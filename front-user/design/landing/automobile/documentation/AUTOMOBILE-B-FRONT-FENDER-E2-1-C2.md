# Automóvil B · E.2.1-C.2 · Front Fender and Wheel Arch Refinement

**Fase 0.5.6-E.2.1-C.2, cerrada el 2026-12-31.** El propietario aprobó consolidar F2, Sculpted Flow. Es el maestro v024 (SHA-256 `2fa54b4a36f9f211a8026179bc9e849a15bad9118ff1f25c1ae2441bc9755b80`, [§14](#14-consolidación-en-v024)). La apariencia definitiva del carro sigue sin aprobar. El estudio compara tres propuestas para la aleta y el paso de rueda delanteros sobre v023 (SHA-256 `7e34a583a17fbf4f167117488a374c246d36e1f714ba41279f7643d3e1526903`), que no se ha modificado. Luz B3 Magnetic Graphite; solo cambia la geometría de la aleta. [Galería](../previews/fender-refinement/README.md) · [Procedimiento](../scripts/README.md#e21-c2--aleta-y-paso-de-rueda-delanteros) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Cifras de `validation/fender-refinement/takes/take-06` (revisión), `diagnosis/take-02` (ablación, calibración) y `masters/set-06`, en la raíz externa. Son mediciones, salvo donde se indica que es una valoración.

## 1. Diagnóstico

El reflejo que se corta sobre la rueda, un gancho claro en forma de «7», es **un problema de geometría**. En D.2 el paso se construyó como un anillo casi plano pegado al costado. La chapa baja casi vertical desde el hombro, se abre de golpe hasta 14–18° y vuelve a quedar vertical en el borde. Cada cambio devuelve la misma luz en otro sitio.

| Prueba, un solo cambio | Resultado |
|---|---|
| Anillo del paso a la mitad de altura | El gancho desaparece. **Causa principal** |
| Sin anillo | También desaparece, pero la esquina del parachoques brilla mucho más |
| Sin normales personalizadas | Gancho idéntico; además asoma el borde dentado. Descartadas |
| Pintura lisa (0,15) o mate (0,60) | Mismo dibujo, más o menos nítido. El material solo gradúa |
| Solo `b3_door_field` | Produce el brazo largo |
| Solo `b3_shoulder_line` | Produce el destello corto junto al faro |
| Luz B1 | Mismo gancho, más brillante |

La luz elige dónde se ve el defecto, pero no lo crea. El resto de la zona:

| Aspecto | En v023 |
|---|---|
| Curvatura vertical | 11 cambios de sentido en ocho secciones; el 55 % de la aleta es cóncavo |
| Transición a la puerta | 7,3° de giro; sobre el arco, la chapa se hunde 1,5 mm respecto al hombro (sección y −1,00) |
| Hombro y unión con el capó | Limpios; la aleta no llega a tensarlos |
| Unión con P2 y con la óptica | Continuas; anillos de cebra junto a la punta del faro, en zona protegida |
| Borde del paso | Radio constante; vuela 11,2–12,2 mm sobre el neumático; hueco radial de 35,0 mm |
| Intersecciones, caras degeneradas, coplanares | Ninguna; lo comprueba el validador |

## 2. Propuestas

`scripts/fender.py` resuelve la zona entera en vez de retocar el anillo: busca la chapa que menos se flexiona, pasando por un borde del paso definido por ángulo y llegando a los límites con su altura y su pendiente.

| | F1 · Precision Continuity | F2 · Sculpted Flow | F3 · Architectural Tension |
|---|---|---|---|
| Idea | Mínima intervención | El plano superior mira algo hacia arriba y lleva la luz a la puerta | Dos planos con un quiebro que nace en el faro |
| Sección impuesta | Ninguna, solo tersura | Suave, caída progresiva | Fuerte, casi recta |
| Borde del paso frente a v023 | Hasta 1,1 mm más adentro | 2,5 mm | 3,9 mm |
| Desplazamiento de la chapa | −3,6 a +6,7 mm | −4,4 a +6,7 mm | −4,4 a +6,5 mm |
| Superficie que cambia más de 1 mm, por lado | 864 cm² | 1.002 cm² | 1.052 cm² |

**Zona modificable:** y −1,61 a −0,84 m, z 0,39 a 0,875 m. Fuera de ella nada se mueve más de 0,03 mm. La anchura máxima la fija el paso trasero; si la aleta la supera, el generador escala el carro entero, así que ninguna propuesta la alcanza.

**Dos defectos propios, corregidos antes de esta entrega.** La primera toma de revisión (`take-05`, conservada) no servía para decidir:

- **Reflejo escalonado en las tres.** El diseño se aplicaba a los puntos de control de la malla como si estuvieran en la superficie, y la subdivisión dejaba parte del relieve antiguo: 0,16 mm de media y 0,7 de P99. Ahora se corrige en cuatro pasadas y queda en 0,02–0,04 mm de media.
- **Borde mordido en F2 y F3.** El labio se asienta 0,6 mm bajo la chapa, justo el límite con que se copian las normales de la piel, así que unos vértices las copiaban y otros no. Con 0,55 mm, solo en el paso delantero y por encima de z 0,42, pasa de 11 y 21 tramos irregulares de 322 a ninguno. Fue una medición puntual y no forma parte de los scripts.

## 3. Resultados

| | v023 | F1 | F2 | F3 |
|---|---|---|---|---|
| Cambios de curvatura, ocho secciones | 11 | 6 | **4** | 6 |
| Superficie cóncava (%) | 54,8 | 30,9 | **24,6** | 26,2 |
| Curvatura vertical, P99 (1/m) | 8,2 | **6,9** | **6,9** | 7,6 |
| Curvatura longitudinal, P99 (1/m) | 2,9 | **2,7** | 3,6 | 3,6 |
| Giro hacia la puerta (°) | 7,3 | 6,7 | 6,0 | **5,9** |
| Columnas donde la tira se dobla, lateral / 3/4 (%) | 67 / 92 | 25 / 74 | 21 / 76 | **19 / 72** |
| Zonas brillantes en la aleta: conceptual, 3/4, 01 móvil | 2, 3, 2 | 1, 2, 1 | 1, 2, 1 | 1, 2, 1 |
| Brillo P98 de la aleta, 01 escritorio | 118 | 94 | 94 | 94 |
| Relieve del borde del paso (mm) | 10,3 | 5,1 | 3,9 | 3,3 |
| Vuelo sobre el neumático (mm) | 11,2–12,2 | 10,5–11,9 | 9,2–11,9 | 7,9–11,9 |

**Lectura visual** (valoración)

- **v023.** El gancho se ve en la cámara conceptual, en el tres cuartos y en móvil, con B3 y con B1. Desde abajo el reflejo hace una Z.
- **F1.** El gancho desaparece. En la vista baja la luz sigue el arco y sube a la puerta con una esquina marcada. Conserva un punto claro suelto junto al hombro.
- **F2.** El trazo más continuo: sale de delante de la rueda, sube en diagonal y se une al hombro. El punto suelto casi se apaga.
- **F3.** Muy parecida a F2 en B3. La tensión arquitectónica buscada apenas se percibe; se nota más en la cebra, donde añade una pinza junto a la puerta.

**Las tres propuestas se parecen mucho entre sí en las cámaras de la landing.** La diferencia clara es entre v023 y cualquiera de ellas; entre propuestas se aprecia en la vista baja, el lateral y las pruebas de reflejo.

**Frente a la referencia.** La lámina tiene un arco con una arista de luz fina y concéntrica y un hombro tenso. Las propuestas se acercan en limpieza y continuidad, pero se alejan en la definición del arco: su borde es más discreto que en v023. No la superan.

## 4. Comparación

Valoración de 1 a 5, juicio propio sobre las láminas. Las filas en cursiva se apoyan en mediciones.

| | v023 | F1 | F2 | F3 |
|---|---|---|---|---|
| Fidelidad a la referencia | 3 | 3 | 4 | 3 |
| *Calidad de superficie* | 2 | 4 | 4 | 3 |
| *Continuidad* | 2 | 4 | 5 | 4 |
| Personalidad | 3 | 3 | 4 | 3 |
| Coherencia con H2, D2 y P2 | 2 | 4 | 5 | 4 |
| Calidad de reflejos | 2 | 4 | 5 | 4 |
| *Estabilidad temporal* | 3 | 4 | 3 | 3 |
| Lectura móvil | 3 | 4 | 4 | 4 |
| Integración con las ópticas | 3 | 4 | 4 | 4 |
| *Integración magnética* | 4 | 4 | 4 | 4 |
| *Coste geométrico* | 5 | 5 | 5 | 5 |
| *Riesgo de regresiones, 5 es el menor* | 5 | 4 | 3 | 2 |

## 5. Regresiones y límites

Afectan a las tres, incluida la recomendada:

- **El arco delantero deja de hacer juego con el trasero.** Su relieve baja de 10,3 mm a 5,1, 3,9 o 3,3; el trasero sigue en 9,5. El validador lo admite (entre 2 y 23 mm), con menos margen en F3. Corresponde a C.3 decidir si el trasero se acerca.
- **La aleta es más oscura.** Al quitar el gancho se pierde también el realce sobre la rueda: en 01 escritorio, el brillo P98 baja de 118 a 94. El contraste con el neumático no baja.
- **El borde se retrae** hasta 2,0 mm sobre el neumático en F2 y 3,3 en F3, sobre todo en la parte trasera del arco. El hueco radial no cambia.
- **Cebra vertical:** el lóbulo junto a la puerta sube más que en v023, sobre todo en F3.
- **El reflejo cian** junto al faro se une en una sola mancha, algo más larga.

Heredados, sin tocar por estar en zona protegida: el pequeño gancho junto a la punta del faro en la vista baja, los anillos de cebra de esa punta y los lóbulos de la puerta. El lado derecho sigue en sombra con B3; el defecto y la mejora son simétricos.

La curvatura se estima con una rejilla de 5 mm y media de 25 mm: compara versiones, pero **no acredita G2 ni Clase A**. Hay continuidad de posición y de tangente en los límites a la precisión medida; la de curvatura no está demostrada.

## 6. Movimiento

36 fotogramas por barrido, 60 en la aproximación y 36 en el recorrido próximo, siempre sobre la aleta.

| | v023 | F1 | F2 | F3 |
|---|---|---|---|---|
| Barrido vertical: regiones por fotograma / apariciones | 3,2 / 18 | 2,0 / 14 | 2,1 / 17 | 2,5 / 19 |
| Barrido horizontal: desplazamiento P95 (mm) | 72,4 | 67,0 | 66,9 | 95,2 |
| Arco horizontal: regiones / P95 (mm) | 2,2 / 48,4 | 1,8 / 43,5 | 1,7 / 44,0 | 1,7 / 51,2 |
| Arco vertical: regiones / P95 (mm) | 3,6 / 71,0 | 3,0 / 75,2 | 3,1 / 77,1 | 2,7 / 77,3 |
| Aproximación: apariciones / P95 (mm) | 6 / 32,3 | 7 / 31,9 | 7 / 35,1 | 9 / 37,3 |
| Recorrido próximo: P95 (mm) | 46,7 | 44,8 | 62,8 | 48,7 |

El reflejo se divide menos en las tres. F1 es la más estable; F2 se mueve más en el recorrido próximo, y F3, en los barridos. En vertical las tres empeoran un poco. No aparecen destellos nuevos: las apariciones bruscas quedan entre 1 y 4, frente a 2–3 en v023.

## 7. Móvil

Cámara 01 móvil. Son **simulaciones** en una pantalla sRGB ideal; no se ha probado un teléfono.

| Contraste | v023 | F1 | F2 | F3 |
|---|---|---|---|---|
| Aleta y neumático a 360 / 390 / 430 px | 12,2 / 12,3 / 12,2 | 12,9 / 13,0 / 12,9 | 12,3 / 12,5 / 12,4 | 12,2 / 12,4 / 12,3 |
| Aleta y puerta a 390 px: original / brillo 35 % / ambiente 3 % | 1,41 / 1,40 / 1,24 | 1,48 / 1,47 / 1,29 | 1,42 / 1,42 / 1,25 | 1,41 / 1,40 / 1,25 |
| Capó y aleta a 390 px, ambiente 3 % | 1,74 | 1,68 | 1,72 | 1,74 |

La silueta es idéntica en las cuatro. El gancho de v023 se reconoce a 360 px como una mancha; en las propuestas queda una luz continua hacia la puerta. Con luz ambiente la diferencia es pequeña.

## 8. Luz recalculada y B1

La luz congelada coincide con la de C.1. Al recalcularla para cada propuesta, las medidas de la aleta son iguales a la décima. Con B1 el orden entre versiones no cambia: el brillo P98 pasa de 149 en v023 a 117 en las tres. La mejora no depende de B3.

## 9. Protección

| Elemento | Máximo en las tres |
|---|---|
| Capó H2 | 0,000 mm; normales, 0,04° |
| Puertas D2 y talonera | 0,001 mm |
| Parachoques P2 | 0,001 mm |
| Zona trasera | 0,000 mm |
| Hombro, banda de transición | 0,030 mm; P99 0,002 |
| Lentes de los faros | 0,014 mm |
| Junta de la puerta | 0,024 mm |
| Firma, `optical_anchor`, puente, ruedas, neumáticos | Sin cambios |
| Caja, vías, batalla, simetría | Iguales; asimetría de 0,001 mm |
| Imagen fuera de la aleta | 0,07 niveles de luma |
| Silueta | Idéntica en todas las vistas medidas salvo la frontal: 401 a 563 píxeles de 1,06 millones |

Las tres pasan los validadores en ambas batallas, sin cambiar criterios. Con el diseño `v023`, el generador reproduce el maestro anterior en sus 247 objetos.

## 10. Origen magnético

Solo diagnóstico: `optical_anchor` (0,42, −1,97, 0,72) no se mueve y las cuatro versiones dan lo mismo.

| Trayectoria | Prueba radial de C.1 | Tramos consecutivos | Distancia mínima |
|---|---|---|---|
| Radial −60° | Bloqueada en 37 de 41 puntos | **Atraviesa la carrocería** en 2 tramos | — |
| Radial −45° | Bloqueada en 24 de 41 | **Atraviesa** en 2 tramos | — |
| Radial −30° | Libre | Libre | 15,3 mm: caben partículas de 10 mm de radio, no de 20 |
| Radiales de −15° a +60° | Libres | Libres | 31–63 mm |
| Bajada: sale, supera el parachoques, llega al suelo y se abre | «Bloqueada» en 53 de 145 | **Libre** | 73,2 mm |

- **Que un punto no se vea desde el origen no implica que la trayectoria choque.** La bajada rodea el parachoques. La prueba radial de C.1 no distinguía ambas cosas.
- **Visibilidad:** el anclaje no se oculta en ningún fotograma de la aproximación.
- La distancia se mide en los puntos muestreados, no a lo largo de cada tramo.
- **Al animar:** salir hacia delante unos 10 cm antes de bajar. Las dos líneas inferiores se resuelven con la curva, no con el parachoques ni moviendo el origen.

## 11. Presupuesto

| | v023 | F1 | F2 | F3 |
|---|---|---|---|---|
| Triángulos evaluados, extendida / estándar | 432.038 / 432.838 | 432.058 / 432.850 | 432.014 / 432.810 | 431.950 / 432.746 |
| Vértices / caras evaluados | 216.347 / 221.650 | 216.357 / 221.654 | 216.335 / 221.652 | 216.303 / 221.656 |
| Maestro (MB) | 3,81 | 3,81 | 3,81 | 3,81 |
| Generación, cuatro en paralelo (s) | 30 | 32 | 32 | 27 |

La malla base (149.251 vértices, 297.834 triángulos), los 209 objetos y los modificadores no cambian. Revisión: 1.359 imágenes en 3.193 s con tres procesos, sin contar una suspensión del equipo. Pico de GPU del sistema: 4.366 de 8.151 MiB. OptiX en la RTX 5050 confirmado en los registros; sin CPU ni CUDA. La carpeta externa del estudio ocupa 12 GB; la galería, 4,5 MB con las vistas de v024.

| Maestro en `masters/set-06/blender` | SHA-256 |
|---|---|
| `f1/automobile-b-clay-f1.blend` | `cef3fb1ca26ab4fd9765099dffb9fc10eb3b20884fbe8e367db33d798be32a9c` |
| `f2/automobile-b-clay-f2.blend` | `d0d140573a2a032013e94feed82d2d4a6131c0931b01a0cb5a7dc19afecd4c9d` |
| `f3/automobile-b-clay-f3.blend` | `23965d80c58e406bf3a310a24c72f90d2ab9ecfc3e3db1a038f252018842be48` |

`fender_report.py` se ajustó después de los renders (rótulos y recortes de láminas); su huella está en `metrics.json` y en el manifiesto.

## 12. Cierre de C.1

- **Comprobado:** identidad de v020–v023, diseños por defecto de C.1 (H2, D2, frontal v023), fondo de la toma a 15 mm, `optical_anchor`, cámaras, reproducibilidad y ambas batallas.
- **Muescas del borde inferior de la toma: relevancia menor.** En el primer plano del labio se ven tres, no dos. A tamaño completo son puntos en el tres cuartos y en la conceptual, y en 01 móvil apenas se distinguen. A 390 px desvían el borde 0,9 px como máximo. No justifican reabrir la geometría; quedan para una limpieza posterior.
- **Hallazgos heredados: se mantienen.** C.2 no mueve el parachoques, y su imagen cambia 0,02 niveles como máximo. Siguen igual la esquina más brillante, el destello del labio, los lóbulos de cebra, la dependencia del fondo de la toma, la estabilidad del frontal en la aproximación y la pérdida de detalle con luz ambiente. Las dos trayectorias inferiores están aclaradas en [§10](#10-origen-magnético).

## 13. Recomendación

**F2, Sculpted Flow.** Es la que mejor conduce la luz desde P2 hasta D2, la de menos cambios de curvatura y la más cercana al lenguaje de H2 y D2.

- **A cambio:** es menos estable que F1 en el recorrido próximo, retrae el borde hasta 2 mm y aumenta la diferencia con el arco trasero.
- **F1** es la opción prudente: quita el gancho, es la más estable y la que menos toca. Elegirla es razonable si se prefiere conservar un arco más marcado.
- **F3** no se recomienda: cuesta más y su idea apenas se ve.
- **Conservar v023** solo tiene sentido si se prefiere que ambos arcos sigan iguales hasta C.3. El gancho es visible en las cámaras principales, así que el cambio está justificado.

**Antes de consolidar** no hay correcciones imprescindibles. **Para después:** armonizar el arco trasero (C.3), la punta del faro si se abre esa zona, y repetir la prueba con la pintura definitiva (E.2.2).

El propietario eligió F2 el 2026-12-31.

## 14. Consolidación en v024

**Maestro.** `blender/v024/automobile-b-clay-v024.blend`, en la raíz externa, construido y validado con `build_automobile.py` en ambas batallas: 432.014 triángulos en la extendida y 432.810 en la estándar. v020, v021, v022 y v023 no cambian.

**Correspondencia con F2.** No hay ninguna diferencia adicional: los 247 objetos tienen la misma huella que en el F2 revisado (transformaciones, vértices, normales, caras, materiales, modificadores y cámaras). El archivo tiene otro SHA-256 porque anota `v024` como nombre del diseño. Con la luz B3 congelada, las cinco vistas comparadas difieren como máximo en 1 nivel de 255, en menos del 0,6 % de los píxeles; es ruido de cálculo. Las medidas y los renders de F2 en este informe valen para v024.

Frente a v023 cambian siete objetos: la piel y su referencia, las dos lentes de los faros (0,014 mm como máximo) y tres cortadores auxiliares.

**Vistas.** La [galería](../previews/fender-refinement/README.md#maestro-v024) incluye la comparación entre candidato y maestro y cinco renders de v024. Los originales están en `validation/v024/frozen-b3`, y las ocho vistas de arcilla, en `renders/v024`.

**Generador.** `v024` es la aleta por defecto de `fender.py`; `f2` da la misma geometría, y `v023`, la anterior. `set-07` reconstruye v023 y F2 con el generador final y da las mismas huellas. Las huellas de `fender.py` y `fender_report.py` difieren por eso de las de `set-06` y `take-06`, que se conservan. Para repetir los estudios de E.2.1-A, E.2.1-B y E.2.1-C.1 hay que fijar `REPU_FENDER_DESIGN=v023`.

**Queda para después** la diferencia de relieve entre el arco delantero, de 3,9 mm, y el trasero, de 9,5. Es la primera decisión de C.3.

Después, [E.2.1-C.3](AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md) partió de v024 y se consolidó en v025, el maestro vigente, con la misma aleta delantera. El relieve trasero queda en 4,4 mm.
