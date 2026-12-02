/**
 * Geometría y tiempo de la landing "La página sin batería" (funciones puras).
 *
 * Una sola fuente para las dos capas de animación:
 * - CSS (scroll-driven animations): los keyframes de la moto, la cámara y el
 *   medidor se GENERAN aquí en build y se inyectan como <style> estático.
 * - JS: el porcentaje visible, el audio, el canvas de la ciudad y la
 *   proyección de los locales usan las mismas funciones.
 *
 * Unidades: las longitudes de escena están en `svh`; el mundo dibujado de la
 * ciudad mide WORLD_W × WORLD_H "px de mundo" (px CSS antes de la cámara).
 */

/* ================================================================== */
/* Escenas y ritmo                                                     */
/* ================================================================== */

export type SceneId = 's1' | 's2' | 's3' | 's45' | 's7' | 's8';

/**
 * `len` = svh de scroll durante los que la escena ocupa el escenario.
 *
 * Patrón "teatro + pista": todas las escenas s1–s7 viven apiladas en un
 * escenario sticky (`.lx-theater`) y unos espaciadores vacíos (`.lx-tl-*`,
 * altura `len + 100lvh`, solapados `-100lvh`) aportan los view-timelines vía
 * `timeline-scope`. Así los cortes son fundidos, nunca una escena deslizándose
 * sobre otra, y no hay scroll muerto entre escenas.
 * `s8` (cierre) va en el flujo normal después del teatro; su `len` es su alto.
 * `s7` es la llegada: un zoom hacia el carro que lleva al cierre, sin texto.
 */
export const SCENES: ReadonlyArray<{ id: SceneId; len: number }> = [
  { id: 's1', len: 70 },
  { id: 's2', len: 160 },
  { id: 's3', len: 180 },
  { id: 's45', len: 420 },
  { id: 's7', len: 110 },
  { id: 's8', len: 100 },
];

/** Escenas que viven en el teatro (todas menos el cierre). */
export const THEATER_SCENES = SCENES.filter((s) => s.id !== 's8');

/** Altura de la compuerta (escena 0), que no es sticky. */
export const GATE_LEN = 100;

/** Fracciones del tramo s45: ruta (escena 4) y luces de la ciudad (escena 5). */
export const ROUTE_PHASE = { start: 0.04, end: 0.6 } as const;
export const LIGHTS_PHASE = { camStart: 0.62, camEnd: 0.76, storesStart: 0.76, storesEnd: 0.9 } as const;
/**
 * Escena 7 (llegada): fracciones del tramo. La cámara vuela hacia el carro,
 * el carro arranca en `ignite` (batería al 100 %) y la luz cubre la pantalla
 * antes de que suba el cierre.
 */
export const ARRIVAL_PHASE = { uiOut: 0.12, ignite: 0.45, cover: 0.65 } as const;

/** Rangos (% del tramo) de cada ventaja: comercios (escena 3) y usuario (escena 4). */
export const SHOP_PERK_RANGES: ReadonlyArray<readonly [number, number]> = [
  [40, 56],
  [55, 71],
  [70, 86],
  [85, 100],
];
export const ROUTE_PERK_RANGES: ReadonlyArray<readonly [number, number]> = [
  [13, 25],
  [24, 37],
  [36, 49],
  [48, 61],
];

const perkBeat = ([a, b]: readonly [number, number]) => (a + b) / 200;

/**
 * Paradas del scroll (fracción 0–1 de cada tramo). En cada una lo que la
 * escena tenía que mostrar ya está completo; el navegador no puede pasarlas de
 * largo aunque el gesto sea fuerte (`scroll-snap-stop: always`), así que un
 * scroll nuevo lleva a la siguiente. Entre parada y parada la animación corre
 * sola mientras el navegador desliza.
 */
