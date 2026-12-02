'use client';

/**
 * Orquestador invisible de la landing.
 *
 * - Mide las secciones y publica en `scrollBus` la escena activa y su
 *   progreso (una lectura por frame, coalescida con rAF; listener pasivo).
 * - Escribe el porcentaje de batería (texto + aria) solo cuando cambia de entero.
 * - Dispara los hitos de sonido y vibración de cada escena, una sola vez.
 * - Arranca el carro en la escena 7 (`ARRIVAL_PHASE.ignite`): sonido,
 *   vibración, batería al 100 % y anuncio.
 * - Refleja el estado discreto del store en atributos del contenedor raíz
 *   (`data-ignited`, `data-city`, `data-scene`): así el CSS
 *   reacciona sin re-renderizar React.
 * - En modo respaldo (`io`/`rm`) añade `.lx-in` a cada escena con
 *   IntersectionObserver.
 */

import { useEffect } from 'react';
import { ARRIVAL_PHASE, SCENES, ROUTE_PHASE, batteryAt, type SceneId } from '@/lib/landingWorld';
import { LANDING_COPY } from '@/lib/landingContent';
import useLandingStore from '@/store/landingStore';
import { publishScroll } from './engine/scrollBus';
import {
  disableAudio,
  enableAudio,
  isAudioRunning,
  onAudioRunningChange,
  playCrackle,
  playCrankFail,
  playEngineStart,
  playNotify,
  setDrone,
  setMotoThrottle,
  suspendAudio,
} from './engine/audio';
import { createScrollStepper } from './engine/scrollStepper';
import { HAPTIC, vibrate } from './engine/haptics';

const MILESTONES = [25, 50, 75];

