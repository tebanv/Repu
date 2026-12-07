'use client';

/**
 * Controles de la escena de la ciudad:
 * - CityPicker: Bogotá / Medellín con un toque (sin geolocalización).
 * - CityStores: locales de ejemplo y puntos "¿Tu local?" como botones 2D
 *   sobre la proyección del plano 3D (`projectWorldPoint`): texto nítido y foco
 *   de teclado normal. Las posiciones se recalculan solo al cambiar el tamaño.
 *   La misma proyección da el punto de fuga de la llegada (`--dive-x/y` en
 *   #lx): el carro en pantalla.
 */

import { useEffect, useRef, type CSSProperties } from 'react';
import { LANDING_CITIES, LANDING_COPY, OPEN_SPOTS, SAMPLE_STORES } from '@/lib/landingContent';
import { CAR_POINT, CITY_CAM, STAGE_3D, projectWorldPoint } from '@/lib/landingWorld';
import useLandingStore from '@/store/landingStore';
import { playTick } from '../engine/audio';
import { HAPTIC, vibrate } from '../engine/haptics';

export function CityPicker() {
  const city = useLandingStore((s) => s.city);
  const setCity = useLandingStore((s) => s.setCity);
  return (
    <div className="lx-picker" role="group" aria-label={LANDING_COPY.route.cityLabel}>
      {LANDING_CITIES.map((c) => (
        <button
          key={c.id}
          type="button"
          aria-pressed={city === c.id}
          onClick={() => setCity(c.id)}
          className="lx-picker-btn"
        >
          {c.label}
        </button>
      ))}
      <span className="lx-sr" aria-live="polite">
        {LANDING_CITIES.find((c) => c.id === city)?.scenery}
      </span>
    </div>
  );
}

export function CityStores() {
  const layer = useRef<HTMLDivElement | null>(null);
  const litSpots = useLandingStore((s) => s.litSpots);
  const lightSpot = useLandingStore((s) => s.lightSpot);
  const openSell = useLandingStore((s) => s.openSell);
  const copy = LANDING_COPY.lights;

  useEffect(() => {
    const el = layer.current;
    const stage = el?.parentElement;
    if (!el || !stage) return;
    const place = () => {
      const width = stage.clientWidth;
      const height = stage.clientHeight;
      const zoom = parseFloat(getComputedStyle(stage).getPropertyValue('--lx-zoom')) || 1;
      const project = (x: number, y: number) =>
        projectWorldPoint({ x, y }, { width, height, zoom, tiltDeg: CITY_CAM.tilt, cam: CITY_CAM, ...STAGE_3D });
      el.querySelectorAll<HTMLElement>('[data-wx]').forEach((node) => {
        const p = project(Number(node.dataset.wx), Number(node.dataset.wy));
        node.style.left = `${p.x.toFixed(1)}px`;
        node.style.top = `${p.y.toFixed(1)}px`;
      });
      const car = project(CAR_POINT.x, CAR_POINT.y);
      const root = document.getElementById('lx');
      root?.style.setProperty('--dive-x', `${car.x.toFixed(1)}px`);
      root?.style.setProperty('--dive-y', `${car.y.toFixed(1)}px`);
    };
    place();
    const ro = new ResizeObserver(place);
    ro.observe(stage);
    return () => ro.disconnect();
  }, []);

  return (
    <div ref={layer} className="lx-stores">
      <p className="lx-stores-tag">{copy.sampleTag}</p>
      {SAMPLE_STORES.map((s, i) => (
        <div
          key={s.id}
          className="lx-store"
          data-wx={s.x}
          data-wy={s.y}
          style={{ '--a': `${76 + i * 2}%`, '--b': `${80 + i * 2}%` } as CSSProperties}
        >
          <span className="lx-store-dot" aria-hidden="true" />
          <span className="lx-store-name">{s.name}</span>
        </div>
      ))}
      {OPEN_SPOTS.map((s, i) => {
        const lit = litSpots.includes(s.id);
        return (
          <button
            key={s.id}
            type="button"
            className="lx-spot"
            data-lit={lit || undefined}
            data-wx={s.x}
            data-wy={s.y}
            style={{ '--a': `${82 + i * 2}%`, '--b': `${86 + i * 2}%` } as CSSProperties}
            aria-label={copy.openSpotLabel}
            onClick={() => {
              lightSpot(s.id);
              playTick();
              vibrate(HAPTIC.tick);
              // La luz propia se ve un instante antes de abrir el formulario.
              window.setTimeout(() => openSell('city-spot'), lit ? 0 : 420);
            }}
          >
            <span className="lx-spot-dot" aria-hidden="true" />
            <span className="lx-spot-name">{copy.openSpot}</span>
          </button>
        );
      })}
    </div>
  );
}
