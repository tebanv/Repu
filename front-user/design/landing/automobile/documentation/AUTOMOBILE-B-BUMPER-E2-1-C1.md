# Automóvil B · E.2.1-C.1 · Front Bumper Refinement

**Fase 0.5.6-E.2.1-C.1, cerrada el 2026-12-30.** El propietario aprobó consolidar P2, Sculpted Precision, con el fondo de la toma corregido. Es el maestro v023 (SHA-256 `7e34a583a17fbf4f167117488a374c246d36e1f714ba41279f7643d3e1526903`, [§13](#13-consolidación-en-v023)). La apariencia definitiva del carro sigue sin aprobar. El estudio compara tres candidatos para el parachoques delantero sobre v022 (SHA-256 `c9dc29fb4d16743a7e11e0c2f366240df466ff63c2a85f9c9ad8bb96bb165362`), que no se ha modificado. Luz B3 Magnetic Graphite; solo cambia la geometría del frontal bajo. [Galería](../previews/bumper-refinement/README.md) · [Procedimiento](../scripts/README.md#e21-c1--parachoques-delantero) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Cifras de `validation/bumper-refinement/takes/take-04` (revisión), `diagnosis/take-01` (ablación, calibración) y `masters/set-03`, en la raíz externa. Si no se dice otra cosa, la cámara es el tres cuartos cercano.

## 1. Causa raíz

El frontal de v022 tiene tres carencias de forma:

- **En planta es casi plano hasta x ≈ 0,35 m y gira de golpe entre 0,5 y 0,63 m.** Ahí se corta el reflejo ancho de la cara.
- **No tiene quiebro inferior.** El radio vertical bajo la cara es de 685 mm: la superficie resbala hasta el labio y nada separa la cara de la zona de la toma.
- **Los conductos son poco hondos** (43 mm) y su fondo devuelve luz, así que parecen parches y no huecos.

### Hipótesis del encargo

| | Resultado | Evidencia |
|---|---|---|
| F1 Volumen central blando | **Confirmada** | Radio inferior de 685 mm; en la cebra no hay ninguna línea que ordene la cara |
| F2 Banda horizontal difusa | **Confirmada, causa combinada** | La luz la crea y la geometría decide su altura, sus bordes y dónde acaba. La pintura solo cambia su nitidez |
| F3 Transición a las esquinas | **Confirmada** | El reflejo empieza a caer en x 515 mm. Con la planta nueva, en 565; al devolver a P2 la planta de v022, otra vez en 515 |
| F4 Entradas mal integradas | **Confirmada** | Contraste del conducto 2,7. Solo cambiando los huecos sube a 3,0; hace falta además la superficie (5,0) |
| F5 Apertura inferior débil | **Confirmada y no resuelta del todo** | La mejora de P2 viene del fondo de la toma, no de las láminas ([§5](#5-la-toma-de-p2)) |
| F6 Relación ópticas–parachoques | **Corregida** | La transición era imprecisa, pero no el contraste: entre 3,5 y 3,6 en las cuatro versiones. Lo que mejora es el canto superior de la cara |
| F7 Lectura móvil | **Confirmada** | Sobre todo en los conductos: a 360 px pasan de 1,9 a 7,6, 19,6 y 19,1 |

### Ablación

Un solo cambio cada vez. Valores de luma de 0 a 255. «Banda» es el reflejo ancho de la cara.

| Caso | Pico | Altura (mm) | Borde superior (luma/cm) | Inicio de la caída (mm) | Toma | Conducto |
|---|---|---|---|---|---|---|
| v022 | 47,1 | 152 | 7,4 | 515 | 2,11 | 2,69 |
| Sin toma ni conductos | 47,0 | 152 | 7,4 | 515 | — | — |
| Con los huecos de P2 | 47,1 | 152 | 7,4 | 515 | 1,85 | 3,04 |
| Sin normales personalizadas | 47,1 | 168 | 7,3 | 515 | 2,03 | 2,87 |
| Rugosidad 0,15 | 62,4 | 120 | 11,8 | 515 | 1,47 | 1,49 |
| Rugosidad 0,60 | 42,5 | 152 | 5,1 | 515 | 1,94 | 2,36 |
| Sin `b3_front_wrap` | 28,1 | 72 | 6,5 | 525 | 1,73 | 2,29 |
| Sin `b3_front_low` | 34,4 | 128 | 6,7 | 495 | 1,66 | 2,42 |
| Sin las tres fuentes cian | 43,9 | 152 | 7,3 | 515 | 1,68 | 2,46 |
| **P1** | 45,4 | 104 | 11,7 | 525 | 1,58 | 4,79 |
| **P2** | 45,2 | 128 | 14,9 | 565 | 3,87 | 5,00 |
| P2 con la planta de v022 | 47,2 | 128 | 14,9 | 515 | 3,46 | 3,68 |
| P2 con quiebros de 50 mm | 44,9 | 184 | 10,4 | 515 | 2,55 | 3,32 |
| P2 sin plano hundido | 45,2 | 128 | 14,9 | 565 | 1,79 | 6,29 |
| P2 sin embudo en los conductos | 45,2 | 128 | 14,9 | 565 | 3,87 | 5,41 |
| **P3** | 45,3 | 208 | 11,5 | 565 | 1,06 | 26,71 |

**Contribución de cada factor**

- **Luz: crea la banda.** `b3_front_wrap` sola aporta un pico de 33 de 47 y ocupa toda la cara. `b3_front_low` añade una franja estrecha de 72 mm. Por eso no se busca eliminar la banda, sino darle una forma intencionada.
- **Geometría: le da forma.** Con la misma luz y pintura, los quiebros fijan altura y bordes, y la planta fija dónde termina. Con quiebros de 50 mm la irregularidad de P2 pasa del 11 al 49 %.
- **Material: gradúa la nitidez.** Una pintura más pulida afila la banda, pero no la mueve. En v022 también bajaría el contraste de las entradas.
- **Descartadas:** normales, exposición (±1 EV conserva el mismo dibujo) y booleanos de los huecos, que no alteran la banda. La subdivisión no se ensayó por separado; es igual en todas las versiones.
- **Esquina:** `b3_corner_wrap` produce por sí sola el destello vertical junto a la rueda (115 de 116).
- **Otras fuentes:** `b3_front_turn` solo pinta una mancha pequeña al final de la cara. `b3_lens_edge` y `b3_signature_off` no afectan al parachoques.

## 2. Referencia y estrategia

La lámina tiene una cara limpia con dos cantos claros, una mandíbula que sube en diagonal hacia cada conducto, un plano inferior retrasado con la toma y un labio fino. Es sobria y se entiende con poca luz. De ahí sale la estrategia: ordenar el frontal en cara, mandíbula, plano hundido y labio, y dejar que la luz existente lo dibuje.

| | P1 · Precision Refinement | P2 · Sculpted Precision | P3 · Magnetic Monolith |
|---|---|---|---|
| Idea | Mínima intervención | Referencia, con el lenguaje de H2 y D2 | Un solo plano arquitectónico |
| Mandíbula | Horizontal, suave, z 0,45–0,47 | z 0,44 en el centro, sube a 0,53 junto al conducto | z 0,35, continua |
| Plano hundido | 10 mm | 24 mm | 34 mm, 20 en la esquina |
| Toma | La de v022, algo menor | Algo más ancha y baja, tres láminas | Ranura de 85 mm, una lámina |
| Conducto | 90 mm, más hondo | 75 mm, bajo la diagonal | Ranura de 35 mm |
| Quiebro superior, radio en x 0 (v022: 51 mm) | 67 | 55 | 48 |
| Quiebro inferior, radio en x 0 (v022: 685 mm) | 461 | 97 | 52 |

Viven en `scripts/front.py`, un campo de planos que se aplica sobre la piel ya resuelta y se desvanece antes de las ópticas y del paso de rueda. Se eligen con `REPU_FRONT_DESIGN`. Durante el estudio, el valor por defecto era `v022`; desde la consolidación es `v023`. `v022` sigue reproduciendo el maestro anterior, con la misma huella.

**Descartes**

- Cerrar más la esquina: el destello pasaba a dominar el tres cuartos.
- Una primera planta de P1 que desplazaba 215 mm el acento cian del labio. La definitiva lo mueve 25 mm.
- Quiebros de 50 mm o más: la banda se parte en dos ([ablación](#ablación)).
- P2 con el conducto 8 mm más alto: el validador encontró dos caras cruzadas (`set-02`). Se bajó la esquina del conducto; el validador no se tocó.
- P3 sin convexidad: el reflejo es más uniforme, pero el frontal parece una tapa plana.
- Splitter, aletas, rejillas y luces nuevas: fuera del encargo.

## 3. Resultados

Luz congelada.

| | v022 | P1 | P2 | P3 |
|---|---|---|---|---|
| Altura de la banda (mm) | 168 | 104 | 128 | 208 |
| Borde superior / inferior (luma/cm) | 7,3 / 13,3 | 11,7 / 5,8 | 14,8 / 5,7 | 11,3 / 5,6 |
| Inicio de la caída (mm) | 515 | 525 | 565 | 565 |
| Irregularidad de la banda (%) | 13,3 | 10,8 | 10,6 | 12,5 |
| Brillo de la esquina, P99 | 116,7 | 129,1 | **136,8** | 108,7 |
| Radio mínimo en planta, z 0,52 (mm) | 388 | 338 | 181 | 257 |
| Contraste de la toma / conducto | 2,1 / 2,8 | **1,6** / 5,0 | 3,9 / 5,4 | **1,1** / 28,3 |
| 01 móvil: toma / conducto | 2,2 / 1,6 | 1,6 / 6,0 | 3,9 / 10,7 | 1,1 / 57,7 |
| Ancho × alto de la toma (mm) | 1265 × 185 | 1265 × 170 | 1295 × 160 | 1335 × 85 |
| Conducto: ancho × alto (mm) | 100 × 255 | 90 × 245 | 75 × 240 | 35 × 205 |
| Desviación media: cara / bajo la cara / esquina (mm) | — | 3,7 / 12,0 / 5,5 | 3,6 / 22,1 / 9,5 | 4,8 / 12,1 / 4,5 |
| Superficie que cambia más de 1 mm (m²) | — | 0,71 | 0,74 | 0,72 |
| Triángulos, batalla extendida | 429.880 | 430.242 | 430.602 | 426.758 |
| Triángulos, batalla estándar | 430.668 | 431.006 | 431.402 | 427.558 |

El borde inferior de la banda se suaviza en los tres. No es un defecto: en v022 la banda se cortaba en el hueco de la toma y ahora termina en la mandíbula. El contraste del conducto de P3 es alto porque su interior es casi negro.

**Lectura visual**

- **P1.** Cara más ordenada y conductos más hondos. A la distancia de la portada casi no se distingue de v022, y la toma pierde contraste. Queda una mancha clara bajo el conducto.
- **P2.** La mandíbula sube en diagonal y une cara, conducto y toma en un solo gesto. Es el único que cambia la identidad del frontal y se reconoce con luz neutra y en móvil.
- **P3.** Limpio, ancho y contemporáneo. Con B3 la toma desaparece, el reflejo se interrumpe junto a la ranura vertical y el frontal pierde relación con las curvas de H2 y D2.

**Valoración** (1–5, juicio propio sobre las láminas)

| | v022 | P1 | P2 | P3 |
|---|---|---|---|---|
| Elegancia | 3 | 3 | 4 | 4 |
| Precisión industrial | 2 | 3 | 4 | 4 |
| Identidad frontal | 2 | 2 | 4 | 3 |
| Originalidad | 2 | 2 | 3 | 4 |
| Futurismo | 2 | 2 | 3 | 4 |
| Minimalismo | 3 | 3 | 3 | 5 |
| Naturalidad del volumen | 2 | 3 | 4 | 3 |
| Calidad de reflejos | 2 | 3 | 3 | 3 |
| Presencia cinematográfica | 3 | 3 | 4 | 3 |
| Cercanía a la referencia | 2 | 3 | 4 | 1 |
| Coherencia con H2 | 3 | 3 | 5 | 3 |
| Coherencia con D2 | 3 | 3 | 5 | 3 |
| Legibilidad móvil | 2 | 2 | 4 | 3 |
| Integración futura de energía magnética | 3 | 3 | 4 | 4 |
| Comportamiento en movimiento | 3 | 3 | 3 | 3 |

**Frente a la referencia.** P2 comparte ya su esquema. La lámina sigue siendo superior en tres puntos: cantos más finos, una hoja exterior que enmarca el conducto y una toma con profundidad real. Parte se debe a su luz y su pintura. No se ha superado la referencia en ninguna región concreta.

## 4. Anclaje óptico

| | v022 | P1 | P2 | P3 |
|---|---|---|---|---|
| Posición y orientación | — | Idénticas | Idénticas | Idénticas |
| Profundidad bajo la piel (mm) | 19,88 | 19,88 | 19,88 | 19,88 |
| Direcciones libres, de 570 | 401 | 401 | 401 | 401 |
| Parachoques por delante del anclaje (mm) | 98,1 | 89,7 | 94,9 | 91,3 |
| Distancia mínima en la aproximación (m) | 1,448 | 1,446 | 1,438 | 1,445 |
| Fotogramas con el anclaje oculto, de 60 | 0 | 0 | 0 | 0 |
| Luz cian a menos de 150 mm, concepto (%) | 33,8 | 34,7 | 41,1 | 34,2 |
| Luz cian en el guardabarros, concepto (%) | 17,5 | 17,7 | 15,9 | 15,6 |

El punto (0,42, −1,97, 0,72) es visible en las mismas cámaras que antes, junto con las 78 muestras de la firma. De las trayectorias auxiliares, las dos más bajas chocan con el parachoques, también en v022. Ningún candidato lo hunde ni crea otro foco; P2 concentra algo más el cian junto a la óptica. Son pruebas de rayos y de cámara: no hay partículas ni shaders.

## 5. La toma de P2

En P2 la franja clara de la toma **no son las láminas: es el fondo** (`lower_intake`). Esa pieza sigue la piel hundida, junto al labio mira entre 7 y 10° hacia arriba y refleja `b3_front_wrap`.

| | Contraste, tres cuartos | Contraste, 01 móvil |
|---|---|---|
| v022 | 2,11 | 2,38 |
| P2 | 3,87 | 3,33 |
| P2 con el fondo a 15 mm de paso | 3,43 | 3,20 |
| P2 con el fondo vertical | 1,21 | 1,09 |

- **La ventaja de P2 en la toma depende de ese reflejo.** Sin él, se leería peor que v022.
- **Tiene un defecto pequeño.** El fondo se muestrea cada 60 mm y la franja muestra escalones de cerca. Con 15 mm desaparecen casi por completo y se conserva el contraste.
- **No se corrigió en el candidato**, para que lo revisado y su maestro coincidieran. Se aplicó al consolidar ([§13](#13-consolidación-en-v023)). En la prueba del fondo vertical, los reflejos del extremo son un artefacto del ensayo.

## 6. Móvil

Imágenes de 01 móvil reducidas a 360 px, sin reencuadrar.

| | v022 | P1 | P2 | P3 |
|---|---|---|---|---|
| Toma | 2,4 | 1,7 | 3,2 | 1,4 |
| Conducto | 1,9 | 7,6 | 19,6 | 19,1 |
| Toma con luz ambiente del 3 % | 1,09 | 1,04 | 1,14 | 1,01 |
| Conducto con luz ambiente del 3 % | 1,13 | 1,12 | 1,33 | 2,37 |

La luz ambiente se simula sumando un velo del 3 %. En esas condiciones la toma casi no se ve en ninguna versión y solo queda la silueta (3,64, igual en las cuatro). No se ha probado en un teléfono físico.

## 7. Movimiento

36 fotogramas por barrido y 60 por recorrido. Las regiones brillantes se siguen sobre el frontal desarrollado.

| | v022 | P1 | P2 | P3 |
|---|---|---|---|---|
| Barrido horizontal: regiones por fotograma / apariciones | 1,1 / 3 | 1,1 / 3 | 1,4 / 5 | 1,3 / 11 |
| Barrido vertical: regiones por fotograma / apariciones | 1,2 / 8 | 1,9 / 12 | 2,1 / 13 | 1,8 / 8 |
| Barrido vertical: salto del reflejo principal, p95 (mm) | 69,5 | 77,6 | 52,5 | 33,6 |
| Arco horizontal con B3: apariciones / salto p95 (mm) | 17 / 44,8 | 18 / 19,5 | 16 / 28,7 | 15 / 35,5 |
| Arco vertical con B3: salto p95 (mm) | 39,8 | 70,7 | 23,7 | 74,8 |
| Aproximación: apariciones / salto p95 (mm) | 9 / 23,8 | 9 / 20,6 | 16 / 33,4 | 12 / 17,2 |

- **P2** divide más el reflejo, porque tiene más planos. En los dos arcos de cámara es más estable que v022; en la aproximación, menos.
- **P3** es el más sereno en el barrido vertical, pero la ranura parte la tira en el horizontal.
- **El lado derecho queda en sombra** en el arco: B3 está orientada al izquierdo. Le corresponde a E.5.

Los cinco vídeos mudos están en `takes/take-04/videos`, con v022 y P1 arriba, P2 y P3 abajo.

## 8. Luz congelada, recalculada y B1

- **Congelada.** B3 se resolvió una vez sobre v022 y coincide con la de E.2.1-B. Las cuatro versiones comparten la misma instantánea de luces, materiales, cámaras y color. La única diferencia admitida, y anotada, son las dos láminas que P3 no tiene.
- **Recalculada.** Solo se mueve `b3_cyan_lip`: 24,8 mm en P1, 19,1 en P2 y 20,6 en P3. La banda da los mismos valores.
- **B1.** Todo es más brillante, pero apenas cambian la altura de la banda (8 mm como máximo), el punto donde cae y el orden entre versiones. La esquina de P2 llega a 159 (141 en v022). La mejora no depende de B3.

## 9. Protección y regresiones

| Elemento | Resultado |
|---|---|
| Validadores del maestro | P1, P2 y P3 pasan en ambas batallas, sin cambiar criterios |
| Planos y cámaras | 2.598 y 16.229 comprobaciones válidas |
| Caja | 4,18 m de largo; diferencia de 0,1 mm como máximo |
| Capó H2 | 0,0 mm; normales, 0,04° como máximo |
| Puertas D2, zona trasera y juntas | 0,0 mm; ningún anillo en puertas |
| Guardabarros y paso de rueda delanteros | 0,56 mm como máximo, junto al parachoques |
| Zona afectada | Nada por encima de z 0,703 m ni por detrás de y −1,693 m |
| Ópticas | Las 62 piezas interiores no cambian; contorno visible de los faros, 0,09 mm como máximo |
| Puente entre faros | Hasta 0,61 mm en el borde inferior |
| Simetría | 0,001 mm |
| Imagen fuera del frontal | 0,03 niveles de luma como máximo; 0,1 en el puente y 1,1 en el puente visto desde arriba |

## 10. Límites y hallazgos

- **Esquina más brillante en P1 y P2.** En P2 se suma una hoja clara sobre el conducto. El destello ya existía.
- **Destello en el extremo del labio**, en los tres.
- **Cebra vertical:** lóbulos junto al conducto en P1 y P2, y un corte en la esquina de P3.
- **Reflejo claro y oscuro sobre el paso de rueda delantero:** ya estaba en v022 y corresponde a C.2.
- **La curvatura es aproximada**: segundas derivadas en rejilla de 5 mm con media de 25 mm. Compara versiones; no acredita G2 ni Clase A.
- **El final de la caída del reflejo y la vista frontal** dan medidas poco estables y no se usan para decidir.
- **El embudo de los conductos** apenas aporta en esta cámara (5,0 con él y 5,4 sin él).
- **Fuera de alcance, sin tocar:** interior de las ópticas, guardabarros, parte trasera, pintura, cristales y rines.

## 11. Tiempos, recursos y reproducción

Construir los cuatro maestros tarda 30 s cada uno, en paralelo. La revisión, 2.687 s con tres procesos y 1.199 imágenes; la ablación, unos 7 minutos. Pico de memoria de GPU del sistema: 4.339 MiB de 8.151. Cycles con OptiX en la NVIDIA GeForce RTX 5050 Laptop GPU, confirmado en cada registro; sin CPU ni CUDA. La carpeta externa ocupa 6,3 GB y la galería, 5,4 MB.

| Maestro en `masters/set-03/blender` | SHA-256 |
|---|---|
| `p1/automobile-b-clay-p1.blend` | `65528cd57707ad6a4e2b287257a1c845bb00756c9bc4fc5e886cda21ca061df6` |
| `p2/automobile-b-clay-p2.blend` | `5e888c6e63d6df708be240a6aff094ecfb8a209ce40bc8c58383609d4e8648ab` |
| `p3/automobile-b-clay-p3.blend` | `7bf39cc6baeba0788df8698fa3009b6ba4cd6ca74eee5d9270a9f668ae0d3d51` |

`set-03` incluye una reconstrucción de v022 para comprobar el generador; su archivo tiene otro SHA, pero la misma huella de geometría. La toma usa el maestro v022 original. Los scripts del generador y de los renders no cambiaron entre `take-04` y la aprobación; los cambios de la consolidación están en [§13](#13-consolidación-en-v023). Los dos casos del fondo de la toma se añadieron después a `diagnosis/take-01` con la misma luz. `bumper_report.py` se terminó tras los renders; su huella está en `metrics.json` y en el manifiesto.

## 12. Recomendación

**P2, Sculpted Precision, con una corrección al consolidar.** Es el único que da al frontal una identidad propia, el que más se acerca a la referencia y el que mejor dialoga con H2 y D2. Mejora los conductos y la lectura móvil sin tocar el anclaje. A cambio, la esquina brilla más, hay más planos en movimiento y la toma depende del reflejo de su fondo. La corrección propuesta es muestrear ese fondo a 15 mm; solo elimina los escalones.

- **P1** es demasiado discreto para justificar un maestro nuevo.
- **P3** es una buena idea para otra dirección de diseño, no para este carro.
- **Conservar v022** es razonable si se prefiere una esquina más tranquila hasta resolver C.2.

El propietario eligió P2 con la corrección el 2026-12-30.

## 13. Consolidación en v023

**Maestro.** `blender/v023/automobile-b-clay-v023.blend`, en la raíz externa, construido y validado con `build_automobile.py` en ambas batallas: 432.038 triángulos en la extendida y 432.838 en la estándar. Son 1.436 más que P2, todos en el fondo de la toma. De sus 247 objetos, solo `lower_intake` tiene una huella distinta de la del P2 revisado (transformaciones, vértices, normales, caras, materiales y cámaras). v020, v021 y v022 no cambian.

**Corrección.** El fondo de la toma se muestrea cada 15 mm en lugar de 60. Con B3 congelada y calidad de revisión, v023 y P2 solo difieren dentro de la toma: los escalones desaparecen y la franja clara queda continua y más estrecha. De cerca quedan dos muescas oscuras de pocos píxeles en su borde inferior. Las cuatro vistas están en `validation/v023/frozen-b3`, y las ocho de arcilla, en `renders/v023`. El resto de renders y medidas de este informe valen para v023, salvo el contraste de la toma, que es el de la fila de 15 mm de [§5](#5-la-toma-de-p2).

**Generador.** `v023` es el frontal por defecto de `front.py`; `p2` conserva el candidato revisado. Por eso las huellas de `front.py`, `body.py` y `build_automobile.py` difieren de las de `set-03` y `take-04`, que se conservan. `set-04` reconstruye v022 y P2 con el generador final y da las mismas huellas de geometría. Para repetir los estudios de E.2.1-A y E.2.1-B hay que fijar `REPU_FRONT_DESIGN=v022`.

**Pendientes que hereda v023.** Siguen abiertos los límites de [§10](#10-límites-y-hallazgos): la esquina más brillante, el destello del labio y los lóbulos de la cebra vertical. La toma sigue dependiendo del reflejo de su fondo; conviene revisarla con la pintura definitiva (E.2.2). También hereda los de [E.2.1-B](AUTOMOBILE-B-FLANK-E2-1-B.md#12-consolidación-en-v022).

Después, [E.2.1-C.2](AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md) partió de v023 y se consolidó en v024, con el mismo parachoques. También lo conserva v025, el maestro vigente.
