/**
 * Piezas de escenografía de la landing (SVG originales, sin referencias a
 * marcas ni lugares reconocibles en detalle):
 * - BatteryMini: batería de la ficha de producto (escena 2).
 * - Finger: dedo índice en línea, para el toque de "Pedir" (escena 2).
 * - Shop: el local de noche, con estantes y tablet (escena 3).
 * - Skylines: cerros orientales (Bogotá) y valle con cable aéreo (Medellín).
 */

export function BatteryMini() {
  return (
    <svg viewBox="0 0 120 80" aria-hidden="true" focusable="false" className="lx-bat-mini">
      <rect x="24" y="6" width="16" height="10" rx="2" fill="#475569" />
      <rect x="80" y="6" width="16" height="10" rx="2" fill="#475569" />
      <rect x="6" y="14" width="108" height="62" rx="8" fill="#111a2e" stroke="#334155" strokeWidth="1.5" />
      <rect x="6" y="14" width="108" height="12" rx="6" fill="#18233a" />
      <path d="M26 46h12M32 40v12M82 46h12" stroke="#94a3b8" strokeWidth="2.4" strokeLinecap="round" />
      <rect x="18" y="62" width="84" height="5" rx="2.5" fill="#22d3ee" opacity="0.65" />
    </svg>
  );
}

export function Finger() {
  return (
    <svg viewBox="0 0 80 160" aria-hidden="true" focusable="false">
      <path
        d="M30 8C30 3 34 0 39 0C44 0 48 3 48 8L48 66C51 62 57 61 61 64C64 66 65 70 65 74L65 80C68 77 73 77 76 80C79 83 80 87 80 91L80 160L14 160L14 112C9 106 2 98 2 89C2 82 8 79 14 82L30 92Z"
        fill="#0d1526"
        stroke="#64748b"
        strokeWidth="1.6"
        strokeLinejoin="round"
      />
      <path d="M33 14C35 11 43 11 45 14" stroke="#475569" strokeWidth="1.4" fill="none" strokeLinecap="round" />
    </svg>
  );
}

/** Estante: 5 baterías por repisa, 3 repisas. Una (la del pedido) se levanta aparte. */
export function Shop() {
  const shelfY = [70, 140, 210];
  return (
    <svg viewBox="0 0 400 300" aria-hidden="true" focusable="false" className="lx-shop-svg">
      <rect x="0" y="0" width="400" height="300" fill="#050a16" />
      {/* Estantería */}
      <rect x="40" y="20" width="320" height="216" rx="4" fill="#070d1c" stroke="#18223a" strokeWidth="1.5" />
      {shelfY.map((y) => (
        <g key={y}>
          {[0, 1, 2, 3, 4].map((i) =>
            // El hueco del medio de la repisa de arriba es la batería que sale.
            y === 70 && i === 2 ? null : (
              <g key={i} transform={`translate(${62 + i * 58} ${y - 38})`}>
                <rect x="0" y="6" width="44" height="32" rx="3" fill="#0f172a" stroke="#1e293b" />
                <rect x="7" y="2" width="7" height="5" rx="1" fill="#334155" />
                <rect x="30" y="2" width="7" height="5" rx="1" fill="#334155" />
              </g>
            )
          )}
          <rect x="46" y={y} width="308" height="3" fill="#1e293b" />
        </g>
      ))}
      {/* Mostrador */}
      <rect x="0" y="236" width="400" height="64" fill="#0a1122" />
      <rect x="0" y="236" width="400" height="2" fill="#1e293b" />
    </svg>
  );
}

export function SkylineBogota() {
  return (
    <svg viewBox="0 0 1200 220" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false" className="lx-sky-svg lx-sky-bog">
      <path
        d="M0 220L0 150C60 140 110 120 170 118C230 116 260 96 320 92C370 88 400 70 455 58C480 52 498 38 516 34C534 38 548 54 572 60C630 74 660 66 720 78C790 92 820 76 880 84C950 94 990 112 1060 116C1110 119 1160 132 1200 136L1200 220Z"
        fill="#0a1222"
      />
      <path
        d="M0 150C60 140 110 120 170 118C230 116 260 96 320 92C370 88 400 70 455 58C480 52 498 38 516 34C534 38 548 54 572 60C630 74 660 66 720 78C790 92 820 76 880 84C950 94 990 112 1060 116C1110 119 1160 132 1200 136"
        fill="none"
        stroke="var(--lx-tint)"
        strokeOpacity="0.35"
        strokeWidth="1.5"
      />
    </svg>
  );
}

export function SkylineMedellin() {
  return (
    <svg viewBox="0 0 1200 220" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false" className="lx-sky-svg lx-sky-med">
      <path d="M0 220L0 40C160 52 330 120 520 180L680 180C870 120 1040 50 1200 26L1200 220Z" fill="#0a1222" />
      <path
        d="M0 40C160 52 330 120 520 180M680 180C870 120 1040 50 1200 26"
        fill="none"
        stroke="var(--lx-tint)"
        strokeOpacity="0.35"
        strokeWidth="1.5"
      />
      {/* Barrios en las laderas: pocas luces, no un patrón decorativo */}
      {[
        [120, 70], [190, 86], [260, 104], [330, 124], [930, 96], [1010, 76], [1080, 60], [860, 116], [220, 110], [980, 104],
      ].map(([x, y]) => (
        <circle key={`${x}-${y}`} cx={x} cy={y} r="1.6" fill="var(--lx-tint)" opacity="0.55" />
      ))}
      {/* Cable aéreo: línea y tres cabinas */}
      <path d="M700 176L1150 46" stroke="#94a3b8" strokeOpacity="0.5" strokeWidth="1.2" />
      {[0.3, 0.55, 0.8].map((t) => {
        const x = 700 + 450 * t;
        const y = 176 - 130 * t;
        return (
          <g key={t}>
            <path d={`M${x} ${y}L${x} ${y + 8}`} stroke="#94a3b8" strokeOpacity="0.6" strokeWidth="1" />
            <rect x={x - 6} y={y + 8} width="12" height="9" rx="2" fill="#1e293b" stroke="var(--lx-tint)" strokeOpacity="0.7" />
          </g>
        );
      })}
    </svg>
  );
}
