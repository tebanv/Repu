'use client';

/**
 * Escena 0 — Portada. Mismo nombre e ícono del login (pin + rayo, "REPU" en
 * Chakra Petch con degradado) sobre un campo de limaduras entre los bornes de
 * una batería (`GateField`). El sonido ya está activado por defecto; se apaga
 * con el botón de la esquina. Solo invita a deslizar.
 *
 * El enlace inferior lleva a la primera parada del scroll (o a la escena 1
 * en el respaldo); sin JS es un ancla normal a `#lx-s1`.
 */

import { LANDING_COPY } from '@/lib/landingContent';
import RepuPin from '../art/RepuPin';
import GateField from './GateField';

const copy = LANDING_COPY.gate;

export default function Gate() {
  const go = (e: React.MouseEvent<HTMLAnchorElement>) => {
    e.preventDefault();
    const sda = document.getElementById('lx')?.dataset.lx === 'sda';
    const target = document.getElementById(sda ? 'lx-beat-s1' : 'lx-s1');
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    target?.scrollIntoView({ behavior: reduce ? 'instant' : 'smooth', block: 'start' });
  };

  return (
    <section id="lx-gate" className="lx-gate" aria-labelledby="lx-gate-title">
      <GateField />
      <span className="lx-sr">{copy.fieldAlt}</span>
      <div className="lx-gate-inner">
        {/* Pin de mapa (destino) y rayo (energía): el ícono del login. */}
        <RepuPin gradientId="lx-gate-grad" className="lx-gate-icon" pinClassName="lx-gate-pin" boltClassName="lx-gate-bolt" />
        <h1 id="lx-gate-title" className="lx-gate-title">
          <span className="lx-gate-brand">{copy.title}</span>
          <span className="lx-gate-sub">{copy.subtitle}</span>
        </h1>
      </div>
      <a href="#lx-s1" className="lx-gate-cue" onClick={go}>
        <span className="lx-hint-touch">{copy.cueTouch}</span>
        <span className="lx-hint-pointer">{copy.cuePointer}</span>
        <noscript>
          <span>{copy.cueTouch}</span>
        </noscript>
        <svg className="lx-gate-chevron" viewBox="0 0 24 24" fill="none" aria-hidden="true" focusable="false">
          <path d="M6 9l6 6 6-6" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </a>
    </section>
  );
}
