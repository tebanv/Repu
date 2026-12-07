/**
 * Rueda del ratón / trackpad en modo scroll-driven: un gesto = una parada.
 *
 * Con `scroll-snap-stop: always` el navegador no deja que UN gesto pase de
 * largo una parada, pero un giro fuerte de rueda son muchos eventos seguidos
 * y cada uno avanza una parada más. Aquí la rueda se toma a mano:
 *
 * - El primer evento de un gesto lleva a la parada siguiente (o anterior)
 *   con un desplazamiento animado cuya duración crece con la distancia, para
 *   que la escena alcance a "correr" entre parada y parada.
 * - Mientras ese desplazamiento dura, y hasta que la rueda quede quieta
 *   `QUIET_MS`, se ignora el resto del gesto (incluida la inercia del
 *   trackpad). Otro gesto lleva a la parada siguiente.
 * - Durante la animación se suspende el snap CSS (si no, cada `scrollTo`
 *   intermedio se volvería a pegar a una parada) y se restaura al llegar.
 *
 * El tacto y el teclado no pasan por aquí: los resuelve el snap nativo.
 */

const QUIET_MS = 220;
const MIN_DELTA = 24;

export interface ScrollStepper {
  /** Recalcula las paradas (cambio de tamaño). */
  measure: () => void;
  destroy: () => void;
}

const ease = (k: number) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);

export function createScrollStepper(root: HTMLElement): ScrollStepper {
  const html = document.documentElement;
  let points: number[] = [];
  let raf = 0;
  let animating = false;
  let waitQuiet = false;
  let lastWheel = 0;
  let acc = 0;

  const measure = () => {
    const abs = (el: Element) => el.getBoundingClientRect().top + window.scrollY;
    const max = html.scrollHeight - window.innerHeight;
    const list = [0, ...Array.from(root.querySelectorAll('.lx-snap'), abs)];
    const closing = root.querySelector('.lx-closing-sec');
    if (closing) list.push(abs(closing));
    points = Array.from(new Set(list.map((y) => Math.round(Math.min(max, Math.max(0, y)))))).sort((a, b) => a - b);
  };

  const stop = () => {
    cancelAnimationFrame(raf);
    raf = 0;
    animating = false;
    html.style.scrollSnapType = '';
  };

  const go = (to: number) => {
    const from = window.scrollY;
    const dist = Math.abs(to - from);
    if (dist < 2) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const dur = reduce ? 1 : Math.min(1500, Math.max(480, 380 + dist * 0.5));
    html.style.scrollSnapType = 'none';
    animating = true;
    const t0 = performance.now();
    const step = (now: number) => {
      const k = Math.min(1, (now - t0) / dur);
      window.scrollTo(0, from + (to - from) * ease(k));
      if (k < 1) raf = requestAnimationFrame(step);
      else stop();
    };
    raf = requestAnimationFrame(step);
  };

  const onWheel = (e: WheelEvent) => {
    if (e.ctrlKey || e.defaultPrevented) return; // zoom del navegador
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    if ((e.target as Element | null)?.closest?.('dialog[open]')) return;
    if (!points.length) measure();

    const now = performance.now();
    const gap = now - lastWheel;
    lastWheel = now;

    const y = window.scrollY;
    const last = points[points.length - 1];
    const delta = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? window.innerHeight : 1);
    // Más allá de la última parada (cierre más alto que la pantalla): nativo.
    if (y >= last - 2 && delta > 0) return;

    e.preventDefault();
    if (animating) return;
    // Resto del mismo gesto (o su inercia) tras llegar: se espera la pausa.
    if (waitQuiet && gap < QUIET_MS) return;
    waitQuiet = false;

    acc = gap > QUIET_MS ? delta : acc + delta;
    if (Math.abs(acc) < MIN_DELTA) return;
    const dir = Math.sign(acc);
    acc = 0;

    const target = dir > 0 ? points.find((p) => p > y + 2) : [...points].reverse().find((p) => p < y - 2);
    if (target === undefined) return;
    waitQuiet = true;
    go(target);
  };

  // Un toque o una tecla interrumpen la animación: el control vuelve a la persona.
  const interrupt = () => {
    if (animating) stop();
  };

  measure();
  window.addEventListener('wheel', onWheel, { passive: false });
  window.addEventListener('touchstart', interrupt, { passive: true });
  window.addEventListener('keydown', interrupt);

  return {
    measure,
    destroy() {
      stop();
      window.removeEventListener('wheel', onWheel);
      window.removeEventListener('touchstart', interrupt);
      window.removeEventListener('keydown', interrupt);
    },
  };
}
