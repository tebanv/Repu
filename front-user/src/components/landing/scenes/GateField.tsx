'use client';

/**
 * Fondo de la compuerta: limaduras de hierro (las "agujas" del login) quietas
 * sobre el campo de una batería. Los bornes + y − flanquean el nombre; cada
 * aguja apunta según el campo de ese dipolo, así que dibujan los arcos que
 * van de un borne al otro. No sigue al puntero ni al dedo.
 *
 * Lo único que se mueve es la luz: una banda de "corriente" recorre los arcos
 * de + a − (fase = potencial del dipolo), en cian cerca del + y en magenta
 * cerca del −.
 *
 * Rendimiento (medido, CPU 4x): redibujar todas las agujas en cada cuadro
 * dejaba la portada en ~32 fps en 375 px y ~18 en 1440 px. Ahora el fondo,
 * las estrellas y todas las agujas en reposo se pintan UNA vez en una capa
 * aparte; cada cuadro copia esa capa y dibuja encima solo las agujas que
 * cruza la banda de luz (~15 %), a 30 Hz. El bucle corre solo con la
 * portada en pantalla y la pestaña visible; con movimiento reducido se pinta
 * un único cuadro.
 */

import { useEffect, useRef } from 'react';

interface Needle {
  ax: number;
  ay: number;
  bx: number;
  by: number;
  /** Posición entre bornes: 0 junto al +, 1 junto al −. */
  u: number;
  /** Intensidad del campo, 0–1. */
  k: number;
}

const BASE = [59, 71, 112] as const; // aguja apagada (mismo tono del login)
const STOPS = [
  [34, 211, 238], // cian (+)
  [192, 132, 252], // púrpura
  [232, 121, 249], // magenta (−)
] as const;
const COLOR_BUCKETS = 5;
const LIGHT_BUCKETS = 3;
/** Ancho de la banda de luz (en fase) y período del recorrido + → −. */
const BAND = 0.0018;
const PERIOD_MS = 6500;
const FRAME_MS = 32;

function tint(u: number): [number, number, number] {
  const t = u * (STOPS.length - 1);
  const i = Math.min(STOPS.length - 2, Math.floor(t));
  const f = t - i;
  const a = STOPS[i];
  const b = STOPS[i + 1];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
}

