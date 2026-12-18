# automobile-B — Brief de diseño y geometría de referencia

**Fase 0.5.6-C · 17 de diciembre de 2026 · Propuesta pendiente de aprobación.**
Este documento consolida lo que pedían 0.5.6-A (brief) y 0.5.6-B (planos y
puntos de referencia) para que 0.5.6-C tenga una base medible. No describe
un modelo 3D construido, porque todavía no existe ninguno. Los valores son
de trabajo, no mediciones de un objeto real.

Documentos relacionados:

- Arquitectura, presupuestos y almacenamiento: [AUTOMOBILE-B-ARCHITECTURE.md](./AUTOMOBILE-B-ARCHITECTURE.md).
- Plan de la landing, etapa 0.5.6: [PLAN-REDISEÑO_LANDING.md](../../../../docs/PLAN-REDISEÑO_LANDING.md) §14.
- Datos (la fuente de verdad son los JSON; este documento los explica):
  - [automobile-B-dimensions.json](../blueprints/automobile-B-dimensions.json)
  - [automobile-B-hardpoints.json](../blueprints/automobile-B-hardpoints.json)
  - [automobile-B-cameras.json](../blueprints/automobile-B-cameras.json)
  - [automobile-B-orthographic.svg](../blueprints/automobile-B-orthographic.svg)

---

## 1. Referencias inspeccionadas

| Archivo | Tamaño | Contenido | SHA-256 |
|---|---|---|---|
| [automobile-B-views.png](../references/automobile-B-views.png) | 1122 × 1402 px | Perfil izquierdo, planta, frente y posterior sobre fondo claro | `ee1fa527…ecc4f57` |
| [automobile-B-concept.png](../references/automobile-B-concept.png) | 1536 × 1024 px | Tres cuartos delantero nocturno y detalles del faro apagado y encendido | `cbabe40e…ee09846` |

Las referencias son del propietario. No se modificaron, recortaron ni
recomprimieron. Las ampliaciones para medir se hicieron en una carpeta
temporal fuera del repositorio. Los hashes completos están en el informe
de la fase. No se usan como recursos de la landing ni se copian a `public/`.

Qué se midió: cajas y perfiles de silueta por vista, en píxeles, con un
umbral contra el fondo uniforme. Cada vista tiene su propia escala, así
que se comparan **proporciones**, no píxeles.

## 2. Brief de diseño

**Qué es.** Hatchback urbano compacto de cinco puertas, original, plausible
en las calles de Bogotá o Medellín. Deportivo y sobrio: debe parecer un
carro que una persona podría tener, no un objeto de exhibición.

**Qué no es.** No es SUV ni crossover, superdeportivo, carro de competencia
ni prototipo de ciencia ficción extremo. No lleva emblemas, logotipos,
parrillas reconocibles ni escapes visibles. No debe recordar a un modelo
comercial concreto.

| Rasgo | Decisión de diseño |
|---|---|
| Volumen | Capó corto, habitáculo amplio y cola corta. Caída moderada del techo hacia un portón casi vertical. |
| Color | Azul grafito oscuro satinado (§6 de la arquitectura). Se lee en penumbra por sus reflejos, no por su color. |
| Cristales | Ahumados y continuos, con el pilar B oscurecido y sin cromados. |
| Techo y cola | Alerón discreto que prolonga el techo. No sobresale de la silueta lateral. |
| Laterales | Línea de hombro continua del faro al piloto, una segunda línea baja que sube hacia atrás y pasos de rueda integrados, sin molduras añadidas. |
| Ruedas | Rines de cinco aspas, 18" (§4). Neumático visible, sin perfil bajo extremo. |
| Espejos y manijas | Espejos convencionales sobre la puerta. Manijas discretas, enrasadas o casi enrasadas. |
| Firma delantera | Luz diurna (DRL) escalonada: tramo exterior alto que baja en un escalón hacia el centro. Su punta interior es el anclaje óptico (§7). |
| Firma posterior | Pilotos horizontales que repiten el escalón del frente, para que delante y detrás se lean como una familia. |
| Interior | Solo lo que se ve desde fuera: tablero, volante y asientos como volúmenes oscuros. El tablero tiene un estado encendido (07). |

## 3. Sistema de coordenadas

Coordenadas de Blender, en metros:

- Mano derecha, **+Z arriba** y **frente hacia −Y**.
- Origen en el suelo (z = 0), en el centro del largo total (y = 0) y del ancho de carrocería (x = 0).
- **Izquierda del conductor = +X** y derecha = −X. Izquierda y derecha se cuentan mirando hacia el frente, desde el asiento.

> **Corrección al planteamiento inicial.** El prompt de la fase proponía
> derecha = +X con el frente en −Y y Z arriba. Esa combinación describe un
> sistema reflejado (de mano izquierda). Con Blender (mano derecha), si el
> frente es −Y, la derecha del conductor queda en −X. Se mantiene el frente
> en −Y, que es la convención de vehículos en Blender, y se corrige el lado.
> El propietario debe aprobar esta corrección.

