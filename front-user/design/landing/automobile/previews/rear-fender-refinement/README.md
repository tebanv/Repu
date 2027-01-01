# REPU · Automóvil B · E.2.1-C.3 · Aleta y paso de rueda traseros

**0.5.6-E.2.1-C.3 · cerrada.** R2, aprobada con una corrección local y consolidada en v025. [Informe](../../documentation/AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md) · [Procedimiento](../../scripts/README.md#e21-c3--aleta-y-paso-de-rueda-traseros) · [Manifiesto](manifest.json)

Entre v024 y las propuestas solo cambia la geometría de la aleta trasera. Luz B3 congelada, con las mismas cámaras, materiales y exposición. Blender 5.3.0 · Cycles · NVIDIA GeForce RTX 5050 Laptop GPU · OptiX. Abrir cada imagen para ampliar.

- **v024.** Maestro anterior.
- **R1 · Integrated Precision.** Mínima intervención.
- **R2 · Sculpted Stability.** El volumen crece del hombro a la rueda. Aprobada.
- **R3 · Monolithic Shoulder.** Un plano casi recto del hombro al paso.

## Maestro v025

R2 con el moteado junto a la puerta corregido. La superficie es la misma que la de R2. SHA-256 `0a7e865b0a4d9ccd6b900e674d4567675ff23b66da8e9a8025a688fdae0defd4`. Las métricas y las huellas de los archivos están en `consolidation`, dentro del [manifiesto](manifest.json).

[![v024, R2 original y v025](consolidation-v025.webp)](consolidation-v025.webp)

[![Corrección del moteado](mottle-correction.webp)](mottle-correction.webp)

[![Origen del moteado](mottle-isolation.webp)](mottle-isolation.webp)

[![Mapas de superficie](v025-surface-diagnostics.webp)](v025-surface-diagnostics.webp)

[![Movimiento](correction-motion.webp)](correction-motion.webp)

| Conjunto | Detalle | Cámaras de la landing |
|---|---|---|
| [Concepto](v025-concept.webp) | [Guardabarros trasero](v025-haunch.webp) | [01 escritorio](v025-01-desktop.webp) |
| [Tres cuartos trasero](v025-rear-quarter.webp) | [Guardabarros delantero](v025-fender.webp) | [07 escritorio](v025-07-desktop.webp) |
| [Perfil lateral](v025-profile.webp) | [Junta con el parachoques](v025-joint.webp) | [01 móvil](v025-01-mobile.webp) |
| | [Junta con la puerta](v025-door-joint.webp) | [07 móvil](v025-07-mobile.webp) |
| | [Labio del paso](v025-lip.webp) | |

## Comparaciones principales

Las tres propuestas, antes de la corrección.

[![Referencia y luz](comparison-reference.webp)](comparison-reference.webp)

[![Detalles](detail-comparison.webp)](detail-comparison.webp)

[![Arcilla neutra](comparison-clay.webp)](comparison-clay.webp)

[![Escritorio](comparison-desktop.webp)](comparison-desktop.webp)

[![Vistas de contexto](comparison-views.webp)](comparison-views.webp)

[![Móvil](comparison-mobile.webp)](comparison-mobile.webp)

[![Móvil a tamaño real, simulado](comparison-mobile-reduced.webp)](comparison-mobile-reduced.webp)

## Diagnóstico

[![Origen de las dos manchas de luz](diagnosis-isolation.webp)](diagnosis-isolation.webp)

[![Reflejos de diagnóstico](reflection-analysis.webp)](reflection-analysis.webp)

[![Mapas de superficie](surface-diagnostics.webp)](surface-diagnostics.webp)

[![Movimiento](temporal-stability.webp)](temporal-stability.webp)

## Comprobaciones

[![Diferencias con v024](geometry-differences.webp)](geometry-differences.webp)

[![Regiones protegidas](protected-regions.webp)](protected-regions.webp)

## Renders individuales

| | Concepto | Tres cuartos trasero | Aleta trasera | 01 escritorio | 01 móvil |
|---|---|---|---|---|---|
| v024 | [Abrir](v024-concept.webp) | [Abrir](v024-rear-quarter.webp) | [Abrir](v024-haunch.webp) | [Abrir](v024-01-desktop.webp) | [Abrir](v024-01-mobile.webp) |
| R1 | [Abrir](r1-concept.webp) | [Abrir](r1-rear-quarter.webp) | [Abrir](r1-haunch.webp) | [Abrir](r1-01-desktop.webp) | [Abrir](r1-01-mobile.webp) |
| R2 | [Abrir](r2-concept.webp) | [Abrir](r2-rear-quarter.webp) | [Abrir](r2-haunch.webp) | [Abrir](r2-01-desktop.webp) | [Abrir](r2-01-mobile.webp) |
| R3 | [Abrir](r3-concept.webp) | [Abrir](r3-rear-quarter.webp) | [Abrir](r3-haunch.webp) | [Abrir](r3-01-desktop.webp) | [Abrir](r3-01-mobile.webp) |
