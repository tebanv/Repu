/**
 * Sonido de la landing, sintetizado con Web Audio API: cero archivos de audio.
 *
 * Reglas:
 * - El AudioContext SOLO se crea dentro de un gesto del visitante (compuerta o
 *   botón de sonido). Nada suena por sí solo.
 * - Todo pasa por `master`; silenciar = rampa a 0, no destruir nodos.
 * - Los parámetros continuos (dron, moto, imán) usan `setTargetAtTime` para
 *   no producir clics y para que llamarlos a 60 Hz sea barato.
 */

type Ctx = AudioContext;

let ctx: Ctx | null = null;
let master: GainNode | null = null;
let noise: AudioBuffer | null = null;
let enabled = false;

// Capas continuas creadas bajo demanda.
let drone: { gain: GainNode; filter: BiquadFilterNode } | null = null;
let moto: { gain: GainNode; osc: OscillatorNode; osc2: OscillatorNode; filter: BiquadFilterNode } | null = null;
let magnet: { gain: GainNode } | null = null;
let idle: { gain: GainNode; stop: () => void } | null = null;

const MASTER_LEVEL = 0.9;

function getCtor(): typeof AudioContext | null {
  if (typeof window === 'undefined') return null;
  const w = window as unknown as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext };
  return w.AudioContext ?? w.webkitAudioContext ?? null;
}

/** Debe llamarse dentro del manejador de un clic/tecla. Devuelve si hay audio. */
export function enableAudio(): boolean {
  const Ctor = getCtor();
  if (!Ctor) return false;
  try {
    if (!ctx) {
      ctx = new Ctor({ latencyHint: 'interactive' });
      master = ctx.createGain();
      master.gain.value = 0;
      // Compresor suave: evita saturación cuando coinciden capas.
      const comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -14;
      comp.ratio.value = 4;
      master.connect(comp).connect(ctx.destination);
      noise = makeNoise(ctx);
    }
    void ctx.resume();
    enabled = true;
    master!.gain.setTargetAtTime(MASTER_LEVEL, ctx.currentTime, 0.05);
    return true;
  } catch {
    enabled = false;
    return false;
  }
}

export function disableAudio(): void {
  enabled = false;
  if (ctx && master) master.gain.setTargetAtTime(0, ctx.currentTime, 0.05);
}

/** Pausa el contexto con la pestaña oculta (batería del teléfono). */
export function suspendAudio(hidden: boolean): void {
  if (!ctx) return;
  if (hidden) void ctx.suspend();
  else if (enabled) void ctx.resume();
}

function ready(): boolean {
  return enabled && ctx !== null && master !== null && ctx.state !== 'closed';
}

function makeNoise(c: Ctx): AudioBuffer {
  const buf = c.createBuffer(1, c.sampleRate, c.sampleRate);
  const data = buf.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  return buf;
}

/** Ráfaga de ruido filtrado con envolvente percusiva. */
function burst(at: number, dur: number, freq: number, q: number, level: number, type: BiquadFilterType = 'bandpass') {
  if (!ctx || !master || !noise) return;
  const src = ctx.createBufferSource();
  src.buffer = noise;
  const f = ctx.createBiquadFilter();
  f.type = type;
  f.frequency.value = freq;
  f.Q.value = q;
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, at);
  g.gain.exponentialRampToValueAtTime(level, at + 0.004);
  g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
  src.connect(f).connect(g).connect(master);
  src.start(at, Math.random() * 0.5);
  src.stop(at + dur + 0.02);
}

/** Tono con caída exponencial (pings metálicos, golpes graves). */
function tone(at: number, dur: number, freq: number, level: number, type: OscillatorType = 'sine', endFreq?: number) {
  if (!ctx || !master) return;
  const o = ctx.createOscillator();
  o.type = type;
  o.frequency.setValueAtTime(freq, at);
  if (endFreq) o.frequency.exponentialRampToValueAtTime(endFreq, at + dur);
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, at);
  g.gain.exponentialRampToValueAtTime(level, at + 0.006);
  g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
  o.connect(g).connect(master);
  o.start(at);
  o.stop(at + dur + 0.02);
}