**Exportación glTF.** glTF usa +Y arriba y +Z hacia el frente del modelo.
El exportador de Blender con «+Y Up» aplica `gltf(x, y, z) = blender(x, z, −y)`:

| Eje | Blender | glTF |
|---|---|---|
| Arriba | +Z | +Y |
| Frente | −Y | +Z |
| Izquierda del carro | +X | +X |

No se rota ni se refleja el modelo a mano antes de exportar, porque la
conversión se aplicaría dos veces. Comprobación prevista para 0.5.6-G:
`opticalAnchor` (0,42, −1,97, 0,72) en Blender debe leerse
(0,42, 0,72, 1,97) en el GLB.

## 4. Dimensiones de trabajo

Estado de cada valor: **aprobado** (ninguno todavía), **propuesto**,
**derivado** (calculado a partir de otros) o **pendiente**.

| Dimensión | Valor | Estado |
|---|---|---|
| Largo total | 4,18 m | propuesto |
| Ancho sin espejos | 1,80 m | propuesto |
| Alto total | 1,46 m | propuesto |
| Distancia entre ejes | 2,62 m | propuesto (ver §5.2) |
| Voladizo delantero | 0,86 m | propuesto |
| Voladizo posterior | 0,70 m | propuesto (ver §5.2) |
| Vía delantera | 1,55 m | propuesto |
| Vía posterior | 1,54 m | propuesto |
| Diámetro de rueda | 0,65 m | propuesto (ver §5.3) |
| Rin | 18" (0,457 m) | propuesto |
| Altura libre mínima | 0,15 m | propuesto |
| Ancho de neumático | 0,215 m | derivado de la medida sugerida |
| Medida de neumático sugerida | 215/45 R18 (Ø ≈ 0,652 m) | derivado |
| Ancho con espejos | ≈ 1,93 m | pendiente de validar (ver §5.4) |
| Línea de cintura | ≈ 1,05 m delante, ≈ 1,11 m atrás | estimado de la referencia |

Comprobaciones:

- 0,86 + 2,62 + 0,70 = 4,18 m.
- El centro de rueda queda a 0,325 m, que es el radio: los neumáticos tocan el suelo.
- Cara exterior del neumático delantero: 1,55/2 + 0,215/2 = 0,8825 m, que no pasa de la mitad del ancho (0,90 m). Posterior: 0,8775 m. No sobresale de la carrocería.

Ejes en y: frente −2,09, eje delantero −1,23, eje trasero +1,39 y cola +2,09.

## 5. Discrepancias entre las vistas

Las cuatro vistas de `automobile-B-views.png` **no son coherentes entre sí**.
Se tratan como referencia de diseño, no como plano.

| Proporción | Vista | Referencia | Conjunto de trabajo | Desvío |
|---|---|---|---|---|
| Largo / alto | Perfil | 2,554 | 2,863 | −10,8 % |
| Entre ejes / largo | Perfil | 0,656 | 0,627 | +4,7 % |
| Voladizo delantero / largo | Perfil | 0,217 | 0,206 | +5,5 % |
| Voladizo posterior / largo | Perfil | 0,127 | 0,167 | −24,2 % |
| Diámetro de rueda / largo | Perfil | 0,188 | 0,156 | +21,1 % |
| Diámetro de rueda / alto | Perfil | 0,481 | 0,445 | +8,0 % |
| Largo / ancho | Planta | 2,368 | 2,322 | +2,0 % |
| Ancho / alto | Frente | 1,207 | 1,233 | −2,1 % |
| Ancho / alto | Posterior | 1,196 | 1,233 | −3,0 % |
| Espejos / ancho | Frente | 1,071 | 1,072 | −0,1 % |
| Espejos / ancho | Planta | 1,167 | 1,072 | +8,9 % |

El desvío es el de la referencia respecto al conjunto de trabajo.

### 5.1. Alto total

Planta y frente juntos implican largo/alto = 2,859, prácticamente igual
al conjunto de trabajo (2,863). El perfil da 2,554: con 4,18 m de largo,
el carro mediría unos 1,64 m de alto, que es altura de crossover y
contradice el brief.

**Resolución propuesta:** mantener la caja global de 4,18 × 1,80 × 1,46 m.

### 5.2. Distancia entre ejes y voladizo posterior

El perfil lleva las ruedas hacia las esquinas: el voladizo posterior es
24 % más corto y la distancia entre ejes 5 % más larga.

**Resolución propuesta:** conservar 2,62 / 0,70 como base y probar en los
renders de arcilla de 0.5.6-D una variante de 2,68 / 0,64 (la suma sigue
siendo 4,18). Decide el propietario.

