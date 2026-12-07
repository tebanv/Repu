/**
 * Carro varado (vista lateral). Diseño original y genérico: sedán sin rasgos de
 * ninguna marca o modelo real. SVG estático (se rasteriza una vez); la luz y
 * el borde cian se encienden con opacidad desde CSS.
 */

const BODY =
  'M20 112C20 98 30 92 48 90L96 86C118 62 150 46 196 44L250 44C282 44 306 60 328 84L362 90C378 93 386 102 386 114L386 124C386 130 382 132 376 132L346 132A30 30 0 0 0 290 132L134 132A30 30 0 0 0 78 132L28 132C22 132 20 128 20 122Z';
const ROOF = 'M48 90L96 86C118 62 150 46 196 44L250 44C282 44 306 60 328 84L362 90C378 93 386 102 386 114';

export default function Car({ rim = false, className }: { rim?: boolean; className?: string }) {
  return (
    <svg viewBox="0 0 400 160" className={className} aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id={rim ? 'lx-car-body-r' : 'lx-car-body'} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1b2537" />
          <stop offset="1" stopColor="#0a101d" />
        </linearGradient>
        <radialGradient id={rim ? 'lx-head-r' : 'lx-head'} cx="0" cy="0.5" r="1">
          <stop offset="0" stopColor="#f8fafc" stopOpacity="0.9" />
          <stop offset="1" stopColor="#f8fafc" stopOpacity="0" />
        </radialGradient>
      </defs>
      {/* Sombra en el piso */}
      <ellipse cx="204" cy="152" rx="190" ry="7" fill="#000" opacity="0.6" />
      <path d={BODY} fill={`url(#${rim ? 'lx-car-body-r' : 'lx-car-body'})`} stroke="#334155" strokeWidth="1.2" />
      {/* Ventanas */}
      <path d="M112 86C130 66 154 56 190 55L196 55L196 86Z" fill="#0b1220" stroke="#273449" strokeWidth="1" />
      <path d="M206 55L246 55C270 55 290 68 306 86L206 86Z" fill="#0b1220" stroke="#273449" strokeWidth="1" />
      {/* Línea de puerta y manija */}
      <path d="M200 88L200 128M150 100L166 100M252 100L268 100" stroke="#263247" strokeWidth="1.4" strokeLinecap="round" />
      {/* Ruedas */}
      {[106, 318].map((cx) => (
        <g key={cx}>
          <circle cx={cx} cy="132" r="22" fill="#05080f" stroke="#2b3647" strokeWidth="2" />
          <circle cx={cx} cy="132" r="9" fill="#111a2a" stroke="#3a475b" strokeWidth="1.2" />
        </g>
      ))}
      {/* Faro y stop: apagados; `.lx-car-lights` los enciende cuando la página prende */}
      <path d="M372 100L384 104L384 112L370 110Z" fill="#1f2937" />
      <path d="M22 100L30 99L30 108L21 110Z" fill="#2a1418" />
      <g className="lx-car-lights">
        <path d="M372 100L384 104L384 112L370 110Z" fill="#f8fafc" />
        <path d="M384 100L400 88L400 128L384 114Z" fill={`url(#${rim ? 'lx-head-r' : 'lx-head'})`} opacity="0.5" />
        <path d="M22 100L30 99L30 108L21 110Z" fill="#fb7185" />
      </g>
      {/* Testigo del tablero: un solo pulso tenue en el arranque fallido (sin parpadeo) */}
      <circle className="lx-car-dash" cx="226" cy="80" r="3" fill="#f59e0b" />
      {rim && (
        <path
          className="lx-car-rim"
          d={ROOF}
          fill="none"
          stroke="#22d3ee"
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      )}
    </svg>
  );
}
