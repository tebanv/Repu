/**
 * Bus de scroll de la landing: UNA lectura de layout por frame, muchos
 * suscriptores. Vive fuera de React a propósito: el scroll es un stream de alta
 * frecuencia y no debe provocar renders (AI_GUIDELINES, heurística A).
 */

import type { SceneId } from '@/lib/landingWorld';

export interface ScrollFrame {
  /** Escena activa y su progreso local (0–1 dentro del tramo fijo). */
  scene: SceneId | 'gate';
  p: number;
  /** Progreso local de cada escena medida (permite leer escenas vecinas). */
  progress: Partial<Record<SceneId, number>>;
  /** Velocidad del scroll en px/ms (con signo), suavizada. */
  velocity: number;
  y: number;
}

type Listener = (f: ScrollFrame) => void;

const listeners = new Set<Listener>();
let last: ScrollFrame | null = null;

export function subscribeScroll(fn: Listener): () => void {
  listeners.add(fn);
  if (last) fn(last);
  return () => {
    listeners.delete(fn);
  };
}

export function publishScroll(frame: ScrollFrame): void {
  last = frame;
  listeners.forEach((fn) => fn(frame));
}

export function lastScrollFrame(): ScrollFrame | null {
  return last;
}
