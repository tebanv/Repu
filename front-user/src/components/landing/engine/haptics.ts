/**
 * Vibración corta (Android). iOS no expone `navigator.vibrate`: no falla, solo
 * no vibra. Los navegadores exigen activación previa del usuario; la compuerta
 * y los gestos de la escena 6 la dan.
 */
export function vibrate(pattern: number | number[]): void {
  if (typeof navigator === 'undefined' || typeof navigator.vibrate !== 'function') return;
  try {
    navigator.vibrate(pattern);
  } catch {
    // Algunos WebView lanzan sin activación del usuario; se ignora.
  }
}

/** Patrones con nombre: un solo lugar para afinar la sensación física. */
export const HAPTIC = {
  crankFail: [30, 90, 30],
  tick: 6,
  clack: [14, 40, 22],
  spark: [18, 30, 18, 30, 60],
  ignite: 90,
} as const;
