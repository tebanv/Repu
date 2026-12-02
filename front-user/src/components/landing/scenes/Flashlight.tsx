'use client';

/**
 * Idea propia 2 — "La linterna del celular" (escena 1).
 * En la oscuridad total, el dedo o el cursor es la única luz y descubre el
 * carro. Enseña sin instrucciones que la página responde al tacto, antes de
 * los cables de la escena 6.
 *
 * Implementación barata: un único disco de penumbra (degradado radial) que se
 * mueve con `transform`. Sin canvas, sin máscaras animadas, sin repintado.
 * - Mouse: sigue al cursor. Táctil: sigue al dedo con listeners pasivos (no
 *   bloquea el scroll). Movimiento reducido: la luz queda fija sobre el carro.
 */

import { useEffect, useRef } from 'react';

export default function Flashlight() {
  const beam = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = beam.current;
    const stage = el?.parentElement?.parentElement;
    if (!el || !stage) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    let tx = 0;
    let ty = 0;
    let x = 0;
    let y = 0;
    let raf = 0;
    let visible = false;

    // Posición inicial: sobre el carro (centro horizontal, 70 % de alto).
    const home = () => {
      const r = stage.getBoundingClientRect();
      tx = r.width * 0.5;
      ty = r.height * 0.66;
      x = tx;
      y = ty;
      paint();
    };
    const paint = () => {
      el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`;
    };
    // Suavizado: la luz tiene un poco de peso, como una linterna en la mano.
    const tick = () => {
      raf = 0;
      x += (tx - x) * 0.22;
      y += (ty - y) * 0.22;
      paint();
      if (Math.abs(tx - x) > 0.5 || Math.abs(ty - y) > 0.5) raf = requestAnimationFrame(tick);
    };
    const aim = (cx: number, cy: number) => {
      if (!visible) return;
      const r = stage.getBoundingClientRect();
      tx = cx - r.left;
      ty = cy - r.top;
      if (!raf) raf = requestAnimationFrame(tick);
    };
    const onPointer = (e: PointerEvent) => {
      if (e.pointerType === 'mouse') aim(e.clientX, e.clientY);
    };
    const onTouch = (e: TouchEvent) => {
      const t = e.touches[0];
      if (t) aim(t.clientX, t.clientY);
    };

    const io = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
    });
    io.observe(stage);
    home();
    window.addEventListener('pointermove', onPointer, { passive: true });
    window.addEventListener('touchstart', onTouch, { passive: true });
    window.addEventListener('touchmove', onTouch, { passive: true });
    window.addEventListener('resize', home, { passive: true });
    return () => {
      cancelAnimationFrame(raf);
      io.disconnect();
      window.removeEventListener('pointermove', onPointer);
      window.removeEventListener('touchstart', onTouch);
      window.removeEventListener('touchmove', onTouch);
      window.removeEventListener('resize', home);
    };
  }, []);

  return (
    <div className="lx-dark" aria-hidden="true">
      <div ref={beam} className="lx-beam" />
    </div>
  );
}
