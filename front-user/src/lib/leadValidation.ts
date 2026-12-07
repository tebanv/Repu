// Validación del formulario "Vender con Repu" (landing pública).
//
// Función pura, sin dependencias de navegador: la usa el cliente y debe poder
// reutilizarla el servidor cuando exista el endpoint (TODO en leadService.ts).
// La validación del cliente es solo UX; el servidor nunca debe confiar en ella.

import type { LeadCity, MerchantLeadErrors, MerchantLeadInput, MerchantType } from '@/types';
import { LANDING_COPY } from './landingContent';

const CITIES: ReadonlySet<LeadCity> = new Set(['bogota', 'medellin', 'otra']);
const TYPES: ReadonlySet<MerchantType> = new Set(['baterias', 'llantas', 'autopartes', 'lubricentro', 'otro']);

/** Caracteres de control y de formato invisibles que no deben llegar a un registro. */
// Se construye desde texto con escapes ASCII: los separadores U+2028/U+2029
// literales romperían un regex en el código fuente.
const CONTROL_CHARS = new RegExp(
  '[\\u0000-\\u001f\\u007f-\\u009f\\u200b-\\u200f\\u2028-\\u202e\\u2060-\\u206f]',
  'g'
);

export function normalizeStoreName(value: string): string {
  return value.replace(CONTROL_CHARS, '').replace(/\s+/g, ' ').trim();
}

/**
 * Normaliza un celular colombiano: acepta espacios, guiones, paréntesis y el
 * prefijo +57/57; devuelve 10 dígitos o null si no es un móvil (empieza por 3).
 */
export function normalizeColombianMobile(value: string): string | null {
  let digits = value.replace(/[\s\-().]/g, '');
  if (digits.startsWith('+')) digits = digits.slice(1);
  if (!/^\d+$/.test(digits)) return null;
  if (digits.length === 12 && digits.startsWith('57')) digits = digits.slice(2);
  return /^3\d{9}$/.test(digits) ? digits : null;
}

export interface LeadFormValues {
  storeName: string;
  city: string;
  whatsapp: string;
  merchantType: string;
  dataConsent: boolean;
}

export type LeadValidationResult =
  | { ok: true; value: Omit<MerchantLeadInput, 'source'> }
  | { ok: false; errors: MerchantLeadErrors };

export function validateMerchantLead(values: LeadFormValues): LeadValidationResult {
  const errors: MerchantLeadErrors = {};
  const msg = LANDING_COPY.validation;

  const storeName = normalizeStoreName(values.storeName ?? '');
  if (storeName.length < 2 || storeName.length > 80) errors.storeName = msg.storeName;

  const city = values.city as LeadCity;
  if (!CITIES.has(city)) errors.city = msg.city;

  const whatsapp = normalizeColombianMobile(values.whatsapp ?? '');
  if (!whatsapp) errors.whatsapp = msg.whatsapp;

  const merchantType = values.merchantType as MerchantType;
  if (!TYPES.has(merchantType)) errors.merchantType = msg.merchantType;

  if (values.dataConsent !== true) errors.dataConsent = msg.dataConsent;

  if (Object.keys(errors).length > 0) return { ok: false, errors };
  return {
    ok: true,
    value: { storeName, city, whatsapp: whatsapp as string, merchantType, dataConsent: true },
  };
}
