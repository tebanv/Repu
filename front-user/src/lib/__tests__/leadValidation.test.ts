import { describe, expect, it } from 'vitest';
import { normalizeColombianMobile, normalizeStoreName, validateMerchantLead } from '../leadValidation';

const valid = {
  storeName: '  Baterías   Puente Viejo ',
  city: 'bogota',
  whatsapp: '+57 300 123 4567',
  merchantType: 'baterias',
  dataConsent: true,
};

describe('leadValidation', () => {
  it('acepta un registro válido y lo normaliza', () => {
    const result = validateMerchantLead(valid);
    expect(result.ok).toBe(true);
    if (result.ok) {
      expect(result.value.storeName).toBe('Baterías Puente Viejo');
      expect(result.value.whatsapp).toBe('3001234567');
    }
  });

  it.each([
    ['3001234567', '3001234567'],
    ['300-123-4567', '3001234567'],
    ['(300) 123 4567', '3001234567'],
    ['573001234567', '3001234567'],
    ['+573001234567', '3001234567'],
    ['6011234567', null], // fijo, no móvil
    ['300123456', null],
    ['30012345678', null],
    ['300abc4567', null],
  ])('normaliza el celular %s → %s', (input, expected) => {
    expect(normalizeColombianMobile(input)).toBe(expected);
  });

  it('elimina caracteres de control e invisibles del nombre', () => {
    expect(normalizeStoreName('Bate\u200Brías\u0007 La\u202E 45')).toBe('Baterías La 45');
  });

  it('exige la autorización de datos y reporta cada campo inválido', () => {
    const result = validateMerchantLead({ storeName: 'x', city: 'cali', whatsapp: '123', merchantType: 'x', dataConsent: false });
    expect(result.ok).toBe(false);
    if (!result.ok) {
      expect(Object.keys(result.errors).sort()).toEqual(['city', 'dataConsent', 'merchantType', 'storeName', 'whatsapp']);
    }
  });

  it('rechaza nombres demasiado largos', () => {
    expect(validateMerchantLead({ ...valid, storeName: 'a'.repeat(81) }).ok).toBe(false);
  });
});
