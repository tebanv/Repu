/**
 * Moto del domiciliario vista desde arriba (apunta hacia "arriba" en su eje
 * local; la rotación la da el keyframe `lx-moto`). Genérica: sin marca.
 * El cono del faro es un degradado: luz sin filtros ni blur.
 */
export default function Moto() {
  return (
    <svg viewBox="-30 -78 60 120" width="60" height="120" aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id="lx-beam" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0" stopColor="#e0f2fe" stopOpacity="0.55" />
          <stop offset="1" stopColor="#e0f2fe" stopOpacity="0" />
        </linearGradient>
        <radialGradient id="lx-moto-halo">
          <stop offset="0" stopColor="#e879f9" stopOpacity="0.45" />
          <stop offset="1" stopColor="#e879f9" stopOpacity="0" />
        </radialGradient>
      </defs>
      <circle cx="0" cy="4" r="30" fill="url(#lx-moto-halo)" />
      {/* Cono del faro */}
      <path d="M-4 -16L-22 -76L22 -76L4 -16Z" fill="url(#lx-beam)" />
      {/* Llantas */}
      <rect x="-2.6" y="-20" width="5.2" height="11" rx="2.6" fill="#0f172a" stroke="#475569" strokeWidth="0.8" />
      <rect x="-2.6" y="15" width="5.2" height="11" rx="2.6" fill="#0f172a" stroke="#475569" strokeWidth="0.8" />
      {/* Cuerpo y manubrio */}
      <path d="M-4 -12L4 -12L5 16L-5 16Z" fill="#1e293b" stroke="#e879f9" strokeWidth="1" />
      <path d="M-10 -11L10 -11" stroke="#94a3b8" strokeWidth="1.6" strokeLinecap="round" />
      {/* Caja de domicilios y casco */}
      <rect x="-7" y="10" width="14" height="12" rx="2" fill="#6E33B4" stroke="#c084fc" strokeWidth="0.8" />
      <circle cx="0" cy="0" r="5" fill="#0f172a" stroke="#cbd5e1" strokeWidth="1" />
      <circle cx="0" cy="-17" r="1.8" fill="#f0f9ff" />
    </svg>
  );
}
