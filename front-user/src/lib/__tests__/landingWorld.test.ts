import { describe, expect, it } from 'vitest';
import {
  ARRIVAL_PHASE,
  ROUTE,
  ROUTE_LENGTH,
  ROUTE_PERK_RANGES,
  SCENES,
  SHOP_PERK_RANGES,
  SNAP_BEATS,
  batteryAt,
  batteryAtRootOffset,
  buildCityLots,
  buildLandingKeyframesCss,
  motoEase,
  motoEaseInverse,
  pointAt,
  projectWorldPoint,
  routeLightClusters,
  routeSegments,
  sceneStarts,
  totalScrollLen,
} from '../landingWorld';

describe('landingWorld — ritmo y batería', () => {
  it('la batería llega a 100 justo cuando el carro arranca (escena 7), no antes', () => {
    const starts = sceneStarts();
    const ignitionAt = starts.s7 + ARRIVAL_PHASE.ignite * SCENES.find((s) => s.id === 's7')!.len;
    for (let off = 0; off <= totalScrollLen(); off += 5) {
      const pct = batteryAtRootOffset(off);
      expect(pct).toBeGreaterThanOrEqual(0);
      if (off < ignitionAt - 1) expect(pct).toBeLessThan(100);
      if (off >= ignitionAt) expect(pct).toBe(100);
    }
  });

  it('la batería es monótona no decreciente a lo largo del recorrido', () => {
    let prev = -1;
    for (let off = 0; off <= totalScrollLen(); off += 2) {
      const pct = batteryAtRootOffset(off);
      expect(pct).toBeGreaterThanOrEqual(prev - 1e-9);
      prev = pct;
    }
  });

  it('cada escena entrega la carga del guion (0 → 20 → 38 → 70 → 90 → 100)', () => {
    expect(batteryAt('s1', 1)).toBe(0);
    expect(batteryAt('s2', 1)).toBe(20);
    expect(batteryAt('s3', 1)).toBe(38);
    expect(batteryAt('s45', 0.6)).toBeCloseTo(70);
    expect(batteryAt('s45', 0.9)).toBeCloseTo(90);
    expect(batteryAt('s7', ARRIVAL_PHASE.ignite)).toBe(100);
    expect(batteryAt('s8', 0)).toBe(100);
  });

  it('el recorrido total queda en el rango de 60–90 s de lectura (≈1000–1300 svh)', () => {
    const total = totalScrollLen();
    expect(total).toBeGreaterThan(1000);
    expect(total).toBeLessThan(1300);
    const starts = sceneStarts();
    expect(starts.s1).toBe(100);
    expect(starts.s8).toBe(total - SCENES[SCENES.length - 1].len);
  });
});

describe('landingWorld — ruta y ciudad', () => {
  it('la moto empieza en el local y termina junto al carro', () => {
    expect(pointAt(0)).toEqual(ROUTE[0]);
    expect(pointAt(ROUTE_LENGTH)).toEqual(ROUTE[ROUTE.length - 1]);
  });

  it('motoEaseInverse invierte motoEase', () => {
    for (const t of [0, 0.1, 0.37, 0.5, 0.82, 1]) {
      expect(motoEaseInverse(motoEase(t))).toBeCloseTo(t, 6);
    }
  });

  it('los segmentos crecen en orden y cubren toda la fase de ruta', () => {
    const segs = routeSegments();
    expect(segs).toHaveLength(ROUTE.length - 1);
    for (let i = 1; i < segs.length; i++) expect(segs[i].from).toBeCloseTo(segs[i - 1].to, 2);
    expect(segs[0].from).toBeCloseTo(4, 2);
    expect(segs[segs.length - 1].to).toBeCloseTo(60, 2);
  });

  it('las luces se encienden en orden y caen dentro del mundo', () => {
    const clusters = routeLightClusters();
    expect(clusters.length).toBeGreaterThan(8);
    expect(clusters.length).toBeLessThan(16);
    for (let i = 1; i < clusters.length; i++) expect(clusters[i].at).toBeGreaterThan(clusters[i - 1].at);
  });

  it('la ciudad es determinista y acotada en nodos', () => {
    const a = buildCityLots();
    expect(buildCityLots()).toEqual(a);
    expect(a.length).toBeGreaterThan(100);
    expect(a.length).toBeLessThan(400);
  });
});