/* ---------------------------- Cues ---------------------------- */

/** Escena 1: "click-click" del solenoide sin batería y un quejido que muere. */
export function playCrankFail(): void {
  if (!ready()) return;
  const t = ctx!.currentTime + 0.05;
  for (const dt of [0, 0.2]) {
    burst(t + dt, 0.05, 2600, 6, 0.5);
    tone(t + dt, 0.07, 1750, 0.12, 'triangle');
    tone(t + dt, 0.09, 120, 0.25, 'sine', 60);
  }
  // Arranque débil: sierra grave que se apaga.
  tone(t + 0.55, 0.6, 42, 0.07, 'sawtooth', 24);
}

/** Escena 3: "Pedido nuevo" en la tablet. Dos notas suaves. */
export function playNotify(): void {
  if (!ready()) return;
  const t = ctx!.currentTime + 0.02;
  tone(t, 0.5, 880, 0.08);
  tone(t + 0.12, 0.7, 1318.5, 0.07);
}

/** Escena 6: la pinza muerde el borne. */
export function playClack(): void {
  if (!ready()) return;
  const t = ctx!.currentTime + 0.005;
  burst(t, 0.04, 3400, 4, 0.6);
  tone(t, 0.09, 95, 0.35, 'sine', 55);
  tone(t, 0.12, 2400, 0.05, 'triangle');
}

/** Escena 6: tic al entrar al campo magnético del borne. */
export function playTick(): void {
  if (!ready()) return;
  tone(ctx!.currentTime + 0.005, 0.03, 3000, 0.05, 'square');
}

/** Escena 7: chispazo corto, crepitante. */
export function playCrackle(): void {
  if (!ready()) return;
  const t = ctx!.currentTime + 0.01;
  for (let i = 0; i < 9; i++) burst(t + i * 0.018 + Math.random() * 0.01, 0.025, 4000 + Math.random() * 3000, 3, 0.35, 'highpass');
}

/**
 * Escena 7: arranque del motor. Burro de arranque (ruido modulado) que
 * acelera, el motor "agarra" y queda en ralentí que se desvanece.
 */
export function playEngineStart(): void {
  if (!ready()) return;
  const c = ctx!;
  const t = c.currentTime + 0.02;
  // Burro de arranque: 8 compresiones que se aceleran.
  let at = t;
  for (let i = 0; i < 8; i++) {
    burst(at, 0.07, 380, 1.2, 0.5, 'lowpass');
    tone(at, 0.08, 70, 0.18, 'sine', 50);
    at += 0.12 - i * 0.008;
  }
  // El motor agarra.
  const catchAt = at;
  const g = c.createGain();
  g.gain.setValueAtTime(0.0001, catchAt);
  g.gain.exponentialRampToValueAtTime(0.16, catchAt + 0.08);
  g.gain.setTargetAtTime(0.055, catchAt + 0.5, 0.4);
  const f = c.createBiquadFilter();
  f.type = 'lowpass';
  f.frequency.setValueAtTime(280, catchAt);
  f.frequency.exponentialRampToValueAtTime(1100, catchAt + 0.25);
  f.frequency.setTargetAtTime(420, catchAt + 0.5, 0.5);
  const o1 = c.createOscillator();
  o1.type = 'sawtooth';
  o1.frequency.setValueAtTime(34, catchAt);
  o1.frequency.exponentialRampToValueAtTime(62, catchAt + 0.25);
  o1.frequency.setTargetAtTime(44, catchAt + 0.5, 0.35);
  const o2 = c.createOscillator();
  o2.type = 'square';
  o2.frequency.value = 22;
  const g2 = c.createGain();
  g2.gain.value = 0.25;
  o1.connect(f);
  o2.connect(g2).connect(f);
  f.connect(g).connect(master!);
  o1.start(catchAt);
  o2.start(catchAt);
  const stop = () => {
    const now = c.currentTime;
    g.gain.cancelScheduledValues(now);
    g.gain.setTargetAtTime(0.0001, now, 0.6);
    o1.stop(now + 3);
    o2.stop(now + 3);
  };
  idle?.stop();
  idle = { gain: g, stop };
  // El ralentí se funde solo tras unos segundos: el silencio también se diseña.
  window.setTimeout(() => {
    if (idle?.gain === g) {
      stop();
      idle = null;
    }
  }, 5200);
  // Acorde de llegada (do mayor): resuelve la tensión del arranque.
  for (const [k, hz] of [261.6, 329.6, 392].entries()) tone(catchAt + 0.35 + k * 0.06, 2.6, hz, 0.035);
}

