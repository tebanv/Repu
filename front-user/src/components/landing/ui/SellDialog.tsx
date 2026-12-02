'use client';

/**
 * Formulario "Vender con Repu" (chunk diferido: solo se descarga con la
 * primera intención de abrirlo).
 *
 * - <dialog> nativo con showModal(): foco atrapado, Esc y capa superior sin
 *   librerías.
 * - Validación en cliente con la misma función que usará el servidor
 *   (`validateMerchantLead`). El envío pasa por `leadService` (Zero-Coupling).
 * - Primera barrera anti-bots: campo trampa oculto + tiempo mínimo de llenado.
 *   TODO(seguridad): el servidor debe revalidarlos y limitar envíos.
 * - Alternativa siempre visible: WhatsApp con el mensaje prellenado.
 */

import { AnimatePresence, LazyMotion, domAnimation, m } from 'framer-motion';
import { X } from 'lucide-react';
import { useEffect, useId, useRef, useState, type FormEvent } from 'react';
import { LANDING_COPY, LEAD_CITY_OPTIONS, MERCHANT_TYPE_OPTIONS, PRIVACY_POLICY_URL } from '@/lib/landingContent';
import { validateMerchantLead, type LeadFormValues } from '@/lib/leadValidation';
import { buildWhatsappUrl, submitMerchantLead } from '@/services/leadService';
import type { MerchantLeadErrors, MerchantLeadInput } from '@/types';

const copy = LANDING_COPY.sellForm;
type Status = 'idle' | 'sending' | 'received' | 'not-ready' | 'error';

const EMPTY: LeadFormValues = { storeName: '', city: '', whatsapp: '', merchantType: '', dataConsent: false };

