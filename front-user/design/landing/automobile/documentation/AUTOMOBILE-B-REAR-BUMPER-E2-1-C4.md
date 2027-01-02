# Automóvil B · E.2.1-C.4 · Rear Bumper and Lower Rear Volume Refinement

**Fase 0.5.6-E.2.1-C.4, en revisión desde el 2027-01-01.** Compara tres propuestas para el parachoques trasero sobre v025 (SHA-256 `0a7e865b0a4d9ccd6b900e674d4567675ff23b66da8e9a8025a688fdae0defd4`), que no se ha modificado. Recomendada: RB1, Refined Minimalism. **Ninguna está aprobada y v026 no existe.** Luz B3 Magnetic Graphite; solo cambia la geometría del parachoques trasero, su moldura, su difusor y el hueco de la placa. [Galería](../previews/rear-bumper-refinement/README.md) · [Procedimiento](../scripts/README.md#e21-c4--parachoques-trasero) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Cifras de `validation/rear-bumper-refinement/takes/take-07` (revisión), `diagnosis/take-02` (ablación, calibración) y `masters/set-09`, en la raíz externa. Son mediciones, salvo donde se indica que es una valoración.

## 1. Diagnóstico

El parachoques de v025 se lee como un bloque redondeado porque **su volumen cae hacia las esquinas**. La altura a la que más sobresale baja 125 mm entre el centro (z 0,55) y la oblicua (z 0,425). El pliegue superior, que en el centro es claro, se deshace antes de llegar a la rueda. Por eso los reflejos bajan en diagonal y el carro parece colgar por los lados.

| Aspecto | En v025 |
|---|---|
| Volumen central | Redondo: la cara está vertical a media altura y se cierra arriba y abajo |
| Pliegue superior | Curvatura de 34 1/m en el centro y de 5 en la oblicua; su altura varía 35 mm |
| Esquinas | La cara se inclina hasta 11° hacia el cielo y por debajo se mete 40° |
| Unión con la aleta R2 | El flanco conserva el anillo antiguo del paso: **doble trazo de luz** tras la junta. Es la dependencia heredada de C.3 |
| Unión con el portón | Continua, sin defectos; la repisa refleja un anillo cerrado |
| Moldura inferior | Termina en punta antes de la esquina y sobresale 8,8–9,7 mm. Parece añadida |
| Perfil | La zaga es convexa de arriba abajo, sin un punto de apoyo |
| Intersecciones, caras degeneradas, coplanares | Ninguna; lo comprueba el validador |

| Prueba, un solo cambio | Resultado |
|---|---|
| Sin normales personalizadas | Mismo dibujo. Descartadas |
| Pintura lisa (0,15) o mate (0,60) | Mismo dibujo, más o menos nítido |
| Sin el anillo del paso | Desaparece el doble trazo del flanco, pero las manchas de la esquina siguen y cambian de sitio |
| Una luz cada vez | Cada mancha nace de una fuente distinta: `b3_corner_wrap` da el doble trazo; `b3_shoulder_line`, la línea alta; `b3_door_field` y `b3_sill_line`, las manchas bajas de la esquina |

Son **dos problemas de geometría**: el anillo del flanco y la caída del volumen en la esquina. Quitar solo el primero no basta.

**En las cámaras de la landing importa poco.** 01, 02, 07 y la conceptual miran el carro por delante: el parachoques trasero ocupa entre 37 y 99 píxeles en móvil y la moldura, ninguno.

## 2. Propuestas

`scripts/rear_bumper.py` define una planta y una sección, y resuelve solo el encuentro con la aleta, el portón, el bajo y el paso de rueda.

| | RB1 · Refined Minimalism | RB2 · Sculpted Balance | RB3 · Architectural Rear |
|---|---|---|---|
| Idea | El mismo volumen, ordenado | La línea baja nace bajo la placa y sube hacia la esquina | Una cara casi plana que vuela sobre un volumen retranqueado |
| Cara | Ligeramente convexa | Ligeramente convexa, con un plano cóncavo sobre la moldura | Plana |
| Pliegue superior, centro | 70 1/m | 71 1/m | 96 1/m |
| Moldura | La de v025, llevada a la esquina | Sube en los extremos | Corre de lado a lado |
| Placa | Sin cambios de contorno | Sin cambios de contorno | Hueco más ancho |
| Cambio de la chapa | −42 a +37 mm | −51 a +42 mm | −43 a +42 mm |
| Superficie que cambia más de 1 mm, por lado | 4.886 cm² | 4.837 cm² | 5.082 cm² |

Comunes a las tres: el punto más saliente queda a altura casi constante, el quiebro superior llega nítido hasta la esquina, y el flanco pasa de la aleta al paso en una sola curva, sin anillo.

**Sin elementos nuevos.** No hay difusores deportivos, escapes, conductos, luces, logotipos ni matrículas. El segundo plano oscuro de la moldura ya existía en v025.

**Dos defectos propios, corregidos antes de esta entrega:**

- El borde del paso sobresalía hasta 0,24 mm más que en v025. El ajuste de anchura escalaba entonces el carro entero, y las puertas, F2 y P2 se movían hasta 0,24 mm. Ahora la anchura máxima es la de v025 y el movimiento, 0,002 mm como máximo.
- El brillo que cruza la junta del portón se ondulaba junto a la aleta. El límite superior de la zona modificable es ahora más bajo en la esquina.

La primera toma de revisión (`take-05`), con ambos defectos, se conserva y no se usa.

## 3. Resultados

| | v025 | RB1 | RB2 | RB3 |
|---|---|---|---|---|
| Variación de altura del punto más saliente, del centro a la oblicua (mm) | 125 | 15 | **10** | 20 |
| Variación de altura del pliegue superior (mm) | 35 | **5** | **5** | **5** |
| Anillos de cebra en la cara, vertical / horizontal | 0 / 1 | 0 / 1 | 1 / 1 | **0 / 0** |
| Giro del reflejo en esos anillos, máximo (°) | 5,5 | **2,2** | 20,8 | — |
| Concavidad máxima del flanco (1/m) | **1,0** | 1,7 | 4,0 | 2,6 |
| Curvatura horizontal en la esquina, P99 (1/m) | 11,5 | **9,5** | 10,2 | 9,8 |
| Columnas donde la tira se dobla en la esquina (%) | **26** | 32 | 30 | 45 |
| Zonas brillantes, conceptual / 01 móvil | 1 / 3 | 1 / 1 | 1 / 1 | 1 / 1 |
| Zonas brillantes, 3/4 trasero / primer plano de la zaga | 6 / 7 | 6 / 7 | 6 / 8 | **5 / 5** |
| Brillo medio / P98 en el primer plano | **18 / 82** | 12 / 47 | 12 / 47 | 11 / 46 |
| Superficie casi negra en el primer plano (%) | **17** | 34 | 32 | 27 |
| Saliente de la moldura, extendida (mm) | 8,8–9,7 | 4,8–7,5 | 5,0–7,4 | 3,6–6,8 |

**Lectura visual** (valoración)

- **v025.** Reflejos inclinados y partidos; la esquina parece blanda.
- **RB1.** Es la más limpia. La luz rodea la esquina en un arco continuo y la cebra es la más ordenada. El volumen se reconoce como el mismo carro, mejor acabado.
- **RB2.** Es la que tiene más personalidad y la moldura mejor resuelta de lado. A cambio, sobre ella queda un hundimiento que la cebra y el barrido vertical convierten en una onda: de cerca puede parecer una abolladura.
- **RB3.** La más gráfica. En el retranqueo la luz se corta en puntos sueltos en la esquina, y el conjunto es más duro que H2, D2, P2 y las aletas.

**Frente a la referencia.** La lámina solo muestra el carro por delante: orienta el carácter, no la forma trasera.

## 4. Comparación

Valoración de 1 a 5, juicio propio sobre las láminas. Las filas en cursiva se apoyan en mediciones.

| | v025 | RB1 | RB2 | RB3 |
|---|---|---|---|---|
| Fidelidad a la referencia | 3 | 4 | 4 | 3 |
| *Calidad de superficie* | 2 | 4 | 3 | 3 |
| *Continuidad* | 2 | 4 | 3 | 3 |
| Personalidad | 2 | 3 | 4 | 4 |
| Coherencia con H2, D2, P2, F2 y R2 | 2 | 5 | 4 | 3 |
| Calidad de reflejos | 2 | 4 | 3 | 3 |
| *Estabilidad temporal* | 3 | 3 | 3 | 2 |
| Lectura móvil | 4 | 4 | 4 | 4 |
| Integración con las ópticas | 4 | 4 | 4 | 4 |
| *Integración magnética* | 4 | 4 | 4 | 4 |
| *Coste geométrico* | 5 | 5 | 5 | 5 |
| *Riesgo de regresiones, 5 es el menor* | 5 | 4 | 3 | 2 |

## 5. Regresiones y límites

Afectan a las tres, incluida la recomendada:

- **La zaga queda más oscura con B3.** El brillo medio baja de 18 a 11–12 niveles en el primer plano y de 18 a 13–14 en el tres cuartos trasero. La cara nueva es más vertical y recoge menos luz del techo. B3 se diseñó para las vistas delanteras; no se ha tocado para compensarlo. Con B1 ocurre lo mismo.
- **Más manchas de luz en movimiento** en el alejamiento y el barrido vertical (§7).
- **La tira estrecha se dobla algo más** en la esquina: 30–45 % de las columnas, frente a 26.
- **Flanco más cóncavo** tras la aleta, sobre todo en RB2 (4,0 1/m).
- **El quiebro superior concentra curvatura.** Es intencionado, pero la cebra forma ahí anillos y bandas muy juntas, y una luz dura lo marca como una línea fina.
- **Empalme con el paso de rueda:** el salto máximo sube de 2,0 a 4,3, 5,1 y 3,8 mm. El validador admite 10.
- **Borde interior del difusor.** En el primer plano de la moldura se ve un dentado fino en RB3, apenas en RB2.

La curvatura se estima con una rejilla de 5 mm y media de 25 mm: compara versiones, pero **no acredita G2 ni Clase A**. El quiebro superior y el inferior son cambios de plano redondeados, no superficies continuas en curvatura.

## 6. Dependencias

| Dónde | Qué queda | Corresponde a |
|---|---|---|
| Aleta R2 | La banda de luz cruza ahora la junta y termina en un solo trazo. El estrechamiento a media altura pertenece a R2 | Aprobada. No se ha tocado |
| Portón | Conserva su curvatura, más suave que la del parachoques nuevo | Sin fase asignada. No se ha tocado |
| Luz trasera | B3 deja la zaga oscura | E.5, o una decisión propia si la landing enseña la parte trasera |

**Recomendación independiente, sin implementar:** si alguna escena muestra la zaga, conviene una luz trasera propia antes que más cambios de forma.

## 7. Movimiento

36 fotogramas por barrido y en el recorrido próximo, 60 en los arcos y el alejamiento, sobre todo el parachoques.

| | v025 | RB1 | RB2 | RB3 |
|---|---|---|---|---|
| Barrido vertical: regiones por fotograma / apariciones | 1,8 / 16 | 2,8 / 15 | 3,7 / 16 | 3,3 / 28 |
| Barrido vertical: desplazamiento P95 (mm) | 87 | **36** | 44 | 76 |
| Barrido horizontal: apariciones / P95 (mm) | 4 / 75 | 7 / 88 | 8 / 82 | 7 / 83 |
| Recorrido próximo: apariciones / P95 (mm) | 12 / 58 | 11 / 55 | 14 / 56 | 17 / 71 |
| Arco horizontal: apariciones / P95 (mm) | 33 / 56 | 35 / 58 | 46 / 60 | 31 / 55 |
| Arco vertical: apariciones / P95 (mm) | 46 / 58 | 45 / 56 | 55 / 52 | 54 / 56 |
| Alejamiento: regiones por fotograma / apariciones | 3,6 / 8 | 4,7 / 49 | 4,8 / 20 | 6,1 / 29 |

RB1 es la más estable en el barrido vertical, queda a la par de v025 en los arcos y de cerca, y es algo peor en el barrido horizontal. **En el alejamiento es la peor en apariciones.** El número de manchas apenas varía, entre 3 y 7. La causa probable es que son más tenues y cruzan el umbral de detección; no se ha demostrado. En los fotogramas revisados no se aprecia un parpadeo.

## 8. Móvil

Son **simulaciones** en una pantalla sRGB ideal; no se ha probado un teléfono.

| Cámara 01 móvil | v025 | RB1 | RB2 | RB3 |
|---|---|---|---|---|
| Píxeles del parachoques a 360 / 390 / 430 px | 53 / 50 / 74 | 62 / 59 / 92 | 69 / 60 / 99 | 65 / 65 / 95 |
| Contraste aleta–parachoques a 390 px: original / brillo 35 % / ambiente 3 % | 5,85 / 5,45 / 2,30 | 4,84 / 4,60 / 2,18 | 4,59 / 4,37 / 2,15 | 4,82 / 4,55 / 2,17 |

A tamaño real las cuatro versiones no se distinguen.

## 9. Luz recalculada y B1

La luz congelada coincide con la de C.3. Al recalcularla para cada propuesta, el brillo del parachoques no cambia en ninguna de las cinco vistas: toda la diferencia es geometría. Con B1 el orden entre versiones se mantiene.

## 10. Protección

En la piel sin huecos, vértice a vértice, máximo entre las tres propuestas:

| Elemento | Máximo | Giro de la normal, P99 / máximo |
|---|---|---|
| Puertas D2, aleta F2, parachoques P2, capó H2, bajo | 0,002 mm | — |
| Aleta R2 | 0,13 mm | 0,7 / 1,1° |
| Paso de rueda trasero, lado de la aleta | 0,07 mm | — |
| Portón | 0,34 mm en RB3; 0,30 en RB1 y RB2 | 0,9 / 1,3° |
| `optical_anchor`, pilotos, ruedas, neumáticos y cámaras | Sin cambios | — |
| Simetría | 0,001 mm | — |

- **Portón y aleta R2.** El movimiento está en el borde de sus juntas: la subdivisión reparte allí una parte mínima del cambio.
- **Imagen fuera del parachoques:** menos de 0,7 niveles de 255 en todas las vistas, salvo una franja del portón pegada a su junta en la vista rasante de la moldura, hasta 15.
- **Piezas.** De 209, 201 son idénticas. Cambian la moldura, el difusor, el fondo de la placa y cinco cortadores ocultos.
- **Dimensiones.** La anchura es la misma y la longitud cambia 0,1 mm como máximo.

Las tres pasan los validadores en ambas batallas, sin cambiar criterios. Con el diseño por defecto, el generador reproduce v025 en sus 247 objetos. v020–v025 conservan su huella. Las herramientas de C.3, ahora compartidas, dan los mismos resultados sobre su toma final.

## 11. Origen magnético

`optical_anchor` (0,42, −1,97, 0,72) no se mueve. La prueba radial difiere de v025 en 0,0003 como máximo, ruido numérico, y la de tramos consecutivos da lo mismo. Coinciden con [C.2, §10](AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md#10-origen-magnético).

## 12. Presupuesto

| | v025 | RB1 | RB2 | RB3 |
|---|---|---|---|---|
| Triángulos evaluados, extendida | 432.098 | 432.092 | 432.320 | 432.816 |
| Maestro (MB) | 3,81 | 3,82 | 3,82 | 3,83 |
| Generación, cuatro en paralelo (s) | 34 | 35 | 36 | 31 |

La malla base, los 209 objetos, los modificadores y los materiales no cambian. Revisión: 1.363 imágenes en 2.826 s con tres procesos. Pico de GPU del sistema: 4.344 de 8.151 MiB. OptiX en la RTX 5050 confirmado en los registros; sin CPU ni CUDA. La carpeta externa del estudio ocupa 12 GB.

| Maestro en `masters/set-09/blender` | SHA-256 |
|---|---|
| `rb1/automobile-b-clay-rb1.blend` | `05b2f7296bd685dbdced2256bb318a7d8752c950cbde463c895c140780125aa9` |
| `rb2/automobile-b-clay-rb2.blend` | `542f8889771d9d58dab88cac1610d07cc2b243eaa90201230c04888bf08c9f7c` |
| `rb3/automobile-b-clay-rb3.blend` | `57c4ac9ffc88304c2a94e94993ff8ceff8fd04cafb39a6f595126ac7fca4687e` |

## 13. Recomendación

**RB1, Refined Minimalism.** Corrige los dos problemas del diagnóstico con la superficie más limpia, y es la que mejor continúa R2 y el resto de la carrocería.

- **A cambio:** la zaga queda más oscura con B3, tiene menos personalidad que RB2 y es la que más apariciones registra en el alejamiento.
- **RB2** es la alternativa si se prefiere más carácter. Antes habría que suavizar el hundimiento sobre la moldura.
- **RB3** no se recomienda: su retranqueo rompe la luz en la esquina y se aparta del lenguaje del frontal.
- **Conservar v025 es razonable** si la landing nunca enseña la parte trasera: en sus cámaras actuales el cambio no se ve. El motivo para cambiar es que la zaga resista una vista propia.

**Antes de consolidar RB1** no hay correcciones imprescindibles. Conviene ver el vídeo del alejamiento. **Para después:** la luz trasera y, solo si se autoriza, el portón.

Pendiente de la elección del propietario. E.2.1-D no está autorizada.
