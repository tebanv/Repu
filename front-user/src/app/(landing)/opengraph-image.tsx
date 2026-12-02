/**
 * Imagen para compartir la landing (Open Graph / WhatsApp / redes).
 * Se genera en build (estática): el logo redibujado sobre el destello final
 * de la escena 7 y la frase de cierre. Sin fuentes ni imágenes externas.
 */

import { ImageResponse } from 'next/og';
import { LOGO_PATHS, LOGO_PURPLE, LOGO_VIEWBOX } from '@/components/landing/art/logoPaths';
import { LANDING_COPY } from '@/lib/landingContent';

export const alt = LANDING_COPY.meta.ogAlt;
export const size = { width: 1200, height: 630 };
export const contentType = 'image/png';

const LOGO_W = 620;
const LOGO_H = Math.round((LOGO_W * LOGO_VIEWBOX.h) / LOGO_VIEWBOX.w);

export default function Image() {
  return new ImageResponse(
    (
      <div
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          background:
            'radial-gradient(ellipse 62% 58% at 50% 46%, #faf5ff 0%, #f5f3ff 42%, #e9d5ff 60%, #c084fc 76%, #6e33b4 90%, #1e1b4b 100%)',
        }}
      >
        <svg width={LOGO_W} height={LOGO_H} viewBox={`0 0 ${LOGO_VIEWBOX.w} ${LOGO_VIEWBOX.h}`}>
          {Object.values(LOGO_PATHS).map((d, i) => (
            <path key={i} d={d} fill={LOGO_PURPLE} fillRule="evenodd" />
          ))}
        </svg>
        <div style={{ marginTop: 44, fontSize: 40, color: '#3b0764', display: 'flex' }}>{LANDING_COPY.meta.tagline}</div>
      </div>
    ),
    size
  );
}