export default function SellDialog({ source, onClose }: { source: MerchantLeadInput['source']; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement | null>(null);
  const openedAt = useRef(0);
  const honeypot = useRef<HTMLInputElement | null>(null);
  const [values, setValues] = useState<LeadFormValues>(EMPTY);
  const [errors, setErrors] = useState<MerchantLeadErrors>({});
  const [status, setStatus] = useState<Status>('idle');
  const uid = useId();
  const fid = (name: string) => `${uid}-${name}`;

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    openedAt.current = performance.now();
    if (!dialog.open) dialog.showModal();
    const onCancel = () => onClose();
    dialog.addEventListener('close', onCancel);
    return () => dialog.removeEventListener('close', onCancel);
  }, [onClose]);

  const set = <K extends keyof LeadFormValues>(key: K, value: LeadFormValues[K]) => {
    setValues((v) => ({ ...v, [key]: value }));
    if (errors[key as keyof MerchantLeadErrors]) setErrors((e) => ({ ...e, [key]: undefined }));
  };

  const cityLabel = LEAD_CITY_OPTIONS.find((c) => c.value === values.city)?.label ?? '';
  const typeLabel = MERCHANT_TYPE_OPTIONS.find((t) => t.value === values.merchantType)?.label ?? '';
  const whatsappUrl = buildWhatsappUrl(copy.whatsappMessage(values.storeName.trim(), cityLabel, typeLabel));

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (status === 'sending') return;
    const result = validateMerchantLead(values);
    if (!result.ok) {
      setErrors(result.errors);
      // Foco al primer campo con error (orden visual).
      const first = (['storeName', 'city', 'whatsapp', 'merchantType', 'dataConsent'] as const).find((k) => result.errors[k]);
      if (first) document.getElementById(fid(first))?.focus();
      return;
    }
    setStatus('sending');
    const res = await submitMerchantLead(
      { ...result.value, source },
      { honeypot: honeypot.current?.value ?? '', elapsedMs: performance.now() - openedAt.current }
    );
    if (res.ok) setStatus('received');
    else if (res.code === 'LEAD_NOT_CONFIGURED' || res.code === 'LEAD_REJECTED') setStatus('not-ready');
    else setStatus('error');
  };

  const errorFor = (k: keyof MerchantLeadErrors) =>
    errors[k] ? (
      <span id={fid(`${k}-err`)} className="lx-field-err">
        {errors[k]}
      </span>
    ) : null;
  const describedBy = (k: keyof MerchantLeadErrors, hint?: string) =>
    [errors[k] ? fid(`${k}-err`) : null, hint ?? null].filter(Boolean).join(' ') || undefined;

  return (
    <dialog ref={ref} className="lx-dialog" aria-labelledby={fid('title')} aria-describedby={fid('intro')}>
      <LazyMotion features={domAnimation}>
        <div className="lx-dialog-head">
          <h2 id={fid('title')} className="lx-dialog-title">
            {copy.title}
          </h2>
          <button type="button" className="lx-dialog-close" onClick={() => ref.current?.close()} aria-label={copy.close}>
            <X aria-hidden="true" size={20} />
          </button>
        </div>
        <p id={fid('intro')} className="lx-dialog-intro">
          {copy.intro}
        </p>
        {/* TODO(negocio): la oferta sale de MERCHANT_LAUNCH_OFFER; confirmar antes de publicar. */}
        <p className="lx-dialog-offer">{copy.offer}</p>

        <form className="lx-form" onSubmit={onSubmit} noValidate>
          <div className="lx-field">
            <label htmlFor={fid('storeName')}>{copy.storeName}</label>
            <input
              id={fid('storeName')}
              name="storeName"
              autoComplete="organization"
              maxLength={80}
              value={values.storeName}
              onChange={(e) => set('storeName', e.target.value)}
              aria-invalid={Boolean(errors.storeName)}
              aria-describedby={describedBy('storeName')}
            />
            {errorFor('storeName')}
          </div>
          <div className="lx-field-row">
            <div className="lx-field">
              <label htmlFor={fid('city')}>{copy.city}</label>
              <select
                id={fid('city')}
                name="city"
                value={values.city}
                onChange={(e) => set('city', e.target.value)}
                aria-invalid={Boolean(errors.city)}
                aria-describedby={describedBy('city')}
              >
                <option value="">{copy.choose}</option>
                {LEAD_CITY_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
              {errorFor('city')}
            </div>
            <div className="lx-field">
              <label htmlFor={fid('merchantType')}>{copy.merchantType}</label>
              <select
                id={fid('merchantType')}
                name="merchantType"
                value={values.merchantType}
                onChange={(e) => set('merchantType', e.target.value)}
                aria-invalid={Boolean(errors.merchantType)}
                aria-describedby={describedBy('merchantType')}
              >
                <option value="">{copy.choose}</option>
                {MERCHANT_TYPE_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
              {errorFor('merchantType')}
            </div>
          </div>
          <div className="lx-field">
            <label htmlFor={fid('whatsapp')}>{copy.whatsapp}</label>
            <input
              id={fid('whatsapp')}
              name="whatsapp"
              type="tel"
              inputMode="tel"
              autoComplete="tel-national"
              maxLength={20}
              value={values.whatsapp}
              onChange={(e) => set('whatsapp', e.target.value)}
              aria-invalid={Boolean(errors.whatsapp)}
              aria-describedby={describedBy('whatsapp', fid('whatsapp-hint'))}
            />
            <span id={fid('whatsapp-hint')} className="lx-field-hint">
              {copy.whatsappHint}
            </span>
            {errorFor('whatsapp')}
          </div>
          {/* Campo trampa: invisible para personas y lectores de pantalla. */}
          <div className="lx-hp" aria-hidden="true">
            <label htmlFor={fid('website')}>Sitio web</label>
            <input ref={honeypot} id={fid('website')} name="website" tabIndex={-1} autoComplete="off" />
          </div>
          <div className="lx-field lx-check">
            <input
              id={fid('dataConsent')}
              name="dataConsent"
              type="checkbox"
              checked={values.dataConsent}
              onChange={(e) => set('dataConsent', e.target.checked)}
              aria-invalid={Boolean(errors.dataConsent)}
              aria-describedby={describedBy('dataConsent')}
            />
            <label htmlFor={fid('dataConsent')}>
              {copy.consent}{' '}
              {/* TODO(legal): PRIVACY_POLICY_URL es un marcador. */}
              <a href={PRIVACY_POLICY_URL} target="_blank" rel="noopener noreferrer">
                {copy.consentLink}
              </a>
              .
            </label>
            {errorFor('dataConsent')}
          </div>

          <div className="lx-form-actions">
            <button type="submit" className="lx-btn lx-btn-primary" disabled={status === 'sending'}>
              {status === 'sending' ? copy.sending : copy.submit}
            </button>
            {whatsappUrl && (
              <a className="lx-btn lx-btn-ghost" href={whatsappUrl} target="_blank" rel="noopener noreferrer">
                {copy.whatsappAlt}
              </a>
            )}
          </div>

          <div aria-live="polite" className="lx-form-status">
            <AnimatePresence mode="wait">
              {status !== 'idle' && status !== 'sending' && (
                <m.p
                  key={status}
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  transition={{ duration: 0.25 }}
                  data-status={status}
                >
                  {status === 'received'
                    ? copy.success
                    : status === 'error'
                      ? copy.error
                      : whatsappUrl
                        ? copy.notReady
                        : copy.notReadyNoWhatsapp}
                </m.p>
              )}
            </AnimatePresence>
          </div>
        </form>
      </LazyMotion>
    </dialog>
  );
}
