import { afterEach, describe, expect, it, vi } from 'vitest';
import { MIN_FILL_MS, buildWhatsappUrl, getSalesWhatsappNumber, submitMerchantLead } from '../leadService';
import type { MerchantLeadInput } from '@/types';

const lead: MerchantLeadInput = {
  storeName: 'Baterías Puente Viejo',
  city: 'bogota',
  whatsapp: '3001234567',
  merchantType: 'baterias',
  dataConsent: true,
  source: 'closing',
};

describe('leadService (placeholder sin endpoint)', () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
  });

  it('no toca la red y nunca simula un éxito', async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal('fetch', fetchSpy);
    const result = await submitMerchantLead(lead, { honeypot: '', elapsedMs: MIN_FILL_MS + 1 });
    expect(result).toEqual({ ok: false, code: 'LEAD_NOT_CONFIGURED' });
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it('descarta envíos con el campo trampa lleno o demasiado rápidos', async () => {
    expect((await submitMerchantLead(lead, { honeypot: 'http://spam', elapsedMs: 9000 })).code).toBe('LEAD_REJECTED');
    expect((await submitMerchantLead(lead, { honeypot: '', elapsedMs: 300 })).code).toBe('LEAD_REJECTED');
  });

  it('lee el número de WhatsApp del entorno y descarta valores inválidos', () => {
    vi.stubEnv('NEXT_PUBLIC_WHATSAPP_NUMBER', '+57 300 123 4567');
    expect(getSalesWhatsappNumber()).toBe('573001234567');
    vi.stubEnv('NEXT_PUBLIC_WHATSAPP_NUMBER', 'abc');
    expect(getSalesWhatsappNumber()).toBeNull();
    vi.stubEnv('NEXT_PUBLIC_WHATSAPP_NUMBER', '');
    expect(getSalesWhatsappNumber()).toBeNull();
  });

  it('arma el enlace wa.me con el mensaje codificado', () => {
    expect(buildWhatsappUrl('Hola & ¿qué tal?', '573001234567')).toBe(
      'https://wa.me/573001234567?text=Hola%20%26%20%C2%BFqu%C3%A9%20tal%3F'
    );
    expect(buildWhatsappUrl('Hola', null)).toBeNull();
  });
});