export const SNAP_BEATS: Readonly<Record<Exclude<SceneId, 's8'>, readonly number[]>> = {
  // Titular y carro varado (la pista aparece entre 32 % y 84 %).
  s1: [0.55],
  // Titular con el carro; ficha antes de pedir; pedido confirmado.
  s2: [0.14, 0.64, 0.86],
  // Local ya abierto con su titular; luego una ventaja por parada.
  s3: [0.3, ...SHOP_PERK_RANGES.map(perkBeat)],
  // Titular de la ruta; una ventaja por parada (la moto avanza entre ellas);
  // ciudad abierta; locales y oferta.
  s45: [0.075, ...ROUTE_PERK_RANGES.map(perkBeat), LIGHTS_PHASE.camEnd, 0.95],
  // Llegada: sin paradas. Un solo gesto recorre el zoom y deja en el cierre.
  s7: [],
};

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/**
 * Carga de la batería (0–100) según la escena y su progreso local (0–1).
 * Llega a 100 % justo cuando el carro arranca (escena 7, `ARRIVAL_PHASE.ignite`).
 */
export function batteryAt(scene: SceneId | 'gate', p: number): number {
  const t = clamp01(p);
  switch (scene) {
    case 'gate':
    case 's1':
      return 0;
    case 's2':
      return lerp(0, 20, t);
    case 's3':
      return lerp(20, 38, t);
    case 's45': {
      const route = clamp01((t - ROUTE_PHASE.start) / (ROUTE_PHASE.end - ROUTE_PHASE.start));
      if (t <= ROUTE_PHASE.end) return lerp(38, 70, route);
      return lerp(70, 90, clamp01((t - ROUTE_PHASE.end) / (LIGHTS_PHASE.storesEnd - ROUTE_PHASE.end)));
    }
    case 's7':
      return lerp(90, 100, clamp01(t / ARRIVAL_PHASE.ignite));
    case 's8':
      return 100;
  }
}

/** Inicio (svh) del tramo sticky de cada escena, medido desde el tope del documento. */
export function sceneStarts(): Record<SceneId, number> {
  let acc = GATE_LEN;
  const out = {} as Record<SceneId, number>;
  for (const s of SCENES) {
    out[s.id] = acc;
    acc += s.len;
  }
  return out;
}

/** Recorrido total de scroll en svh (aprox.: ignora la diferencia lvh/svh). */
export function totalScrollLen(): number {
  return GATE_LEN + SCENES.reduce((a, s) => a + s.len, 0);
}

/** Batería en función del scroll de la raíz (svh desde el tope). */
export function batteryAtRootOffset(offset: number): number {
  const starts = sceneStarts();
  let current: SceneId | 'gate' = 'gate';
  let p = 0;
  for (const s of SCENES) {
    if (offset >= starts[s.id]) {
      current = s.id;
      p = (offset - starts[s.id]) / s.len;
    }
  }
  return batteryAt(current, p);
}

/* ================================================================== */
/* Mundo de la ciudad                                                  */
/* ================================================================== */

export const WORLD_W = 1000;
export const WORLD_H = 1400;
export const STREETS_X = [60, 170, 270, 390, 500, 610, 720, 830, 940] as const;
export const STREETS_Y = [80, 200, 330, 450, 580, 700, 830, 950, 1080, 1210, 1320] as const;
/** Avenidas (más anchas) por índice. */
export const AVENUE_X = new Set([5]);
export const AVENUE_Y = new Set([5]);

export interface Pt {
  x: number;
  y: number;
}

/** Ruta del domiciliario: del local (escena 3) al carro varado (escena 1). */
export const ROUTE: ReadonlyArray<Pt> = [
  { x: 170, y: 1210 },
  { x: 170, y: 950 },
  { x: 390, y: 950 },
  { x: 390, y: 700 },
  { x: 610, y: 700 },
  { x: 610, y: 450 },
  { x: 830, y: 450 },
  { x: 830, y: 215 },
];
export const SHOP_POINT: Pt = ROUTE[0];
export const CAR_POINT: Pt = { x: 830, y: 192 };

/** Cámara al final de la escena 5 (vista abierta de la ciudad). */
export const CITY_CAM = { x: 500, y: 760, scale: 0.42, tilt: 36 } as const;
export const ROUTE_TILT = 56;

