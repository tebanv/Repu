/**
 * Ícono de Repu (pin de mapa + rayo), el mismo del login. Lo usan la portada
 * (se dibuja al cargar) y la llegada (la cámara lo atraviesa).
 * `gradientId` debe ser único en la página.
 */

interface Props {
  gradientId: string;
  className?: string;
  pinClassName?: string;
  boltClassName?: string;
  strokeWidth?: number;
}

export const PIN_PATH = 'M24 5C15.7 5 9 11.7 9 20c0 10.5 15 23 15 23s15-12.5 15-23c0-8.3-6.7-15-15-15Z';
export const BOLT_PATH = 'M26.5 12 18 25.5h5.5L21.5 36 30 22.5h-5.5L26.5 12Z';

export default function RepuPin({ gradientId, className, pinClassName, boltClassName, strokeWidth = 2 }: Props) {
  return (
    <svg className={className} viewBox="0 0 48 48" fill="none" aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#22d3ee" />
          <stop offset="100%" stopColor="#e879f9" />
        </linearGradient>
      </defs>
      <path
        className={pinClassName}
        pathLength={1}
        d={PIN_PATH}
        stroke={`url(#${gradientId})`}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
      <path
        className={boltClassName}
        pathLength={1}
        d={BOLT_PATH}
        stroke={`url(#${gradientId})`}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
    </svg>
  );
}