describe('landingWorld — CSS generado', () => {
  const css = buildLandingKeyframesCss();

  it('define los cuatro keyframes y solo anima propiedades de compositor', () => {
    for (const name of ['lx-moto', 'lx-cam', 'lx-tilt', 'lx-meter']) expect(css).toContain(`@keyframes ${name}{`);
    const props = [...css.matchAll(/[{;]([a-z-]+):/g)].map((m) => m[1]);
    expect(new Set(props)).toEqual(new Set(['transform', 'rotate', 'scale']));
  });

  it('no produce valores no numéricos', () => {
    expect(css).not.toMatch(/NaN|Infinity|undefined/);
  });
});

describe('landingWorld — proyección', () => {
  const base = {
    width: 400,
    height: 800,
    perspective: 800,
    originX: 0.5,
    originY: 0.4,
    focusX: 0.5,
    focusY: 0.64,
    zoom: 1,
    tiltDeg: 36,
    cam: { x: 500, y: 760, scale: 0.42 },
  };

  it('el punto de la cámara cae en el foco del escenario', () => {
    const p = projectWorldPoint({ x: 500, y: 760 }, base);
    expect(p.x).toBeCloseTo(200, 6);
    expect(p.y).toBeCloseTo(512, 6);
  });

  it('lo lejano (arriba del mapa) se acerca al origen de perspectiva', () => {
    const near = projectWorldPoint({ x: 900, y: 1200 }, base);
    const far = projectWorldPoint({ x: 900, y: 200 }, base);
    expect(Math.abs(far.x - 200)).toBeLessThan(Math.abs(near.x - 200));
    expect(far.y).toBeLessThan(near.y);
  });
});

describe('landingWorld — paradas del scroll', () => {
  it('cada escena con contenido tiene paradas crecientes dentro de (0, 1); la llegada no', () => {
    expect(SNAP_BEATS.s7).toHaveLength(0);
    for (const s of SCENES.filter((x) => x.id !== 's8' && x.id !== 's7')) {
      const beats = SNAP_BEATS[s.id as keyof typeof SNAP_BEATS];
      expect(beats.length).toBeGreaterThan(0);
      beats.forEach((b, i) => {
        expect(b).toBeGreaterThan(0);
        expect(b).toBeLessThan(1);
        if (i > 0) expect(b).toBeGreaterThan(beats[i - 1]);
      });
    }
  });

  it('cada ventaja tiene una parada donde se ve completa (18 %–82 % de su rango)', () => {
    const fullyShown = ([a, b]: readonly [number, number], p: number) =>
      p * 100 >= a + (b - a) * 0.18 && p * 100 <= a + (b - a) * 0.82;
    for (const r of SHOP_PERK_RANGES) expect(SNAP_BEATS.s3.some((p) => fullyShown(r, p))).toBe(true);
    for (const r of ROUTE_PERK_RANGES) expect(SNAP_BEATS.s45.some((p) => fullyShown(r, p))).toBe(true);
  });

  it('la llegada ordena sus fases: texto fuera → arranque → pantalla cubierta', () => {
    expect(ARRIVAL_PHASE.uiOut).toBeLessThan(ARRIVAL_PHASE.ignite);
    expect(ARRIVAL_PHASE.ignite).toBeLessThan(ARRIVAL_PHASE.cover);
    expect(ARRIVAL_PHASE.cover).toBeLessThan(1);
  });

  it('entre dos paradas nunca hay más de ~1,2 pantallas de recorrido', () => {
    for (const s of SCENES.filter((x) => x.id !== 's8')) {
      const beats = SNAP_BEATS[s.id as keyof typeof SNAP_BEATS];
      for (let i = 1; i < beats.length; i++) expect((beats[i] - beats[i - 1]) * s.len).toBeLessThanOrEqual(120);
    }
  });
});
