import { beforeEach, describe, expect, it, vi } from 'vitest';
import { HttpError } from '@/services/httpClient';
import type { ServerCart } from '@/services/cartService';
import type { CartProductInput } from '@/types';

// Sincronización `cartStore` ↔ carrito del servidor (docs/PLAN-PEDIDOS.md §2.2).
// Se simulan las funciones de red de cartService; la clasificación de errores
// es la real.
vi.mock('@/services/cartService', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/services/cartService')>();
  return {
    ...actual,
    getActiveServerCart: vi.fn(),
    getServerCart: vi.fn(),
    setServerItemQuantity: vi.fn(),
    clearServerCart: vi.fn(),
  };
});

import * as cartService from '@/services/cartService';
import useCartStore, { reconcileWithServerCart, resetCartSyncForTests } from '../cartStore';

const service = vi.mocked(cartService);

function product(overrides: Partial<CartProductInput> = {}): CartProductInput {
  return { id: 'p1', name: 'Batería', price: 100, stock: 20, storeId: 's1', storeSlug: 't1', storeName: 'T1', ...overrides };
}

function serverCart(storeId: string, items: Array<[string, number, number?]>): ServerCart {
  return {
    storeId,
    total: 0,
    items: items.map(([productId, quantity, unitPrice = 100]) => ({
      productId,
      name: `Server ${productId}`,
      unitPrice,
      quantity,
    })),
  };
}

/** Simula un servidor que guarda exactamente lo que se le envía. */
function echoServer() {
  const carts = new Map<string, Map<string, number>>();
  service.setServerItemQuantity.mockImplementation(async (storeId, productId, quantity) => {
    const cart = carts.get(storeId) ?? new Map<string, number>();
    if (quantity > 0) cart.set(productId, quantity);
    else cart.delete(productId);
    carts.set(storeId, cart);
    return serverCart(storeId, [...cart.entries()]);
  });
  return carts;
}

beforeEach(() => {
  resetCartSyncForTests();
  vi.clearAllMocks();
  service.getActiveServerCart.mockResolvedValue(null);
  service.getServerCart.mockResolvedValue(null);
  service.clearServerCart.mockResolvedValue(undefined);
  localStorage.clear();
  useCartStore.setState({
    storeId: null,
    storeSlug: null,
    storeName: null,
    items: [],
    itemCount: 0,
    subtotal: 0,
    lastUpdatedAt: null,
    cartNotice: null,
    hasHydrated: true,
    pendingSync: [],
    pendingClearStoreIds: [],
    syncStatus: 'idle',
  });
});

describe('cartStore ↔ ms-orders — envío', () => {
  it('una ráfaga de cambios sobre un producto es una sola petición con la cantidad final', async () => {
    echoServer();
    const store = useCartStore.getState();
    store.addItem(product(), 1);
    for (let quantity = 2; quantity <= 6; quantity += 1) {
      useCartStore.getState().updateQuantity('p1', quantity);
    }

    expect(useCartStore.getState().syncStatus).toBe('syncing');
    const result = await useCartStore.getState().flushSync();

    expect(service.setServerItemQuantity).toHaveBeenCalledTimes(1);
    expect(service.setServerItemQuantity).toHaveBeenCalledWith('s1', 'p1', 6);
    expect(result).toEqual({ ok: true, pendingCount: 0 });
    expect(useCartStore.getState().pendingSync).toEqual([]);
    expect(useCartStore.getState().syncStatus).toBe('idle');
  });

  it('la respuesta actualiza el precio con el del servidor', async () => {
    service.setServerItemQuantity.mockResolvedValue(serverCart('s1', [['p1', 2, 90]]));
    useCartStore.getState().addItem(product(), 2);

    await useCartStore.getState().flushSync();

    expect(useCartStore.getState().items[0].price).toBe(90);
    expect(useCartStore.getState().subtotal).toBe(180);
  });

  it('quitar el último producto vacía el carrito del servidor en lugar de enviar cantidad 0', async () => {
    echoServer();
    useCartStore.getState().addItem(product(), 1);
    useCartStore.getState().removeItem('p1');

    await useCartStore.getState().flushSync();

    expect(service.setServerItemQuantity).not.toHaveBeenCalled();
    expect(service.clearServerCart).toHaveBeenCalledWith('s1');
    expect(useCartStore.getState().pendingClearStoreIds).toEqual([]);
  });

  it('vaciar y cambiar de tienda: vacía la tienda anterior y luego agrega en la nueva', async () => {
    echoServer();
    useCartStore.getState().addItem(product(), 1);
    await useCartStore.getState().flushSync();

    useCartStore.getState().clearCart();
    useCartStore.getState().addItem(product({ id: 'p9', storeId: 's2' }), 1);
    await useCartStore.getState().flushSync();

    expect(service.clearServerCart).toHaveBeenCalledWith('s1');
    expect(service.setServerItemQuantity).toHaveBeenLastCalledWith('s2', 'p9', 1);
    expect(service.clearServerCart.mock.invocationCallOrder[0]).toBeLessThan(
      service.setServerItemQuantity.mock.invocationCallOrder.at(-1) as number,
    );
  });

  it('resetAfterCheckout no vacía el servidor (el carrito ya quedó CONVERTIDO)', async () => {
    echoServer();
    useCartStore.getState().addItem(product(), 1);
    await useCartStore.getState().flushSync();

    useCartStore.getState().resetAfterCheckout();
    await useCartStore.getState().flushSync();

    expect(service.clearServerCart).not.toHaveBeenCalled();
    expect(useCartStore.getState().items).toEqual([]);
  });
});

