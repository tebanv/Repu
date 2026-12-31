# Automóvil B · E.2.1-B · Door and Rocker Surface Refinement

**Fase 0.5.6-E.2.1-B, cerrada el 2026-12-30.** El propietario aprobó consolidar D2, Sculpted Tension, que pasó a ser el maestro v022 (SHA-256 `c9dc29fb4d16743a7e11e0c2f366240df466ff63c2a85f9c9ad8bb96bb165362`, [§12](#12-consolidación-en-v022)). La apariencia definitiva del carro sigue sin aprobar. El estudio compara tres candidatos para puertas y estribo sobre v021 (SHA-256 `1c6f599ee8444ad57ad816abc4276431de7b61f0e2c5ea1d8488ecd2db4825b3`), que no se ha modificado. Luz B3 Magnetic Graphite. Solo cambia la geometría del costado. [Galería](../previews/flank-refinement/README.md) · [Procedimiento](../scripts/README.md#e21-b--puertas-y-estribo) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Cifras de `validation/flank-refinement/takes/take-04` (revisión), `diagnosis/take-02` (ablación, calibración) y `masters/set-01`, en la raíz externa.

## 1. Causa raíz de S4

S4 son dos reflejos ovalados: uno en las puertas y otro en el estribo. En v021 el costado tiene, de abajo arriba:

- **Un resalte de 22 mm en el estribo** (`wheel_arch.sculpt`), con forma de tubo. Entre él y la línea inferior queda un canal de unos 15 mm.
- **Un valle de hasta 32 mm** entre la línea inferior y el hombro.

En ambos sitios la superficie gira mucho y vuelve: la normal llega a mirar 28° hacia arriba. Desde la cámara conceptual, las fuentes laterales de B3 se reflejan con inclinaciones de unos 5 a 18°. El plano alcanza ese ángulo, lo rebasa y vuelve a pasar por él, así que cada fuente aparece dos veces y las dos líneas se unen en los extremos. El centro oscuro es la zona que se pasó de ángulo.

### Ablación

Un solo cambio cada vez, cámara conceptual. «Anillo» es la profundidad del hueco oscuro cercado por luz ([§5](#5-cómo-se-mide-un-anillo)); 0 significa que no hay ninguno.

| Caso | Puertas | Estribo |
|---|---|---|
| v021 | 60,7 | 23,9 |
| Sin el resalte del estribo | 61,1 | 4,3 |
| Valle de las puertas menos hondo | 0 | 23,9 |
| Las dos cosas | 5,3 | 0 |
| Sin dureza en el pliegue | 9,3 | 23,7 |
| Sin normales personalizadas | 55,6 | 24,0 |
| Rugosidad 0,15 en lugar de 0,43 | 117,5 | 68,0 |
| Solo `b3_door_field` | 36,1 | 14,0 |
| Solo `b3_sill_line` | 54,4 | 30,2 |
| Sin `b3_door_field` | 49,0 | 18,7 |
| Sin `b3_sill_line` | 29,1 | 9,0 |
| Sin `b3_shoulder_line` | 67,3 | 36,4 |
| Sin `b3_side_sheen` | 60,7 | 23,8 |
| **D2** | **0** | **0** |
| D2 con el valle de v021 | 23,7 | 0 |
| D2 con el resalte de v021 | 0 | 0 |

- **Geometría: causa principal.** Cada anillo tiene su propia forma culpable, y corregir una no arregla la otra. En las puertas el pliegue duro concentra el efecto: sin él, el anillo casi desaparece. Pero no hace falta renunciar a la línea: D2 la mantiene marcada y no lo forma. La geometría es el único factor probado que los elimina.
- **Iluminación: los revela y gradúa su contraste.** `b3_door_field` y `b3_sill_line` dibujan los dos anillos cada una por su cuenta. No hay una fuente defectuosa: quitar una de las dos solo los atenúa entre un 20 y un 60 %.
- **Material: no los causa, los suaviza.** Al bajar la rugosidad de 0,43 a 0,15 el contraste se duplica o más. Una pintura más pulida en E.2.2 los habría empeorado.
- **Normales: descartadas.** Sin la transferencia de normales el resultado es casi el mismo. El nivel de subdivisión no se ensayó por separado; es igual en v021 y en los candidatos.

El resalte sobre D2 no crea un anillo en concepto, pero en 01 móvil añade una segunda barra que encierra un hueco (6,8). Por eso se eliminó en los tres candidatos.

**Qué es cada cosa**

| Tipo | Observación |
|---|---|
| Defecto geométrico | Resalte del estribo y valle de las puertas |
| Comportamiento óptico natural | Cualquier franja con principio y fin se cierra un momento antes de desaparecer. También ocurre en los candidatos ([§6](#6-movimiento)) |
| Consecuencia de la luz provisional | El perfil casi negro: B3 está pensada para el tres cuartos |
| Decisión artística | Cuánto debe marcarse la línea inferior: D1, D2 o D3 |

## 2. Junta delantera

El consolidado de H2 registró que `cut_shut_front` se había movido 8,69 mm entre v020 y v021. **Confirmado, y no es una regresión.**

| v020 → v021 | Valor |
|---|---|
| Eje de la junta, máximo | 8,69 mm |
| Vértices del volumen de corte, máximo | 9,22 mm |
| Desplazamiento visto de perfil (y, z) | 0,02 mm |
| Zona afectada | Solo por encima de z 0,90 m; por debajo, 0 |
| Anchura visible, mediana | 4,9 mm en ambos |
| Profundidad visible, mediana | 11,12 mm en ambos |

La junta se proyecta de lado sobre la chapa. H2 ensanchó la base del capó, la chapa salió hacia fuera y la junta la siguió. Su dibujo de perfil, su anchura y su profundidad son los mismos. Medido sobre la chapa ya cortada, en 71 puntos. **v021 queda como referencia y no se restaura v020.**

## 3. Referencia y estrategia

La lámina tiene una puerta tranquila, un plano que mira algo hacia arriba y recoge la luz, un pliegue nítido que nace bajo tras la rueda y sube curvándose, y un estribo negro. Hay **una sola** línea de luz. Medido en la lámina, el pliegue pasa por z 0,38 m al nacer y 0,57 m al llegar a la rueda trasera.

| | D1 · Continuous Flow | D2 · Sculpted Tension | D3 · Minimal Sculpture |
|---|---|---|---|
| Idea | Corregir v021 sin cambiar su línea | Acercarse a la referencia | Un solo volumen |
| Línea inferior | La de v021, más suave | Nueva: nace baja, se curva y sube más | Inflexión ancha, sin arista |
| Fuerza de la línea, mediana (1/m) | 7,5 | 12,0 | 2,0 |
| Altura en y −0,50 / 0,26 / 0,90 (m) | 0,36 / 0,44 / 0,49 | 0,37 / 0,47 / 0,51 | 0,36 / 0,445 / 0,46 |
| Estribo | Sin resalte, recogido hacia dentro | Igual | Igual |

Los diseños están en `surface.FLANKS` y se eligen con `REPU_FLANK_DESIGN`. Durante el estudio, el valor por defecto era `v021`; desde la consolidación es `d2`. `v021` sigue reproduciendo el maestro anterior: misma huella de vértices y normales evaluados.

**Descartes.** Se probaron varias rondas de variantes rápidas antes de fijar estas tres. Quitar solo el resalte conserva el anillo de puertas. Una D2 más marcada (`d2g`) definía mejor la línea, pero ondulaba más la cebra vertical.

## 4. Resultados

Luz congelada salvo que se indique.

| | v021 | D1 | D2 | D3 |
|---|---|---|---|---|
| Anillos en concepto: puertas / estribo | 60,9 / 27,6 | 0 / 0 | 4,7 / 0 | 5,0 / 0 |
| Anillo mayor · 01 / 02 / 07 escritorio | 61,5 / 18,6 / 67,3 | 0 / 0 / 0 | 0 / 7,9 / 0 | 0 / 5,5 / 0 |
| Anillo mayor · 01 / 02 / 07 móvil | 29,8 / 5,5 / 16,7 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Longitud total de anillos en concepto (mm) | 2.533 | 0 | 113 | 195 |
| Valle más hondo de la puerta (mm) | 32,0 | 22,1 | 19,7 | 13,6 |
| Inclinación máxima hacia arriba (°) | 28,0 | 12,8 | 11,3 | 5,2 |
| Concavidad máxima (1/m) | 22,8 | 3,0 | 2,4 | 2,1 |
| Cambios de signo de curvatura, puerta delantera / trasera | 4 / 4 | 4 / 2 | 4 / 4 | 2 / 2 |
| Variación de curvatura, p95 (1/m²) | 807 | 306 | 399 | 236 |
| Línea inferior: longitud visible (mm) | 1.660 | 1.660 | 1.660 | 1.340 |
| Línea inferior: separación de una cúbica (mm) | 6,2 | 7,4 | 13,0 | 8,6 |
| Luma media puertas / estribo · concepto | 40 / 50 | 39 / 43 | 40 / 46 | 30 / 44 |
| Luma media puertas / estribo · 01 móvil | 47 / 53 | 40 / 21 | 43 / 21 | 31 / 21 |
| Desviación en puertas y estribo: mín. / máx. / media (mm) | — | −19 / 13 / 4,9 | −22 / 28 / 8,4 | −20 / 22 / 7,6 |
| Triángulos, batalla extendida | 429.868 | 429.852 | 429.880 | 429.836 |
| Triángulos, batalla estándar | 430.648 | 430.644 | 430.668 | 430.604 |

El encargo cita 429.868 triángulos para la batalla estándar. Esa cifra es la de la extendida, que es la elegida. D2 usa 12 triángulos más por los cortes de las juntas; la malla base es la misma (296.294).

**Lectura visual**

- **Escritorio y concepto.** En v021 se ven dos óvalos. D1 deja una cuña recta y limpia. D2, una sola cuña curva que nace tras la rueda y sube. D3 casi no tiene línea: es muy limpio, pero la puerta pierde carácter.
- **Móvil.** v021 muestra dos barras paralelas. En D2 queda un gesto único que se lee en pequeño; en D3 desaparece casi por completo.
- **Luz neutra.** Con gris mate, D2 conserva la línea visible en perfil y en tres cuartos. D1 la insinúa y D3 no la muestra.
- **Cebra.** La horizontal pierde los lazos apretados sobre la línea y el estribo. En D1 queda un óvalo ancho en la puerta. En la vertical, D2 ondula en S al cruzar la línea.

**Valoración** (1–5, juicio propio sobre las láminas)

| | v021 | D1 | D2 | D3 |
|---|---|---|---|---|
| Elegancia | 2 | 4 | 5 | 4 |
| Precisión industrial | 2 | 4 | 4 | 3 |
| Naturalidad del volumen | 2 | 4 | 4 | 5 |
| Limpieza de reflejos | 1 | 5 | 4 | 4 |
| Sensación de movimiento | 3 | 3 | 5 | 2 |
| Continuidad superficial | 2 | 4 | 4 | 5 |
| Coherencia con H2 | 3 | 4 | 5 | 3 |
| Legibilidad móvil | 3 | 4 | 5 | 2 |
| Cercanía a la referencia | 2 | 3 | 5 | 2 |
| Identidad Magnetic World | 2 | 3 | 5 | 3 |

**Frente a la referencia.** D2 comparte ya el esquema: puerta tranquila, un plano iluminado, pliegue ascendente y estribo oscuro. La lámina todavía tiene el pliegue más fino y el estribo separado en negro. Parte de esa diferencia es pintura (E.2.2).

## 5. Cómo se mide un anillo

Se inunda la imagen desde el borde de la zona de puertas y estribo. Lo que la inundación no alcanza es oscuro y está rodeado de luz. Su profundidad es la diferencia entre el punto más bajo del cerco y el fondo. Una banda clara y rellena da cero, así que la métrica separa «brillante» de «anillo».

- **Qué cuenta como anillo.** Un hueco alargado (≥ 4 a 1) y estrecho (≤ 60 mm sobre la chapa). Una puerta oscura entre dos planos claros también queda cercada, pero no es S4; se registra aparte como panel oscuro. Los límites separan los casos vistos, no son una norma. Los huecos de D2 cerca de ese límite (02 escritorio, 7,9 y 50 mm de grosor) son de ese tipo.
- **Umbral.** 4 niveles de luma y un 10 % del cerco.
- **Resolución.** De 450 a 1.200 px de ancho, los valores no cambian; a 450 px v021 pierde un anillo débil de tres. Con el umbral doble (8 y 20 %) los candidatos dan 0 y v021 conserva sus dos anillos. Con la mitad aparecen restos de unos 3–5 niveles en los tres.
- **Exposición.** Con −1 y +1 EV, v021 mantiene dos anillos en concepto (42 y 77). D2 da 0 y 6,7.
- **Cámara.** Se comprueba en las 17 vistas y a lo largo del recorrido.

## 6. Movimiento

Cuatro secuencias por versión: 36 fotogramas por barrido y 48 por recorrido de cámara. «Marcado» significa una profundidad de 12 niveles o más.

| Fotogramas con anillo / marcado | v021 | D1 | D2 | D3 |
|---|---|---|---|---|
| Barrido vertical (36) | 32 / 24 | 6 / 6 | 12 / 7 | 4 / 3 |
| Barrido longitudinal (36) | 16 / 6 | 5 / 0 | 6 / 4 | 3 / 0 |
| Cámara con B3, horizontal (48) | 22 / 19 | 5 / 0 | 10 / 0 | 11 / 0 |
| Cámara con B3, vertical (48) | 22 / 7 | 13 / 0 | 3 / 0 | 11 / 0 |

- **Barrido vertical.** En v021 el óvalo de las puertas y el del estribo acompañan casi todo el recorrido. En D1 y D2 la banda baja, se cierra durante unos cinco fotogramas y desaparece. En ese instante el contraste es alto (145–153): es una superficie negra casi pulida y el cierre no se puede evitar mientras exista una línea.
- **Barrido longitudinal.** La franja cruza las puertas con un quiebro en la línea. En D2 aparecen huecos pequeños en cuatro fotogramas, junto a los pasos de rueda.
- **Cámara.** Con B3 y la pintura provisional ningún candidato tiene un anillo marcado en los 96 fotogramas. No hay saltos: el brillo cambia como mucho 5,6 niveles entre fotogramas seguidos.

Los vídeos mudos de las cuatro secuencias están en `takes/take-04/videos`, con v021 y D1 arriba, D2 y D3 abajo.

## 7. Luz congelada, recalculada y B1

- **Congelada.** B3 se resolvió una vez sobre v021. Coincide con la registrada en E.2.1-A y los tres renders comparables difieren como máximo en 1 nivel de 255. Antes de cada trabajo se compara la instantánea completa de luces, mundo, materiales, cámaras, color y muestreo; las cuatro versiones dan la misma huella.
- **Recalculada.** Seis fuentes de B3 se colocan con rayos y ninguna apunta a las puertas. Se mueven 0,1 mm como máximo. Los resultados son iguales: toda la mejora viene de la geometría.
- **B1.** Con la otra luz, v021 vuelve a mostrar los dos anillos (74,3 y 36,8). D1 da 0, D2 6,5 y D3 4,6. La corrección no depende de B3.

## 8. Regresiones

| Elemento | Resultado |
|---|---|
| Validadores | Los tres candidatos pasan en ambas batallas, sin cambiar criterios |
| Caja, ejes, ruedas, `optical_anchor` y cámaras | Idénticos |
| Capó H2 | Desviación máxima de 0,001 mm; diferencia de imagen de 0,01 niveles |
| Techo, cristales, montantes, retrovisores, parachoques, ópticas y firma | Mallas idénticas, salvo redondeo de 0,001 mm como máximo en los canales de aire y el alojamiento de los pilotos |
| Hombro | 0 mm en D1; hasta 0,7 mm en D2 y 1,1 mm en D3 |
| Manijas | 0 mm en D1; 0,07 mm en D2 y 0,11 mm en D3. Siguen a la chapa y conservan saliente (7,68 mm) y empotramiento (4,13 mm) |
| Juntas | Misma anchura (4,9 mm) y profundidad (11,12 mm). De perfil se mueven 0,14 mm como máximo |
| Simetría | 0,001 mm entre ambas caras |
| Pasos de rueda | Escalón máximo de 4,6 mm, igual que v021 |

**Cambios fuera de las puertas**

- **Aleta delantera.** Hasta 1,8 mm en D2 y D3, y 0,6 mm en D1. Más de 1 mm solo en 0,005 m². Las líneas del costado son continuas y pasan por la aleta: al bajar el pliegue en la puerta cambia su tangente de entrada. Se mantiene, porque cortarla ahí crearía un quiebro en la junta.
- **Guardabarros trasero.** Hasta 0,7 mm, por el mismo motivo.
- **Estribo visto desde arriba.** Al quitar el resalte asoma menos. En la vista del capó cambia el 0,2–0,3 % de la silueta. El ancho total no varía.
- **Volúmenes de corte de las juntas.** El central se mueve hasta 27 mm hacia fuera, con la chapa. No es una desviación del dibujo de la junta. La malla auxiliar `skin_reference` da cifras mayores (77 mm) porque sus vértices se deslizan sobre la superficie.

## 9. Límites y hallazgos

- **D2 no es perfecto.** Queda un hueco de 11 cm y 4,7 niveles en concepto que apenas se ve.
- **Mancha clara en la esquina delantera inferior**, bajo el pliegue y junto a la rueda, en los tres. Nace en la vuelta del paso de rueda, que está fuera del alcance.
- **Cebra vertical de D2 en S** y remolinos alrededor de los pasos de rueda. Estos ya estaban en v021 y corresponden a E.2.1-C.
- **El extremo trasero del plano iluminado** termina en un borde vertical suave ante el guardabarros, en los cuatro casos.
- **El perfil queda muy oscuro con B3**, igual que en v021. Es un asunto de luz, para E.5.
- **La curvatura es aproximada**: segundas derivadas en rejilla de 5 mm con media de 25 mm. Compara versiones; no acredita G2 ni Clase A.
- **La posición de la línea se lee en pasos de 5 mm**, los de la rejilla.
- **Fuera de alcance, sin tocar:** S2, S5, parachoques, guardabarros, pintura, cristales, rines y ópticas.

## 10. Tiempos, recursos y reproducción

Construir y validar cuatro maestros tarda menos de un minuto. La toma de revisión, 1.766 s con tres procesos y 824 imágenes. Pico de memoria de GPU del sistema: 4.378 MiB de 8.151. Cycles con OptiX en la NVIDIA GeForce RTX 5050 Laptop GPU, confirmado en cada registro; sin CPU ni CUDA. La carpeta externa ocupa 5,2 GB y la galería, 4,7 MB.

Los renders usan ahora los datos persistentes de Cycles, que evitan volver a exportar la malla en cada fotograma. Los barridos y recorridos tardan un tercio y las imágenes comparadas difieren en 1 nivel como máximo.

`flank_report.py` se terminó después de lanzar `take-04`. No afecta a los renders; su huella está en `metrics.json` y en el manifiesto de la galería. `set-01` y `diagnosis/take-02` son anteriores a los últimos cambios de los scripts del estudio y conservan sus huellas originales; el generador es el mismo en todos, y la métrica de la ablación recalculada con el script final da los mismos valores.

## 11. Recomendación

**D2, Sculpted Tension.** Elimina los dos anillos y sustituye dos barras por un único gesto. Es el que más se acerca a la referencia, conserva carácter con luz neutra y en móvil, y su línea dialoga con los nervios de H2. Mueve la superficie más que D1 y su cebra es algo menos serena, a cambio de una puerta con identidad.

- **D1** es la alternativa prudente: el reflejo más limpio y el menor cambio, con una línea menos expresiva.
- **D3** no se recomienda. Resuelve S4 casi borrando la línea, y la puerta pierde presencia en móvil.

El propietario eligió D2 el 2026-12-30.

## 12. Consolidación en v022

**Maestro.** `blender/v022/automobile-b-clay-v022.blend`, en la raíz externa, construido y validado con `build_automobile.py` en ambas batallas (429.880 triángulos en la extendida y 430.668 en la estándar). Sus 247 objetos tienen la misma huella que el D2 revisado (transformaciones, vértices, normales, caras, materiales y cámaras), y coinciden las 2.176 mediciones que comparten. Los renders de B3 y B1 de este informe valen para v022 y no se repitieron. Las ocho vistas de arcilla están en `renders/v022/`. v020 y v021 no cambian.

**Generador.** `d2` pasa a ser el costado por defecto de `surface.py`. `build_automobile.py` rechaza `REPU_FLANK_DESIGN`: un maestro numerado siempre usa el diseño aprobado. Por eso las huellas de ambos scripts difieren de las de `set-01` y `take-04`, que se conservan. Para repetir los estudios de E.2.1-A hay que fijar `REPU_FLANK_DESIGN=v021`.

**Pendientes que hereda v022.** La aprobación cubre D2 tal como se revisó, así que no se retocó nada. Siguen abiertos los límites de [§9](#9-límites-y-hallazgos): el hueco residual, la mancha clara junto a la rueda delantera, la cebra vertical en S y el perfil oscuro con B3. También los que ya heredó v021 de [E.2.1-A](AUTOMOBILE-B-HOOD-E2-1-A.md#8-consolidación-en-v021).

Después, [E.2.1-C.1](AUTOMOBILE-B-BUMPER-E2-1-C1.md) partió de v022 y se consolidó en v023, con el mismo costado. También lo conserva v024, el maestro vigente.
