/**
 * Landing pública "La página sin batería" (componente de servidor).
 *
 * Estructura:
 *   Compuerta (flujo normal)
 *   Show: teatro sticky con s1–s7 apiladas + pista de espaciadores con los
 *         view-timelines (ver SCENES en landingWorld.ts)
 *   Cierre (flujo normal)
 *
 * Modo (`data-lx` en #lx), decidido por un script en línea ANTES del primer
 * pintado (sin parpadeo ni error de hidratación):
 *   sda → CSS scroll-driven animations (Chrome/Edge/Samsung 115+, Safari 26+)
 *   io  → respaldo: escenas en secuencia con transiciones por IntersectionObserver
 *   rm  → prefers-reduced-motion: escenas estáticas, sin transiciones
 * Sin JS no hay atributo: se ve el respaldo estático completo.
 * `?respaldo=1` fuerza `io` para probar el respaldo en cualquier navegador.
 */

import type { CSSProperties } from 'react';
import { LANDING_COPY } from '@/lib/landingContent';
import { SNAP_BEATS, THEATER_SCENES, buildLandingKeyframesCss } from '@/lib/landingWorld';
import LandingController from './LandingController';
import Gate from './scenes/Gate';
import SceneArrival from './scenes/SceneArrival';
import SceneCity from './scenes/SceneCity';
import SceneClosing from './scenes/SceneClosing';
import { ScenePin, SceneShop, SceneStranded } from './scenes/StoryScenes';
import { ChargeMeter, SkipLink, SoundToggle } from './ui/Chrome';
import SellDialogHost from './ui/SellDialogHost';

const BOOT = `(function(){try{var r=document.currentScript.parentElement;var m=window.matchMedia;var rm=m('(prefers-reduced-motion: reduce)').matches;var c=window.CSS&&CSS.supports;var sda=c&&CSS.supports('animation-timeline: scroll()')&&CSS.supports('animation-range: 0% 100%')&&CSS.supports('timeline-scope: --a');var f=/[?&]respaldo=1/.test(location.search);r.setAttribute('data-lx',rm?'rm':(sda&&!f)?'sda':'io');r.setAttribute('data-pointer',m('(pointer: fine)').matches?'fine':'coarse');}catch(e){}})();`;

/** Keyframes de la moto, cámara y medidor: se calculan en build (página estática). */
const KEYFRAMES = buildLandingKeyframesCss();

export default function Landing() {
  return (
    <div id="lx" className="lx-root" data-city="bogota" suppressHydrationWarning>
      <script dangerouslySetInnerHTML={{ __html: BOOT }} />
      <style dangerouslySetInnerHTML={{ __html: KEYFRAMES }} />
      <LandingController />

      <div className="lx-chrome">
        <SoundToggle />
        <SkipLink />
      </div>
      <ChargeMeter />

      <main>
        <Gate />
        <div className="lx-show">
          <div className="lx-theater">
            <SceneStranded />
            <ScenePin />
            <SceneShop />
            <SceneCity />
            <SceneArrival />
          </div>
          <div className="lx-track" aria-hidden="true">
            {THEATER_SCENES.map((s) => (
              <div key={s.id} id={`lx-tl-${s.id}`} className={`lx-tl lx-tl-${s.id}`} style={{ '--len': s.len } as CSSProperties}>
                {/* Paradas del scroll (ver SNAP_BEATS): marcadores vacíos. */}
                {SNAP_BEATS[s.id as keyof typeof SNAP_BEATS].map((p, i) => (
                  <i
                    key={p}
                    id={i === 0 ? `lx-beat-${s.id}` : undefined}
                    className="lx-snap"
                    style={{ '--p': p } as CSSProperties}
                  />
                ))}
              </div>
            ))}
          </div>
        </div>
        <SceneClosing />
      </main>

      <SellDialogHost />
      {/* Anuncios importantes (porcentaje por hitos, arranque del carro). */}
      <p id="lx-live" className="lx-sr" aria-live="polite" />
      <noscript>
        <p className="lx-sr">{LANDING_COPY.meta.description}</p>
      </noscript>
    </div>
  );
}
