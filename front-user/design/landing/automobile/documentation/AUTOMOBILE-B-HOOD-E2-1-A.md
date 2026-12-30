# Automóvil B · E.2.1-A · Hood Surface Refinement

**Fase 0.5.6-E.2.1-A, cerrada el 2026-12-24.** El propietario aprobó consolidar H2, que pasó a ser el maestro v021 (SHA-256 `1c6f599ee8444ad57ad816abc4276431de7b61f0e2c5ea1d8488ecd2db4825b3`, [§8](#8-consolidación-en-v021)). La apariencia definitiva del carro sigue sin aprobar. El estudio parte de v020 (SHA-256 `7416db9263dd6846dd35ee6a5ebc7a53f86c94e1911e6c45177fa95ac45cef42`), que no se ha modificado, y de la luz B3 Magnetic Graphite, aprobada como dirección artística. Solo cambia la geometría del capó. [Galería](../previews/hood-refinement/README.md) · [Procedimiento](../scripts/README.md#e21-a--superficie-del-capó) · [Plan, §14](../../../../docs/PLAN-REDISEÑO_LANDING.md)

Cifras de `validation/hood-refinement/takes/take-04` (revisión), `diagnosis/take-03` (ablación, calibración) y `masters/set-02`, en la raíz externa.

## 1. Diagnóstico de S1

El generador define el capó con cinco filas de una jaula Catmull-Clark (`surface.py`, `hood_row`). En v020:

- **Flanco hundido.** Entre el nervio y la aleta, la jaula baja hasta 29 mm respecto a la corona del capó y el perfil queda cóncavo. En conjunto, el 68 % del panel es cóncavo en sentido transversal.
- **Nervio que termina en seco.** Un pliegue al 100 % recorre las filas 1 a 5 y se corta unos 90 mm antes del parabrisas. La curvatura de la cresta cae de 9,9 a 2,1 1/m entre y −1,30 y −1,00.
- **Panel central hundido** unos 26 mm respecto a las crestas.
- **Base ancha.** La superficie se curva hacia el cristal a lo largo de 110–145 mm, en vez de quebrar en la línea del vidrio.

El reflejo baja por el nervio, no encuentra continuidad y vuelve por el valle del flanco. Ese recorrido es el gancho.

### Ablación

Un solo cambio cada vez, con la luz B3. «Hueco» es la caída media de luma entre los dos brazos claros del gancho, en la cámara conceptual.

| Caso | Hueco |
|---|---|
| v020 | 52,1 |
| v020 sin nervio | 29,6 |
| v020 sin el pliegue del nervio | 46,8 |
| v020 con base tensa | 57,4 |
| v020 sin normales personalizadas | 52,0 |
| v020 con rugosidad 0,15 | 82,5 |
| v020 solo con `b3_hood_streak` / sin ella | 36,6 / 25,7 |
| H2 completo | 12,6 |
| H2 con la base ancha de v020 | 18,5 |
| H2 con el flanco hundido de v020 | 45,0 |

- **Geometría: causa principal.** Primero el flanco hundido y después el nervio. La base ancha contribuye poco y tensarla sola no corrige nada.
- **Sombreado: descartado.** Quitar la transferencia de normales no cambia el resultado.
- **Material: no lo causa, lo suaviza.** Con menos rugosidad el gancho se marca más. Una pintura más pulida en E.2.2 lo habría empeorado.
- **Iluminación: lo revela.** `b3_hood_streak` aporta la mayor parte, pero sin ella el gancho persiste.

### Mancha amplia en móvil

Es otro problema. En 01 móvil, sin `b3_hood_streak` el área del capó con luma ≥ 120 baja del 32 % al 8 %; sin nervio, solo al 30 %. **La causa es la luz**: una fuente larga que esa cámara ve reflejada en casi todo el panel. La hondonada central la concentra. Con rugosidad 0,15 el brillo máximo sube, así que tampoco nace del material.

## 2. Candidatos

| | H1 · Conservative Refinement | H2 · Sculpted Precision |
|---|---|---|
| Técnica | Solo filas y pliegues de la jaula | Base sin nervio, columnas cerradas en torno a la cresta y nervio calculado sobre los puntos densos |
| Nervio | El de v020, con pliegue 1 → 0,95 → 0,70 → 0,25 | Cresta con radio creciente; entra y sale con un paso quíntico |
| Panel central | Hondonada de 26 a 6 mm | Corona de 4 mm sobre las crestas (y −1,5) |
| Flanco | Algo más alto | Elevado y repartido hacia la esquina del parabrisas |
| Base del parabrisas | Llegada recta y quiebro en la línea del vidrio | Igual |

Los diseños viven en `surface.HOODS` y se eligen con `REPU_HOOD_DESIGN`. Desde la consolidación el valor por defecto es `h2`. El diseño `v020` reproduce el maestro anterior: vértices y normales evaluados de todas las mallas dan la misma huella.

**Descartes.**

- **H3 · Alternative Surface Reconstruction.** Prototipo numérico de una superficie única para todo el capó. Hundía el flanco junto al montante y creaba una banda nueva de curvatura en la junta lateral. No se construyó: H2 ya resolvía S1.
- **H2 inicial** (`set-01`, `take-03`). Cresta de 4,3 1/m, demasiado tenue con luz difusa. Se tensó a 6,4.
- **H2 más tenso** (pendiente exterior 0,36). Quebraba el reflejo a los lados de la cresta.

## 3. Resultados

Luz congelada salvo que se indique.

| | v020 | H1 | H2 |
|---|---|---|---|
| Hueco de S1 · concepto | 53,0 | 35,6 | **19,6** |
| Hueco de S1 · 01 / 02 / 07 escritorio | 51 / 40 / 42 | 36 / 28 / 41 | **22 / 9 / 30** |
| Hueco de S1 · detalle de la base | 27,4 | 13,3 | **7,9** |
| Hueco de S1 · detalle frontal | 19,8 | 20,8 | 19,4 |
| Hueco de S1 · 01 / 02 / 07 móvil | 8 / 7 / 5 | 15 / 6 / 11 | 11 / 5 / 9 |
| Giro de la normal, mediana / p95 (°/m) | 41,7 / 299 | 22,2 / 134 | 19,0 / 110 |
| Variación de la curvatura, p95 (1/m²) | 104 | 35 | 52 |
| Cresta, máximo (1/m) | 10,1 | 4,9 | 6,4 |
| Caída más brusca de la cresta hacia el parabrisas (1/m²) | 79 | 24 | 31 |
| Panel cóncavo en sentido transversal (%) | 68 | 27 | 12 |
| Banda cóncava ante el cristal, x 0,50 (mm) | 145 | 90 | 100 |
| Capó con luma ≥ 200 · concepto / 01 móvil (%) | 1,4 / 6,4 | 4,1 / 5,0 | 5,0 / 4,3 |
| Luma mediana del capó · concepto / 01 móvil | 49 / 70 | 58 / 68 | 52 / 70 |
| Desviación en el capó: mín. / máx. / media cuadrática (mm) | — | −10 / 28 / 10 | −7 / 36 / 16 |
| Desviación en la aleta: máx. / área > 5 mm | — | 24 mm / 0,04 m² | 30 mm / 0,08 m² |
| Triángulos del capó | 15.210 | 15.068 | 15.045 |
| Triángulos del carro | 429.980 | 429.860 | 429.868 |

**Lectura visual.**

- **Escritorio y concepto.** En v020 el reflejo dibuja un gancho cerrado. H1 lo abre, pero deja una C suave. En H2 cruza el flanco y llega al parabrisas sin enrollarse, y la cresta separa panel y flanco.
- **Móvil.** El panel deja de mostrar una mancha continua: el reflejo es una banda diagonal y la cresta se lee. La cifra del hueco sube, porque la cresta crea ahora dos zonas claras con una más oscura entre ellas. En móvil la zona tiene unas 160 columnas de píxeles y la métrica no distingue ese contraste de un gancho; ahí decide la imagen.
- **Cebra.** El remolino vertical junto al montante de v020 desaparece en los dos.
- **Movimiento.** La tira longitudinal forma un lazo en v020; H2 la mantiene casi recta. La transversal pasa de una W marcada a una línea con dos quiebros suaves en las crestas, y desaparece el bucle de la esquina del parabrisas.

**Frente a la referencia.** H2 se acerca en panel central limpio, nervios que nacen junto a las ópticas y llegada tensa al cristal. La referencia aún tiene crestas más finas y un reflejo más estrecho en el flanco. Parte de esa diferencia es pintura (E.2.2).

## 4. Luz congelada y recalculada

- **Congelada.** B3 coloca seis fuentes con rayos contra la carrocería y take-16 guarda sus posiciones redondeadas. Se reconstruyó B3 sobre v020: los registros coinciden y los ocho renders comparables difieren como máximo en 1 nivel de 255. Los rayos se guardaron sin redondear y se reutilizan en cada candidato. Antes de renderizar se compara la instantánea completa de luces, difusores, enlaces, banderas, paneles, mundo, materiales, cámaras, color, muestreo y semilla. Las tres versiones dan la misma huella, `da9a35e3…d273`.
- **Recalculada.** Las seis fuentes se desplazan como máximo 0,1 mm y no giran. Sus rayos tocan el frontal, la aleta y el parabrisas, que apenas cambian. Las dos modalidades son equivalentes a la vista y en las métricas. Toda la mejora viene de la geometría.

## 5. Regresiones

- **Contrato.** Las tres versiones pasan la validación en ambas batallas. De 2.176 valores registrados cambian 17 en H1 y 28 en H2: recuentos de malla y variaciones por debajo de la milésima en vidrio, arcos y firma.
- **Caja exterior, ruedas, ejes, `optical_anchor` y cámaras.** Idénticos.
- **Piezas vecinas.** Parabrisas 0,15 mm y marcos 0,5 mm como máximo. En H2 la carcasa del faro cambia hasta 1,6 mm en su borde superior; en H1, nada.
- **Imagen fuera del capó.** Diferencia media ≤ 0,1 niveles en parabrisas, ópticas, firma, frontal, rines y techo; alrededor de 1 nivel en aleta y puertas, junto al capó.
- **Silueta.** Cambia entre el 0,02 y el 0,4 % de los píxeles del carro según la cámara, siempre en el borde del capó.
- **Firma y cian.** Sin cambios.

## 6. Límites y hallazgos

- **La esquina trasera exterior sube hasta 36 mm en H2 y 28 mm en H1.** Es el relleno del valle de v020. Afecta también a la parte alta de la aleta y al pie del montante; es la mayor desviación y conviene revisarla de perfil.
- **Brillo nuevo junto al espejo derecho** en concepto, detalle frontal y 01 móvil. Esa esquina del capó ahora recibe luz. No es un gancho, pero en v020 no estaba.
- **En concepto el reflejo de H2 es más ancho y claro** que en v020 (5,0 % del capó con luma ≥ 200, frente a 1,4 %).
- **La cresta de H2 es más blanda que el pliegue de v020** y con luz difusa se nota poco. Se lee por el cambio de plano.
- **La cebra no queda limpia del todo.** En la horizontal se ve un anillo cerrado en la esquina trasera exterior, en H1 y en H2, y en la vertical un foco donde nace el nervio de H2. En un fotograma del barrido el reflejo se abre en dos al pasar por el flanco delantero.
- **La curvatura es aproximada**: segundas derivadas sobre una rejilla de 5 mm con media de 25 mm, sensible a las facetas. Compara versiones; no acredita G2 ni Clase A.
- **Fuera de alcance, sin tocar:** S2, S4, S5, parachoques, pintura, cristales, rines y ópticas. S5 se ve igual en las tres versiones.

## 7. Tiempos y recursos

Construir y validar tres maestros en paralelo tarda 30 s. La toma de revisión, 614 s con tres procesos: 38 renders de B3, 30 pases de regiones y 123 imágenes de diagnóstico. Pico de memoria de GPU del sistema: 4.195 MiB de 8.151. Cycles con OptiX en la NVIDIA GeForce RTX 5050 Laptop GPU, confirmado en cada registro; sin CPU ni CUDA. La carpeta externa ocupa 3,7 GB.

**Script de láminas.** `hood_report.py` cambió después de renderizar `take-04`: la lámina de cebra se exporta a 1.900 px para no superar el peso admitido. No toca métricas ni renders. `take.json` conserva la huella anterior; la vigente está en `reportSha256`, dentro de `metrics.json` y del manifiesto de la galería.

## 8. Consolidación en v021

**Motivo de la recomendación.** H2 es el que más reduce el gancho: en concepto y en escritorio ya no se lee como un trazo cerrado. También limpia el panel y define la cresta sin gastar más triángulos. H1 mueve menos la superficie, pero conserva la C.

**Maestro.** `blender/v021/automobile-b-clay-v021.blend`, en la raíz externa, construido y validado con `build_automobile.py`. Sus vértices y normales evaluados tienen la misma huella que el H2 revisado, y coinciden las 2.176 mediciones que comparten. Los renders de B3 de este informe valen para v021 y no se repitieron. v020 no cambia.

**Generador.** `h2` pasa a ser el diseño por defecto de `surface.py`, y `build_automobile.py` rechaza `REPU_HOOD_DESIGN`: un maestro numerado siempre usa el diseño aprobado. Por eso las huellas de ambos scripts difieren de las de `set-02` y `take-04`, que se conservan.

**Pendientes que hereda v021.** La aprobación cubre H2 tal como se revisó, así que no se retocó nada. Quedan para E.2.1-D: la altura de la esquina trasera, el anillo que deja en la cebra, el ancho del reflejo del flanco y el brillo junto al espejo derecho.

Después, [E.2.1-B](AUTOMOBILE-B-FLANK-E2-1-B.md) partió de v021 y se consolidó en v022, con el mismo capó. También lo conserva v023, el maestro vigente.