describe('cartStore ↔ ms-orders — errores', () => {
  it('error de red: el cambio queda pendiente y se reintenta en el siguiente flush', async () => {
    service.setServerItemQuantity
      .mockRejectedValueOnce(new TypeError('Failed to fetch'))
      .mockResolvedValueOnce(serverCart('s1', [['p1', 2]]));
    useCartStore.getState().addItem(product(), 2);

    const first = await useCartStore.getState().flushSync();
    expect(first).toEqual({ ok: false, pendingCount: 1 });
    expect(useCartStore.getState().syncStatus).toBe('error');
    expect(useCartStore.getState().items[0].quantity).toBe(2); // no se pierde el cambio local

    const second = await useCartStore.getState().flushSync();
    expect(second.ok).toBe(true);
    expect(useCartStore.getState().syncStatus).toBe('idle');
  });

  it('producto no disponible: se quita y se avisa', async () => {
    service.setServerItemQuantity.mockRejectedValue(
      new HttpError(404, 'x', undefined, 'PRODUCT_NOT_AVAILABLE'),
    );
    useCartStore.getState().addItem(product(), 1);

    await useCartStore.getState().flushSync();

    const state = useCartStore.getState();
    expect(state.items).toEqual([]);
    expect(state.cartNotice?.code).toBe('PRODUCT_UNAVAILABLE');
    expect(state.cartNotice?.message).toContain('Batería');
    expect(state.pendingSync).toEqual([]);
  });

  it('tienda no disponible: se vacía el carrito y se avisa', async () => {
    service.setServerItemQuantity.mockRejectedValue(
      new HttpError(404, 'x', undefined, 'COMPANY_NOT_FOUND'),
    );
    useCartStore.getState().addItem(product(), 1);

    await useCartStore.getState().flushSync();

    expect(useCartStore.getState().items).toEqual([]);
    expect(useCartStore.getState().cartNotice?.code).toBe('STORE_UNAVAILABLE');
  });
});

describe('cartStore ↔ ms-orders — conflicto, vaciado y stock', () => {
  const stockError = (available: number) =>
    new cartService.CartStockError(new HttpError(409, 'x', undefined, 'INSUFFICIENT_STOCK'), available);

  it('STORE_CONFLICT conserva el pendiente y flushSync no responde ok', async () => {
    service.setServerItemQuantity.mockRejectedValue(new HttpError(409, 'x', undefined, 'STORE_CONFLICT'));
    useCartStore.getState().addItem(product(), 1);
    expect(await useCartStore.getState().flushSync()).toEqual({ ok: false, pendingCount: 1 });
    expect(useCartStore.getState().items).toHaveLength(1);
    expect(service.getServerCart).not.toHaveBeenCalled();
  });

  it('un vaciado sin confirmar impide el ok de flushSync', async () => {
    service.clearServerCart.mockRejectedValue(new TypeError('Failed to fetch'));
    useCartStore.setState({ pendingClearStoreIds: ['s0'] });
    expect(await useCartStore.getState().flushSync()).toEqual({ ok: false, pendingCount: 1 });
  });

  it('stock insuficiente: ajusta, avisa y reenvía lo disponible', async () => {
    service.setServerItemQuantity
      .mockRejectedValueOnce(stockError(3))
      .mockResolvedValueOnce(serverCart('s1', [['p1', 3]]));
    useCartStore.getState().addItem(product(), 5);
    await useCartStore.getState().flushSync();
    // El reenvío respeta el debounce; el segundo flush lo vence.
    expect((await useCartStore.getState().flushSync()).ok).toBe(true);
    const state = useCartStore.getState();
    expect(service.setServerItemQuantity).toHaveBeenLastCalledWith('s1', 'p1', 3);
    expect(state.items[0]).toMatchObject({ quantity: 3, stockSnapshot: 3 });
    expect(state.cartNotice?.code).toBe('STOCK_ADJUSTED');
  });

  it('sin stock: quita el producto y avisa', async () => {
    service.setServerItemQuantity.mockRejectedValue(stockError(0));
    useCartStore.getState().addItem(product(), 2);
    expect((await useCartStore.getState().flushSync()).ok).toBe(true);
    expect(useCartStore.getState().items).toEqual([]);
    expect(useCartStore.getState().cartNotice?.title).toBe('Producto agotado');
  });

  it('maxQuantity menor que la cantidad del servidor: ajusta y sube el cambio', async () => {
    const cart = serverCart('s1', [['p1', 5]]);
    cart.items[0].maxQuantity = 2;
    service.getServerCart.mockResolvedValue(cart);
    echoServer();
    useCartStore.setState({ storeId: 's1' });
    await useCartStore.getState().syncWithServer();
    expect((await useCartStore.getState().flushSync()).ok).toBe(true);
    expect(service.setServerItemQuantity).toHaveBeenCalledWith('s1', 'p1', 2);
    expect(useCartStore.getState().items[0].quantity).toBe(2);
    expect(useCartStore.getState().cartNotice?.code).toBe('STOCK_ADJUSTED');
  });
});

