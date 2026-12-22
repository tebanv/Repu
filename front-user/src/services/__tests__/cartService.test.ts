import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { HttpError } from '../httpClient';
import {
  classifyCartSyncError,
  clearServerCart,
  getActiveServerCart,
  getServerCart,
  setServerItemQuantity,
} from '../cartService';

// Carrito de `ms-orders` con cantidad absoluta (docs/PLAN-PEDIDOS.md §2.2).

function jsonResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    headers: new Headers({ 'content-type': 'application/json' }),
    json: async () => body,
    text: async () => JSON.stringify(body),
  } as unknown as Response;
}

function cart(items: Array<{ id: string; productId: string; quantity: number; unitPrice?: number }>) {
  return {
    id: 'cart-1',
    companyId: 's1',
    items: items.map((item) => ({
      productName: `Producto ${item.productId}`,
      unitPrice: 1000.4,
      subtotal: 0,
      ...item,
    })),
    total: 5000.6,
  };
}

const notFound = (code: string) => jsonResponse({ code, message: code, details: {} }, 404);

let fetchMock: ReturnType<typeof vi.fn>;
const calls = () =>
  fetchMock.mock.calls.map(([url, init]) => {
    const body = (init as RequestInit).body;
    return `${(init as RequestInit).method} ${url}${body ? ` ${body}` : ''}`;
  });

beforeEach(() => {
  fetchMock = vi.fn();
  vi.stubGlobal('fetch', fetchMock);
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('cartService — lectura y adaptador', () => {
  it('adapta el carrito y redondea el dinero a COP', async () => {
    fetchMock.mockResolvedValue(jsonResponse(cart([{ id: 'i1', productId: 'p1', quantity: 2 }])));

    const result = await getServerCart('s1');

    expect(result).toEqual({
      storeId: 's1',
      items: [{ productId: 'p1', name: 'Producto p1', unitPrice: 1000, quantity: 2 }],
      total: 5001,
    });
    expect(calls()[0]).toBe('GET /ms-orders/api/cart?companyId=s1');
  });

  it('CART_NOT_FOUND → null', async () => {
    fetchMock.mockResolvedValue(notFound('CART_NOT_FOUND'));
    await expect(getServerCart('s1')).resolves.toBeNull();
  });
});

describe('cartService — descubrir el carrito activo', () => {
  it('lee sin companyId e informa la tienda del carrito', async () => {
    fetchMock.mockResolvedValue(jsonResponse(cart([{ id: 'i1', productId: 'p1', quantity: 2 }])));
    await expect(getActiveServerCart()).resolves.toMatchObject({ storeId: 's1' });
    expect(calls()).toEqual(['GET /ms-orders/api/cart']);
  });

  it('CART_NOT_FOUND → null', async () => {
    fetchMock.mockResolvedValue(notFound('CART_NOT_FOUND'));
    await expect(getActiveServerCart()).resolves.toBeNull();
  });
});

describe('cartService — cantidad absoluta', () => {
  it('fija la cantidad con un solo PUT, sin leer antes el carrito', async () => {
    fetchMock.mockResolvedValue(jsonResponse(cart([{ id: 'i1', productId: 'p1', quantity: 3 }])));

    const result = await setServerItemQuantity('s1', 'p1', 3);

    expect(calls()).toEqual([
      'PUT /ms-orders/api/cart/items/p1 {"companyId":"s1","quantity":3}',
    ]);
    expect(result.items[0].quantity).toBe(3);
  });

  it('cantidad 0 quita; acepta la respuesta sin carrito (id null)', async () => {
    fetchMock.mockResolvedValue(jsonResponse({ id: null, companyId: 's1', items: [], total: 0 }));

    await expect(setServerItemQuantity('s1', 'p1', 0)).resolves.toEqual({
      storeId: 's1',
      items: [],
      total: 0,
    });
    expect(calls()).toEqual([
      'PUT /ms-orders/api/cart/items/p1 {"companyId":"s1","quantity":0}',
    ]);
  });

  it('tras un error de red, el reintento repite la misma cantidad absoluta', async () => {
    fetchMock
      .mockRejectedValueOnce(new TypeError('Failed to fetch')) // el PUT pudo aplicarse
      .mockResolvedValueOnce(jsonResponse(cart([{ id: 'i1', productId: 'p1', quantity: 3 }])));

    await expect(setServerItemQuantity('s1', 'p1', 3)).rejects.toThrow('Failed to fetch');
    await setServerItemQuantity('s1', 'p1', 3);

    expect(calls()[1]).toBe(calls()[0]);
  });

  it('INSUFFICIENT_STOCK: informa la cantidad absoluta disponible', async () => {
    fetchMock.mockResolvedValue(
      jsonResponse({ code: 'INSUFFICIENT_STOCK', message: 'x', details: { available: 3 } }, 409),
    );
    await expect(setServerItemQuantity('s1', 'p1', 5)).rejects.toMatchObject({
      name: 'CartStockError',
      available: 3,
    });
  });
});

describe('cartService — vaciar', () => {
  it('comprueba la tienda y vacía con un solo DELETE', async () => {
    fetchMock
      .mockResolvedValueOnce(jsonResponse(cart([{ id: 'i1', productId: 'p1', quantity: 1 }])))
      .mockResolvedValueOnce(jsonResponse(undefined, 204));

    await clearServerCart('s1');

    expect(calls()).toEqual(['GET /ms-orders/api/cart?companyId=s1', 'DELETE /ms-orders/api/cart']);
  });

  it('no borra el carrito activo de otra tienda', async () => {
    fetchMock.mockResolvedValue(
      jsonResponse({ code: 'STORE_CONFLICT', message: 'x', details: {} }, 409),
    );
    await clearServerCart('s1');
    expect(calls()).toEqual(['GET /ms-orders/api/cart?companyId=s1']);
  });

  it('sin carrito no envía DELETE; un error de red se propaga', async () => {
    fetchMock.mockResolvedValueOnce(notFound('CART_NOT_FOUND'));
    await clearServerCart('s1');
    expect(calls()).toHaveLength(1);

    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'));
    await expect(clearServerCart('s1')).rejects.toThrow('Failed to fetch');
  });
});

describe('cartService — clasificación de errores', () => {
  it.each([
    [new HttpError(404, 'x', undefined, 'PRODUCT_NOT_AVAILABLE'), 'product_unavailable'],
    [new HttpError(404, 'x', undefined, 'COMPANY_NOT_FOUND'), 'store_unavailable'],
    [new HttpError(409, 'x', undefined, 'STORE_CONFLICT'), 'store_conflict'],
    [new HttpError(401, 'x'), 'unauthorized'],
    [new HttpError(503, 'x'), 'retryable'],
    [new TypeError('Failed to fetch'), 'retryable'],
    [new HttpError(400, 'x', undefined, 'INVALID_REQUEST'), 'rejected'],
  ])('%s → %s', (error, kind) => {
    expect(classifyCartSyncError(error)).toBe(kind);
  });
});