/**
 * Cámara del escenario 3D de la ciudad. El CSS recibe estos valores como
 * estilo en línea (SceneCity) y la proyección JS usa los mismos: una sola fuente.
 */
export const STAGE_3D = { perspective: 800, originX: 0.5, originY: 0.36, focusX: 0.5, focusY: 0.62 } as const;

/** Generador pseudoaleatorio determinista (mulberry32): mismo dibujo en SSR y cliente. */
export function seeded(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface CityLot {
  x: number;
  y: number;
  w: number;
  h: number;
  shade: number; // 0..1, variación de tono de la manzana
}

/**
 * Manzanas de la ciudad: el espacio entre calles se divide en 1–4 lotes.
 * ~250 rectángulos; se dibujan UNA vez en un canvas (cero nodos DOM).
 */
export function buildCityLots(seed = 7): CityLot[] {
  const rnd = seeded(seed);
  const lots: CityLot[] = [];
  const xs = [0, ...STREETS_X, WORLD_W];
  const ys = [0, ...STREETS_Y, WORLD_H];
  const half = (isAvenue: boolean) => (isAvenue ? 15 : 9);
  for (let i = 0; i < xs.length - 1; i++) {
    for (let j = 0; j < ys.length - 1; j++) {
      const x0 = xs[i] + (i === 0 ? 0 : half(AVENUE_X.has(i - 1)));
      const x1 = xs[i + 1] - (i + 1 === xs.length - 1 ? 0 : half(AVENUE_X.has(i)));
      const y0 = ys[j] + (j === 0 ? 0 : half(AVENUE_Y.has(j - 1)));
      const y1 = ys[j + 1] - (j + 1 === ys.length - 1 ? 0 : half(AVENUE_Y.has(j)));
      if (x1 - x0 < 8 || y1 - y0 < 8) continue;
      // División del bloque en lotes: corte vertical y/u horizontal.
      const cutX = rnd() < 0.55 ? lerp(x0, x1, 0.35 + rnd() * 0.3) : null;
      const cutY = rnd() < 0.55 ? lerp(y0, y1, 0.35 + rnd() * 0.3) : null;
      const cols = cutX ? [[x0, cutX - 3], [cutX + 3, x1]] : [[x0, x1]];
      const rows = cutY ? [[y0, cutY - 3], [cutY + 3, y1]] : [[y0, y1]];
      for (const [ax, bx] of cols) {
        for (const [ay, by] of rows) {
          lots.push({ x: ax, y: ay, w: bx - ax, h: by - ay, shade: rnd() });
        }
      }
    }
  }
  return lots;
}

/* ================================================================== */
/* Ruta: longitud de arco, moto, cámara, segmentos y luces             */
/* ================================================================== */

function segLengths(pts: ReadonlyArray<Pt>): number[] {
  const out: number[] = [];
  for (let i = 1; i < pts.length; i++) out.push(Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y));
  return out;
}

export const ROUTE_LENGTH = segLengths(ROUTE).reduce((a, b) => a + b, 0);

/** Punto de la ruta a una distancia `d` (px de mundo) desde el local. */
export function pointAt(d: number): Pt {
  const lens = segLengths(ROUTE);
  let rest = Math.max(0, Math.min(ROUTE_LENGTH, d));
  for (let i = 0; i < lens.length; i++) {
    if (rest <= lens[i] || i === lens.length - 1) {
      const t = lens[i] === 0 ? 0 : rest / lens[i];
      return { x: lerp(ROUTE[i].x, ROUTE[i + 1].x, t), y: lerp(ROUTE[i].y, ROUTE[i + 1].y, t) };
    }
    rest -= lens[i];
  }
  return ROUTE[ROUTE.length - 1];
}

/** Promedio de la ruta en una ventana de ±w px: suaviza giros (cámara y rumbo). */
function smoothedAt(d: number, w: number, n = 9): Pt {
  let x = 0;
  let y = 0;
  for (let k = 0; k < n; k++) {
    const p = pointAt(d - w + (2 * w * k) / (n - 1));
    x += p.x;
    y += p.y;
  }
  return { x: x / n, y: y / n };
}