### 5.3. Diámetro de rueda

El perfil dibuja ruedas de unos 0,75 m con aspecto de rin de 21".
En un compacto colombiano eso sería poco plausible.

**Resolución propuesta:** mantener 0,65 m con rin de 18". Si la arcilla
pierde postura, la alternativa es 225/40 R19 (≈ 0,663 m). Decide el
propietario.

### 5.4. Espejos

El frente da 1,93 m de ancho con espejos y la planta 2,11 m.

**Resolución propuesta:** usar 1,93 m, que coincide con la proporción
habitual, y confirmarlo con el espejo modelado en 0.5.6-D.

### 5.5. Posición del parabrisas

En la planta, la base del parabrisas queda unos 0,3 m más adelante que en
el perfil. El plano usa el perfil para el capó (`hoodEnd` y ≈ −0,96 m)
y registra la planta a esa estación.

### Cómo se resuelven

Las discrepancias se resuelven de forma **paramétrica**. Las cotas del
JSON gobiernan y los contornos de referencia se normalizan a ellas:

- Perfil: escala longitudinal por tramos (punta, eje, eje, punta) y escala vertical a 1,46 m.
- Frente y posterior: escala a 1,80 m de ancho.
- Planta: registrada al parabrisas del perfil.

Si el propietario aprueba otra resolución, se cambia el JSON y se
regeneran el SVG y las proyecciones de cámara.

## 6. Planos ortogonales

[automobile-B-orthographic.svg](../blueprints/automobile-B-orthographic.svg)
reúne las cuatro vistas a la misma escala (1 unidad = 1 mm):

- Fila superior, sobre una línea de suelo común: frente a la izquierda,
  perfil al centro (frente a la izquierda) y posterior a la derecha.
- Debajo: la planta, alineada con el perfil y con la izquierda del carro
  (+X) hacia abajo.

**Qué es trazado y qué es estimado.**

- Trazado: el contorno de cada vista (línea continua), normalizado como en §5.
- Estimado (línea discontinua): cristales, líneas de carácter, lámparas y espejos.

**Grupos del SVG.** Los identificadores van en inglés:

- Un grupo por vista: `side_view`, `front_view`, `rear_view` y `top_view`.
- Dentro de cada vista, grupos con prefijo, porque SVG no admite identificadores repetidos: `side_body_outline`, `front_reference_axes`, `top_wheel_centers`, `side_dimension_lines`, `front_optical_anchor` y similares.
- Cada grupo lleva además la clase sin prefijo (`body_outline`, `reference_axes`, `wheel_centers`, `dimension_lines`, `optical_anchor`) para seleccionarlo en todas las vistas.
- Los grupos estimados llevan `data-source="estimated"`.

Las anotaciones visibles están en español.

**No es:**

- Una ilustración comercial ni una superficie de ingeniería.
- Una medición de un objeto real.

Las superficies se definen al modelar.

## 7. Anclaje óptico

**Definición.** El anclaje es la **punta interior de la luz diurna
izquierda del carro** (+X): el extremo de la firma más cercano al centro,
en la base del escalón descendente.

| Campo | Valor |
|---|---|
| Objeto de Blender | `optical_anchor` (vacío, sin geometría) |
| Clave JSON | `opticalAnchor` |
| Coincide con | `leftRunningLightInnerTip` |
| Posición | x 0,42 · y −1,97 · z 0,72 m |
| Tolerancia | ± 0,04 m |
| Estado | estimado de la referencia; se valida en el render de arcilla de 0.5.6-D |

**Por qué este lado.** En los detalles de `automobile-B-concept.png`, la
punta interior está a la izquierda de la lámpara y el tramo exterior sube
hacia la derecha bajo la línea del capó. Esa es la lámpara izquierda del
carro vista de frente. También es la lámpara cercana en el tres cuartos
delantero izquierdo, que es el ángulo de las cámaras de 01 y 07.

**Ambigüedad registrada.** En el concepto, las dos lámparas muestran
puntos cian. Solo la izquierda es funcional. La derecha
(`rightRunningLightInnerTip`, x −0,42) se modela igual por simetría, pero
no lleva el anclaje.

**Por qué es útil.**

- Está en la cara del carro que ven las dos cámaras.
- No lo tapan el espejo ni la rueda.
- Queda a una altura (0,72 m) en la que el impulso de 00 puede llegar sin cruzar el titular.
- Es el mismo punto apagado en 01 y encendido en 07.

Solo existe **un** anclaje funcional. La estrategia de proyección a
pantalla está en la arquitectura, §8.

## 8. Puntos de referencia (hardpoints)

[automobile-B-hardpoints.json](../blueprints/automobile-B-hardpoints.json)
registra 22 puntos: los 20 obligatorios más `windshieldTop` y `spoilerTip`.

