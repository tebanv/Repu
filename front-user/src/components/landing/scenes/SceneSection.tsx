/**
 * Escenario de una escena. En modo scroll-driven vive apilado dentro del
 * teatro sticky (`.lx-theater`) y se muestra solo durante el rango de su
 * timeline (`--tl-<id>`, declarado en su espaciador de la pista). En el
 * respaldo es un bloque normal de al menos una pantalla.
 */

import type { CSSProperties, ReactNode } from 'react';
import type { SceneId } from '@/lib/landingWorld';

interface Props {
  id: SceneId;
  label: string;
  /** Descripción de la escena para lectores de pantalla (la imagen es decorativa). */
  description?: string;
  className?: string;
  /** Ancla en el inicio de la sección (destino del botón Saltar). */
  anchorId?: string;
  children: ReactNode;
}

export default function SceneSection({ id, label, description, className = '', anchorId, children }: Props) {
  return (
    <section
      id={`lx-${id}`}
      className={`lx-stage lx-sec lx-${id} ${className}`}
      style={{ '--tl': `--tl-${id}` } as CSSProperties}
      aria-label={label}
    >
      {anchorId && <span id={anchorId} className="lx-anchor" />}
      {description && <p className="lx-sr">{description}</p>}
      {children}
    </section>
  );
}