/**
 * Avance de la moto (0–1 de distancia) según el progreso de la fase de ruta.
 * Seno de entrada/salida: arranca con peso, acelera y frena al llegar.
 */
export function motoEase(t: number): number {
  return (1 - Math.cos(Math.PI * clamp01(t))) / 2;
}

/** Inversa de motoEase: en qué progreso de la fase la moto llega a `f` de distancia. */
export function motoEaseInverse(f: number): number {
  return Math.acos(1 - 2 * clamp01(f)) / Math.PI;
}

/** Progreso local de s45 (0–1) cuando la moto está a la distancia `d`. */
export function s45ProgressAtDistance(d: number): number {
  const t = motoEaseInverse(d / ROUTE_LENGTH);
  return ROUTE_PHASE.start + t * (ROUTE_PHASE.end - ROUTE_PHASE.start);
}

export interface RouteSegment {
  x: number;
  y: number;
  len: number;
  angle: number; // grados
  from: number; // % del tramo s45
  to: number;
}

/** Segmentos rectos de la línea magenta con el rango de scroll en que crecen. */
export function routeSegments(): RouteSegment[] {
  const lens = segLengths(ROUTE);
  const out: RouteSegment[] = [];
  let acc = 0;
  for (let i = 0; i < lens.length; i++) {
    const a = ROUTE[i];
    const b = ROUTE[i + 1];
    out.push({
      x: a.x,
      y: a.y,
      len: lens[i],
      angle: (Math.atan2(b.y - a.y, b.x - a.x) * 180) / Math.PI,
      from: round(s45ProgressAtDistance(acc) * 100, 2),
      to: round(s45ProgressAtDistance(acc + lens[i]) * 100, 2),
    });
    acc += lens[i];
  }
  return out;
}

export interface LightCluster {
  x: number;
  y: number;
  at: number; // % del tramo s45 en que se enciende
}

/** Grupos de ventanas que se encienden al paso de la moto (≈12 nodos). */
export function routeLightClusters(step = 135, offset = 58): LightCluster[] {
  const out: LightCluster[] = [];
  let side = 1;
  for (let d = 60; d < ROUTE_LENGTH - 30; d += step) {
    const p = pointAt(d);
    const q = pointAt(d + 4);
    const len = Math.hypot(q.x - p.x, q.y - p.y) || 1;
    // Normal a la dirección de avance; alterna lado para no alinear las luces.
    const nx = -(q.y - p.y) / len;
    const ny = (q.x - p.x) / len;
    out.push({ x: round(p.x + nx * offset * side), y: round(p.y + ny * offset * side), at: round(s45ProgressAtDistance(d) * 100, 2) });
    side = -side;
  }
  return out;
}

function round(v: number, digits = 1): number {
  const k = 10 ** digits;
  return Math.round(v * k) / k;
}

/** Ángulo desenrollado (sin saltos de 360°) para interpolar rotaciones. */
function unwrap(prev: number, next: number): number {
  let a = next;
  while (a - prev > 180) a -= 360;
  while (a - prev < -180) a += 360;
  return a;
}

/**
 * CSS estático con los keyframes que dependen de la geometría:
 * - `lx-moto`: posición y rumbo de la moto (precalculados sobre la ruta,
 *   porque `offset-path` no se anima en el compositor).
 * - `lx-cam`: cámara que sigue a la moto suavizada y luego abre la ciudad.
 * - `lx-tilt`: inclinación del plano de la ciudad.
 * - `lx-meter`: llenado del medidor ligado al scroll de la raíz.
 * Solo usan `transform`/`translate`/`rotate`/`scale`: compositor puro.
 */