describe('cartStore ↔ ms-orders — arranque y reconciliación', () => {
  it('syncWithServer: gana el servidor en lo no pendiente y sube lo pendiente', async () => {
    echoServer().set('s1', new Map([['otro-dispositivo', 2]]));
    useCartStore.setState({
      storeId: 's1',
      items: [
        { productId: 'viejo', name: 'Ya comprado', price: 100, image: null, quantity: 1, stockSnapshot: null, maxPerOrder: null },
        { productId: 'nuevo', name: 'Sin subir', price: 100, image: null, quantity: 3, stockSnapshot: null, maxPerOrder: null },
      ],
      pendingSync: ['nuevo'],
    });
    service.getServerCart.mockResolvedValue(serverCart('s1', [['otro-dispositivo', 2, 50]]));

    await useCartStore.getState().syncWithServer();
    await useCartStore.getState().flushSync();

    const ids = useCartStore.getState().items.map((item) => item.productId).sort();
    expect(ids).toEqual(['nuevo', 'otro-dispositivo']);
    expect(service.setServerItemQuantity).toHaveBeenCalledWith('s1', 'nuevo', 3);
  });

  it('sin carrito local adopta el del servidor, sin reenviarlo', async () => {
    service.getActiveServerCart.mockResolvedValue(serverCart('s1', [['p1', 2, 50]]));

    await useCartStore.getState().syncWithServer();
    expect(await useCartStore.getState().flushSync()).toEqual({ ok: true, pendingCount: 0 });

    const state = useCartStore.getState();
    expect(state).toMatchObject({ storeId: 's1', storeSlug: null, itemCount: 2, subtotal: 100 });
    expect(state.lastUpdatedAt).not.toBeNull(); // sin fecha, el TTL lo descartaría
    expect(service.setServerItemQuantity).not.toHaveBeenCalled();

    // El primer producto de esa tienda completa el contexto que faltaba.
    state.addItem(product({ id: 'p2' }), 1);
    expect(useCartStore.getState()).toMatchObject({ storeSlug: 't1', storeName: 'T1' });
  });

  it('no adopta un carrito que está pendiente de vaciar', async () => {
    useCartStore.setState({ pendingClearStoreIds: ['s1'] });
    service.getActiveServerCart.mockResolvedValue(serverCart('s1', [['p1', 2]]));

    await useCartStore.getState().syncWithServer();
    await useCartStore.getState().flushSync();

    expect(useCartStore.getState().items).toEqual([]);
    expect(service.clearServerCart).toHaveBeenCalledWith('s1');
  });

  it('no mezcla el carrito descubierto con uno empezado durante la lectura', async () => {
    echoServer();
    service.getActiveServerCart.mockImplementation(async () => {
      useCartStore.getState().addItem(product({ id: 'p9', storeId: 's2' }), 1);
      return serverCart('s1', [['p1', 2]]);
    });

    await useCartStore.getState().syncWithServer();

    expect(useCartStore.getState().storeId).toBe('s2');
    expect(useCartStore.getState().items.map((item) => item.productId)).toEqual(['p9']);
  });

  it('syncWithServer concurrente comparte una sola lectura', async () => {
    useCartStore.setState({ storeId: 's1' });
    await Promise.all([
      useCartStore.getState().syncWithServer(),
      useCartStore.getState().syncWithServer(),
    ]);
    expect(service.getServerCart).toHaveBeenCalledTimes(1);
  });

  it('reconcileWithServerCart respeta los productos protegidos', () => {
    useCartStore.setState({
      storeId: 's1',
      items: [{ productId: 'p1', name: 'Local', price: 100, image: null, quantity: 5, stockSnapshot: null, maxPerOrder: null }],
    });
    useCartStore.setState((state) => {
      reconcileWithServerCart(state, serverCart('s1', [['p1', 1, 80]]), new Set(['p1']));
    });

    expect(useCartStore.getState().items[0]).toMatchObject({ quantity: 5, price: 100 });
  });
});