/** Silencio total por `ms` (el medio segundo de oscuridad antes de la chispa). */
export function duck(ms: number): void {
  if (!ready()) return;
  const now = ctx!.currentTime;
  master!.gain.cancelScheduledValues(now);
  master!.gain.setTargetAtTime(0, now, 0.03);
  master!.gain.setTargetAtTime(MASTER_LEVEL, now + ms / 1000, 0.02);
}

/* ---------------------- Capas continuas ---------------------- */

/** Dron ambiental que "se carga" con la batería (0–1). 0 = silencio. */
export function setDrone(level: number): void {
  if (!ready()) return;
  const c = ctx!;
  if (!drone && level > 0) {
    const gain = c.createGain();
    gain.gain.value = 0;
    const filter = c.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 180;
    filter.Q.value = 0.7;
    for (const [hz, det] of [
      [55, -4],
      [82.4, 3],
      [110, 6],
    ] as const) {
      const o = c.createOscillator();
      o.type = 'triangle';
      o.frequency.value = hz;
      o.detune.value = det;
      o.connect(filter);
      o.start();
    }
    filter.connect(gain).connect(master!);
    drone = { gain, filter };
  }
  if (!drone) return;
  const t = c.currentTime;
  drone.gain.gain.setTargetAtTime(Math.max(0, Math.min(1, level)) * 0.06, t, 0.25);
  drone.filter.frequency.setTargetAtTime(160 + level * 1100, t, 0.25);
}

/** Motor de la moto (escena 4): el acelerador es la velocidad del scroll (0–1). */
export function setMotoThrottle(v: number): void {
  if (!ready()) return;
  const c = ctx!;
  if (!moto && v > 0) {
    const gain = c.createGain();
    gain.gain.value = 0;
    const filter = c.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 500;
    const osc = c.createOscillator();
    osc.type = 'sawtooth';
    osc.frequency.value = 60;
    const osc2 = c.createOscillator();
    osc2.type = 'square';
    osc2.frequency.value = 30;
    const g2 = c.createGain();
    g2.gain.value = 0.3;
    osc.connect(filter);
    osc2.connect(g2).connect(filter);
    filter.connect(gain).connect(master!);
    osc.start();
    osc2.start();
    moto = { gain, osc, osc2, filter };
  }
  if (!moto) return;
  const t = c.currentTime;
  const x = Math.max(0, Math.min(1, v));
  moto.gain.gain.setTargetAtTime(x > 0.01 ? 0.018 + x * 0.04 : 0, t, 0.12);
  moto.osc.frequency.setTargetAtTime(55 + x * 85, t, 0.15);
  moto.osc2.frequency.setTargetAtTime(27 + x * 42, t, 0.15);
  moto.filter.frequency.setTargetAtTime(380 + x * 900, t, 0.15);
}

/** Zumbido del imán del borne (escena 6), 0–1 según la cercanía. */
export function setMagnet(k: number): void {
  if (!ready()) return;
  const c = ctx!;
  if (!magnet && k > 0) {
    const gain = c.createGain();
    gain.gain.value = 0;
    for (const hz of [120, 240.6]) {
      const o = c.createOscillator();
      o.frequency.value = hz;
      o.connect(gain);
      o.start();
    }
    gain.connect(master!);
    magnet = { gain };
  }
  magnet?.gain.gain.setTargetAtTime(Math.max(0, Math.min(1, k)) * 0.035, c.currentTime, 0.05);
}
