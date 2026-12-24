# Automóvil B · E.1 · Cinematic Lighting & Surface Exploration

**Fase 0.5.6-E.1, autorizada el 2026-12-23. Resultados técnicos y exploratorios aprobados.** El propietario eligió B, Magnetic Pulse, como base artística; la iluminación final no está aprobada y continúa en [E.1.1](AUTOMOBILE-B-LIGHTING-E1-1.md). El estudio no modifica el maestro de arcilla v020 (SHA-256 `7416db9263dd6846dd35ee6a5ebc7a53f86c94e1911e6c45177fa95ac45cef42`), su geometría, las cámaras narrativas ni `optical_anchor`. [Galería](../previews/lighting/README.md) · [Procedimiento](../scripts/README.md#e1--iluminación-cinematográfica-y-superficies--v020) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

## 1. Lectura de las referencias

Fuentes: `references/automobile-B-concept.png` y `references/automobile-B-views.png`. Solo se leen; no se usan como fondo ni como textura. No hay otras referencias aprobadas de Magnetic World en el proyecto. `src/components/auth/MagneticBackground.tsx` solo indica la continuidad azul noche hacia el inicio de sesión.

| Aspecto | Lectura del concepto | Origen |
|---|---|---|
| Dirección de la luz | Fuente amplia alta y algo adelantada; contraluz frío detrás del techo | Iluminación |
| Oscuridad | Fondo azul noche con viñeta; mitad inferior del frontal y faldones en penumbra | Composición e iluminación |
| Ancho de los brillos | Brillos anchos y suaves en capó y guardabarros; línea fina y continua en el borde del techo | Material (pintura satinada con capa) e iluminación |
| Capó | Gradiente largo del borde al parabrisas, sin quemar | Geometría (capó con caída) e iluminación |
| Hombro | Línea continua que nace en el faro y muere en el piloto | Geometría |
| Parabrisas | Reflejos rectos de tiras horizontales; cristal casi negro entre ellos | Iluminación y material |
| Techo y pilar C | Techo separado del fondo por un borde claro; pilar C oscuro | Iluminación y composición |
| Cristal frente a carrocería | El cristal es más oscuro y más especular que la pintura | Material |
| Pasos de rueda | Sombra densa dentro del paso; rin con cara mecanizada clara | Geometría y material |
| Contraste | Alto pero sin negros aplastados; los negros conservan detalle | Iluminación y transformación de color |
| Frío y neutro | Base azul grafito neutra; cian solo en la firma encendida | Material e iluminación |
| Pavimento | Hormigón húmedo oscuro, reflejos suaves y alargados, sin espejo | Material del entorno |

Diferencias que no son de luz: cámara del concepto aproximada a 58 mm, rueda al 18,8 % del largo en la lámina frente al 16,4 % del contrato, firma encendida en los detalles del concepto y apagada en E.1.

## 2. Estrategia

Cada fuente tiene una función escrita en su configuración. Las fuentes de carrocería se colocan por **reflexión**: un rayo desde la cámara de 01 escritorio llega a un punto elegido de la carrocería, se refleja y la fuente se sitúa sobre esa dirección. Así el brillo cae donde se diseña y no donde salga. Las fuentes son invisibles a la cámara.

El suelo húmedo reflejaba el derrame de esas fuentes como manchas blancas. Se controla con **enlace de luz** de Cycles, que equivale a faldas y banderas de estudio. Por defecto las fuentes de carrocería no iluminan el pavimento. Cada propuesta añade una fuente que ilumina **solo** el pavimento para conservar la sombra de contacto y el reflejo húmedo. En B, las dos fuentes cian se cortan además sobre el difusor de la firma apagada, que es gris claro y se leía como encendido.

Fijos entre propuestas: maestro, cámaras, materiales provisionales, pavimento, mundo, AgX con Medium High Contrast, exposición 0, semilla 17, muestreo y rebotes. El bordillo provisional se oculta porque §9 pide un entorno sin carretera; sigue en el maestro.

**Materiales comunes** (`scripts/studies/lighting/common.json`): pintura azul grafito satinada de D.3 (base 0,026/0,041/0,079, metálico 0,75, rugosidad 0,43, capa 0,55 a 0,13), cristal ahumado opaco y reflectante, caucho, metal satinado, plástico técnico, ópticas apagadas, interior oscuro y asfalto húmedo con charcos de rugosidad 0,14 a 0,44. Sin pintura final, escamas, refracción ni estados de luz.

## 3. Propuestas

### A · Silent Graphite

Elegancia oscura. Penumbra amplia, contorno superior fino, capó con un reflejo suave y la línea de hombro limpia. Cristal casi negro, ruedas discretas, pavimento sobrio.

| Fuente | Función | Tamaño (m) | W | Color | Apertura | Recibe |
|---|---|---|---|---|---|---|
| `a_roof_contour` | Contorno superior continuo sobre techo y alerón | 11 × 0,18 | 14 | 0,70 0,80 1,00 | 40° | carro |
| `a_hood_soft` | Reflejo largo del capó | 3,4 × 0,45 | 5 | 0,74 0,83 1,00 | 40° | carro |
| `a_shoulder_line` | Línea limpia a lo largo del hombro | 12 × 0,2 | 10 | 0,70 0,80 1,00 | 40° | carro |
| `a_face_fill` | Relleno mínimo del frontal | 3 × 0,9 | 4 | 0,70 0,80 1,00 | 40° | carro |
| `a_wheel_kick` | Lectura de radios y flanco | 0,9 × 0,35 | 3 | 0,72 0,82 1,00 | 40° | carro |
| `a_back_rim` | Contraluz alto: techo, alerón y cola contra el fondo | 4 × 0,5 | 40 | 0,66 0,78 1,00 | 45° | carro |
| `a_pavement_pool` | Charco acero: sombra de contacto y reflejo húmedo | 5 × 3 | 60 | 0,70 0,80 1,00 | 60° | solo pavimento |

### B · Magnetic Pulse

Energía latente alrededor del carro. Base grafito más presente, contraluces azul hielo, reflejo diagonal en el parabrisas y cian muy localizado en el guardabarros y junto al anclaje. Todo el cian es externo: la firma sigue apagada, sin líneas emisivas, partículas ni cable.

| Fuente | Función | Tamaño (m) | W | Color | Apertura | Recibe |
|---|---|---|---|---|---|---|
| `b_rim_left_back` | Contraluz izquierdo: hombro, pilar C y alerón | 3,5 × 0,3 | 45 | 0,62 0,86 1,00 | 45° | carro |
| `b_rim_right_back` | Contraluz derecho: techo contra el fondo | 4 × 0,3 | 40 | 0,62 0,86 1,00 | 45° | carro |
| `b_windshield_diagonal` | Reflejo diagonal del parabrisas | 5 × 0,14 | 12 | 0,80 0,90 1,00 | 180° | carro |
| `b_hood_gradient` | Gradiente del capó hacia el frente | 3 × 0,6 | 9 | 0,76 0,86 1,00 | 45° | carro |
| `b_side_soft` | Relleno lateral de puertas y paso | 6 × 1,4 | 8 | 0,72 0,84 1,00 | 45° | carro |
| `b_fender_cyan` | Reflejo cian en el guardabarros delantero | 0,07 × 1,6 | 1,5 | 0,05 0,75 0,95 | 12° | carro, sin firma |
| `b_anchor_whisper` | Reflejo frío sobre la pintura junto al anclaje | 0,6 × 0,04 | 0,8 | 0,05 0,75 0,95 | 8° | carro, sin firma |
| `b_face_fill` | Relleno frontal tenue | 3 × 0,8 | 4 | 0,72 0,84 1,00 | 25° | carro |
| `b_pavement_pool` | Charco frío hacia el morro | 4 × 2,6 | 55 | 0,62 0,84 1,00 | 60° | solo pavimento |
| `b_floor_glow` | Panel lejano aditivo, reflejo ambiental en el suelo | 20 × 1,6 | — | gradiente radial | — | — |

### C · Midnight Sculpture

Lectura escultórica y asimétrica. Muro luminoso lateral fragmentado por tres banderas, contraluz superior dominante y dos gradientes de fondo de gran escala que sugieren una arquitectura fuera de cámara. El frontal queda en sombra.

| Fuente | Función | Tamaño (m) | W | Color | Apertura | Recibe |
|---|---|---|---|---|---|---|
| `c_side_wall` | Muro lateral: puertas y hombro | 5 × 2,2 | 24 | 0,80 0,86 1,00 | 50° | carro |
| `c_rear_top` | Contraluz superior: techo, alerón y silueta | 5 × 1 | 80 | 0,72 0,82 1,00 | 50° | carro |
| `c_rear_low_left` | Rasante trasera: arco y neumático | 1,2 × 0,4 | 110 | 0,62 0,84 1,00 | 60° | carro |
| `c_hood_slit` | Una rendija sobre el capó | 3,6 × 0,07 | 10 | 0,80 0,88 1,00 | 180° | carro |
| `c_lens_kiss` | Destello mínimo en la lente | 0,6 × 0,08 | 2 | 0,70 0,86 1,00 | 180° | carro |
| `c_pavement_rake` | Franja de suelo iluminada desde fuera | 1 × 6 | 140 | 0,72 0,82 1,00 | 50° | solo pavimento |
| `c_slat_0`–`c_slat_2` | Banderas negras entre el muro y el carro | 0,25–0,45 × 3,4 | — | negro | — | bloquean por sombra |
| `c_backdrop_vertical`, `c_backdrop_glow` | Halos radiales aditivos de fondo | 44 × 26 y 12 × 8 | — | gradiente | — | — |

Las posiciones y rotaciones resueltas de cada fuente quedan en `job-proposal-{a,b,c}.json` de la toma.

## 4. Mediciones

Toma de revisión `validation/lighting/v020/take-12`, 384 muestras adaptativas, OptiX. Luminancia en sRGB de 8 bits sobre la máscara del carro. Son mediciones de diagnóstico, no umbrales de gusto. Mediana de las ocho tomas narrativas salvo indicación.

| Medida | A | B | C |
|---|---|---|---|
| Carro p50 / p95 | 6,8 / 200,5 | 22,4 / 221,4 | 10,5 / 223,0 |
| Quemado, máximo por toma (%) | 0,6 | 2,1 | 3,4 |
| Píxeles del carro ≤ 5 (%) | 48,4 | 34,2 | 47,4 |
| Contraste local | 17,0 | 16,1 | 18,3 |
| Borde carro/fondo | 75,1 | 81,8 | 34,7 |
| Contorno superior / columnas legibles (%) | 113,1 / 95,0 | 112,0 / 96,5 | 1,6 / 78,8 |
| Fondo, luminancia media | 12,2 | 12,6 | 22,0 |
| Ruedas, rango p5–p95 | 217,4 | 59,9 | 227,4 |
| Anclaje, contraste de la pieza | 21,3 | 27,8 | 2,1 |
| Estabilidad: p50 mín–máx, CV | 5,8–12,0, 0,30 | 19,0–23,0, 0,06 | 1,1–18,9, 0,73 |
| Ruido del fondo, máximo | 0,52 | 0,52 | 0,53 |
| Render de 13 tomas (s) | 91,2 | 99,1 | 136,7 |
| Proceso completo (s) | 96,5 | 104,5 | 142,0 |
| Pico de memoria GPU del sistema, tomas 11 / 12 (MiB) | 1475 / 1475 | 1501 / 1475 | 957 / 1475 |

Cámaras de inspección (p50 / quemado % / borde):

| Toma | A | B | C |
|---|---|---|---|
| Concepto | 7,0 / 0,5 / 74,7 | 20,9 / 0,4 / 75,0 | 16,2 / 3,1 / 28,0 |
| Perfil | 1,0 / 0,0 / -4,9 | 5,6 / 0,0 / 5,1 | 19,3 / 0,0 / -2,3 |
| Tres cuartos trasero | 2,0 / 0,0 / 23,5 | 7,1 / 0,2 / 28,8 | 18,0 / 0,0 / 6,5 |
| Detalle frontal | 5,8 / 0,2 / 65,4 | 19,6 / 2,0 / 46,2 | 0,8 / 0,6 / -8,0 |
| Guardabarros trasero | 0,9 / 0,0 / 0,1 | 7,3 / 0,0 / -0,0 | 27,3 / 0,1 / 9,1 |

Máscaras: 125,6 s, 42 imágenes. Diagnóstico: 136,7 s, 37 imágenes, pico 1137 MiB. Todas las imágenes con `Path tracing on:` NVIDIA GeForce RTX 5050 Laptop GPU (OptiX). La memoria se mide con `nvidia-smi` sobre todo el sistema cada 0,5 s; el muestreo puede perder picos breves, por eso se dan las dos tomas. Las 39 imágenes de `take-12` difieren de `take-11` como máximo en 1 nivel de 8 bits.

**Cómo leerlas.** `p50` es el tono medio del carro; `quemado` el porcentaje de píxeles del carro con algún canal ≥ 250; `≤ 5` el porcentaje de píxeles casi negros; `borde` la diferencia entre 4 px dentro y fuera de la silueta en su mitad superior; `contorno` la diferencia en el borde del techo, columna a columna; `ruedas` el rango p5–p95 dentro de la máscara de ruedas; `anclaje` el contraste entre la pieza de la firma y un anillo de 5 px. Un `≤ 5` alto no es un defecto en una propuesta de penumbra; sí lo sería con `contorno` bajo.

## 5. Estudio de superficies

`surface-diagnostics` sustituye pintura y cristal por un espejo bajo franjas horizontales y verticales en cinco cámaras de inspección, y añade luz rasante. `reflection-sweep` mueve una tira por seis posiciones sobre el techo y por el costado, recortado a los cristales. Las observaciones son visuales: no se afirma continuidad G1 ni G2.

| Id | Prioridad | Objeto y zona | Cámara | Evidencia | Causa probable | Escritorio | Móvil | Fase |
|---|---|---|---|---|---|---|---|---|
| S1 | P1 | `body_shell`, capó junto a la base del parabrisas | `e1_concept` | `sweep-overhead-3-e1_concept.png` | Geometría: abultamiento local donde la tapa superior pasa del capó al parabrisas; el reflejo de una tira forma un anillo cerrado | Visible en 01 y 07 cuando el capó recibe luz | Poco visible | E.2 |
| S2 | P1 | `body_shell`, guardabarros trasero entre el pilar C y el arco | `e1_rear_arch` | `zebra-vertical-e1_rear_arch.png` | Geometría: las franjas verticales se rompen a lo largo de una línea que baja hacia el arco, compatible con un pliegue entre parches de la piel. Zona con historial de correcciones | Visible en el tres cuartos trasero | No aparece en las cámaras narrativas | E.2 |
| S3 | P2 | `glass_rear`, luneta | `study_rear_quarter` | `sweep-overhead-4-study_rear_quarter.png` | Normales o curvatura: el reflejo de una sola tira se parte en dos piezas, una ancha y otra triangular | Solo en vistas traseras | No aparece | E.3 |
| S4 | P2 | `body_shell`, puertas | `e1_profile_left` | `zebra-horizontal-e1_profile_left.png` | Geometría: lazos cerrados en las franjas horizontales indican una zona amplia casi plana o en silla en el centro de las puertas | Brillo ancho en perfil y en 01 | Bajo | E.2 |
| S5 | P2 | `body_shell`, guardabarros delantero detrás de la rueda | `e1_profile_left` | `zebra-vertical-e1_profile_left.png` | Geometría: anillos concéntricos, cúpula local | Bajo | Bajo | E.2 |
| S6 | P2 | Pintura en capó y techo vistos rasantes | `e1_front_detail` | `proposal-*-front-detail.png` | Material: rugosidad 0,43 del metálico provisional; con Fresnel rasante el capó se aclara en las tres propuestas | Visible en detalle; tolerable en 01 | Bajo | E.2 |
| S7 | P2 | `light_running_*`, difusor de la firma apagada | `e1_front_detail` | Ronda de calibración `take-08` | Material: el gris claro del difusor apagado capta cualquier luz frontal y se lee como encendido. Resuelto en B con un corte de luz | Alto si se ilumina el frontal | Alto | E.4 |
| S8 | P3 | Ruedas sin disco ni pinza | `e1_rear_arch` | `proposal-c-rear-arch.png` | Geometría ausente por alcance | Visible solo en C y de cerca, donde la rasante ilumina el rin; en 01 y 07 no se nota | No se nota | E.3 |
| S9 | P3 | Parachoques delantero bajo franjas verticales | `e1_front_detail` | `zebra-vertical-e1_front_detail.png` | Iluminación de diagnóstico: muaré por franjas densas sobre superficie casi perpendicular; no es defecto de forma | — | — | — |
| S10 | P3 | Cristales laterales delanteros | `e1_concept` | `proposal-a-concept.png` | Iluminación: un rectángulo reflejado en vidrio curvo dibuja un arco; coherente, pero llamativo en A | Visible en 01 | Bajo | E.1 (decisión de luz) |

No se encontraron defectos P0. Ninguno impide elegir una dirección de luz.

## 6. Recomendaciones para E.2 y E.3

- **E.2.** Revisar S1 y S2 antes de afinar la pintura: un capó y un guardabarros limpios son lo que más se ve en 01 y 07. Bajar la rugosidad del metálico o separar base y capa para que el capó no se aclare con luz rasante (S6). Comprobar S4 y S5 con la misma cebra tras cada cambio.
- **E.3.** Luneta con refracción y revisión de normales (S3). Disco y pinza solo si la dirección elegida ilumina el interior del rin, como C. Neumático con flanco legible: B lo deja casi negro.
- **E.4.** Difusor de la firma apagada más oscuro o con lente ahumada delante (S7), para que el estado OFF no dependa de cortes de luz.

## 7. Límites

- Una sola toma de revisión por propuesta. La estabilidad entre cámaras se mide, pero no hay animación.
- El cristal es opaco hasta E.3; el interior se ve poco y las lecturas de cristal no incluyen refracción.
- El enlace de luz y las banderas invisibles a rayos especulares son decisiones de estudio documentadas, no física estricta.
- El pavimento y el mundo son diagnósticos; no son el entorno final de la landing.
- Los tiempos son de render sin conexión en esta GPU; no son el presupuesto web.
