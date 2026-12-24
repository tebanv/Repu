# Automóvil B · E.1.1 · Magnetic Graphite, refinamiento de la iluminación

**Fase 0.5.6-E.1.1, cerrada el 2026-12-24.** El propietario aprobó B3 como dirección de iluminación y dejó B1 como referencia secundaria de legibilidad móvil. S1 se trata en [E.2.1-A](AUTOMOBILE-B-HOOD-E2-1-A.md). Parte de la propuesta B (Magnetic Pulse) de [E.1](AUTOMOBILE-B-LIGHTING-E1.md), que el propietario eligió como base artística. Solo cambia la luz: el maestro v020 (SHA-256 `7416db9263dd6846dd35ee6a5ebc7a53f86c94e1911e6c45177fa95ac45cef42`), la geometría, los materiales provisionales, las cámaras, `optical_anchor`, AgX Medium High Contrast, 0 EV, la semilla y el muestreo son los de E.1. [Galería](../previews/lighting-refinement/README.md) · [Procedimiento](../scripts/README.md#e11--refinamiento-de-la-iluminación--v020) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Toma de revisión: `validation/lighting-refinement/v020/take-16` en la raíz externa. Todas las cifras son de esa toma salvo que se indique otra.

## 1. Qué fallaba en B

La contribución de cada fuente se midió con grupos de luz de Cycles, en lineal y antes de AgX (`take-01/contributions.json`).

| Defecto visible | Fuente responsable | Aporte lineal a la zona |
|---|---|---|
| Franja blanca del parabrisas | `b_hood_gradient`, no la diagonal | 96–97 %; la diagonal aporta 3–4 % |
| Capó plateado | `b_hood_gradient` en concepto; `b_rim_right_back` en móvil y detalle | 80 % y 81–85 % |
| Contorno de techo grueso | `b_rim_right_back` | 93–94 % |
| Puertas blanqueadas | `b_rim_left_back` | 98–99 % |
| Rectángulo del parachoques | `b_face_fill`, reflejado entero en una cara casi plana | 55–64 %, más 26–37 % de `b_anchor_whisper` |
| Manchas del pavimento | Reflejo del costado iluminado por `b_rim_left_back` | 77–81 %; el charco propio, 12–19 % |
| Cian en el guardabarros | `b_fender_cyan`; además `b_anchor_whisper` apuntaba al guardabarros (0,706, −1,787, 0,84) y no al anclaje | 36–45 % del guardabarros |
| Rines oscuros | Sin fuente propia; `b_side_soft` estaba en z = −0,81 m, bajo el suelo, y aportaba 0 | — |

## 2. Cambios por fuente

Cada fuente se coloca por reflexión y se comprueba con dos rayos. Uno va de la cámara a la carrocería y registra pieza, impacto, normal y dirección reflejada. El otro va de la fuente a su objetivo: la primera pieza alcanzada debe ser la prevista. Los registros están en `job-b{1,2,3}.json`. Posiciones, tamaños, colores y la razón de cada cambio están en `scripts/studies/refinement/*.json`.

| Origen en B (W) | Pasa a ser | B1 | B2 | B3 |
|---|---|---|---|---|
| `b_hood_gradient` (9) | `hood_field`: panel difuso, sin iluminar el cristal | 44 | 17 | 28 |
| | `hood_streak`: reflejo a lo largo de los nervios | 16 | 17 | 34 |
| `b_rim_right_back` (40) | `roof_edge`: a ras del horizonte, solo el filo | 150 | 150 | 210 |
| | `hood_far` · `roof_crown` | 3 · 36 | 0,8 · 8 | 1,6 · 24 |
| `b_rim_left_back` (45) | `door_field` · `shoulder_line` | 95 · 115 | 30 · 70 | 52 · 120 |
| | `side_sheen`: solo cristales laterales | 40 | 14 | 32 |
| `b_side_soft` (8, sin efecto) | `sill_line`, sobre el horizonte | 44 | 16 | 34 |
| `b_face_fill` (4) | `front_wrap`: arco de 9 m con bordes degradados | 215 | 125 | 145 |
| | `front_turn` · `front_low` | 66 · 26 | 34 · 14 | 46 · 16 |
| | `signature_off`: nivel fijo del difusor apagado | 60 | 38 | 48 |
| `b_fender_cyan` (1,5) | `corner_wrap`: volumen neutro de la esquina | 270 | 165 | 185 |
| | `cyan_fender`: residuo | 0,09 | 0,015 | 0,04 |
| `b_anchor_whisper` (0,8) | `cyan_bridge` · `cyan_lip`, junto al anclaje | 0,10 · 0,12 | 0,035 · 0,04 | 0,14 · 0,15 |
| | `lens_edge`, neutro | 1,4 | 0,9 | 1,1 |
| `b_windshield_diagonal` (12) | Diagonal · segunda · velo | 3,4 · 1,2 · — | 1,3 · — · — | 2,2 · 0,8 · 3,0 |
| `b_pavement_pool` (55) | `floor_bounce` · `floor_sheen` · `floor_pool` | 780 · 36 · 360 | 300 · 14 · 160 | 640 · 32 · 280 |
| | `tire_*` por rueda | 130 | 55 | 90 |
| Sin equivalente | `wheel_front` · `wheel_rear` | 9 · 22,5 | 4 · 10 | 7 · 17,5 |
| `b_floor_glow` | Halo radial detrás del carro | 0,062 | 0,040 | 0,074 |

Las potencias no se comparan directamente con B. Las fuentes nuevas son mayores, están más lejos, tienen bordes degradados y casi todas iluminan una sola pieza. B2 añade una bandera negra que recorta la fuente de las puertas.

## 3. Variantes

- **B1 · Refined.** La más clara y conservadora. Volumen legible en todo el carro, dos diagonales finas y cian contenido. Su frontal azul es el más uniforme y el menos dramático.
- **B2 · Deep Graphite.** Penumbra profunda, cristal casi negro con un solo reflejo y cian apenas perceptible. Es la más sobria, y la que más pierde con brillo bajo o luz ambiental.
- **B3 · Magnetic Graphite.** Capó oscuro con reflejo longitudinal marcado, halo de fondo más cerrado y el cian más legible junto a la firma. Tiene más contraste que B1 y más lectura que B2.

## 4. Resultados frente a B

Dos espacios que no se mezclan. **Pantalla**: PNG de 8 bits tras AgX, luma Rec. 709 sobre sRGB codificado. **Lineal**: escena sin AgX. Las regiones salen de pasadas de posición, normal y pieza, no de recortes manuales. Son diagnósticos, no umbrales de gusto.

| Pantalla, concepto (p05 / p50 / p95) | B | B1 | B2 | B3 |
|---|---|---|---|---|
| Capó | 16 / 114 / 229 | 4 / 57 / 164 | 2 / 32 / 126 | 3 / 49 / 166 |
| Parabrisas | 0 / 2 / 236 | 0 / 0 / 32 | 0 / 0 / 3 | 0 / 1 / 22 |
| Techo | 26 / 175 / 255 | 3 / 88 / 206 | 1 / 42 / 201 | 3 / 69 / 218 |
| Puertas | 10 / 28 / 160 | 28 / 42 / 143 | 11 / 19 / 82 | 22 / 33 / 119 |
| Frontal | 1 / 5 / 70 | 4 / 16 / 73 | 1 / 8 / 49 | 2 / 11 / 55 |
| Guardabarros delantero | 5 / 50 / 129 | 5 / 23 / 81 | 2 / 10 / 40 | 3 / 16 / 61 |
| Rines | 0 / 12 / 56 | 0 / 42 / 172 | 0 / 21 / 115 | 0 / 36 / 161 |
| Neumáticos | 0 / 16 / 57 | 0 / 17 / 38 | 0 / 6 / 18 | 0 / 11 / 29 |
| Pavimento | 0 / 9 / 110 | 0 / 17 / 48 | 0 / 6 / 25 | 0 / 13 / 43 |

| Pantalla | B | B1 | B2 | B3 |
|---|---|---|---|---|
| Capó con luma ≥ 200, concepto / móvil (%) | 20,8 / 38,4 | 0,4 / 2,3 | 0,0 / 0,9 | 1,4 / 6,4 |
| Parabrisas con luma ≥ 200 (%) | 33,6 | 0 | 0 | 0 |
| Carro saturado, máximo de las cuatro tomas principales (%) | 2,1 | 0 | 0 | 0 |
| Pintura legible que sigue azul, concepto / móvil (%) | 87,8 / 77,4 | 99,4 / 98,6 | 99,3 / 98,8 | 99,0 / 96,9 |
| Luz del carro en capó y parabrisas (%) | 41,4 | 20,2 | 22,1 | 22,0 |
| Rin p75 − neumático p50 | 9,6 | 97,5 | 57,7 | 90,2 |
| Contorno superior: diferencia / columnas legibles (%) | 66,6 / 97,1 | 104,2 / 91,3 | 52,6 / 83,9 | 89,8 / 89,0 |
| Píxeles del carro ≤ 5 (%) | 34,2 | 28,5 | 38,4 | 33,7 |
| Contraste de la firma apagada | 28,8 | 24,8 | 16,4 | 20,3 |
| p50 del carro en las ocho tomas narrativas, mín–máx | 19,0–23,0 | 18,9–23,7 | 8,2–10,4 | 13,1–17,3 |
| Coeficiente de variación | 0,056 | 0,093 | 0,100 | 0,110 |

**Dónde B sigue por delante.** Su contorno es legible en más columnas en concepto y móvil, separa mejor el neumático del pavimento en móvil y es algo más estable entre cámaras. El contraste rin-neumático alto no es mérito por sí solo: véase el aro delantero en §8.

«Azul» significa que (B − R) / máximo es al menos 0,15 en la pintura con luma ≥ 20. La concentración de altas luces por encima de la línea del capó que señaló el encargo se confirma con otra máscara: el 90,2 % de los píxeles de B con luma ≥ 200 en concepto están en capó, parabrisas y techo. Ese porcentaje no sirve para comparar variantes, porque en ellas quedan entre 15 y 50 veces menos píxeles por encima de 200.

## 5. Cian y `optical_anchor`

**Método.** Dos renders con la misma semilla, con y sin las fuentes cian. Se restan en lineal y se descarta lo inferior al 5 % del pico, porque el eliminador de ruido altera un poco toda la imagen. El centro se calcula sobre el carro y se compara con el anclaje proyectado por la cámara.

| Distancia del centro del cian al anclaje, px (% del ancho del carro) | B | B1 | B2 | B3 |
|---|---|---|---|---|
| Concepto | 274 (18,6) | 73 (4,9) | 76 (5,2) | 45 (3,0) |
| 01 escritorio | 171 (17,3) | 46 (4,6) | 48 (4,8) | 24 (2,4) |
| 01 móvil | 116 (16,9) | 58 (8,5) | 65 (9,4) | 49 (7,2) |
| Detalle frontal | 452 (23,6) | 38 (2,0) | 268 (14,0) | 77 (4,0) |

| Reparto del aporte en concepto (%) | B | B1 | B2 | B3 |
|---|---|---|---|---|
| Puente frontal, contiguo a la firma | 0 | 11,9 | 9,8 | 16,6 |
| Frontal | 29,6 | 77,7 | 78,6 | 71,6 |
| Guardabarros | 59,4 | 5,2 | 2,0 | 2,0 |
| Ópticas apagadas | 5,4 | 0,0 | 0,0 | 0,1 |
| Pavimento | 0,3 | 0,0 | 0,0 | 0,0 |
| A menos del 10 % del ancho del anclaje | 6,8 | 47,2 | 40,3 | 60,0 |

- El método por tono reproduce la medición del encargo: en B, 01 móvil y llevado a 686 px de ancho, el anclaje queda en X ≈ 285 y la mediana del cian en X ≈ 410 (285 y 407 en el encargo).
- El 14 % de B2 en detalle frontal no es un cian desplazado. Su pico es tan bajo que el rebote difuso del parachoques supera el umbral y arrastra el centro. El foco visible sigue junto al anclaje.
- En móvil el centro cae hacia el parachoques por la misma difusión. El pavimento recibe entre 1,1 y 3,2 % en móvil y como máximo 4,6 % (B2) en 01 escritorio.
- La firma apagada no recibe cian medible (reparto 0,0 %) y conserva un nivel gris propio. No hay emisión, neón ni partículas. Quedan libres los estados OFF, FAILED_START y ON del contrato; sus luces son de E.4.

## 6. Baja legibilidad

Tres lecturas a 390 × 844: original, brillo al 35 % (escala de la luz lineal) y luz ambiental con un reflejo del 3 % del blanco. Se mide el cociente de luminancia entre zonas vecinas con 0,05 % de negro de pantalla; 1 es indistinguible. Es una simulación sobre sRGB ideal. No sustituye una prueba en teléfonos reales ni reproduce OLED, brillo automático o adaptación del ojo.

| 01 móvil, con luz ambiental del 3 % | B | B1 | B2 | B3 |
|---|---|---|---|---|
| Silueta / fondo | 5,63 | 3,39 | 2,70 | 3,07 |
| Capó / parabrisas | 1,42 | 5,71 | 3,93 | 5,70 |
| Óptica / pintura | 1,95 | 1,95 | 1,37 | 1,59 |
| Frontal / puente | 1,99 | 1,57 | 1,30 | 1,33 |
| Rin / neumático | 1,01 | 2,18 | 1,46 | 2,06 |
| Neumático / pavimento | 3,77 | 1,37 | 1,11 | 1,27 |
| Zona de la energía, con / sin cian | 1,04 | 1,33 | 1,10 | 1,37 |

La última fila compara la luminancia a menos del 5 % del ancho del carro del anclaje, con y sin fuentes cian. Sin luz ambiental es 1,13 en B, 3,36 en B1, 2,05 en B2 y 3,44 en B3.

Con brillo al 35 % las tres variantes conservan silueta, capó, parabrisas y rines; en B, el rin ya se confundía con el neumático a brillo normal (1,02). Con luz ambiental, B2 pierde los bajos y casi la óptica; B1 es la más robusta de las tres y B3 queda en medio. En las tres, el neumático se funde con el suelo.

## 7. Superficies S1–S10

No se ha oscurecido ninguna zona para tapar un defecto. Esta revisión es visual, sobre las cámaras de E.1; no repite la cebra.

| Id | Estado bajo la nueva luz |
|---|---|
| S1 | **Confirmado como geometría.** En B se perdía en el blanco. Ahora el reflejo largo rodea el abultamiento junto al parabrisas y forma un gancho visible en concepto y detalle frontal, más marcado en B3. Es el defecto que más limita el capó |
| S2 | Confirmado. En `e1_rear_arch` el brillo se quiebra al bajar hacia el arco en las tres. No aparece en 01, 02 ni 07 |
| S3 | Sin cambio visible: la luneta queda oscura. Pendiente de E.3 |
| S4 | **Más visible.** Los reflejos de la puerta trasera y del estribo se cierran en anillos en concepto y escritorio. En B eran barras. Coincide con los lazos de la cebra de E.1; el degradado de las fuentes los hace más legibles. Sube a P1 |
| S5 | Visible en concepto y detalle: el brillo sobre el arco delantero se dobla en dos lóbulos |
| S6 | Reducido en pantalla, no resuelto. Con menos luz rasante el capó ya no se aclara hasta plata. La rugosidad 0,43 sigue ensanchando los reflejos |
| S7 | Controlado con una fuente dedicada. El material no ha cambiado y sigue dependiendo de la luz |
| S8 | Más evidente: con las aspas iluminadas se nota el vacío sin disco ni pinza |
| S9 | No aplica; era muaré del diagnóstico |
| S10 | Resuelto en estas cámaras. El arco del cristal lateral es ahora un velo sin borde |

No se han encontrado defectos nuevos fuera de los ampliados en S4 y S5.

## 8. Límites que la luz no resuelve

- **Parachoques.** El rectángulo con borde desaparece, pero la cara plana aún muestra una banda ancha que termina con suavidad antes de la esquina. La causa es el cambio de curvatura entre ambas; una fuente mayor solo la desplaza.
- **Aro delantero.** En concepto el borde del rin refleja la fuente completa y se lee como un anillo claro. En 01 móvil es discreto. Bajarlo por luz también apaga las aspas: necesita rugosidad o bisel propios (E.3).
- **Nervios del capó.** La referencia dibuja líneas tensas y el maestro tiene transiciones blandas. Ninguna de las tres alcanza ese dibujo.
- **Pintura.** Sin escamas ni capa final, el brillo es ancho y algo plástico. El azul de las variantes es más saturado que el grafito neutro de la referencia.
- **Cristal.** Es opaco: las diagonales no muestran interior ni refracción.
- **Fondo.** El halo es un gradiente provisional. En móvil se percibe como una banda azul sobre el carro.

## 9. Iteraciones descartadas

| Toma | Resultado |
|---|---|
| 01 | Contribuciones de A y B; base del diagnóstico |
| 02–04 | Biblioteca de fuentes. `take-03` repitió la 02 por un error del generador; no aporta información |
| 05 | Incompleta: el carro bloqueaba el rayo de `floor_sheen`. Se movió el objetivo |
| 06 | Primera traducción. B2 y B3 se parecían demasiado y el frontal era azul marino saturado |
| 07 | Incompleta: el patrón de piezas de los neumáticos no se resolvía |
| 08–10 | Neumáticos demasiado claros, después corregidos; velo de cristal añadido |
| 11 | La firma quedó casi negra al excluirla de las fuentes frontales |
| 12 | Tres niveles de prueba para la firma apagada |
| 13 | Evaluación en trece cámaras. Mancha clara en el suelo móvil, halo con pico, B2 ilegible |
| 14 | Descartada: cerrar la apertura del rebote concentró la luz y empeoró el suelo |
| 15 | Rebote a 32° de azimut, fuera del reflejo de las cámaras. La mancha desaparece |
| 16 | Revisión completa |

También se descartaron un punto cian en la lente, que parecía un LED encendido, y una tira en el cristal lateral que dibujaba un gancho.

## 10. Producción

| `take-16` | Imágenes | Tiempo (s) | Pico de GPU del sistema (MiB) |
|---|---|---|---|
| Regiones | 13 | 58,5 | 1252 |
| Control B, con y sin cian | 8 | 74,2 | 1840 |
| B1 | 17 | 195,7 | 1840 |
| B2 | 17 | 178,0 | 1850 |
| B3 | 17 | 182,6 | 1840 |

Cycles con 384 muestras adaptativas y semilla 17, OptiX en la NVIDIA GeForce RTX 5050 Laptop GPU, confirmado en el registro de cada trabajo. El SHA del maestro coincide antes y después.

**Compatibilidad del control.** El B de las láminas es `lighting/v020/take-12`. Malla, materiales, cámaras y configuración de render son idénticos a los de las tres variantes, los 13 PNG conservan su SHA y las cuatro tomas repetidas difieren como máximo en 1 nivel de 8 bits.

**Script de informe.** La fila de la zona de la energía se añadió a `refinement_report.py` después de renderizar. Las métricas y láminas se regeneraron desde los mismos PNG y el resto de cifras no cambió. Por eso el SHA de ese script en `take.json` y en el manifiesto es el anterior; el de `refinement.py` y las configuraciones coincide. La revisión tiene su propio [registro](../previews/lighting-refinement/report-revision-2.json): huella, motivo, datos, comprobación y pasos para repetirla.

## 11. Recomendaciones

Estado de cada entrega en el [plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md).

- **E.2.1 · Body Surface Refinement.** Orden propuesto: S1 (capó y base del parabrisas), S4 (puertas y estribo), transición del parachoques a la esquina, S5 y S2. Tensar los nervios del capó. Aceptar con la misma cebra de E.1 y con la luz que elija el propietario, sin anillos cerrados en concepto ni en 01. Requiere un maestro nuevo.
- **E.2.2 · Automotive Paint Development.** Después de E.2.1. Separar base y capa transparente, bajar la rugosidad de la base, probar escamas finas y llevar el azul hacia un grafito más neutro. Volver a medir S6 y el azul conservado.
- **E.3 y E.4.** Bisel y rugosidad del aro, disco y pinza (S8); difusor apagado más oscuro (S7) para no depender de una fuente dedicada.
- **F.** Revisar la posición vertical del carro en móvil frente a la referencia móvil aprobada. En `cam_01_mobile` la silueta ocupa aproximadamente entre el 50 y el 70 % del alto. No se han tocado cámaras.
