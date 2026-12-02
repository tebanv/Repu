'use client';

/**
 * Escena 0 — Compuerta de sonido. Primera pantalla, en el flujo normal (no es
 * un modal): quien hace scroll sin elegir entra sin sonido y nadie queda
 * atrapado. Los dos botones son enlaces a `#lx-s1`, así funcionan sin JS.
 */

import { LANDING_COPY } from '@/lib/landingContent';
import useLandingStore from '@/store/landingStore';
import { enableAudio } from '../engine/audio';

const copy = LANDING_COPY.gate;

export default function Gate() {
  const setSound = useLandingStore((s) => s.setSound);

  const enter = (withSound: boolean) => (e: React.MouseEvent<HTMLAnchorElement>) => {
    e.preventDefault();
    // El AudioContext nace dentro de este gesto (política de autoplay).
    setSound(withSound ? enableAudio() : false);
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    document.getElementById('lx-s1')?.scrollIntoView({ behavior: reduce ? 'instant' : 'smooth', block: 'start' });
  };

  return (
    <section id="lx-gate" className="lx-gate" aria-labelledby="lx-gate-title">
      <div className="lx-gate-inner">
        <h1 id="lx-gate-title" className="lx-gate-title">
          <span className="lx-gate-brand">{copy.title}</span>
          <span className="lx-gate-sub">{copy.subtitle}</span>
        </h1>
        <p className="lx-gate-line">{copy.line}</p>
        <div className="lx-gate-actions">
          <a href="#lx-s1" className="lx-btn lx-btn-primary lx-js-only" onClick={enter(true)}>
            {copy.withSound}
          </a>
          <a href="#lx-s1" className="lx-btn lx-btn-ghost" onClick={enter(false)}>
            {copy.withoutSound}
          </a>
        </div>
        <p className="lx-gate-hint lx-js-only">{copy.hint}</p>
      </div>
      <span className="lx-gate-scroll" aria-hidden="true" />
    </section>
  );
}