function seeded(seed: number) {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export default function GateField() {
  const ref = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = ref.current;
    const section = canvas?.parentElement;
    const ctx = canvas?.getContext('2d', { alpha: false });
    if (!canvas || !section || !ctx) return;

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let W = 0;
    let H = 0;
    let needles: Needle[] = [];
    let stars: Array<[number, number, number]> = [];
    let poles: Array<{ x: number; y: number; sign: 1 | -1 }> = [];
    const base = document.createElement('canvas');
    const bctx = base.getContext('2d', { alpha: false });
    if (!bctx) return;
    // Colores de la banda por cubo (tono × brillo).
    const styles: string[] = [];
    for (let c = 0; c < COLOR_BUCKETS; c++) {
      const [r, g, b] = tint((c + 0.5) / COLOR_BUCKETS);
      for (let l = 0; l < LIGHT_BUCKETS; l++) {
        const k = (l + 1) / LIGHT_BUCKETS;
        styles.push(`rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${(0.3 + 0.65 * k).toFixed(2)})`);
      }
    }
    // Agujas en reposo: tono por posición, brillo por intensidad del campo.
    const restStyle = (u: number, k: number) => {
      const [r, g, b] = tint(u);
      const m = 0.08 + k * 0.4;
      const mix = (x: number, y: number) => Math.round(x + (y - x) * m);
      return `rgba(${mix(BASE[0], r)},${mix(BASE[1], g)},${mix(BASE[2], b)},${(0.22 + 0.5 * m).toFixed(2)})`;
    };

    const build = () => {
      const rect = section.getBoundingClientRect();
      W = rect.width;
      H = rect.height;
      if (!W || !H) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      canvas.width = base.width = Math.round(W * dpr);
      canvas.height = base.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      bctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      // Bornes a los lados del nombre.
      const brand = section.querySelector('.lx-gate-brand')?.getBoundingClientRect();
      const cy = brand ? brand.top - rect.top + brand.height / 2 : H * 0.42;
      const d = Math.min(Math.max(W * 0.38, 120), 360);
      poles = [
        { x: W / 2 - d, y: cy, sign: 1 },
        { x: W / 2 + d, y: cy, sign: -1 },
      ];

      const spacing = W < 640 ? 22 : 27;
      const rnd = seeded(20261201);
      needles = [];
      for (let gy = spacing / 2; gy < H; gy += spacing) {
        for (let gx = spacing / 2; gx < W; gx += spacing) {
          const x = gx + (rnd() - 0.5) * spacing * 0.45;
          const y = gy + (rnd() - 0.5) * spacing * 0.45;
          let bx = 0;
          let by = 0;
          let phi = 0;
          let near = Infinity;
          for (const p of poles) {
            const dx = x - p.x;
            const dy = y - p.y;
            const r2 = dx * dx + dy * dy;
            const r = Math.sqrt(r2);
            near = Math.min(near, r);
            bx += (p.sign * dx) / (r2 * r);
            by += (p.sign * dy) / (r2 * r);
            phi += p.sign / r;
          }
          if (near < 16) continue; // el borne mismo queda limpio
          const ang = Math.atan2(by, bx);
          const len = 6 + rnd() * 2.6;
          const cx = Math.cos(ang) * len;
          const cyy = Math.sin(ang) * len;
          // |B| en escala logarítmica, normalizado a la separación de bornes.
          const mag = Math.hypot(bx, by) * d * d;
          const k = Math.max(0, Math.min(1, 0.45 + Math.log10(mag) * 0.32));
          needles.push({ ax: x - cx, ay: y - cyy, bx: x + cx, by: y + cyy, u: 0.5 - 0.5 * Math.tanh(phi * d * 0.55), k });
        }
      }

      stars = [];
      const n = Math.round((W * H) / 24000);
      for (let i = 0; i < n; i++) stars.push([rnd() * W, rnd() * H, rnd() < 0.85 ? 1 : 1.6]);

      // Capa en reposo: fondo, estrellas y todas las agujas (una sola vez).
      const bg = bctx.createLinearGradient(0, 0, 0, H);
      bg.addColorStop(0, '#070d1d');
      bg.addColorStop(0.55, '#0b1226');
      bg.addColorStop(1, '#020617');
      bctx.fillStyle = bg;
      bctx.fillRect(0, 0, W, H);
      bctx.fillStyle = 'rgba(190,210,255,0.35)';
      for (const [x, y, sz] of stars) bctx.fillRect(x, y, sz, sz);
      bctx.lineCap = 'round';
      bctx.lineWidth = 1.25;
      const groups = new Map<string, Path2D>();
      for (const n of needles) {
        const key = restStyle(Math.round(n.u * 8) / 8, Math.round(n.k * 4) / 4);
        let path = groups.get(key);
        if (!path) groups.set(key, (path = new Path2D()));
        path.moveTo(n.ax, n.ay);
        path.lineTo(n.bx, n.by);
      }
      groups.forEach((path, style) => {
        bctx.strokeStyle = style;
        bctx.stroke(path);
      });
    };

    const paths: Path2D[] = [];
    const draw = (now: number) => {
      if (!W || !H) return;
      ctx.drawImage(base, 0, 0, W, H);

      // Banda de corriente: recorre los arcos de + a −.
      const t = reduced ? 0.35 : now / PERIOD_MS;
      for (let i = 0; i < COLOR_BUCKETS * LIGHT_BUCKETS; i++) paths[i] = new Path2D();
      for (const n of needles) {
        let ph = (n.u - t) % 1;
        if (ph < 0) ph += 1;
        const dist = Math.min(ph, 1 - ph);
        if (dist > 0.075) continue;
        const wave = Math.exp(-(dist * dist) / BAND) * (0.45 + 0.55 * n.k);
        if (wave < 0.12) continue;
        const c = Math.min(COLOR_BUCKETS - 1, Math.floor(n.u * COLOR_BUCKETS));
        const l = Math.min(LIGHT_BUCKETS - 1, Math.floor(wave * LIGHT_BUCKETS));
        const path = paths[c * LIGHT_BUCKETS + l];
        path.moveTo(n.ax, n.ay);
        path.lineTo(n.bx, n.by);
      }
      ctx.lineCap = 'round';
      ctx.lineWidth = 1.35;
      for (let i = 0; i < paths.length; i++) {
        ctx.strokeStyle = styles[i];
        ctx.stroke(paths[i]);
      }

      // Bornes: halo que respira y su signo.
      const breathe = reduced ? 0.5 : 0.5 + 0.5 * Math.sin(now / 900);
      for (const p of poles) {
        const [r, g, b] = p.sign > 0 ? STOPS[0] : STOPS[2];
        const halo = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 34);
        halo.addColorStop(0, `rgba(${r},${g},${b},${0.32 + 0.18 * breathe})`);
        halo.addColorStop(1, `rgba(${r},${g},${b},0)`);
        ctx.fillStyle = halo;
        ctx.fillRect(p.x - 34, p.y - 34, 68, 68);
        ctx.strokeStyle = `rgba(${r},${g},${b},0.9)`;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(p.x - 5, p.y);
        ctx.lineTo(p.x + 5, p.y);
        if (p.sign > 0) {
          ctx.moveTo(p.x, p.y - 5);
          ctx.lineTo(p.x, p.y + 5);
        }
        ctx.stroke();
      }
    };

    let raf = 0;
    let onScreen = false;
    let lastDraw = 0;
    const loop = (now: number) => {
      raf = 0;
      // 30 Hz bastan para una banda que tarda 6,5 s en cruzar.
      if (now - lastDraw >= FRAME_MS) {
        lastDraw = now;
        draw(now);
      }
      if (onScreen && !document.hidden) raf = requestAnimationFrame(loop);
    };
    const start = () => {
      if (reduced) {
        draw(0);
        return;
      }
      if (!raf && onScreen && !document.hidden) raf = requestAnimationFrame(loop);
    };

    build();
    draw(performance.now());

    const io = new IntersectionObserver(([e]) => {
      onScreen = e.isIntersecting;
      start();
    });
    io.observe(section);
    const ro = new ResizeObserver(() => {
      build();
      draw(performance.now());
    });
    ro.observe(section);
    const onVis = () => start();
    document.addEventListener('visibilitychange', onVis);
    // El nombre cambia de tamaño cuando carga su fuente: recolocar los bornes.
    let alive = true;
    document.fonts?.ready.then(() => {
      if (!alive) return;
      build();
      draw(performance.now());
    });

    return () => {
      alive = false;
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener('visibilitychange', onVis);
    };
  }, []);

  return <canvas ref={ref} className="lx-gate-field" aria-hidden="true" />;
}