export default function LandingController() {
  useEffect(() => {
    const root = document.getElementById('lx');
    if (!root) return;
    const mode = root.dataset.lx ?? 'io';
    const sticky = mode === 'sda';

    const meter = document.getElementById('lx-meter');
    const meterNum = document.getElementById('lx-meter-num');
    const meterFill = document.getElementById('lx-meter-fill');
    const live = document.getElementById('lx-live');

    // En scroll-driven se miden los espaciadores de la pista (dan el ritmo);
    // en el respaldo, las escenas mismas. El cierre siempre va en el flujo.
    const theater = root.querySelector<HTMLElement>('.lx-theater');
    const sections = SCENES.map((s) => {
      const spacer = sticky ? document.getElementById(`lx-tl-${s.id}`) : null;
      return { id: s.id, el: spacer ?? document.getElementById(`lx-${s.id}`), flow: !spacer };
    }).filter((s): s is { id: SceneId; el: HTMLElement; flow: boolean } => s.el !== null);

    let geo: { id: SceneId; top: number; len: number; h: number; flow: boolean }[] = [];
    let vh = window.innerHeight;

    const measure = () => {
      vh = window.innerHeight;
      const y = window.scrollY;
      const stageH = theater?.offsetHeight || vh;
      geo = sections
        .map(({ id, el, flow }) => {
          const r = el.getBoundingClientRect();
          return { id, flow, top: r.top + y, h: el.offsetHeight, len: Math.max(1, el.offsetHeight - stageH) };
        })
        // La llegada no existe en el respaldo (display: none): no cuenta.
        .filter((g) => g.h > 0);
    };

    // --- Estado de hitos (una sola vez por visita) ---
    const fired = new Set<string>();
    let lastPct = -1;
    let lastScene = '';
    let lastY = window.scrollY;
    let lastT = performance.now();
    let velocity = 0;
    let raf = 0;
    let idleTimer = 0;

    const announce = (text: string) => {
      if (live) live.textContent = text;
    };

    const frame = () => {
      raf = 0;
      const y = window.scrollY;
      const now = performance.now();
      const dt = Math.max(1, now - lastT);
      velocity = velocity * 0.75 + ((y - lastY) / dt) * 0.25;
      lastY = y;
      lastT = now;

      // Escena activa: la última cuyo tramo ya empezó.
      let scene: SceneId | 'gate' = 'gate';
      let p = 0;
      const progress: Partial<Record<SceneId, number>> = {};
      for (const g of geo) {
        // Pista: progreso dentro del tramo fijo. Flujo normal (respaldo y
        // cierre): la línea media del viewport recorre la sección.
        const local = g.flow ? (y + vh * 0.5 - g.top) / g.h : (y - g.top) / g.len;
        progress[g.id] = Math.max(0, Math.min(1, local));
        if (local >= 0) {
          scene = g.id;
          p = progress[g.id]!;
        }
      }

      const state = useLandingStore.getState();
      const ignited = state.ignited;
      const pct = ignited ? 100 : Math.round(batteryAt(scene, p));

      if (pct !== lastPct) {
        if (meterNum) meterNum.textContent = `${pct} %`;
        meter?.setAttribute('aria-valuenow', String(pct));
        // En scroll-driven CSS el relleno lo anima el compositor; aquí solo en respaldo.
        if (!sticky && meterFill) meterFill.style.scale = `${pct / 100} 1`;
        for (const m of MILESTONES) {
          if (lastPct >= 0 && lastPct < m && pct >= m && !fired.has(`m${m}`)) {
            fired.add(`m${m}`);
            announce(LANDING_COPY.chrome.meterAnnounce(m));
          }
        }
        lastPct = pct;
      }

      if (scene !== lastScene) {
        root.dataset.scene = scene;
        lastScene = scene;
      }

      // --- Hitos por escena ---
      if (scene === 's1' && p > 0.1 && !fired.has('crank')) {
        fired.add('crank');
        playCrankFail();
        vibrate([...HAPTIC.crankFail]);
        root.classList.add('lx-crank');
        window.setTimeout(() => root.classList.remove('lx-crank'), 1400);
      }
      if (scene === 's3' && p > 0.18 && !fired.has('notify')) {
        fired.add('notify');
        playNotify();
      }
      // La cámara cruza el pin: el carro arranca.
      if (scene === 's7' && p >= ARRIVAL_PHASE.ignite && !ignited) {
        state.ignite();
        playCrackle();
        playEngineStart();
        vibrate([...HAPTIC.ignite]);
        announce(LANDING_COPY.arrival.announce);
      }
      // Llegar al cierre sin pasar por la llegada (Saltar, respaldo): la
      // página queda encendida sin la secuencia.
      if (scene === 's8' && !ignited) state.ignite();

      // --- Capas continuas de sonido ---
      if (state.sound) {
        setDrone(scene === 'gate' || scene === 's1' ? 0 : ignited ? 0.25 : pct / 100);
        const inRoute = scene === 's45' && p > ROUTE_PHASE.start && p < ROUTE_PHASE.end;
        setMotoThrottle(inRoute ? Math.min(1, Math.abs(velocity) / 2.2) : 0);
      }

      publishScroll({ scene, p, progress, velocity, y });

      // Sin eventos nuevos, el acelerador vuelve a ralentí.
      window.clearTimeout(idleTimer);
      idleTimer = window.setTimeout(() => {
        velocity = 0;
        schedule();
      }, 140);
    };

    const schedule = () => {
      if (!raf) raf = window.requestAnimationFrame(frame);
    };

    measure();
    schedule();

    // Rueda: un gesto = una parada (solo con las animaciones de scroll).
    const stepper = sticky ? createScrollStepper(root) : null;

    const onResize = () => {
      measure();
      stepper?.measure();
      schedule();
    };
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', onResize, { passive: true });
    const ro = new ResizeObserver(onResize);
    ro.observe(root);

    // --- Respaldo sin scroll-driven animations ---
    let io: IntersectionObserver | null = null;
    if (!sticky) {
      io = new IntersectionObserver(
        (entries) => {
          for (const e of entries) {
            if (e.isIntersecting) {
              e.target.classList.add('lx-in');
              io?.unobserve(e.target);
            }
          }
        },
        { threshold: 0.2 }
      );
      root.querySelectorAll('.lx-sec').forEach((el) => io?.observe(el));
    }

    // --- Store → atributos del DOM ---
    const apply = (s: ReturnType<typeof useLandingStore.getState>) => {
      root.dataset.city = s.city;
      if (s.ignited) root.dataset.ignited = 'true';
      else delete root.dataset.ignited;
    };
    apply(useLandingStore.getState());
    const unsub = useLandingStore.subscribe((s, prev) => {
      apply(s);
      if (prev.sound && !s.sound) disableAudio();
      if (s.ignited !== prev.ignited) schedule();
    });

    const onVisibility = () => suspendAudio(document.hidden);
    document.addEventListener('visibilitychange', onVisibility);

    // --- Sonido activado por defecto ---
    // El navegador solo deja arrancar audio dentro de un gesto de activación
    // (toque, clic o tecla; el scroll con rueda no cuenta). Se intenta en cada
    // uno hasta que suene. El botón de sonido decide por sí mismo.
    const syncAudioAttr = () => {
      const on = useLandingStore.getState().sound;
      root.dataset.audio = !on ? 'off' : isAudioRunning() ? 'on' : 'waiting';
    };
    const unlock = (e: Event) => {
      if (!useLandingStore.getState().sound || isAudioRunning()) return;
      const target = e.target as Element | null;
      if (target?.closest?.('.lx-sound')) return;
      if (!enableAudio()) useLandingStore.getState().setSound(false);
    };
    const UNLOCK_EVENTS = ['pointerdown', 'pointerup', 'touchend', 'keydown', 'click'] as const;
    UNLOCK_EVENTS.forEach((t) => window.addEventListener(t, unlock, { capture: true, passive: true }));
    const offAudio = onAudioRunningChange(syncAudioAttr);
    const unsubSound = useLandingStore.subscribe((s, prev) => {
      if (s.sound !== prev.sound) syncAudioAttr();
    });
    syncAudioAttr();

    return () => {
      window.cancelAnimationFrame(raf);
      window.clearTimeout(idleTimer);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', onResize);
      document.removeEventListener('visibilitychange', onVisibility);
      UNLOCK_EVENTS.forEach((t) => window.removeEventListener(t, unlock, { capture: true }));
      offAudio();
      unsubSound();
      stepper?.destroy();
      ro.disconnect();
      io?.disconnect();
      unsub();
    };
  }, []);

  return null;
}
