'use client';

/**
 * Monta el formulario de comercios solo cuando alguien lo pide. El chunk
 * (formulario + Framer Motion) no forma parte de la carga inicial.
 * Al cerrar, devuelve el foco al elemento que lo abrió.
 */

import dynamic from 'next/dynamic';
import { useCallback, useEffect, useRef } from 'react';
import useLandingStore from '@/store/landingStore';

const SellDialog = dynamic(() => import('./SellDialog'), { ssr: false, loading: () => null });

export default function SellDialogHost() {
  const source = useLandingStore((s) => s.sellSource);
  const closeSell = useLandingStore((s) => s.closeSell);
  const opener = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (source) opener.current = document.activeElement as HTMLElement | null;
  }, [source]);

  const onClose = useCallback(() => {
    closeSell();
    opener.current?.focus?.();
  }, [closeSell]);

  return source ? <SellDialog source={source} onClose={onClose} /> : null;
}
