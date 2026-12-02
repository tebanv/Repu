'use client';

/**
 * Escenas 6 y 7 — Los bornes y LA CHISPA (un solo escenario).
 *
 * Idea propia 1 — "La sonrisa ya estaba ahí": la batería se dibuja en el
 * sistema de coordenadas del logo. El borne + cae sobre el ojo de la "ü", el
 * borne − sobre el guiño, y la calcomanía de la batería es la sonrisa. Al
 * cerrar el circuito la corriente recorre la sonrisa, la cámara se aleja y
 * aparece "Rep": conectaste el logo sin saberlo.
 *
 * Interacción (gestos, no botones):
 * - Arrastrar cada pinza; dentro del radio del borne hay atracción magnética
 *   (tic háptico y zumbido al entrar), y al soltar cerca muerde con "clack".
 * - Orden real de un mecánico: primero el rojo al positivo.
 * - Teclado y tap: cada pinza es un <button>; Enter o un toque la llevan sola.
 * - Si el visitante sigue bajando, los cables se conectan solos: nadie queda
 *   atrapado.
 *
 * Rendimiento: la física corre en rAF SOLO mientras algo se mueve y la escena
 * está visible; las pinzas se mueven con `transform`; los cables son un canvas
 * con dos trazos. La chispa usa opacidad/transform y un solo trazo SVG corto.
 */

import { useEffect, useRef, useState } from 'react';
import { AUTO_CONNECT_AT } from '@/lib/landingWorld';
import { LANDING_COPY } from '@/lib/landingContent';
import useLandingStore from '@/store/landingStore';
import { LOGO_PATHS } from '../art/logoPaths';
import { Rope } from '../engine/rope';
import { subscribeScroll } from '../engine/scrollBus';
import { duck, playClack, playCrackle, playEngineStart, playTick, setMagnet } from '../engine/audio';
import { HAPTIC, vibrate } from '../engine/haptics';
import SceneSection from './SceneSection';

type Color = 'red' | 'black';
type Hint = 'red' | 'black' | 'order' | 'done';

interface Clamp {
  x: number;
  y: number;
  vx: number;
  vy: number;
  angle: number;
  rest: { x: number; y: number };
  term: { x: number; y: number };
  dragging: boolean;
  moved: boolean;
  down: { x: number; y: number };
  grab: { x: number; y: number };
  target: { x: number; y: number };
  connected: boolean;
  inField: boolean;
  auto: { fx: number; fy: number; t0: number; dur: number; done: () => void } | null;
}

/** Largo de la pinza (de la punta al cable), en px CSS. */
/** Alto reservado arriba para la barra fija (44 px de botón + márgenes). */
const CHROME_SAFE = 76;
const CLAMP_LEN = 46;
const MAGNET_R = 96;
const SNAP_R = 42;

const copy = LANDING_COPY.terminals;

function announce(text: string) {
  const live = document.getElementById('lx-live');
  if (live) live.textContent = text;
}

