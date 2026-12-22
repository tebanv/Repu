// src/services/cartService.ts
// Carrito del servidor en `ms-orders` (docs/PLAN-PEDIDOS.md §2.2 y §3).
//
// Expone una API de **cantidad absoluta** (`setServerItemQuantity`): el store
// dice "este producto debe quedar en N" y `PUT /api/cart/items/{productId}` lo
// fija en una sola petición. Al ser idempotente, el store puede agrupar ráfagas
// de clics y reintentar tras un error de red sin duplicar unidades.
//
// El servidor mantiene un único carrito activo por usuario. El módulo no guarda
// estado: cada respuesta trae el carrito completo.

import { HttpError, httpClient } from './httpClient';

const CART_BASE = '/ms-orders/api/cart';

// --- Respuesta cruda de `ms-orders` ---

interface CartItemResponse {
  productId: string;
  productName?: string | null;
  unitPrice?: number | string | null;
  quantity: number;
  subtotal?: number | string | null;
  /** Stock disponible (C4); `0` si está agotado o desactivado. */
  maxQuantity?: number | null;
}

interface CartResponse {
  companyId: string;
  items?: CartItemResponse[] | null;
  total?: number | string | null;
}

// --- Modelo que consume el store ---

export interface ServerCartItem {
  productId: string;
  name: string | null;
  /** Precio actual en COP enteros (`COALESCE(oferta, base)` del servidor). */
  unitPrice: number;
  quantity: number;
  /** Máximo que el servidor permite hoy; ausente si no lo informa. */
  maxQuantity?: number;
}

export interface ServerCart {
  storeId: string;
  items: ServerCartItem[];
  /** Total del servidor en COP enteros. */
  total: number;
}

/** Cómo debe reaccionar el store ante un error de sincronización. */
export type CartSyncErrorKind =
  /** El producto ya no está disponible para esa tienda: quitarlo del carrito. */
  | 'product_unavailable'
  /** La tienda no existe o está inactiva: vaciar el carrito. */
  | 'store_unavailable'
  /** El servidor no tiene stock para la cantidad pedida: ajustarla y avisar. */
  | 'insufficient_stock'
  /** El carrito activo del servidor es de otra tienda: conservar el pendiente. */
  | 'store_conflict'
  /** Sesión vencida: lo maneja el flujo global de auth. */
  | 'unauthorized'
  /** Red o 5xx: conservar el cambio pendiente y reintentar. */
  | 'retryable'
  /** Otro 4xx: el servidor rechazó el cambio; volver al estado del servidor. */
  | 'rejected';

/** Stock insuficiente, con la cantidad total (absoluta) que sí se puede pedir. */
export class CartStockError extends HttpError {
  readonly available: number;

  constructor(source: HttpError, available: number) {
    super(source.status, source.message, source.payload, source.code);
    this.name = 'CartStockError';
    this.available = available;
  }
}

/** `details.available` del error de `ms-orders`; `null` si no viene. */
function readAvailable(error: HttpError): number | null {
  const details = (error.payload as { details?: { available?: unknown } } | undefined)?.details;
  const value = details?.available;
  return typeof value === 'number' && Number.isFinite(value) ? Math.max(0, Math.floor(value)) : null;
}

function toCop(value: unknown): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? Math.max(0, Math.round(parsed)) : 0;
}

/** Adaptador `CartResponse` → `ServerCart`. Exportado para pruebas. */
export function toServerCart(raw: CartResponse): ServerCart {
  const items = (raw.items ?? []).map((item) => ({
    productId: item.productId,
    name: item.productName?.trim() || null,
    unitPrice: toCop(item.unitPrice),
    quantity: Math.max(0, Math.floor(Number(item.quantity) || 0)),
    maxQuantity:
      typeof item.maxQuantity === 'number' ? Math.max(0, Math.floor(item.maxQuantity)) : undefined,
  }));
  return { storeId: raw.companyId, items, total: toCop(raw.total) };
}

export function classifyCartSyncError(error: unknown): CartSyncErrorKind {
  if (!(error instanceof HttpError)) return 'retryable';
  if (error.status === 401) return 'unauthorized';
  if (error.code === 'PRODUCT_NOT_AVAILABLE') return 'product_unavailable';
  if (error.code === 'COMPANY_NOT_FOUND') return 'store_unavailable';
  if (error instanceof CartStockError) return 'insufficient_stock';
  if (error.code === 'STORE_CONFLICT') return 'store_conflict';
  if (error.status >= 500 || error.status === 408 || error.status === 429) return 'retryable';
  return 'rejected';
}

// --- Operaciones ---

async function readCart(path: string): Promise<ServerCart | null> {
  try {
    return toServerCart(await httpClient.get<CartResponse>(path));
  } catch (error) {
    if (error instanceof HttpError && error.code === 'CART_NOT_FOUND') return null;
    throw error;
  }
}

/**
 * Carrito activo del usuario, sea de la tienda que sea. `null` si no hay.
 * Permite descubrirlo en un dispositivo sin carrito local.
 */
export function getActiveServerCart(): Promise<ServerCart | null> {
  return readCart(CART_BASE);
}

/**
 * Carrito activo de una tienda. `null` si no existe; `STORE_CONFLICT` si el
 * carrito activo tiene productos de otra.
 */
export function getServerCart(storeId: string): Promise<ServerCart | null> {
  return readCart(`${CART_BASE}?companyId=${encodeURIComponent(storeId)}`);
}

/**
 * Deja `productId` con exactamente `quantity` unidades en el carrito de la
 * tienda (`0` lo quita) y devuelve el carrito resultante del servidor.
 */
export async function setServerItemQuantity(
  storeId: string,
  productId: string,
  quantity: number,
): Promise<ServerCart> {
  try {
    const raw = await httpClient.put<CartResponse>(
      `${CART_BASE}/items/${encodeURIComponent(productId)}`,
      { companyId: storeId, quantity: Math.max(0, Math.floor(quantity)) },
    );
    return toServerCart(raw);
  } catch (error) {
    if (error instanceof HttpError && error.code === 'INSUFFICIENT_STOCK') {
      // En `PUT`, `available` ya es la cantidad total que se puede pedir.
      const available = readAvailable(error);
      if (available !== null) throw new CartStockError(error, available);
    }
    throw error;
  }
}

/**
 * Vacía el carrito de una tienda en el servidor.
 *
 * `DELETE /api/cart` borra el carrito activo sin importar la tienda, así que
 * antes se comprueba que sea el de `storeId`: un vaciado pendiente no debe
 * llevarse el carrito que el usuario abrió en otra tienda desde otro dispositivo.
 */
export async function clearServerCart(storeId: string): Promise<void> {
  try {
    const cart = await getServerCart(storeId);
    if (!cart || cart.items.length === 0) return;
  } catch (error) {
    // El carrito activo es de otra tienda: en esta no hay nada que vaciar.
    if (classifyCartSyncError(error) === 'store_conflict') return;
    throw error;
  }
  await httpClient.delete<void>(CART_BASE);
}
