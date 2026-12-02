'use client';

/**
 * Escena 8 — Cierre. Una sola pregunta y dos botones que respiran.
 *
 * - "Pedir ahora" es un enlace real a /mapa (funciona sin JS). Con JS, el
 *   escenario hace zoom hacia el botón antes de navegar: entras a la app.
 *   La sesión la resuelve el guard de la app, no la landing.
 * - El medidor de batería se "abre" y se convierte en el botón de pedir
 *   (comparten forma: cápsula con borne).
 */

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';
import { APP_ENTRY_PATH, LANDING_COPY, LOGIN_PATH, PRIVACY_POLICY_URL } from '@/lib/landingContent';
import SceneSection from './SceneSection';
import SellButton from '../ui/SellButton';

const copy = LANDING_COPY.closing;

export default function SceneClosing() {
  const router = useRouter();

  useEffect(() => {
    // Precarga del mapa cuando el navegador esté libre (no compite con la escena).
    const id = window.setTimeout(() => router.prefetch(APP_ENTRY_PATH), 4000);
    return () => window.clearTimeout(id);
  }, [router]);

  const enterApp = (e: React.MouseEvent<HTMLAnchorElement>) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    e.preventDefault();
    const root = document.getElementById('lx');
    const btn = e.currentTarget.getBoundingClientRect();
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (root) {
      root.style.setProperty('--lx-zoom-x', `${btn.left + btn.width / 2}px`);
      root.style.setProperty('--lx-zoom-y', `${btn.top + btn.height / 2}px`);
      root.classList.add('lx-leaving');
    }
    window.setTimeout(() => router.push(APP_ENTRY_PATH), reduced ? 120 : 460);
  };

  return (
    <SceneSection id="s8" label={copy.question} className="lx-type-8 lx-closing lx-closing-sec" anchorId="cierre">
      <span className="lx-aurora" aria-hidden="true" />
      <div className="lx-closing-inner">
        <h2 id="cierre-title" className="lx-title lx-s8-title" tabIndex={-1}>
          {copy.question}
        </h2>
        <div className="lx-ctas">
          <div className="lx-cta-col">
            <Link href={APP_ENTRY_PATH} prefetch={false} className="lx-cta lx-cta-order" onClick={enterApp}>
              <span className="lx-cta-label">{copy.order}</span>
              <span className="lx-cta-nub" aria-hidden="true" />
            </Link>
            <p className="lx-cta-hint">{copy.orderHint}</p>
          </div>
          <div className="lx-cta-col">
            <SellButton source="closing" className="lx-cta lx-cta-sell">
              <span className="lx-cta-label">{copy.sell}</span>
            </SellButton>
            <p className="lx-cta-hint">{copy.sellHint}</p>
          </div>
        </div>
        <Link href={LOGIN_PATH} className="lx-login">
          {copy.login}
        </Link>
      </div>
      <footer className="lx-foot">
        <span>© Repu · {copy.cities}</span>
        {/* TODO(legal): PRIVACY_POLICY_URL es un marcador; ver landingContent.ts. */}
        <a href={PRIVACY_POLICY_URL}>{copy.privacy}</a>
      </footer>
    </SceneSection>
  );
}
