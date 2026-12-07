// src/services/leadService.ts
// Registro de comercios desde la landing pública ("Vender con Repu").
//
// Punto ÚNICO de integración del formulario con la red (Zero-Coupling: la UI
// no hace fetch). Hoy NO envía nada: no existe todavía un endpoint en los
// microservicios para recibir prospectos, y el contrato no se inventa.
//
// TODO(backend): cuando exista el endpoint (p. ej. en ms-companies o un
// servicio de prospectos), implementar aquí `submitMerchantLead` con
// `httpClient`, revalidando en servidor con la misma regla de
// `src/lib/leadValidation.ts`.
// TODO(seguridad): antes de activar el envío, agregar en el servidor
// anti-bots (desafío o token), límite de envíos por IP/teléfono y
// deduplicación; el cliente solo deja un campo trampa (`honeypot`) y un tiempo
// mínimo de llenado como primera barrera, que el servidor debe revalidar.
// TODO(caché): las respuestas de este endpoint no deben cachearse.

import type { ActionResult, MerchantLeadInput } from '@/types';

/** Metadatos anti-bots que el cliente adjunta y el servidor debe revalidar. */
export interface LeadAntiBotMeta {
  /** Valor del campo trampa oculto; un humano lo deja vacío. */
  honeypot: string;
  /** Milisegundos entre abrir el formulario y enviarlo. */
  elapsedMs: number;
}

export type LeadSubmitCode = 'LEAD_RECEIVED' | 'LEAD_NOT_CONFIGURED' | 'LEAD_REJECTED';

/** Menos de este tiempo de llenado se trata como envío automatizado. */
export const MIN_FILL_MS = 2500;

/**
 * Envía el prospecto. Mientras no haya endpoint devuelve `LEAD_NOT_CONFIGURED`
 * sin tocar la red, y la UI ofrece WhatsApp como alternativa. Nunca simula un
 * éxito: un comercio no debe creer que quedó registrado si no fue así.
 */
export async function submitMerchantLead(
  lead: MerchantLeadInput,
  meta: LeadAntiBotMeta
): Promise<ActionResult> {
  if (meta.honeypot.trim() !== '' || meta.elapsedMs < MIN_FILL_MS) {
    // Respuesta indistinguible para el bot; no se registra nada.
    return { ok: false, code: 'LEAD_REJECTED' satisfies LeadSubmitCode };
  }
  void lead; // TODO(backend): enviar `lead` al endpoint real.
  return { ok: false, code: 'LEAD_NOT_CONFIGURED' satisfies LeadSubmitCode };
}

/**
 * Número de WhatsApp de ventas, de `NEXT_PUBLIC_WHATSAPP_NUMBER` (público por
 * diseño: aparece en el enlace). Formato internacional sin "+", p. ej. 573001234567.
 * TODO(negocio): definir el número en el entorno de despliegue.
 */
export function getSalesWhatsappNumber(): string | null {
  const raw = process.env.NEXT_PUBLIC_WHATSAPP_NUMBER?.replace(/\D/g, '') ?? '';
  return /^\d{10,15}$/.test(raw) ? raw : null;
}

/** Enlace `wa.me` con mensaje prellenado, o null si no hay número configurado. */
export function buildWhatsappUrl(message: string, number = getSalesWhatsappNumber()): string | null {
  if (!number) return null;
  return `https://wa.me/${number}?text=${encodeURIComponent(message)}`;
}
