/**
 * Escenas 1–3 (componentes de servidor: su HTML llega completo e indexable).
 * Todo el movimiento es CSS scroll-driven (`landing.css`); en el respaldo cada
 * escena muestra su "fotograma de reposo".
 *
 * Hilo de luz entre cortes: el punto cian del pin (fin de la escena 2) cae en
 * el mismo lugar de la pantalla que el LED de la tablet (inicio de la 3).
 */

import type { CSSProperties } from 'react';
import { DEMO_BATTERY, LANDING_COPY } from '@/lib/landingContent';
import Car from '../art/Car';
import { BatteryMini, Finger, Shop } from '../art/Scenery';
import Flashlight from './Flashlight';
import SceneSection from './SceneSection';

/** Rango de aparición de una línea dentro del tramo de su escena (en %). */
const range = (a: number, b: number) => ({ '--a': `${a}%`, '--b': `${b}%` }) as CSSProperties;

/* ------------------------------------------------------------------ */
/* Escena 1 — "Click-click"                                            */
/* ------------------------------------------------------------------ */

export function SceneStranded() {
  const copy = LANDING_COPY.stranded;
  return (
    <SceneSection id="s1" label={copy.title} description={copy.carAlt} className="lx-type-1">
      <div className="lx-shot">
        <div className="lx-car-pos">
          <div className="lx-car-push">
            <Car className="lx-car" />
          </div>
        </div>
        <span className="lx-ground" aria-hidden="true" />
      </div>
      <Flashlight />
      <div className="lx-shot lx-copy-top">
        <h2 className="lx-title lx-s1-title">
          <span className="lx-when-off">{copy.title}</span>
          <span className="lx-when-on">{copy.titleIgnited}</span>
        </h2>
      </div>
      <p className="lx-hint lx-s1-hint lx-js-only" aria-hidden="true">
        <span className="lx-hint-touch">{copy.hintTouch}</span>
        <span className="lx-hint-pointer">{copy.hintPointer}</span>
      </p>
    </SceneSection>
  );
}

/* ------------------------------------------------------------------ */
/* Escena 2 — El pin                                                   */
/* ------------------------------------------------------------------ */

export function ScenePin() {
  const copy = LANDING_COPY.pin;
  return (
    <SceneSection id="s2" label={copy.title} description={copy.sceneAlt} className="lx-type-2">
      <div className="lx-shot">
        <span className="lx-streets" aria-hidden="true" />
        <div className="lx-car-pos">
          <div className="lx-s2-car">
            <Car rim className="lx-car" />
          </div>
        </div>
        <figure className="lx-card" aria-hidden="true">
          <BatteryMini />
          <figcaption>
            <strong>{DEMO_BATTERY.name}</strong>
            <span className="lx-card-specs">
              {DEMO_BATTERY.voltage} · {DEMO_BATTERY.cca} · {DEMO_BATTERY.warranty}
            </span>
            <span className="lx-card-fit">{DEMO_BATTERY.fit}</span>
          </figcaption>
          <span className="lx-card-btn">
            <span className="lx-card-btn-a">{copy.cta}</span>
            <span className="lx-card-btn-b">{copy.confirmed}</span>
          </span>
          <span className="lx-ripple" />
          <span className="lx-finger">
            <Finger />
          </span>
        </figure>
      </div>
      {/* Hilo de luz: el pin no se funde al salir; el LED de la escena 3 nace en el mismo punto. */}
      <span className="lx-pin" aria-hidden="true" />
      <div className="lx-shot lx-copy-top">
        <h2 className="lx-title lx-s2-title">{copy.title}</h2>
      </div>
      {/* Texto real del producto para buscadores y lectores (la ficha es ilustración). */}
      <p className="lx-sr">
        {DEMO_BATTERY.name}: {DEMO_BATTERY.voltage}, {DEMO_BATTERY.cca}, {DEMO_BATTERY.warranty}. {DEMO_BATTERY.fit}.
      </p>
    </SceneSection>
  );
}

/* ------------------------------------------------------------------ */
/* Escena 3 — El local despierta                                       */
/* ------------------------------------------------------------------ */

export function SceneShop() {
  const copy = LANDING_COPY.shop;
  const perkRanges: Array<[number, number]> = [
    [40, 56],
    [55, 71],
    [70, 86],
    [85, 100],
  ];
  return (
    <SceneSection id="s3" label={copy.title} description={copy.sceneAlt} className="lx-type-3">
      <div className="lx-shot">
        <div className="lx-shop-cam">
          <Shop />
          {/* La batería del pedido sale de la repisa (pieza aparte para animarla). */}
          <span className="lx-shop-lift" aria-hidden="true" />
          {/* Bordes de repisa y mostrador que se tiñen de púrpura (HTML: animar
              rects SVG obligaría a repintar todo el dibujo en cada frame). */}
          {['23.33%', '46.67%', '70%'].map((top) => (
            <i key={top} className="lx-edge" style={{ top }} aria-hidden="true" />
          ))}
          <i className="lx-edge lx-edge-counter" aria-hidden="true" />
          <div className="lx-tablet" aria-hidden="true">
            <span className="lx-tablet-led" />
            <span className="lx-tablet-text">
              {copy.tablet}
              <small>
                {DEMO_BATTERY.voltage} · {DEMO_BATTERY.cca}
              </small>
            </span>
          </div>
        </div>
        <span className="lx-shop-glow" aria-hidden="true" />
      </div>
      <div className="lx-shot lx-copy-top">
        <h2 className="lx-title lx-s3-title">{copy.title}</h2>
      </div>
      <div className="lx-shot lx-copy-bottom">
        <p className="lx-kicker lx-s3-kicker">{copy.kicker}</p>
        <ul className="lx-perks">
          {copy.perks.map((perk, i) => (
            <li key={perk} className="lx-perk" style={range(...perkRanges[i])}>
              {perk}
            </li>
          ))}
        </ul>
      </div>
    </SceneSection>
  );
}
