/**
 * Cable con física de Verlet (escena 6). Unos 16 puntos por cable: la
 * simulación cuesta microsegundos y se duerme cuando el cable se queda quieto.
 * Sin dependencias: un motor de física completo sería cientos de KB para dos
 * cuerdas.
 */

const GRAVITY = 1600; // px/s²
const DAMPING = 0.986;
const ITERATIONS = 10;

export class Rope {
  readonly n: number;
  readonly x: Float32Array;
  readonly y: Float32Array;
  readonly px: Float32Array;
  readonly py: Float32Array;
  private seg: number;
  ax = 0;
  ay = 0;

  constructor(ax: number, ay: number, bx: number, by: number, length: number, n = 16) {
    this.n = n;
    this.x = new Float32Array(n);
    this.y = new Float32Array(n);
    this.px = new Float32Array(n);
    this.py = new Float32Array(n);
    this.seg = length / (n - 1);
    this.reset(ax, ay, bx, by, length);
  }

  /** Recoloca el cable colgando entre el ancla y el extremo (al medir de nuevo). */
  reset(ax: number, ay: number, bx: number, by: number, length: number): void {
    this.ax = ax;
    this.ay = ay;
    this.seg = length / (this.n - 1);
    const straight = Math.hypot(bx - ax, by - ay);
    const sag = Math.max(0, (length - straight) * 0.45);
    for (let i = 0; i < this.n; i++) {
      const t = i / (this.n - 1);
      const x = ax + (bx - ax) * t;
      const y = ay + (by - ay) * t + Math.sin(Math.PI * t) * sag;
      this.x[i] = this.px[i] = x;
      this.y[i] = this.py[i] = y;
    }
  }

  /** Un paso de simulación con el extremo fijado en (ex, ey). Devuelve la energía cinética aproximada. */
  step(ex: number, ey: number, dt: number): number {
    const { n, x, y, px, py } = this;
    const g = GRAVITY * dt * dt;
    let energy = 0;
    for (let i = 1; i < n - 1; i++) {
      const vx = (x[i] - px[i]) * DAMPING;
      const vy = (y[i] - py[i]) * DAMPING;
      px[i] = x[i];
      py[i] = y[i];
      x[i] += vx;
      y[i] += vy + g;
      energy += vx * vx + vy * vy;
    }
    x[0] = this.ax;
    y[0] = this.ay;
    x[n - 1] = ex;
    y[n - 1] = ey;
    for (let k = 0; k < ITERATIONS; k++) {
      for (let i = 0; i < n - 1; i++) {
        const dx = x[i + 1] - x[i];
        const dy = y[i + 1] - y[i];
        const d = Math.hypot(dx, dy) || 1e-6;
        // Solo se tensa (no empuja): un cable no es una varilla.
        if (d <= this.seg) continue;
        const diff = (d - this.seg) / d;
        const fixedA = i === 0;
        const fixedB = i + 1 === n - 1;
        const wa = fixedA ? 0 : fixedB ? 1 : 0.5;
        const wb = fixedB ? 0 : fixedA ? 1 : 0.5;
        x[i] += dx * diff * wa;
        y[i] += dy * diff * wa;
        x[i + 1] -= dx * diff * wb;
        y[i + 1] -= dy * diff * wb;
      }
    }
    return energy;
  }

  /** Dirección del último tramo (para inclinar la pinza), en radianes. */
  endAngle(): number {
    const { n, x, y } = this;
    return Math.atan2(x[n - 1] - x[n - 3], y[n - 1] - y[n - 3]);
  }

  /** Trazo suave por puntos medios (curvas cuadráticas). */
  trace(ctx: CanvasRenderingContext2D): void {
    const { n, x, y } = this;
    ctx.beginPath();
    ctx.moveTo(x[0], y[0]);
    for (let i = 1; i < n - 1; i++) {
      ctx.quadraticCurveTo(x[i], y[i], (x[i] + x[i + 1]) / 2, (y[i] + y[i + 1]) / 2);
    }
    ctx.lineTo(x[n - 1], y[n - 1]);
  }
}
