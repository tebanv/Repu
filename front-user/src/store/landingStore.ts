'use client';

/**
 * Estado de la landing pública (`/`). Sin persistencia y sin red.
 *
 * Solo hitos discretos (sonido elegido, ciudad, cables, chispa, formulario).
 * Lo continuo —scroll, puntero, física de los cables, porcentaje— vive en
 * refs y en CSS, nunca aquí (AI_GUIDELINES, heurística A).
 */

import { create } from 'zustand';
import type { LandingCity } from '@/lib/landingContent';
import type { MerchantLeadInput } from '@/types';

/** Fases de la chispa (escena 7). `idle` = aún sin conectar. */
export type SparkPhase = 'idle' | 'dark' | 'arc' | 'logo' | 'bloom' | 'done';

export type CableState = 'idle' | 'red' | 'both';

interface LandingState {
  /** El visitante eligió sonido en la compuerta o con el botón de sonido. */
  sound: boolean;
  city: LandingCity;
  cables: CableState;
  spark: SparkPhase;
  /** Formulario "Vender con Repu" abierto y desde dónde. */
  sellSource: MerchantLeadInput['source'] | null;
  /** Puntos "¿Tu local?" encendidos por el visitante. */
  litSpots: string[];

  setSound: (on: boolean) => void;
  setCity: (city: LandingCity) => void;
  connectRed: () => void;
  connectBlack: () => void;
  setSpark: (phase: SparkPhase) => void;
  openSell: (source: MerchantLeadInput['source']) => void;
  closeSell: () => void;
  lightSpot: (id: string) => void;
  /** Llegar al cierre sin chispa: queda encendida de una vez, sin secuencia. */
  skipToIgnited: () => void;
}

const useLandingStore = create<LandingState>()((set) => ({
  sound: false,
  city: 'bogota',
  cables: 'idle',
  spark: 'idle',
  sellSource: null,
  litSpots: [],

  setSound: (on) => set({ sound: on }),
  setCity: (city) => set({ city }),
  connectRed: () => set((s) => (s.cables === 'idle' ? { cables: 'red' } : s)),
  connectBlack: () => set((s) => (s.cables === 'red' ? { cables: 'both' } : s)),
  setSpark: (phase) => set({ spark: phase }),
  openSell: (source) => set({ sellSource: source }),
  closeSell: () => set({ sellSource: null }),
  lightSpot: (id) => set((s) => (s.litSpots.includes(id) ? s : { litSpots: [...s.litSpots, id] })),
  // Un solo `set`: cables y chispa cambian juntos, así nadie ve `both` + `idle`
  // y dispara la secuencia completa por error.
  skipToIgnited: () => set({ cables: 'both', spark: 'done' }),
}));

/** La página quedó "encendida" (la chispa terminó o se saltó). */
export const useIsIgnited = () => useLandingStore((s) => s.spark === 'bloom' || s.spark === 'done');

export default useLandingStore;
