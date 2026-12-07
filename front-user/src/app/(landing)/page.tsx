/**
 * `/` — Landing pública (estática, sin lógica de sesión ni llamadas de red).
 * El mapa de la app vive en `/mapa` (grupo protegido `(main)`).
 */

import type { Metadata, Viewport } from 'next';
import Landing from '@/components/landing/Landing';
import { LANDING_COPY } from '@/lib/landingContent';

const { title, description } = LANDING_COPY.meta;

export const metadata: Metadata = {
  title,
  description,
  alternates: { canonical: '/' },
  openGraph: {
    type: 'website',
    locale: 'es_CO',
    siteName: 'Repu',
    title,
    description,
    url: '/',
  },
  twitter: { card: 'summary_large_image', title, description },
  robots: { index: true, follow: true },
};

export const viewport: Viewport = {
  themeColor: '#020617',
  colorScheme: 'dark',
};

export default function LandingPage() {
  return <Landing />;
}