export function buildLandingKeyframesCss(samples = 48): string {
  const { start, end } = ROUTE_PHASE;
  const moto: string[] = [];
  const cam: string[] = [];
  let prevAngle = -90;
  for (let i = 0; i <= samples; i++) {
    const t = i / samples;
    const d = motoEase(t) * ROUTE_LENGTH;
    const p = pointAt(d);
    const ahead = smoothedAt(Math.min(ROUTE_LENGTH, d + 6), 22);
    const behind = smoothedAt(Math.max(0, d - 6), 22);
    const raw = (Math.atan2(ahead.y - behind.y, ahead.x - behind.x) * 180) / Math.PI + 90;
    const angle = i === 0 ? raw : unwrap(prevAngle, raw);
    prevAngle = angle;
    const c = smoothedAt(d, 90);
    const pct = round((start + t * (end - start)) * 100, 2);
    moto.push(`${pct}%{transform:translate3d(${round(p.x)}px,${round(p.y)}px,0) rotate(${round(angle)}deg)}`);
    cam.push(`${pct}%{transform:translate3d(${round(-c.x)}px,${round(-c.y)}px,0) scale(1)}`);
  }
  // Holds antes y después de la ruta + apertura de la ciudad (escena 5).
  const first = moto[0].replace(/^[\d.]+%/, '0%');
  const last = moto[moto.length - 1].replace(/^[\d.]+%/, '100%');
  const camFirst = cam[0].replace(/^[\d.]+%/, '0%');
  const camHold = cam[cam.length - 1].replace(/^[\d.]+%/, `${LIGHTS_PHASE.camStart * 100}%`);
  const s = CITY_CAM.scale;
  const camOpen = `${LIGHTS_PHASE.camEnd * 100}%,100%{transform:translate3d(${round(-CITY_CAM.x * s)}px,${round(-CITY_CAM.y * s)}px,0) scale(${s})}`;

  const meter: string[] = [];
  const total = totalScrollLen();
  for (let off = 0; off <= total; off += 10) {
    meter.push(`${round((off / total) * 100, 2)}%{scale:${round(batteryAtRootOffset(off) / 100, 3)} 1}`);
  }

  return [
    `@keyframes lx-moto{${first}${moto.join('')}${last}}`,
    `@keyframes lx-cam{${camFirst}${cam.join('')}${camHold}${camOpen}}`,
    `@keyframes lx-tilt{0%,${LIGHTS_PHASE.camStart * 100}%{rotate:x ${ROUTE_TILT}deg}${LIGHTS_PHASE.camEnd * 100}%,100%{rotate:x ${CITY_CAM.tilt}deg}}`,
    `@keyframes lx-meter{${meter.join('')}}`,
  ].join('\n');
}

/* ================================================================== */
/* Proyección: punto del mundo → pantalla (para los locales en 2D)     */
/* ================================================================== */

export interface StageProjection {
  width: number;
  height: number;
  /** Distancia de perspectiva del escenario (px). */
  perspective: number;
  /** Origen de la perspectiva (fracción del escenario). */
  originX: number;
  originY: number;
  /** Punto focal del plano (fracción del escenario). */
  focusX: number;
  focusY: number;
  /** Escala responsiva del plano (`--lx-zoom`). */
  zoom: number;
  tiltDeg: number;
  cam: { x: number; y: number; scale: number };
}

/**
 * Reproduce la cadena de transformaciones CSS del plano:
 * cámara (translate+scale) → zoom → rotateX → perspectiva del escenario.
 * Los locales de ejemplo se dibujan como botones 2D sobre ese punto: texto
 * nítido, foco de teclado normal y sin `preserve-3d` en los botones.
 */
export function projectWorldPoint(p: Pt, s: StageProjection): Pt {
  const lx = (p.x - s.cam.x) * s.cam.scale * s.zoom;
  const ly = (p.y - s.cam.y) * s.cam.scale * s.zoom;
  const th = (s.tiltDeg * Math.PI) / 180;
  const fx = s.focusX * s.width;
  const fy = s.focusY * s.height;
  const X = fx + lx;
  const Y = fy + ly * Math.cos(th);
  const Z = ly * Math.sin(th);
  const ox = s.originX * s.width;
  const oy = s.originY * s.height;
  const f = s.perspective / (s.perspective - Z);
  return { x: ox + (X - ox) * f, y: oy + (Y - oy) * f };
}
