# Automóvil B · E.2.1-C.3 · Rear Fender and Wheel Arch Refinement

**Fase 0.5.6-E.2.1-C.3, cerrada el 2027-01-01.** R2, Sculpted Stability, aprobada con una corrección local del moteado junto a la puerta y consolidada en v025 ([§14](#14-corrección-del-moteado) y [§15](#15-consolidación-en-v025)). Compara tres propuestas para la aleta y el paso de rueda traseros sobre v024 (SHA-256 `2fa54b4a36f9f211a8026179bc9e849a15bad9118ff1f25c1ae2441bc9755b80`), que no se ha modificado. Luz B3 Magnetic Graphite; solo cambia la geometría de la aleta trasera. [Galería](../previews/rear-fender-refinement/README.md) · [Procedimiento](../scripts/README.md#e21-c3--aleta-y-paso-de-rueda-traseros) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Cifras de `validation/rear-fender-refinement/takes/take-08` (revisión), `diagnosis/take-02` (ablación, calibración) y `masters/set-08`, en la raíz externa. Son mediciones, salvo donde se indica que es una valoración. Las secciones 1 a 13 recogen la revisión de las tres propuestas, antes de la corrección.

## 1. Diagnóstico

En v024 la luz se parte en dos sobre la rueda trasera: una mancha rectangular bajo el hombro y otra doble junto a la junta del parachoques. Es **el mismo problema de geometría que tenía el paso delantero**: un anillo casi plano pegado al costado. La chapa baja vertical desde el hombro (0–2°), se abre hasta 13–28° y vuelve a cerrarse en el borde.

| Prueba, un solo cambio | Resultado |
|---|---|
| Sin anillo | Una sola banda cruza la aleta hasta la rueda. **Causa principal** |
| Anillo a la mitad de altura | Las dos manchas se acercan, pero siguen separadas |
| Sin normales personalizadas | Mismo dibujo; asoma el borde dentado de las juntas. Descartadas |
| Pintura lisa (0,15) o mate (0,60) | Mismo dibujo, más o menos nítido |
| Solo `b3_corner_wrap` | Produce las dos manchas de las vistas traseras |
| Solo `b3_door_field` | Produce casi todo el brillo de la aleta en la cámara conceptual |
| Luz B1 | Mismo dibujo, más brillante |

| Aspecto | En v024 |
|---|---|
| Forma y corona del arco | Radio constante; hueco radial de 35,0 mm; vuela 8,0–12,8 mm sobre el neumático |
| Espesor de la moldura | 9,5 mm de relieve, frente a 3,9 del paso delantero F2. Es lo que recuerda a una moldura añadida |
| Curvatura vertical | 12 cambios de sentido en ocho secciones; el 42 % de la aleta es cóncavo |
| Terminación anterior, junto a la talonera | Sin extremos flotantes. El arranque del anillo está en la esquina de la puerta D2 y deja remolinos de cebra: zona protegida |
| Terminación posterior | El anillo sigue por el flanco del parachoques, con un doble trazo de luz: zona de C.4 |
| Junta de la puerta, hombro, pilar C y piloto | Continuos. El hombro no está afectado |
| Intersecciones, caras degeneradas, coplanares | Ninguna; lo comprueba el validador |

## 2. Propuestas

`scripts/rear_fender.py` usa el método de la aleta delantera: resuelve la chapa que menos se flexiona entre la junta de la puerta, la del parachoques, el hombro y un borde del paso definido por ángulo.

| | R1 · Integrated Precision | R2 · Sculpted Stability | R3 · Monolithic Shoulder |
|---|---|---|---|
| Idea | Mínima intervención | La inclinación crece poco a poco del hombro al paso | Un plano casi recto del hombro al paso |
| Sección impuesta | Ninguna, solo tersura | Suave | Más firme y desde más arriba |
| Borde en la corona, frente a v024 | 0,9 mm más adentro | 3,1 mm | 3,5 mm |
| Desplazamiento de la chapa | −1,8 a +6,9 mm | −3,8 a +11,7 mm | −4,2 a +13,6 mm |
| Superficie que cambia más de 1 mm, por lado | 499 cm² | 762 cm² | 902 cm² |

**Zona modificable:** de la junta de la puerta a 55 mm tras la del parachoques, entre z 0,35 y 0,94 m. Los 55 mm son la banda de unión con el parachoques, que se mueve hasta 6,4, 9,4 y 10,3 mm en R1, R2 y R3. Sin ella quedaría un escalón en la junta. La anchura máxima del carro no cambia: está en la parte baja del paso, que es del parachoques.

**Un defecto propio, corregido antes de esta entrega.** En la primera toma de revisión (`take-06`, conservada), el borde del paso de R2 y R3 se hundía hasta 6 mm entre la corona y el parachoques. En las imágenes fijas parecía bien, incluso con una banda de luz más larga, pero en el barrido horizontal el reflejo se partía en dos. Ahora el borde se sostiene hasta la junta. A cambio, la banda bajo el hombro es más corta.

## 3. Resultados

| | v024 | R1 | R2 | R3 |
|---|---|---|---|---|
| Cambios de curvatura, ocho secciones | 12 | 10 | 8 | **7** |
| Superficie cóncava (%) | 42,1 | 39,9 | 46,0 | **33,3** |
| Curvatura vertical, P99 (1/m) | 7,4 | 4,1 | 4,1 | **3,9** |
| Curvatura longitudinal, P99 (1/m) | **3,9** | 4,9 | 5,4 | 5,6 |
| Anillos cerrados de cebra, vertical / horizontal | **0 / 0** | 0 / 1 | 1 / 2 | 2 / 2 |
| Columnas donde la tira se dobla, lateral / 3/4 (%) | 63 / 71 | 58 / 67 | 49 / 50 | **29 / 49** |
| Zonas brillantes: conceptual, 3/4 trasero, primer plano | 2, 2, 3 | 2, 2, 2 | 1, 1, 2 | 1, 1, 2 |
| Brillo P98: conceptual / 01 móvil | 133 / 154 | 135 / 148 | 133 / 135 | 127 / 139 |
| Relieve del paso, extendida / estándar (mm) | 9,5 / 9,1 | 4,9 / 4,4 | 4,4 / 3,5 | 2,9 / 2,1 |
| Hundimiento del borde del paso (mm) | **0,6** | 0,9 | 1,4 | 1,4 |

**Lectura visual** (valoración)

- **v024.** Dos manchas separadas por una franja oscura. De lado, la tira de luz hace una Z y se parte sobre el arco.
- **R1.** La Z se suaviza, pero sigue ahí. El parecido con v024 es grande.
- **R2.** La franja oscura desaparece. En el tres cuartos trasero la luz baja del hombro a la rueda en un solo volumen, con un estrechamiento a media altura. De cerca siguen viéndose dos zonas brillantes, unidas por un degradado.
- **R3.** Parecida a R2, con el volumen algo más alto y el arco más discreto. La diferencia entre ambas solo se aprecia de lado y en las pruebas de reflejo.

**En las cámaras de la landing el cambio apenas se nota.** 01, 02, 07 y la conceptual miran el carro por delante, y la aleta trasera ocupa muy poco. La mejora se ve en el tres cuartos trasero, el lateral y los primeros planos.

**Frente a la referencia.** La lámina solo muestra el carro por delante: orienta el carácter, no la forma trasera. Su arco tiene una arista de luz fina que ninguna propuesta reproduce.

## 4. Comparación

Valoración de 1 a 5, juicio propio sobre las láminas. Las filas en cursiva se apoyan en mediciones.

| | v024 | R1 | R2 | R3 |
|---|---|---|---|---|
| Fidelidad a la referencia | 3 | 3 | 3 | 3 |
| *Calidad de superficie* | 2 | 3 | 4 | 4 |
| *Continuidad* | 2 | 3 | 4 | 4 |
| Personalidad | 3 | 3 | 4 | 4 |
| Coherencia con H2, D2, P2 y F2 | 2 | 4 | 5 | 4 |
| Calidad de reflejos | 2 | 3 | 4 | 4 |
| *Estabilidad temporal* | 3 | 3 | 4 | 3 |
| Lectura móvil | 4 | 4 | 4 | 4 |
| Integración con las ópticas | 4 | 4 | 4 | 4 |
| *Integración magnética* | 4 | 4 | 4 | 4 |
| *Coste geométrico* | 5 | 5 | 5 | 5 |
| *Riesgo de regresiones, 5 es el menor* | 5 | 4 | 3 | 2 |

## 5. Regresiones y límites

Afectan a las tres, incluida la recomendada:

- **Cebra junto a la puerta.** Aparecen anillos pequeños que v024 no tiene, a 23–62 mm de la junta: uno en R1, tres en R2 y cuatro en R3. El reflejo gira en ellos entre 2 y 5°.
- **Facetas tenues en la misma zona.** En el primer plano del labio, la pintura muestra un moteado suave: claro en R3, débil en R2 y apenas visible en R1. Causa y corrección, en [§14](#14-corrección-del-moteado). No se aprecia en el resto de vistas.
- **Más curvatura a lo largo** junto al parachoques: la aleta nueva tiene que encontrarse con un flanco que no cambia.
- **El borde se retrae** en la corona 0,9, 3,1 y 3,5 mm. El hueco radial no cambia.
- **Aleta algo menos contrastada en móvil:** el contraste con la puerta a 390 px baja de 1,69 a 1,63, 1,41 y 1,35, al desaparecer la mancha más intensa.
- **R3 deja poco margen:** 2,1 mm de relieve en la batalla estándar, con un mínimo admitido de 2.
- **R2 es más cóncava que v024** (46 % frente a 42): la transición bajo el hombro es más suave, pero más larga.

La curvatura se estima con una rejilla de 5 mm y media de 25 mm: compara versiones, pero **no acredita G2 ni Clase A**. Hay continuidad de posición y de tangente en los límites a la precisión medida; la de curvatura no está demostrada.

## 6. Dependencias

| Dónde | Qué queda | Corresponde a |
|---|---|---|
| Flanco del parachoques tras la rueda | Conserva el anillo antiguo, con el doble trazo de luz. La ablación indica que sin él la banda llegaría entera a la rueda | **C.4, dependencia prioritaria.** No se ha adelantado |
| Esquina inferior trasera de la puerta D2 | Arranque del anillo, con remolinos de cebra | D2 está aprobada. Tocarla necesita autorización propia |

Mientras no se trabaje C.4, cualquiera de las tres termina en un parachoques con más relieve que la aleta.

## 7. Movimiento

36 fotogramas por barrido y en el recorrido próximo, 60 en los arcos y el alejamiento, siempre sobre la aleta.

| | v024 | R1 | R2 | R3 |
|---|---|---|---|---|
| Barrido vertical: regiones por fotograma / apariciones | 1,8 / 11 | 1,6 / 9 | 1,4 / 7 | 1,4 / 8 |
| Barrido vertical: desplazamiento P95 (mm) | 78 | 73 | 57 | 58 |
| Barrido horizontal: desplazamiento P95 (mm) | 84 | 88 | 87 | 87 |
| Recorrido próximo: apariciones / P95 (mm) | 6 / 57 | 7 / 46 | 3 / 47 | 4 / 50 |
| Arco horizontal: apariciones / P95 (mm) | 8 / 52 | 10 / 58 | 7 / 75 | 13 / 75 |
| Arco vertical: apariciones / P95 (mm) | 8 / 73 | 11 / 18 | 10 / 54 | 11 / 62 |
| Alejamiento: regiones por fotograma | 2,0 | 2,0 | 2,0 | 1,6 |

R2 es la más estable en los barridos y de cerca. En el arco horizontal, el reflejo de R2 y R3 se desplaza más que el de v024. Las apariciones bruscas no aumentan en R2 ni en R3; en R1 pasan de 2 a 3 en el barrido vertical.

## 8. Móvil

Cámara 01 móvil. Son **simulaciones** en una pantalla sRGB ideal; no se ha probado un teléfono.

| Contraste | v024 | R1 | R2 | R3 |
|---|---|---|---|---|
| Aleta y neumático a 360 / 390 / 430 px | 15,0 / 14,9 / 14,9 | 14,5 / 14,4 / 14,3 | 12,6 / 12,5 / 12,6 | 12,1 / 11,9 / 12,0 |
| Aleta y puerta a 390 px: original / brillo 35 % / ambiente 3 % | 1,69 / 1,67 / 1,41 | 1,63 / 1,61 / 1,38 | 1,41 / 1,40 / 1,25 | 1,35 / 1,34 / 1,21 |
| Silueta a 390 px, ambiente 3 % | 3,28 | 3,28 | 3,28 | 3,28 |

A tamaño real las cuatro versiones son casi indistinguibles.

## 9. Luz recalculada y B1

La luz congelada coincide con la de C.2. Al recalcularla para cada propuesta, el brillo P98 de la aleta cambia 0,1 niveles como máximo. Con B1 el número de zonas brillantes se reduce igual en la conceptual y en el tres cuartos trasero (de 2 a 1 en R2 y R3). La mejora no depende de B3.

## 10. Protección

Máximo entre las tres propuestas, en la piel sin huecos, vértice a vértice:

| Elemento | Máximo | P99 |
|---|---|---|
| Capó H2, parachoques P2, aleta F2, talonera | 0,003 mm | 0,003 |
| Puertas D2 | 0,22 mm en R3; 0,11 y 0,14 en R1 y R2 | 0,05 |
| Hombro trasero | 0,03 mm | 0,01 |
| Portón | 0,002 mm | 0,002 |
| Parachoques trasero, tras la banda de unión | 0,31 mm | 0,03 |
| Alojamiento de los pilotos / celdas de luz | 0,06 / 0,03 mm | — |
| `optical_anchor`, cámaras, ruedas y neumáticos | Sin cambios | — |
| Simetría | 0,001 mm | — |

- **Puertas D2.** El movimiento está en el borde de la junta: la subdivisión reparte a la puerta una parte mínima del cambio. No se ve en la imagen (0,2 niveles de 255 como máximo).
- **Junta del portón.** Su esquina delantera cae dentro de la banda de unión. El cortador de la ranura se mueve ahí hasta 0,37 mm en R2 y 0,55 en R3.
- **Imagen fuera de la aleta y de la banda:** menos de 0,75 niveles en todas las vistas salvo el primer plano del labio, donde el parachoques cambia hasta 3,3.
- **Silueta:** solo cambia en la vista trasera y por el volumen bajo el hombro, hasta 1.219 píxeles de 1,14 millones en R3 y 871 en R2.

Las tres pasan los validadores en ambas batallas, sin cambiar criterios. Con el diseño por defecto, el generador reproduce v024 en sus 247 objetos. v020–v024 conservan su huella.

## 11. Origen magnético

`optical_anchor` (0,42, −1,97, 0,72) no se mueve. La prueba radial y la de tramos consecutivos dan lo mismo en las cuatro versiones y coinciden con [C.2, §10](AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md#10-origen-magnético).

## 12. Presupuesto

| | v024 | R1 | R2 | R3 |
|---|---|---|---|---|
| Triángulos evaluados, extendida / estándar | 432.014 / 432.810 | 432.014 / 432.766 | 432.098 / 432.854 | 432.106 / 432.814 |
| Vértices / caras evaluados | 216.335 / 221.652 | 216.335 / 221.654 | 216.377 / 221.654 | 216.381 / 221.654 |
| Maestro (MB) | 3,81 | 3,81 | 3,81 | 3,82 |
| Generación, cuatro en paralelo (s) | 34 | 37 | 37 | 31 |

La malla base, los 209 objetos y los modificadores no cambian. Revisión: 1.359 imágenes en 4.012 s con tres procesos. Pico de GPU del sistema: 4.342 de 8.151 MiB. OptiX en la RTX 5050 confirmado en los registros; sin CPU ni CUDA. La carpeta externa del estudio ocupa 15 GB.

| Maestro en `masters/set-08/blender` | SHA-256 |
|---|---|
| `r1/automobile-b-clay-r1.blend` | `62e8c195edbe0703bc552dd2abedaf31d4413a9112850b3b87d14b2d9870042b` |
| `r2/automobile-b-clay-r2.blend` | `2c05ae4b8438ae67e964576a00ea5be090a3de5c8fd3b11e0893397f1c5245f7` |
| `r3/automobile-b-clay-r3.blend` | `05c0248544966c54efaa0f2058ecf91cbd1d95a9127f3ea7bf79180b46a6d730` |

## 13. Recomendación

**R2, Sculpted Stability.** Quita la franja oscura que separa el hombro de la rueda, es la más estable de cerca y deja el relieve trasero en 4,4 mm, junto a los 3,9 del delantero. Es la que mejor continúa F2.

- **A cambio:** mueve la banda de unión del parachoques hasta 9,4 mm, añade tres anillos pequeños de cebra y un moteado débil junto a la puerta, y deja a la vista que el parachoques conserva el relieve antiguo.
- **R1** es la opción prudente, pero corrige poco: la luz sigue partida.
- **R3** no se recomienda. Se parece mucho a R2, se acerca al límite del validador y es la que más toca.
- **Conservar v024 es una opción razonable** si la landing nunca va a mostrar la parte trasera: en sus cámaras actuales la mejora apenas se ve. El motivo para cambiar es que los dos arcos hablen el mismo idioma y que el tres cuartos trasero resista una vista propia.

**Antes de consolidar** conviene suavizar el moteado junto a la puerta; es un ajuste local y no cambia el diseño. Si la zona nunca se verá de cerca, puede esperar. **Para después:** el flanco del parachoques (C.4) y, solo si se autoriza, la esquina de la puerta D2.

## 14. Corrección del moteado

**Origen.** El moteado es una cuadrícula regular que sigue las caras de la malla, de unos 29 × 12 mm en esa zona. También está en v024 y en R1, más débil. Se ha aislado cambiando un solo factor sobre R2; la amplitud es la oscilación del brillo con el período de la malla, en niveles de 255 (`diagnosis/take-04`, cámara del labio):

| Prueba | Amplitud | Lectura |
|---|---|---|
| R2 | 0,52 | Referencia |
| Sin normales transferidas | 0,53 | No es la transferencia de normales |
| Normales tomadas de una piel más densa | 0,56 | No es la resolución de las normales de origen |
| Malla visible más densa | 0,34 | Cuadrícula más pequeña |
| Malla y normales más densas | 0,17 | Mínimo de referencia, con el triple de caras en toda la carrocería |
| Triangulada con la misma diagonal | 0,52 | Triangular no cambia nada |
| **Triangulada con la otra diagonal** | **0,23** | **Desaparece la cuadrícula. Causa demostrada** |

El motor parte cada cara en dos triángulos e interpola la normal dentro de cada uno. Junto a esta junta el brillo cambia en diagonal y la partición lo cruzaba. El error medio de la normal en el centro de las caras es de 0,57° con la diagonal original y de 0,37° con la otra. Junto al parachoques ocurre lo contrario (0,17° y 0,19°), así que ahí no se toca. La forma de R2 no era la causa: al afinar la malla sin cambiar la superficie, el defecto se reduce.

**Corrección.** `rear_fender.diagonals` gira la diagonal en 48 caras de la jaula densa, que son 192 de la malla visible, repartidas por igual en los dos lados. Ocupan una franja de 210 mm como máximo tras la junta de la puerta, entre z 0,71 y 0,93 m. No hay subdivisión ni suavizado.

| R2 original frente a R2 corregida (`take-09`) | Resultado |
|---|---|
| Vértices de toda la carrocería | Idénticos: diferencia máxima 0,0 mm |
| Objetos del carro | 246 de 247 idénticos; en `body_shell` solo cambian caras y normales |
| Normales fuera de la franja | 0,03° como máximo |
| Triángulos evaluados | Los mismos, 432.098 |
| Moteado en el labio | De 0,48 a **0,14**; v024 tiene 0,42 |
| Imagen fuera de la aleta, 22 vistas | 2 niveles de 255 como máximo, media inferior a 0,01 |

**Lo que se pidió vigilar.** Como la superficie no cambia, la corrección no mejora ni empeora ninguno de estos puntos, salvo el último:

| | v024 | R2 original | R2 corregida |
|---|---|---|---|
| Anillos pequeños de cebra | 0 | 3 | 3, en el mismo sitio y con bordes más limpios |
| Hundimiento del borde del paso (mm) | 0,6 | 1,4 | 1,4 |
| Curvatura longitudinal, P99 (1/m) | 3,9 | 5,4 | 5,4 |
| Banda de unión de 55 mm, máximo (mm) | — | 9,4 | 9,4 |
| Borde de la puerta D2, máximo (mm) | — | 0,14 | 0,14 |
| Arco horizontal, P95 (mm) | 52 | 75 | 82 |

**Sobre el arco horizontal.** Entre las dos R2, los fotogramas difieren como mucho en 6 niveles y 38 píxeles. La subida de 75 a 82 mm viene de unas pocas celdas que cruzan el umbral con que se detectan las manchas. Al variar ese umbral entre el 40 y el 60 % del brillo máximo, R2 da 58–80 mm, la corregida 57–80 y v024 49–66. **La diferencia entre las dos R2 no es concluyente; la regresión frente a v024 sí es real** y aparece con al menos cuatro de los cinco umbrales probados.

**R2 no es mejor en todos los movimientos.** Desplazamiento P95 del reflejo, en mm, y apariciones:

| | v024 | R2 original | R2 corregida | Frente a v024 |
|---|---|---|---|---|
| Barrido vertical | 78 / 11 | 57 / 7 | 58 / 7 | Mejora |
| Recorrido próximo | 57 / 6 | 47 / 3 | 47 / 3 | Mejora |
| Arco vertical | 73 / 8 | 54 / 10 | 54 / 10 | Menos desplazamiento, más apariciones |
| Barrido horizontal | 84 / 5 | 87 / 5 | 87 / 5 | Algo peor |
| Alejamiento | 3,7 / 2 | 5,4 / 2 | 5,4 / 2 | Algo peor |
| Arco horizontal | 52 / 8 | 75 / 7 | 82 / 7 | **Peor** |

**Condiciones.** La luz B3 congelada coincide byte a byte con la de `take-08`. Por eso `take-09` enlaza sus imágenes de v024 y R2 y solo calcula la corregida: 579 imágenes en 833 s, con OptiX en la RTX 5050.

## 15. Consolidación en v025

**Maestro.** `blender/v025/automobile-b-clay-v025.blend`, en la raíz externa, construido y validado con `build_automobile.py` en ambas batallas: 432.098 triángulos en la extendida y 432.854 en la estándar, sin colisiones con los neumáticos. SHA-256 `0a7e865b0a4d9ccd6b900e674d4567675ff23b66da8e9a8025a688fdae0defd4`. v020, v021, v022, v023 y v024 conservan su huella.

**Correspondencia.** Los 247 objetos coinciden con los de la R2 corregida que se revisó (`masters/set-11`, SHA-256 `0c99d6932a4100a87601c509828f243f38eabb0a102a9283b4522f560a320a3e`): transformaciones, vértices, normales, caras, materiales y modificadores. Solo cambia la anotación del diseño, `v025`, y por eso el archivo tiene otra huella. Con la luz B3 congelada, las doce vistas comparadas difieren como máximo en 1 nivel de 255, en menos del 0,6 % de los píxeles; es ruido de cálculo.

**Reproducibilidad.** Una segunda construcción (`masters/set-12`) da los mismos 247 objetos que el maestro. También se reconstruyen v024 y R2 original, objeto a objeto. La huella del archivo `.blend` no se repite entre construcciones; la de la geometría, sí.

**Vistas.** La [galería](../previews/rear-fender-refinement/README.md#maestro-v025) incluye la comparación entre v024, R2 original y v025, el diagnóstico del moteado y doce renders del maestro. Los originales están en `validation/v025/frozen-b3`, y las ocho vistas de arcilla, en `renders/v025`.

**Generador.** `v025` es la aleta trasera por defecto de `rear_fender.py`; `r2c` da la misma geometría, `r2` la original y `v024` la anterior. Para repetir los estudios de E.2.1-A, E.2.1-B, E.2.1-C.1 y E.2.1-C.2 hay que fijar `REPU_REAR_FENDER_DESIGN=v024`.

**Dependencia prioritaria de C.4.** La continuidad entre la aleta y el flanco del parachoques trasero. La aleta tiene 4,4 mm de relieve y el flanco conserva el anillo anterior, que en v024 tenía 9,5: la luz baja en un solo trazo por la aleta y se divide en dos al pasar la junta. La banda de unión de 55 mm absorbe la diferencia y es donde C.4 debería empezar.

**Otros pendientes.** La esquina inferior trasera de la puerta D2, que solo se tocaría con autorización propia, y los tres anillos pequeños de cebra.

E.2.1-C.4 y D no están autorizadas.
