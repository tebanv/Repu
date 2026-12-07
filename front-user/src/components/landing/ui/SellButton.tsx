'use client';

/**
 * Disparador del formulario "Vender con Repu". Precarga el chunk del diálogo
 * con la primera intención (hover/foco/toque) para que abra sin espera, sin
 * cargarlo para quien nunca lo usa.
 */

import type { ReactNode } from 'react';
import type { MerchantLeadInput } from '@/types';
import useLandingStore from '@/store/landingStore';

export const preloadSellDialog = () => {
  void import('./SellDialog');
};

export default function SellButton({
  source,
  className,
  children,
}: {
  source: MerchantLeadInput['source'];
  className?: string;
  children: ReactNode;
}) {
  const openSell = useLandingStore((s) => s.openSell);
  return (
    <button
      type="button"
      className={className}
      onPointerEnter={preloadSellDialog}
      onFocus={preloadSellDialog}
      onTouchStart={preloadSellDialog}
      onClick={() => openSell(source)}
      aria-haspopup="dialog"
    >
      {children}
    </button>
  );
}
