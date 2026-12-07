'use client';

/**
 * Interfaz fija y discreta de la landing:
 * - "Saltar": enlace real a `#cierre` (funciona sin JS); con JS mueve el foco
 *   al título del cierre para lectores de pantalla y teclado.
 * - Sonido: solo se activa por elección del visitante.
 * - Medidor de batería: el relleno lo anima CSS (scroll-driven) y el número lo
 *   escribe LandingController; aquí solo está el marcado.
 */

import { Volume2, VolumeX } from 'lucide-react';
import { LANDING_COPY } from '@/lib/landingContent';
import useLandingStore from '@/store/landingStore';
import { enableAudio } from '../engine/audio';

const copy = LANDING_COPY.chrome;

export function SkipLink() {
  return (
    <a
      href="#cierre"
      className="lx-skip"
      aria-label={copy.skipLabel}
      onClick={(e) => {
        const target = document.getElementById('cierre');
        if (!target) return;
        e.preventDefault();
        target.scrollIntoView({ behavior: 'instant', block: 'start' });
        document.getElementById('cierre-title')?.focus({ preventScroll: true });
        history.replaceState(null, '', '#cierre');
      }}
    >
      {copy.skip}
    </a>
  );
}

export function SoundToggle() {
  const sound = useLandingStore((s) => s.sound);
  const setSound = useLandingStore((s) => s.setSound);
  return (
    <button
      type="button"
      className="lx-sound"
      aria-pressed={sound}
      aria-label={sound ? copy.soundOn : copy.soundOff}
      onClick={() => {
        if (sound) setSound(false);
        else setSound(enableAudio());
      }}
    >
      {sound ? <Volume2 aria-hidden="true" size={18} /> : <VolumeX aria-hidden="true" size={18} />}
    </button>
  );
}

export function ChargeMeter() {
  return (
    <div
      id="lx-meter"
      className="lx-meter"
      role="meter"
      aria-label={copy.meterLabel}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={0}
    >
      <span className="lx-meter-cell" aria-hidden="true">
        <span id="lx-meter-fill" className="lx-meter-fill" />
      </span>
      <span id="lx-meter-num" className="lx-meter-num" aria-hidden="true">
        0 %
      </span>
    </div>
  );
}
