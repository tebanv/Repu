/**
 * Escenas 4 y 5 — La ruta y las luces de la ciudad (un solo escenario).
 *
 * Cámara: `.lx-tilt` inclina el plano y `.lx-cam` lo traslada; la moto vive
 * DENTRO del plano y usa el mismo timeline que la cámara, así quedan
 * sincronizadas en el compositor (sin temblor). Sus keyframes vienen de
 * `buildLandingKeyframesCss()`.
 *
 * La línea magenta son segmentos rectos que crecen con `scale` (compositor)
 * en el rango de scroll en que la moto los recorre; las ventanas se encienden
 * con opacidad cuando la moto pasa. ~30 nodos animados en total.
 */

import type { CSSProperties } from 'react';
import { LANDING_COPY } from '@/lib/landingContent';
import {
  CAR_POINT,
  CITY_CAM,
  ROUTE,
  ROUTE_PERK_RANGES,
  SHOP_POINT,
  STAGE_3D,
  WORLD_H,
  WORLD_W,
  routeLightClusters,
  routeSegments,
} from '@/lib/landingWorld';
import Moto from '../art/Moto';
import { SkylineBogota, SkylineMedellin } from '../art/Scenery';
import CityCanvas from './CityCanvas';
import { CityPicker, CityStores } from './CityControls';
import SceneSection from './SceneSection';

const SEGMENTS = routeSegments();
const CLUSTERS = routeLightClusters();

const at = (x: number, y: number) => ({ left: `${x}px`, top: `${y}px` });

/**
 * Fotograma de reposo (respaldo y movimiento reducido): ciudad abierta, ruta
 * completa y moto junto al carro. En scroll-driven las animaciones lo pisan.
 */
const END = ROUTE[ROUTE.length - 1];
const REST = {
  tilt: { rotate: `x ${CITY_CAM.tilt}deg` } as CSSProperties,
  cam: {
    width: WORLD_W,
    height: WORLD_H,
    transform: `translate3d(${-CITY_CAM.x * CITY_CAM.scale}px, ${-CITY_CAM.y * CITY_CAM.scale}px, 0) scale(${CITY_CAM.scale})`,
  } as CSSProperties,
  moto: { transform: `translate3d(${END.x}px, ${END.y}px, 0)` } as CSSProperties,
};

export default function SceneCity() {
  const route = LANDING_COPY.route;
  const lights = LANDING_COPY.lights;
  const perkRanges = ROUTE_PERK_RANGES;
  const stageStyle = {
    perspective: `${STAGE_3D.perspective}px`,
    perspectiveOrigin: `${STAGE_3D.originX * 100}% ${STAGE_3D.originY * 100}%`,
    '--focus-x': `${STAGE_3D.focusX * 100}%`,
    '--focus-y': `${STAGE_3D.focusY * 100}%`,
  } as CSSProperties;

  return (
    <SceneSection id="s45" label={route.title} description={route.sceneAlt} className="lx-type-4 lx-city-stage">
      <div className="lx-shot lx-city-world">
        {/* Capa de la llegada (escena 7): escala hacia el carro. Separada de
            .lx-city-world para que ningún elemento lleve dos animaciones
            con timelines distintos (WebKit no las aplicaba bien). */}
        <div className="lx-dive" style={stageStyle}>
          <div className="lx-sky" aria-hidden="true">
            <SkylineBogota />
            <SkylineMedellin />
          </div>
          <div className="lx-tilt" aria-hidden="true" style={REST.tilt}>
            <div className="lx-cam" style={REST.cam}>
              <CityCanvas />
              {CLUSTERS.map((c) => (
                <i
                  key={`${c.x}-${c.y}`}
                  className="lx-cluster"
                  style={{ ...at(c.x, c.y), '--a': `${c.at}%`, '--b': `${c.at + 3}%` } as CSSProperties}
                />
              ))}
              {SEGMENTS.map((s) => (
                <i
                  key={`${s.x}-${s.y}`}
                  className="lx-seg"
                  style={
                    {
                      ...at(s.x, s.y),
                      width: `${s.len}px`,
                      rotate: `${s.angle}deg`,
                      '--a': `${s.from}%`,
                      '--b': `${s.to}%`,
                    } as CSSProperties
                  }
                />
              ))}
              <i className="lx-mark lx-mark-shop" style={at(SHOP_POINT.x, SHOP_POINT.y)} />
              <i className="lx-mark lx-mark-car" style={at(CAR_POINT.x, CAR_POINT.y)} />
              <div className="lx-moto" style={REST.moto}>
                <Moto />
              </div>
            </div>
          </div>
          <span className="lx-fog" aria-hidden="true" />
          {/* Escena 5: locales de ejemplo y "¿Tu local?". Dentro del mundo para
              que la proyección use su tamaño también en el respaldo. */}
          <CityStores />
        </div>
      </div>

      {/* Escena 4: titular y ventajas para el usuario, una a la vez. */}
      <div className="lx-shot lx-copy-top lx-route-copy">
        <h2 className="lx-title lx-s4-title">{route.title}</h2>
      </div>
      <div className="lx-shot lx-copy-bottom lx-route-copy">
        <p className="lx-kicker lx-s4-kicker">{route.kicker}</p>
        <ul className="lx-perks">
          {route.perks.map((perk, i) => (
            <li
              key={perk}
              className="lx-perk"
              style={{ '--a': `${perkRanges[i][0]}%`, '--b': `${perkRanges[i][1]}%` } as CSSProperties}
            >
              {perk}
            </li>
          ))}
        </ul>
      </div>
      <div className="lx-picker-wrap">
        <CityPicker />
      </div>

      {/* Escena 5: la ciudad se enciende. */}
      <div className="lx-shot lx-copy-top lx-lights-copy">
        <h2 className="lx-title lx-s5-title">{lights.title}</h2>
      </div>
      <div className="lx-shot lx-copy-bottom lx-lights-copy lx-offer">
        <p className="lx-offer-line">{lights.offer}</p>
        <p className="lx-offer-wait">{lights.waitlist}</p>
      </div>
    </SceneSection>
  );
}
