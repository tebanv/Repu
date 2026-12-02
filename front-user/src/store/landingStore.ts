'use client';

/**
 * Estado de la landing pública (`/`). Sin persistencia y sin red.
 *
 * Solo hitos discretos (sonido elegido, ciudad, encendido, formulario).
 * Lo continuo —scroll, puntero, porcentaje— vive en refs y en CSS, nunca
 * aquí (AI_GUIDELINES, heurística A).
 */

import { create } from 'zustand';
import type { LandingCity } from '@/lib/landingContent';
import type { MerchantLeadInput } from '@/types';

interface LandingState {
  /**
   * Intención de sonido. Activado por defecto; el visitante lo apaga con el
   * botón de la esquina. Que suene de verdad depende del primer gesto
   * (ver `engine/audio.ts`).
   */
  sound: boolean;
  city: LandingCity;
  /** El carro arrancó (escena 7, o se llegó al cierre de otra forma). */
  ignited: boolean;
  /** Formulario "Vender con Repu" abierto y desde dónde. */
  sellSource: MerchantLeadInput['source'] | null;
  /** Puntos "¿Tu local?" encendidos por el visitante. */
  litSpots: string[];

  setSound: (on: boolean) => void;
  setCity: (city: LandingCity) => void;
  ignite: () => void;
  openSell: (source: MerchantLeadInput['source']) => void;
  closeSell: () => void;
  lightSpot: (id: string) => void;
}

const useLandingStore = create<LandingState>()((set) => ({
  sound: true,
  city: 'bogota',
  ignited: false,
  sellSource: null,
  litSpots: [],

  setSound: (on) => set({ sound: on }),
  setCity: (city) => set({ city }),
  ignite: () => set({ ignited: true }),
  openSell: (source) => set({ sellSource: source }),
  closeSell: () => set({ sellSource: null }),
  lightSpot: (id) => set((s) => (s.litSpots.includes(id) ? s : { litSpots: [...s.litSpots, id] })),
}));

export default useLandingStore;