Cada punto tiene uno de tres estados:

- **derivado**: se calcula de las dimensiones (ruedas, origen).
- **estimado**: se lee de la referencia, con su tolerancia.
- **pendiente de validación 3D**: `dashboardCenter`.

Los valores se redondean al centímetro. Con estas referencias no hay base
para una precisión milimétrica.

| Punto | x | y | z | Estado | ± m |
|---|---|---|---|---|---|
| `origin` | 0 | 0 | 0 | derivado | — |
| `frontLeftWheelCenter` / `frontRightWheelCenter` | ±0,78 | −1,23 | 0,325 | derivado | — |
| `rearLeftWheelCenter` / `rearRightWheelCenter` | ±0,77 | 1,39 | 0,325 | derivado | — |
| `frontLeftHeadlight` / `frontRightHeadlight` | ±0,57 | −1,90 | 0,76 | estimado | 0,06 |
| `leftRunningLightInnerTip` / `rightRunningLightInnerTip` | ±0,42 | −1,97 | 0,72 | estimado | 0,04 |
| `rearLeftTaillight` / `rearRightTaillight` | ±0,58 | 1,90 | 0,95 | estimado | 0,08 |
| `dashboardCenter` | 0 | −0,70 | 0,95 | pendiente 3D | 0,10 |
| `roofPeak` | 0 | 0,34 | 1,46 | estimado | 0,10 |
| `hoodStart` | 0 | −1,97 | 0,79 | estimado | 0,05 |
| `hoodEnd` | 0 | −0,96 | 1,04 | estimado | 0,06 |
| `frontBumperCenter` | 0 | −2,09 | 0,40 | estimado | 0,05 |
| `rearBumperCenter` | 0 | 2,09 | 0,53 | estimado | 0,05 |
| `leftMirror` / `rightMirror` | ±0,87 | −0,72 | 1,07 | estimado | 0,05 |
| `windshieldTop` | 0 | −0,19 | 1,42 | estimado | 0,08 |
| `spoilerTip` | 0 | 1,57 | 1,37 | estimado | 0,06 |
| `opticalAnchor` | 0,42 | −1,97 | 0,72 | estimado | 0,04 |

Las vías se redondean a ±0,78 y ±0,77 m; los valores exactos son
±0,775 y ±0,770 m. La simetría se comprobó en todos los pares
izquierdo/derecho.

## 9. Cámaras de referencia

[automobile-B-cameras.json](../blueprints/automobile-B-cameras.json)
define `cam_01_desktop`, `cam_01_mobile`, `cam_02_start` (con su variante
vertical), `cam_07_desktop` y `cam_07_mobile`.

- Todas miran el tres cuartos delantero izquierdo.
- Escritorio: 50 mm y sensor horizontal de 36 mm.
- Móvil: composición propia, con 35 mm y sensor vertical.
- 07 se acerca un poco respecto a 01 sin cambiar el ángulo. Así el anclaje casi no se mueve en pantalla: 0,001 del cuadro en escritorio y 0,003 en móvil, con un objetivo de < 0,05.

Las proyecciones son **cálculos estenopeicos**, no renders. Todas las
cámaras están en estado `proposedPendingClayRender` hasta los renders de
arcilla de 0.5.6-D. Las áreas de texto, los viewports comprobados y los
casos que fallan se explican en la arquitectura, §8.

## 10. Convención de nombres

- Los identificadores técnicos van en **inglés**.
- La documentación, los informes y el texto visible de la landing van en **español**.

| Elemento | Convención | Ejemplo |
|---|---|---|
| Directorios | minúsculas o kebab-case | `blueprints`, `documentation` |
| Recursos | kebab-case con la letra B en mayúscula | `automobile-B-orthographic.svg` |
| Documentos de especificación | UPPER-KEBAB-CASE.md | `AUTOMOBILE-B-DESIGN.md` |
| Objetos, cámaras y materiales de Blender | snake_case | `optical_anchor`, `cam_07_mobile`, `mat_body_graphite_blue` |
| Propiedades JSON | camelCase | `opticalAnchorProjection`, `wheelbase` |
| Variante | letra mayúscula | `B` |

Se usa `automobile`, el nombre aprobado por el propietario. Los archivos
existentes no se renombran (por ejemplo, `docs/PLAN-REDISEÑO_LANDING.md`).

## 11. Decisiones pendientes del propietario

1. Corrección del lado: izquierda del conductor = +X (§3).
2. Caja global de 4,18 × 1,80 × 1,46 m (§5.1).
3. Distancia entre ejes y voladizo posterior: 2,62/0,70 o 2,68/0,64, tras la arcilla (§5.2).
4. Diámetro de rueda: 18" o 19" (§5.3).
5. Ancho con espejos: 1,93 m (§5.4).
6. Anclaje en la luz diurna izquierda (§7).
