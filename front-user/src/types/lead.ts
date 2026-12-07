// Registro de comercios interesados desde la landing pública ("Vender con Repu").
// No es un contrato del backend: todavía no existe un endpoint que lo reciba
// (TODO en src/services/leadService.ts). Cuando exista, el adaptador vive en el
// servicio y este tipo sigue siendo el contrato de la UI.

export type LeadCity = 'bogota' | 'medellin' | 'otra';

export type MerchantType = 'baterias' | 'llantas' | 'autopartes' | 'lubricentro' | 'otro';

export interface MerchantLeadInput {
  /** Nombre comercial del local. */
  storeName: string;
  city: LeadCity;
  /** Celular colombiano de 10 dígitos (sin +57), normalizado por la validación. */
  whatsapp: string;
  merchantType: MerchantType;
  /** Autorización expresa de tratamiento de datos (Ley 1581 de 2012). */
  dataConsent: boolean;
  /** Desde qué punto de la landing llegó (métrica de producto, sin datos personales). */
  source: 'closing' | 'city-spot' | 'shop-scene';
}

export type MerchantLeadField = 'storeName' | 'city' | 'whatsapp' | 'merchantType' | 'dataConsent';

export type MerchantLeadErrors = Partial<Record<MerchantLeadField, string>>;
