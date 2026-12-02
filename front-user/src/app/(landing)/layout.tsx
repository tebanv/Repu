import type { Metadata } from 'next';
import { Anybody } from 'next/font/google';
import './landing.css';

/**
 * Layout de la landing pública. Carga SOLO aquí su tipografía display y su CSS
 * (el resto de la app no los descarga).
 *
 * Anybody: variable en peso (100–900) y ancho (50–150 %). Su aire de rotulado
 * de tablero automotor permite la idea "la letra se carga": los titulares
 * pasan de finos y condensados (0 %) a negros y extendidos (100 %), con
 * valores fijos por escena (sin animar layout). Inter queda para el texto.
 */
const anybody = Anybody({
  subsets: ['latin'],
  axes: ['wdth'],
  variable: '--font-anybody',
  display: 'swap',
});

// En el layout (no en la página): la imagen Open Graph del segmento se
// resuelve aquí. TODO(despliegue): definir NEXT_PUBLIC_SITE_URL.
export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || 'http://localhost:3000'),
};

export default function LandingLayout({ children }: { children: React.ReactNode }) {
  return <div className={anybody.variable}>{children}</div>;
}