export default function SceneTerminals() {
  const cables = useLandingStore((s) => s.cables);
  const [hint, setHint] = useState<Hint>('red');

  const stageRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const redRef = useRef<HTMLButtonElement | null>(null);
  const blackRef = useRef<HTMLButtonElement | null>(null);
  const posRef = useRef<SVGCircleElement | null>(null);
  const negRef = useRef<SVGCircleElement | null>(null);
  const zapRef = useRef<HTMLSpanElement | null>(null);
  const timers = useRef<number[]>([]);
  const sequenceStarted = useRef(false);

  /* ------------------------- Física e interacción ------------------------- */
  useEffect(() => {
    const stage = stageRef.current?.closest('.lx-stage') as HTMLElement | null;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d');
    const btn = { red: redRef.current, black: blackRef.current };
    const termEl = { red: posRef.current, black: negRef.current };
    if (!stage || !canvas || !ctx || !btn.red || !btn.black || !termEl.red || !termEl.black) return;

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const mk = (): Clamp => ({
      x: 0, y: 0, vx: 0, vy: 0, angle: 0,
      rest: { x: 0, y: 0 }, term: { x: 0, y: 0 },
      dragging: false, moved: false, down: { x: 0, y: 0 }, grab: { x: 0, y: 0 }, target: { x: 0, y: 0 },
      connected: false, inField: false, auto: null,
    });
    const clamps: Record<Color, Clamp> = { red: mk(), black: mk() };
    const ropes: Partial<Record<Color, Rope>> = {};
    let W = 0;
    let H = 0;
    let raf = 0;
    let last = performance.now();
    // `visible` = en pantalla Y es la escena en curso. En modo scroll-driven
    // todas las escenas comparten el teatro (IO las ve "visibles" aunque estén
    // ocultas): ahí manda la escena que publica el controlador.
    let onScreen = false;
    let inScene = document.getElementById('lx')?.dataset.lx !== 'sda';
    let visible = false;
    let measured = false;
    let wokeAt = 0;
    const SETTLE_MS = 2500;

    const allowed = (c: Color) => {
      const state = useLandingStore.getState().cables;
      return c === 'red' ? state === 'idle' : state === 'red';
    };

    const syncConnected = () => {
      const state = useLandingStore.getState().cables;
      clamps.red.connected = state !== 'idle';
      clamps.black.connected = state === 'both';
    };

    /** Mide bornes y escenario (la batería ya está escalada por CSS). */
    const measure = () => {
      const sr = stage.getBoundingClientRect();
      if (sr.width === 0) return;
      W = sr.width;
      H = sr.height;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      syncConnected();
      const spread = Math.min(120, Math.max(46, W * 0.13));
      const lift = Math.min(210, Math.max(120, H * 0.22));
      (['red', 'black'] as Color[]).forEach((c) => {
        const r = termEl[c]!.getBoundingClientRect();
        const k = clamps[c];
        k.term = { x: r.left + r.width / 2 - sr.left, y: r.top + r.height / 2 - sr.top };
        // Nunca bajo la barra superior (sonido / Saltar): la parte alta de la
        // pinza queda a ≥ CHROME_SAFE px del borde.
        k.rest = { x: k.term.x + (c === 'red' ? -spread : spread), y: Math.max(CHROME_SAFE + 78, k.term.y - lift) };
        if (!k.dragging && !k.auto) {
          const p = k.connected ? k.term : k.rest;
          k.x = p.x;
          k.y = p.y;
        }
        const ax = k.rest.x + (c === 'red' ? -26 : 26);
        const ay = -30;
        const length = Math.max(Math.hypot(k.rest.x - ax, k.rest.y - CLAMP_LEN - ay) * 1.18, Math.hypot(k.term.x - ax, k.term.y - CLAMP_LEN - ay) * 1.06);
        const rope = ropes[c];
        if (rope) rope.reset(ax, ay, k.x, k.y - CLAMP_LEN, length);
        else ropes[c] = new Rope(ax, ay, k.x, k.y - CLAMP_LEN, length);
      });
      measured = true;
      wake();
    };

    const toStage = (e: PointerEvent) => {
      const sr = stage.getBoundingClientRect();
      return { x: e.clientX - sr.left, y: e.clientY - sr.top };
    };

    const zap = (c: Color) => {
      const z = zapRef.current;
      if (!z) return;
      const k = clamps[c];
      z.style.translate = `${k.term.x}px ${k.term.y}px`;
      z.classList.remove('is-on');
      void z.offsetWidth; // reinicia la animación de una sola vez
      z.classList.add('is-on');
    };

    const connect = (c: Color) => {
      const k = clamps[c];
      k.connected = true;
      k.auto = null;
      k.x = k.term.x;
      k.y = k.term.y;
      playClack();
      vibrate([...HAPTIC.clack]);
      zap(c);
      setMagnet(0);
      const store = useLandingStore.getState();
      if (c === 'red') {
        store.connectRed();
        setHint('black');
        announce(copy.connectedRed);
      } else {
        store.connectBlack();
        setHint('done');
        announce(copy.connectedBlack);
      }
      wake();
    };

    /** Lleva la pinza sola hasta su borne (teclado, tap o scroll). */
    const requestConnect = (c: Color, after?: () => void) => {
      const k = clamps[c];
      if (k.connected || k.auto) return;
      if (!allowed(c)) {
        setHint('order');
        announce(copy.orderHint);
        timers.current.push(window.setTimeout(() => setHint(useLandingStore.getState().cables === 'idle' ? 'red' : 'black'), 2200));
        return;
      }
      k.auto = {
        fx: k.x,
        fy: k.y,
        t0: performance.now(),
        dur: reduced ? 1 : 520,
        done: () => {
          connect(c);
          after?.();
        },
      };
      wake();
    };

    /* ----------------------------- Bucle ----------------------------- */
    const loop = (now: number) => {
      raf = 0;
      const dt = Math.min(0.034, (now - last) / 1000);
      last = now;
      let busy = false;

      (['red', 'black'] as Color[]).forEach((c) => {
        const k = clamps[c];
        if (k.auto) {
          const t = Math.min(1, (now - k.auto.t0) / k.auto.dur);
          const e = 1 - Math.pow(1 - t, 3);
          // Arco suave hacia el borne: sube un poco y cae, como una mano.
          k.x = k.auto.fx + (k.term.x - k.auto.fx) * e;
          k.y = k.auto.fy + (k.term.y - k.auto.fy) * e - Math.sin(Math.PI * e) * 24;
          busy = true;
          if (t >= 1) k.auto.done();
        } else if (k.dragging) {
          k.x += (k.target.x - k.x) * Math.min(1, dt * 30);
          k.y += (k.target.y - k.y) * Math.min(1, dt * 30);
          busy = true;
        } else if (k.connected) {
          k.x = k.term.x;
          k.y = k.term.y;
        } else {
          // Resorte amortiguado de vuelta al reposo: la pinza "pesa".
          k.vx += (k.rest.x - k.x) * 90 * dt;
          k.vy += (k.rest.y - k.y) * 90 * dt;
          k.vx *= Math.pow(0.0009, dt);
          k.vy *= Math.pow(0.0009, dt);
          k.x += k.vx * dt;
          k.y += k.vy * dt;
          if (Math.abs(k.vx) + Math.abs(k.vy) > 2 || Math.hypot(k.rest.x - k.x, k.rest.y - k.y) > 0.6) busy = true;
        }
      });

      ctx.clearRect(0, 0, W, H);
      (['red', 'black'] as Color[]).forEach((c) => {
        const k = clamps[c];
        const rope = ropes[c];
        if (!rope) return;
        // El cable se ata al extremo superior de la pinza, que gira sobre su
        // punta: (0, -L) rotado θ en coordenadas de pantalla = (L·sinθ, -L·cosθ).
        const ex = k.x + Math.sin(k.angle) * CLAMP_LEN;
        const ey = k.y - Math.cos(k.angle) * CLAMP_LEN;
        // Dos subpasos por frame: más estable con dt grandes (CPU lenta).
        let energy = rope.step(ex, ey, dt / 2);
        energy += rope.step(ex, ey, dt / 2);
        if (energy > 0.004) busy = true;
        // Inclinación de la pinza según el último tramo del cable (±28°).
        const target = k.connected ? 0 : Math.max(-0.5, Math.min(0.5, -rope.endAngle()));
        k.angle += (target - k.angle) * Math.min(1, dt * 12);

        rope.trace(ctx);
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.strokeStyle = '#020617';
        ctx.lineWidth = 9;
        ctx.stroke();
        ctx.strokeStyle = c === 'red' ? '#be123c' : '#1e293b';
        ctx.lineWidth = 6;
        ctx.stroke();
        ctx.strokeStyle = c === 'red' ? 'rgba(253,164,175,0.45)' : 'rgba(148,163,184,0.55)';
        ctx.lineWidth = 1.4;
        ctx.stroke();

        const el = btn[c]!;
        el.style.transform = `translate3d(${(k.x - 32).toFixed(1)}px, ${(k.y - 78).toFixed(1)}px, 0) rotate(${k.angle.toFixed(3)}rad)`;
      });

      // Reposo: sin arrastre ni viaje automático, el cable se da por quieto
      // a los 2,5 s (el Verlet nunca llega a energía cero exacta).
      const handled = clamps.red.dragging || clamps.black.dragging || clamps.red.auto || clamps.black.auto;
      if (!handled && now - wokeAt > SETTLE_MS) busy = false;
      if (busy && visible) raf = requestAnimationFrame(loop);
    };

    function wake() {
      wokeAt = performance.now();
      if (!raf && visible && measured) {
        last = wokeAt;
        raf = requestAnimationFrame(loop);
      }
    }

    /* ---------------------------- Puntero ---------------------------- */
    const handlers = (['red', 'black'] as Color[]).map((c) => {
      const el = btn[c]!;
      const k = clamps[c];
      const down = (e: PointerEvent) => {
        if (k.connected || k.auto || e.button > 0) return;
        el.setPointerCapture(e.pointerId);
        const p = toStage(e);
        k.dragging = true;
        k.moved = false;
        k.down = p;
        k.grab = { x: k.x - p.x, y: k.y - p.y };
        k.target = { x: k.x, y: k.y };
        el.classList.add('is-grabbed');
        wake();
      };
      const move = (e: PointerEvent) => {
        if (!k.dragging) return;
        const p = toStage(e);
        if (Math.hypot(p.x - k.down.x, p.y - k.down.y) > 6) k.moved = true;
        let tx = p.x + k.grab.x;
        let ty = p.y + k.grab.y;
        const d = Math.hypot(k.term.x - tx, k.term.y - ty);
        if (allowed(c) && d < MAGNET_R) {
          // Atracción magnética: suave lejos, firme cerca del borne.
          let m = 1 - d / MAGNET_R;
          m = m * m * (3 - 2 * m);
          tx += (k.term.x - tx) * m * 0.78;
          ty += (k.term.y - ty) * m * 0.78;
          if (!k.inField) {
            k.inField = true;
            playTick();
            vibrate(HAPTIC.tick);
          }
          setMagnet(m);
        } else if (k.inField) {
          k.inField = false;
          setMagnet(0);
        }
        k.target = { x: Math.max(16, Math.min(W - 16, tx)), y: Math.max(CLAMP_LEN + 8, Math.min(H - 8, ty)) };
        wake();
      };
      const up = () => {
        if (!k.dragging) return;
        k.dragging = false;
        k.inField = false;
        el.classList.remove('is-grabbed');
        setMagnet(0);
        const d = Math.hypot(k.term.x - k.x, k.term.y - k.y);
        if (!k.moved) requestConnect(c);
        else if (allowed(c) && d < SNAP_R) connect(c);
        else if (!allowed(c) && d < SNAP_R * 1.6) requestConnect(c); // muestra "Primero el rojo"
        k.vx = 0;
        k.vy = 0;
        wake();
      };
      // Teclado: Enter/Espacio llegan como click con detail 0.
      const click = (e: MouseEvent) => {
        if (e.detail === 0) requestConnect(c);
      };
      el.addEventListener('pointerdown', down);
      el.addEventListener('pointermove', move);
      el.addEventListener('pointerup', up);
      el.addEventListener('pointercancel', up);
      el.addEventListener('click', click);
      return () => {
        el.removeEventListener('pointerdown', down);
        el.removeEventListener('pointermove', move);
        el.removeEventListener('pointerup', up);
        el.removeEventListener('pointercancel', up);
        el.removeEventListener('click', click);
      };
    });

    /* ------------- Visibilidad, tamaño y conexión automática ------------- */
    const setVisible = (next: boolean) => {
      if (next === visible) return;
      visible = next;
      if (visible) measure();
      else {
        cancelAnimationFrame(raf);
        raf = 0;
      }
    };
    const io = new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      setVisible(onScreen && inScene);
    });
    io.observe(stage);
    const ro = new ResizeObserver(() => visible && measure());
    ro.observe(stage);

    const unsubScroll = subscribeScroll((f) => {
      if (document.getElementById('lx')?.dataset.lx === 'sda') {
        inScene = f.scene === 's67' || f.scene === 's8' || (f.scene === 's45' && f.p > 0.97);
        setVisible(onScreen && inScene);
      }
      const p = f.progress.s67 ?? 0;
      const state = useLandingStore.getState().cables;
      if (p > AUTO_CONNECT_AT && state !== 'both' && measured) {
        if (state === 'idle') requestConnect('red', () => timers.current.push(window.setTimeout(() => requestConnect('black'), 240)));
        else requestConnect('black');
      }
    });
    const unsubStore = useLandingStore.subscribe((s, prev) => {
      if (s.cables !== prev.cables) {
        syncConnected();
        if (s.cables === 'both') setHint('done');
        wake();
      }
    });

    return () => {
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      handlers.forEach((off) => off());
      unsubScroll();
      unsubStore();
      setMagnet(0);
    };
  }, []);

  /* ------------------------- Secuencia de la chispa ------------------------- */
  useEffect(() => {
    if (cables !== 'both' || sequenceStarted.current) return;
    sequenceStarted.current = true;
    const store = useLandingStore.getState();
    if (store.spark !== 'idle') return; // llegó encendida (Saltar): sin secuencia
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const at = (ms: number, fn: () => void) => timers.current.push(window.setTimeout(fn, ms));
    // Tiempos (ms): 0 apagón · 520 arco · 640 burro de arranque · 1150 logo · 2150 color · 3300 reposo.
    const T = reduced
      ? { arc: 260, engine: 300, logo: 520, bloom: 900, done: 1500 }
      : { arc: 520, engine: 640, logo: 1150, bloom: 2150, done: 3300 };
    store.setSpark('dark');
    duck(T.arc);
    at(T.arc, () => {
      useLandingStore.getState().setSpark('arc');
      playCrackle();
      vibrate([...HAPTIC.spark]);
    });
    at(T.engine, () => playEngineStart());
    at(T.logo, () => useLandingStore.getState().setSpark('logo'));
    at(T.bloom, () => {
      useLandingStore.getState().setSpark('bloom');
      vibrate(HAPTIC.ignite);
      announce(LANDING_COPY.spark.announce);
    });
    at(T.done, () => useLandingStore.getState().setSpark('done'));
  }, [cables]);

  useEffect(() => {
    const list = timers.current;
    return () => list.forEach((t) => window.clearTimeout(t));
  }, []);

  const hintText = hint === 'red' ? copy.redHint : hint === 'black' ? copy.blackHint : hint === 'order' ? copy.orderHint : '';

  return (
    <SceneSection id="s67" label={copy.title} description={copy.sceneAlt} className="lx-type-6 lx-term-stage">
      <span className="lx-bloom" aria-hidden="true" />
      <div ref={stageRef} className="lx-logo-pos" aria-hidden="true">
        <div className="lx-logo-zoom">
          <svg viewBox="0 0 560 210" className="lx-logo-svg" focusable="false">
            <defs>
              <linearGradient id="lx-bat-face" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor="#152038" />
                <stop offset="1" stopColor="#0a1122" />
              </linearGradient>
            </defs>
            <g className="lx-bat">
              <rect x="370" y="68" width="164" height="138" rx="10" fill="url(#lx-bat-face)" stroke="#26334d" strokeWidth="1" />
              <rect x="364" y="60" width="176" height="14" rx="4" fill="#131d33" stroke="#26334d" strokeWidth="0.8" />
              {/* Calcomanía de la batería = la sonrisa del logo (se enciende en la chispa). */}
              <path d={LOGO_PATHS.smile} fill="#101b33" stroke="#22304a" strokeWidth="0.8" />
              {[415, 489].map((x) => (
                <g key={x}>
                  <rect x={x - 12} y="38" width="24" height="24" rx="3" fill="#6b7686" />
                  <ellipse cx={x} cy="38" rx="12" ry="4.2" fill="#a3aebf" />
                </g>
              ))}
              <path d="M386 68h10M391 63v10" stroke="#fb7185" strokeWidth="1.6" strokeLinecap="round" />
              <path d="M508 68h10" stroke="#94a3b8" strokeWidth="1.6" strokeLinecap="round" />
              <text x="452" y="192" textAnchor="middle" fontSize="9" fill="#5b677a" letterSpacing="2">
                12 V
              </text>
              <circle ref={posRef} cx="415" cy="40" r="1" fill="none" />
              <circle ref={negRef} cx="489" cy="40" r="1" fill="none" />
            </g>
            <g className="lx-logo-g">
              {(['R', 'e', 'p'] as const).map((k, i) => (
                <path key={k} className="lx-letter" d={LOGO_PATHS[k]} pathLength={1} fillRule="evenodd" style={{ '--i': i } as React.CSSProperties} />
              ))}
              <path className="lx-smile-glow" d={LOGO_PATHS.smile} pathLength={1} />
              <path className="lx-smile" d={LOGO_PATHS.smile} pathLength={1} />
              <path className="lx-eye" d={LOGO_PATHS.eye} />
              <path className="lx-wink" d={LOGO_PATHS.wink} />
            </g>
          </svg>
        </div>
      </div>
      <canvas ref={canvasRef} className="lx-ropes" aria-hidden="true" />
      <span ref={zapRef} className="lx-zap" aria-hidden="true">
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <i key={i} style={{ rotate: `${i * 60 + 15}deg` }} />
        ))}
      </span>
      <button ref={redRef} type="button" className="lx-clamp lx-clamp-red" aria-label={copy.redButton} disabled={cables !== 'idle'}>
        <ClampArt color="red" />
      </button>
      <button ref={blackRef} type="button" className="lx-clamp lx-clamp-black" aria-label={copy.blackButton} disabled={cables === 'both'}>
        <ClampArt color="black" />
      </button>
      <p className="lx-tagline">{LANDING_COPY.meta.tagline}</p>
      <div className="lx-shot lx-copy-bottom lx-term-copy">
        <h2 className="lx-title lx-s6-title">{copy.title}</h2>
        <p className="lx-term-hint" aria-live="polite" data-hint={hint}>
          {hintText}
        </p>
      </div>
    </SceneSection>
  );
}

/** Pinza de caimán (vista frontal): mango de color arriba, mordaza metálica abajo. */
function ClampArt({ color }: { color: Color }) {
  const body = color === 'red' ? '#be123c' : '#1e293b';
  const edge = color === 'red' ? '#fda4af' : '#94a3b8';
  return (
    <svg viewBox="0 0 64 84" width="64" height="84" aria-hidden="true" focusable="false">
      {/* Halo de agarre: un poco de luz propia para encontrarla en la penumbra */}
      <circle className="lx-clamp-halo" cx="32" cy="44" r="30" />
      <path d="M22 8h20l3 26H19Z" fill={body} stroke={edge} strokeOpacity="0.55" strokeWidth="1" />
      <path d="M26 12h12M26 18h12M26 24h12" stroke={edge} strokeOpacity="0.35" strokeWidth="1.2" />
      <path d="M20 34h24l-4 28-8 16-8-16Z" fill="#8a95a6" stroke="#c4ccd8" strokeWidth="0.8" />
      <path d="M32 40v36" stroke="#4b5565" strokeWidth="1.2" />
      <path d="M25 50l7 4 7-4M26 60l6 4 6-4" stroke="#5c6778" strokeWidth="1" fill="none" />
    </svg>
  );
}
