'use client';

/**
 * Ciudad dibujada (escenas 4 y 5): ~250 manzanas y sus ventanas apagadas en
 * un canvas que se pinta UNA sola vez. Cero nodos DOM por manzana; la cámara
 * lo mueve con `transform` (compositor).
 *
 * Medido (Chromium, CPU 4x, 375 px): un <canvas> dentro del plano 3D animado
 * dejaba la escena en ~40 fps; el mismo dibujo como <img> la deja en ~58.
 * Por eso, ya pintado, se convierte en imagen (blob local, sin red) y el
 * canvas se descarta. Si la conversión falla, queda el canvas.
 *
 * Resolución limitada a 1,5x: la ciudad es fondo en penumbra y una textura a
 * 3x en un teléfono costaría ~50 MB de memoria de GPU.
 */

import { useEffect, useRef, useState } from 'react';
import { WORLD_H, WORLD_W, STREETS_X, STREETS_Y, AVENUE_X, AVENUE_Y, buildCityLots, seeded } from '@/lib/landingWorld';

export default function CityCanvas() {
  const ref = useRef<HTMLCanvasElement | null>(null);
  const [src, setSrc] = useState<string | null>(null);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(WORLD_W * dpr);
    canvas.height = Math.round(WORLD_H * dpr);
    const ctx = canvas.getContext('2d', { alpha: false });
    if (!ctx) return;
    ctx.scale(dpr, dpr);

    // Piso de la ciudad.
    ctx.fillStyle = '#040915';
    ctx.fillRect(0, 0, WORLD_W, WORLD_H);

    // Manzanas.
    const rnd = seeded(11);
    for (const lot of buildCityLots()) {
      const l = 15 + lot.shade * 7;
      ctx.fillStyle = `hsl(222 38% ${l * 0.62}%)`;
      ctx.beginPath();
      ctx.roundRect(lot.x, lot.y, lot.w, lot.h, 3);
      ctx.fill();
      // Ventanas apagadas: textura mínima para que se lea "ciudad".
      const n = Math.floor((lot.w * lot.h) / 1400);
      ctx.fillStyle = 'rgba(148,163,184,0.09)';
      for (let k = 0; k < n; k++) {
        ctx.fillRect(lot.x + 4 + rnd() * (lot.w - 8), lot.y + 4 + rnd() * (lot.h - 8), 2, 2);
      }
    }

    // Avenidas: línea central discontinua.
    ctx.strokeStyle = 'rgba(148,163,184,0.16)';
    ctx.lineWidth = 1;
    ctx.setLineDash([8, 10]);
    STREETS_X.forEach((x, i) => {
      if (!AVENUE_X.has(i)) return;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, WORLD_H);
      ctx.stroke();
    });
    STREETS_Y.forEach((y, i) => {
      if (!AVENUE_Y.has(i)) return;
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(WORLD_W, y);
      ctx.stroke();
    });
    ctx.setLineDash([]);

    // Viñeta: los bordes del mundo se funden con la noche (sin máscara CSS).
    const g = ctx.createRadialGradient(WORLD_W / 2, WORLD_H / 2, WORLD_W * 0.35, WORLD_W / 2, WORLD_H / 2, WORLD_H * 0.62);
    g.addColorStop(0, 'rgba(2,6,23,0)');
    g.addColorStop(1, 'rgba(2,6,23,1)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, WORLD_W, WORLD_H);

    let url: string | null = null;
    let cancelled = false;
    canvas.toBlob((blob) => {
      if (!blob || cancelled) return;
      url = URL.createObjectURL(blob);
      const img = new Image();
      img.src = url;
      // Se cambia solo cuando la imagen ya está decodificada: sin parpadeo.
      img
        .decode()
        .then(() => !cancelled && url && setSrc(url))
        .catch(() => undefined);
    }, 'image/png');
    return () => {
      cancelled = true;
      if (url) URL.revokeObjectURL(url);
    };
  }, []);

  if (src) {
    // eslint-disable-next-line @next/next/no-img-element -- blob local generado en el cliente; next/image no aplica.
    return <img src={src} className="lx-city-canvas" width={WORLD_W} height={WORLD_H} alt="" aria-hidden="true" decoding="async" />;
  }
  return <canvas ref={ref} className="lx-city-canvas" width={WORLD_W} height={WORLD_H} aria-hidden="true" />;
}
