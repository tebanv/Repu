# Validación local de automobile-B

Python 3.10 o posterior, solo biblioteca estándar. Ejecutar desde `front-user/` o pasar la ruta absoluta del script desde cualquier directorio. Sin Blender, red, instalación ni escrituras. La opción `-B` evita caché de bytecode.

```bash
python3 -B design/landing/automobile/validation/validate_geometry.py
python3 -B design/landing/automobile/validation/validate_cameras.py
python3 -B design/landing/automobile/validation/validate_geometry.py --self-test
python3 -B design/landing/automobile/validation/validate_cameras.py --self-test
python3 -B design/landing/automobile/validation/validate_cameras.py --stress
python3 -B design/landing/automobile/validation/validate_cameras.py --report
```

El primer programa lee dimensiones, puntos y plano. El segundo repite el contrato numérico y lee cámaras. Ejecutar ambos. La salida normal cuenta comprobaciones básicas, incluidas claves únicas, números finitos y profundidades de puntos. Los contadores se superponen. Código 0 si pasa la matriz exigida y distinto de cero ante el primer incumplimiento. Cada `--self-test` parte de datos válidos, altera copias en memoria y exige detectar las regresiones. Los fallos impresos dentro de esa sección son esperados.

- Geometría comprueba contratos fijos de C.1, ecuaciones, pares, distancias, ejes y proyecciones. Tolerancia absoluta 10⁻⁹ en unidades del cálculo y 10⁻⁵ mm en el SVG. Son límites numéricos, independientes de la libertad artística del diseño.
- Plano XML con espacio de nombres SVG, identificadores y enlaces locales, trazados absolutos M/L/C/A/Z con un comando por segmento. Se evalúan raíces interiores de la derivada cúbica en contornos acotados y semicírculos horizontales del plano. No introducir transformaciones en la geometría medida. Se permiten rotaciones de rótulos y aspas. Conservar la etiqueta numérica después de su línea de cota. Este lector cubre el subconjunto del plano. Revisar también el rasterizado, un XML bien formado no certifica la imagen.
- Cámaras usa 10⁻⁶ para testigos UV y grados de FOV, 10⁻⁷ px en contactos con límites y deriva 01/07 estrictamente menor que 0,05 en distancia UV. Los testigos se calcularon también por trigonometría de azimut y elevación. Si cambia una toma, contrastar con una proyección independiente antes de renovar `reference`. Comprobar en arcilla la silueta, perspectiva, línea de visión y máscaras.
- `--report` emite JSON por salida estándar con la matriz base. Cada fila identifica familia, cámara, variante y viewport. Las cajas son [izquierda, arriba, derecha, abajo] en píxeles CSS. `projection` contiene núcleo y maestro, campos nominal y desplazado, horizonte, UV y profundidad. `initialAreaPx` conserva la reserva histórica. `availablePx` descuenta controles y separación. `proposedPx` prueba la tipografía hipotética en el origen anterior. `correctedPx` se ajusta al sitio disponible. Las tres intersecciones se comprueban independientemente. `alternativeRequired` evalúa la necesidad de otro flujo bajo las hipótesis. `pendingClayAndHtml` se mantiene incluso cuando todo cabe.
- `--stress` repite la composición con 91 px superiores y 94 inferiores. Señala qué escenarios adicionales exigen flujo normal sin invalidar la matriz base. Es una prueba de sensibilidad. Esos tamaños no describen un dispositivo concreto.

Los scripts no validan la superficie 3D ni la capacidad del navegador. El [informe](../documentation/AUTOMOBILE-B-TECHNICAL-REVIEW.md) registra la interpretación y los controles de la siguiente fase.
