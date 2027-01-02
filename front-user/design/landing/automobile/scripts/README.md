# Automóvil B · Generador de arcilla D.1, D.1.1 y D.2, comparación D.3 y estudios E.1, E.1.1, E.2.1-A, E.2.1-B, E.2.1-C.1, E.2.1-C.2, E.2.1-C.3 y E.2.1-C.4

Ejecutar desde `front-user/` en la estación de autoría. El controlador usa Python del sistema, Git local, Blender oficial 5.3.0 y Pillow ya disponible para inspección y codificación. El proceso de Blender usa su propio Python, NumPy incluido, BMesh y las funciones de [validación v3](../validation/README.md). No guardar preferencias. Revisar antes el estado del árbol y ejecutar los validadores v3.

```bash
export REPU_ASSETS_ROOT="${REPU_ASSETS_ROOT:-$HOME/Projects/Repu-Assets}"
tool=design/landing/automobile/scripts/build_automobile.py
python3 -B "$tool" build --variant extendedWheelbase
```

El primer renglón indica la versión reservada. Usar ese valor en `v`. Para consultar el maestro actual, usar `v=v025` y omitir la construcción y el render. Cada construcción reserva el siguiente número en las tres ramas externas, incluso si una entrega anterior quedó incompleta.

```bash
read -r -p "Versión reservada (vNNN) " v
python3 -B "$tool" validate --version "$v"
python3 -B "$tool" render --version "$v"
python3 -B "$tool" previews --version "$v"
"$HOME/Applications/blender-5.3.0-linux-x64/blender" --factory-startup "$REPU_ASSETS_ROOT/landing/automobile/blender/$v/automobile-b-clay-$v.blend"
```

- `all` encadena las cuatro operaciones para una nueva versión. `build --variant standardWheelbase` genera un maestro alternativo. La validación siempre reabre el maestro y construye la otra batalla en memoria.
- Para iterar usar `render --version "$v" --views 01-desktop left rear-quarter`. Una versión parcial no puede sustituir la galería. Para completarla pasar solo los nombres pendientes. Conservar el registro de intentos fallidos.
- `previews` no ejecuta Blender. Parte de PNG verificados, ya transformados por AgX a sRGB. Pillow permite leer esos píxeles sin otra transformación de vista, reducir con Lanczos, codificar y medir en el mismo proceso. Comprueba el códec en memoria y mide error cuadrático medio por canal RGB de 8 bits frente a la reducción previa, con raíz cuadrada máxima de 6 y error inferior al de la imagen invertida. Estos controles requieren además revisión humana de aristas y degradados.
- El conjunto idéntico se conserva sin reescribir. Una actualización distinta exige que Git no indique cambios locales, archivos ignorados ni archivos sin seguimiento en la galería. El intercambio de directorios usa `renameat2` de Linux. Conservar cambios del propietario antes de actualizar.
- El manifiesto externo `landing/automobile/validation/$v/production.json` vincula maestro, validación, registros, originales y derivados. Las rutas de producción parten de la raíz externa. El hash del generador cubre el mapa ordenado de hashes de Python y JSON v3. El commit identifica la base del árbol de trabajo. Conservar por separado la revisión exacta de los scripts. Los respaldos de [arquitectura §10](../documentation/AUTOMOBILE-B-ARCHITECTURE.md) siguen pendientes.

## Superficies provisionales

- `surface.py` define la jaula de la piel. Cada fila es una línea del diseño (hombro, repisa bajo faros, pliegue bajo, faldón) y la tapa superior reúne capó, parabrisas, techo y luneta. `panels.py` proyecta contornos sobre esa piel para abrir huecos, juntas y piezas enrasadas. `body.py` guarda los contornos en metros y arma el conjunto. Son decisiones editables de forma entre puntos de referencia. Las láminas de vidrio en arcilla son opacas. El tablero interior funciona como reserva de volumen.
- `geometry.py` construye anillos, perfiles de neumático y cinco palas con giro coherente al reflejar la geometría en X sin escala negativa. Los pivotes permiten dirección y rodadura. El radio de contacto procede del diámetro nominal. Los cortes booleanos del paso son editables en `render_helpers`.
- `studio.py` conserva la misma clave de área, mundo, suelo y bordillo. Las cámaras narrativas almacenan su resolución en `pixels`. Usar `activate` para cambiar cámara y formato juntos. La escena 02 hereda primero 01. Las cámaras elevadas corresponden al hito siguiente.
- `checks.py` mide mallas evaluadas, topología, solapamientos BVH entre neumáticos y estructura, rayos hacia la firma y recortes de los vértices proyectados. Las cajas incluyen piezas ocultas. El informe no sustituye una prueba de tipografía HTML ni garantiza continuidad de curvatura. Se admiten 2 mm en envolventes suavizadas y 0,1 mm en ruedas y directrices, con error UV menor de 0,000002.

## D.2 · Piel nueva · v019

Frente y costado aprobados en v017. Cola aprobada como base en v018. Conjunto aprobado en v019 el 2026-12-22, sustituido después por [v020](#cristales-corregidos--v020), que es la versión de la galería de Git. Las ocho vistas están en `renders/v019` de la raíz externa, el estudio de pasos en `validation/wheel-arches/v019` y las comparaciones entre versiones en `validation/comparisons`. Las imágenes traseras de esa carpeta añaden una luz posterior de diagnóstico, porque el estudio común deja la cola en sombra.

**Cambio de construcción.** En D.1 la carrocería era una pila de secciones horizontales que capó, hombro y faros cruzaban en diagonal. Ahora las aristas siguen esas líneas y Catmull-Clark reparte la curvatura entre ellas. Parabrisas, luneta, ventanillas, faros, tomas, pilotos y placa son huecos reales en la chapa. Las juntas son surcos de 4,2 mm. El habitáculo queda vacío para el vidrio translúcido de E. El faldón oscuro termina en una arista de la malla.

| Batalla | Junta construida a R = 432,5 | Misma puerta, junta fija | Margen del remate al paso | Vértices | Caras | Triángulos |
|---|---:|---:|---:|---:|---:|---:|
| Extendida, elegida | 12,12 mm | 12,12 mm | 115,06 mm | 215 318 | 220 008 | 429 980 |
| Estándar | 12,16 mm | −28,86 mm | 151,44 mm | 215 714 | 220 364 | 430 772 |

**Corrección del método, 2026-12-22.** El [diseño](../documentation/AUTOMOBILE-B-DESIGN.md) exige comparar las batallas con la misma junta. Desde D.2 `body.py` la desplazaba con el eje, y los 12 mm de la estándar eran consecuencia de acortar la puerta 60 mm. Con la puerta fija, 348 de los 680 vértices del negativo entran en el relieve. No llegan al hueco de la rueda, que queda a unos 26 mm. La estándar exigiría rediseñar la puerta. `checks.py` informa ambas medidas (`rearSeamMargin`, `rearSeamFixed`) y rechaza que la batalla elegida, `selectedVariant` del contrato, adapte la junta.

**Reproducir v019.** El maestro no cambia. Sus huellas corresponden al generador del commit `262788d`, y desde este ajuste `build_automobile.py` pide otra versión. La portada de la galería se regeneró desde su manifiesto para retirar un estado de aprobación fijo. Su huella ya no coincide con `production.json`. Las imágenes y los manifiestos sí.

**Firma empotrada, v017.** En v016 la tira unía con rectas los puntos del plano y no consultaba la óptica, cuyo fondo estaba 54 mm bajo la piel. Flotaba entre 13 y 34 mm y, vista desde el centro, su punta exterior tapaba la carrocería. `signature` en `body.py` resuelve la capa paralela a la piel que pasa por el anclaje (19,84 mm) y apoya en ella lente, canal y tira. La tira es una lámina de 13 mm con canto de 0,7 mm y junta de 0,8 mm. Su cara queda entre 1,41 y 1,70 mm por debajo de la lente en 15 estaciones. Los proyectores usan la misma capa. La banda central baja 11 mm para acercarse a los faros.

**Cola, v018.** Los pilotos usan la construcción del faro con la tira a 12 mm bajo la piel y hundida 1,24–1,43 mm en su lente. Terminan en punta sobre el costado. La fila `face` de la jaula forma la repisa entre portón y parachoques. El alerón prolonga la sección del techo, se sumerge en el pilar y se cierra con dos derivas. La luneta gana ancho. Se añaden las juntas de portón y de aleta, el segundo plano del difusor y un hueco de placa mayor. `settle` escala también el negativo de los pasos, porque con el corte fijo la anchura no convergía. Las caras ocultas de las piezas enrasadas usan una malla más abierta, sin efecto visible.

**Refinamientos, v019.**

- Piel: la transición de los pasos crece de 12 a unos 22 cm y la esquina delantera gana entre 2 y 7 mm de cuerpo en la jaula. Desaparece el pliegue de reflejo entre faro y paso. Los nervios del capó y la repisa trasera ganan relieve. La repisa cae menos y la junta del portón corre por su raíz.
- Sombreado: `reference` conserva una copia de la piel sin huecos y la chapa cortada recupera sus normales. Los bordes de las juntas ya no ensucian el reflejo.
- Ópticas: dos módulos por reserva en el faro, con 34 mm de fondo. En el piloto, dos celdas de 19 mm con láminas verticales bajo la tira.
- Rueda: cinco tornillos hexagonales entre los radios, tapa central y neumático con cuatro canales y 64 pasos de taco oblicuo.
- Limpialuneta en `rear_wiper_*`. Es la única pieza asimétrica y queda fuera del control de simetría de piezas.

**Controles.** `checks.py` mide el hundimiento de las firmas delantera y trasera (0,8–2,4 mm, variación menor que 0,8), exige que en las tomas 01, 02 y 07 se vean la tira y la lente que la rodea, y rechaza una tira adelantada 15 mm. Los demás umbrales de `checks.py` y `arch_checks.py` no cambian. Se actualizan el número esperado de booleanos, de 2 a 17, y el origen de la junta trasera, que ahora se mide en su negativo. La cantidad de triángulos es orientativa, hasta 500 000 en arcilla ([presupuesto](../documentation/AUTOMOBILE-B-ARCHITECTURE.md#3-presupuesto-geométrico)).

**Rueda de 19″.** `python3 -B design/landing/automobile/scripts/wheel_study.py "$v"` construye ambas medidas en memoria con la misma piel, cámaras, luz y holgura de 35 mm. Repite el control de los cuatro pasos y del contacto del neumático. No guarda maestros ni modifica planos. Resultados en `validation/wheel-size/$v`.

| Medida | Diámetro | Radio del paso | Diámetro / largo |
|---|---:|---:|---:|
| 215/45 R18, contrato v2 anterior | 0,650 m | 0,3600 m | 15,55 % |
| 225/45 R19, elegida, contrato v3 | 0,685 m | 0,3775 m | 16,39 % |
| Lámina de referencia | — | — | ≈ 18,8 % |

**Límites.** La prueba con pintura es un diagnóstico de reflejos, no el material de E. El remate del labio de los pasos junto al estribo conserva un escalón de color de pocos milímetros, visible solo de muy cerca. Detrás de los radios hay un fondo oscuro, sin disco ni pinza de freno. v014 y v015 no superaron la validación de la batalla estándar (anchura y junta trasera) y se conservan como intentos.

## E.1 · Iluminación cinematográfica y superficies · v020

Estudio de 0.5.6-E.1. El propietario eligió B como base de E.1.1. [Informe](../documentation/AUTOMOBILE-B-LIGHTING-E1.md) · [Galería](../previews/lighting/README.md). Abre el maestro v020 limpio en un proceso de Blender por propuesta y no lo guarda. Comprueba el SHA-256 del maestro antes y después, y en cada proceso la huella de vértices, normales de los cristales y modificadores.

```bash
export REPU_ASSETS_ROOT="${REPU_ASSETS_ROOT:-$HOME/Projects/Repu-Assets}"
tool=design/landing/automobile/scripts/studies/lighting.py
python3 -B "$tool" v020 --quality calibration --shots 01-desktop concept --proposals A   # iteración rápida
python3 -B "$tool" v020 --quality review --diagnostics                                    # toma completa
python3 -B design/landing/automobile/scripts/studies/lighting_report.py "$REPU_ASSETS_ROOT/landing/automobile/validation/lighting/v020/take-NN" gallery
```

- Configuración declarativa en `studies/lighting/`: `common.json` (materiales, mundo, pavimento, cámaras de inspección, tomas y calidad), una propuesta por archivo y `diagnostics.json`. Cambiar luz no exige tocar código.
- Cada ejecución crea `validation/lighting/v020/take-NN` y nunca reescribe una anterior. `take.json` registra estado (`calibration`, `complete` o `incomplete`), commit, hashes de scripts y configuraciones, SHA del maestro antes y después, trabajos con backend, dispositivo real del log, tiempo y pico de memoria de GPU, y el SHA de cada PNG. Cada `job-*.json` guarda las fuentes resueltas, materiales, huella de cámaras y de render.
- Orden: máscaras (silueta, ruedas, pieza de la firma y cristales), A, B, C y diagnóstico. Cada trabajo prueba OptiX y pasa a CUDA solo si falla el dispositivo; un error del script detiene la toma. Exige una línea `Path tracing on:` con la RTX 5050 y el backend usado por imagen.
- `lighting_report.py` corre en Python del sistema: métricas con máscaras, recortes de viewport con el `objectPosition` del contrato, láminas con rótulos fuera de la imagen y galería WebP.
- Tomas: `take-01`–`take-10` son calibración a 40 % y 96 muestras; `take-03` y `take-09` quedaron incompletas por errores del script (ver su `incomplete.json`). `take-11` es la primera revisión completa; `take-12` repite la revisión con los scripts finales y alimenta la galería.

## E.1.1 · Refinamiento de la iluminación · v020

Estudio de 0.5.6-E.1.1, cerrado con B3. [Informe](../documentation/AUTOMOBILE-B-LIGHTING-E1-1.md) · [Galería](../previews/lighting-refinement/README.md). Reutiliza `lighting.py` y `lighting_report.py` sin modificarlos y no guarda el maestro.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
python3 -B $studies/refinement.py v020 --quality calibration --look --shots concept 01-mobile
python3 -B $studies/refinement.py v020 --quality calibration --contributions B
python3 -B $studies/refinement.py v020 --quality review --note "motivo"
python3 -B $studies/refinement_report.py "$REPU_ASSETS_ROOT/landing/automobile/validation/lighting-refinement/v020/take-NN" gallery
```

- `studies/refinement/common.json` fija el control (B de E.1, `take-12`) y el SHA de la configuración común de E.1; si esta cambia, el estudio no arranca. Hay un archivo por variante, con origen, función y cambio de cada fuente, y `candidates.json` con la biblioteca de pruebas.
- Cada fuente se comprueba con rayos: pieza alcanzada, impacto, normal y dirección reflejada. Si la pieza no es la prevista, la toma se detiene y queda `incomplete`.
- `--look` omite control y pases sin cian. `--contributions` genera un grupo de luz por fuente. La revisión añade regiones, control y pases sin cian, y tarda unos doce minutos.
- Cada ejecución crea `validation/lighting-refinement/v020/take-NN`, copia ahí las configuraciones y registra lo mismo que E.1. `take-01`–`take-15` son calibración (`take-05` y `take-07`, incompletas); `take-16` es la revisión y alimenta la galería. [Motivo de cada iteración](../documentation/AUTOMOBILE-B-LIGHTING-E1-1.md#9-iteraciones-descartadas).

## E.2.1-A · Superficie del capó

Estudio de 0.5.6-E.2.1-A, cerrado con H2, consolidado en v021. [Informe](../documentation/AUTOMOBILE-B-HOOD-E2-1-A.md) · [Galería](../previews/hood-refinement/README.md). Usa `worker.py`, `lighting.py` y `refinement.py` sin modificarlos.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
hood="$REPU_ASSETS_ROOT/landing/automobile/validation/hood-refinement"
python3 -B $studies/hood.py masters
python3 -B $studies/hood.py render set-NN --quality calibration --kinds mesh frozen
python3 -B $studies/hood.py render set-NN --quality review
python3 -B $studies/hood_ablation.py
python3 -B $studies/hood_report.py "$hood/takes/take-NN" "$hood/diagnosis/take-NN"
python3 -B $studies/hood_report.py "$hood/takes/take-NN" "$hood/diagnosis/take-NN" gallery
```

- `REPU_HOOD_DESIGN` elige un diseño de `surface.HOODS`. Sin ella se construye H2, el aprobado; `v020` reproduce el maestro anterior. `body_shell['hoodDesign']` anota el diseño, salvo en v020. `build_automobile.py` rechaza la variable.
- `masters` construye y valida en `masters/set-NN`. No reserva versiones: los maestros numerados se crean con `build_automobile.py`.
- Este estudio es anterior a D2, a P2 y a F2. Para repetir `hood.py masters` o `hood_ablation.py`, ejecutar antes `export REPU_FLANK_DESIGN=v021 REPU_FRONT_DESIGN=v022 REPU_FENDER_DESIGN=v023` y quitar las tres al terminar con `unset`.
- `render` resuelve los rayos de B3 sobre v020, los compara con `take-16` y los reutiliza sin redondear. Si algo aparte de la geometría difiere, el trabajo se detiene. `recalculated` vuelve a trazarlos sobre el candidato.
- `studies/hood/common.json` define cámaras auxiliares, tomas y diagnósticos. No cambia las cámaras oficiales.
- Tomas: `take-01` y `take-02`, calibración; `take-03`, revisión del primer H2; `take-04`, revisión final. `diagnosis/take-02` quedó incompleta por un error en un caso; `take-03` es la válida. `set-01` contiene el primer H2 y `set-02` el final.

## E.2.1-B · Puertas y estribo

Estudio de 0.5.6-E.2.1-B, cerrado con D2, consolidado en v022. [Informe](../documentation/AUTOMOBILE-B-FLANK-E2-1-B.md) · [Galería](../previews/flank-refinement/README.md). Reutiliza la instantánea, el lanzador y las regiones de `hood.py`, sin modificarlo.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
flank="$REPU_ASSETS_ROOT/landing/automobile/validation/flank-refinement"
python3 -B $studies/flank.py masters
python3 -B $studies/flank.py render set-NN --quality calibration --kinds mesh frozen
python3 -B $studies/flank.py render set-NN --quality review
python3 -B $studies/flank_ablation.py            # take-NN como argumento para reanudar
python3 -B $studies/flank_report.py "$flank/takes/take-NN" "$flank/diagnosis/take-NN"
python3 -B $studies/flank_report.py "$flank/takes/take-NN" "$flank/diagnosis/take-NN" gallery
```

- `REPU_FLANK_DESIGN` elige un diseño de `surface.FLANKS`. Sin ella se construye D2, el aprobado; `v021` reproduce el costado anterior. `body_shell['flankDesign']` anota el diseño, salvo en v021. `build_automobile.py` rechaza la variable.
- `render` resuelve B3 y B1 sobre v021 y comprueba B3 contra la toma final de E.2.1-A. `secondary` usa B1; `sweeps` mueve una fuente y `travel` mueve la cámara. La toma de revisión completa tarda media hora.
- Este estudio es anterior a P2 y a F2. Para repetir `flank.py masters` o `flank_ablation.py`, ejecutar antes `export REPU_FRONT_DESIGN=v022 REPU_FENDER_DESIGN=v023` y quitar ambas al terminar con `unset`.
- `studies/flank/common.json` define cámaras auxiliares, diagnósticos y recorridos. No cambia las cámaras oficiales.
- `flank_report.py` necesita `ffmpeg` para los vídeos, que se quedan en la raíz externa.
- Tomas: `take-01`, calibración; `take-02`, interrumpida por lenta; `take-03`, prueba de datos persistentes; `take-04`, revisión final. En `diagnosis`, `take-01` usa una resolución demasiado baja para el estribo; `take-02` es la válida.

## E.2.1-C.1 · Parachoques delantero

Estudio de 0.5.6-E.2.1-C.1, cerrado con P2, consolidado en v023. [Informe](../documentation/AUTOMOBILE-B-BUMPER-E2-1-C1.md) · [Galería](../previews/bumper-refinement/README.md). Reutiliza la instantánea, el lanzador y las regiones de `hood.py` y `flank.py`, sin modificarlos.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
bumper="$REPU_ASSETS_ROOT/landing/automobile/validation/bumper-refinement"
python3 -B $studies/bumper.py masters
python3 -B $studies/bumper.py render set-NN --quality calibration --kinds mesh frozen
python3 -B $studies/bumper.py render set-NN --quality review
python3 -B $studies/bumper_ablation.py take-NN            # segundo argumento: diagnóstico que se reanuda
python3 -B $studies/bumper_report.py "$bumper/takes/take-NN" "$bumper/diagnosis/take-NN"
python3 -B $studies/bumper_report.py "$bumper/takes/take-NN" "$bumper/diagnosis/take-NN" gallery
```

- `REPU_FRONT_DESIGN` elige un diseño de `front.FRONTS` (`p1`, `p2`, `p3`). Sin ella se construye `v023`, el aprobado: P2 con el fondo de la toma a 15 mm. `v022` reproduce el frontal anterior. `body_shell['frontDesign']` anota el diseño, salvo en v022. `build_automobile.py` rechaza la variable.
- Este estudio es anterior a F2. Para repetir `bumper.py masters` o `bumper_ablation.py`, ejecutar antes `export REPU_FENDER_DESIGN=v023` y quitarla al terminar con `unset`.
- `front.py` mueve la piel del frontal bajo después de resolver la escala de la caja, así que no reajusta el resto del carro. `body.py` lee de él la toma y los conductos.
- `render` resuelve B3 y B1 sobre v022 y comprueba B3 contra la toma final de E.2.1-B. Entre versiones solo admite que falten láminas de la toma, y lo anota. La toma de revisión completa tarda 45 minutos.
- `studies/bumper/common.json` define cámaras auxiliares, diagnósticos y recorridos. No cambia las cámaras oficiales.
- `bumper_report.py` necesita `ffmpeg` para los vídeos, que se quedan en la raíz externa.
- Maestros: `set-01`, primeros diseños; `set-02`, incompleto, P2 rechazado por caras cruzadas; `set-03`, los candidatos revisados; `set-04`, v022 y P2 reconstruidos con el generador final.
- Tomas: `take-01`, incompleta por las láminas ausentes de P3; `take-02` y `take-03`, calibración y prueba de secuencias; `take-04`, revisión final.

## E.2.1-C.2 · Aleta y paso de rueda delanteros

Estudio de 0.5.6-E.2.1-C.2, cerrado con F2, consolidado en v024. [Informe](../documentation/AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md) · [Galería](../previews/fender-refinement/README.md). Reutiliza `bumper.py`, `flank.py` y `hood.py`, sin modificarlos.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
fender="$REPU_ASSETS_ROOT/landing/automobile/validation/fender-refinement"
python3 -B $studies/fender.py masters
python3 -B $studies/fender.py render set-NN --quality calibration --kinds mesh frozen
python3 -B $studies/fender.py render set-NN --quality review
python3 -B $studies/fender_ablation.py take-NN
python3 -B $studies/fender_report.py "$fender/takes/take-NN" "$fender/diagnosis/take-NN"
python3 -B $studies/fender_report.py "$fender/takes/take-NN" "$fender/diagnosis/take-NN" gallery
python3 -B $studies/fender_report.py "$fender/takes/take-NN" vNNN consolidated
```

- `REPU_FENDER_DESIGN` elige un diseño de `fender.FENDERS` (`f1`, `f2`, `f3`). Sin ella se construye `v024`, el aprobado, con la geometría de F2. `v023` reproduce la aleta anterior. `body_shell['fenderDesign']` anota el diseño, salvo en v023. `build_automobile.py` rechaza la variable.
- `scripts/fender.py` es el generador y `studies/fender.py`, el estudio. Comparten nombre: la ablación carga el segundo por su ruta.
- La aleta se resuelve en una rejilla de 10 mm y se aplica a los puntos de control en cuatro pasadas (`PASSES`), porque la subdivisión suaviza lo que se les pide. El registro muestra el resto de cada pasada.
- `fender.seat` sube 0,05 mm el asiento del labio, solo en el paso delantero y solo con un diseño nuevo activo.
- La anchura máxima la fija el paso trasero. Si la aleta la supera, `settle` escala el carro entero.
- `fender_report.py` compara también las trayectorias auxiliares por tramos consecutivos. Necesita `ffmpeg`; los vídeos se quedan en la raíz externa.
- `consolidated` compara el candidato aprobado con el maestro numerado y añade sus vistas a la galería. Necesita antes los renders del maestro en `validation/vNNN/frozen-b3`, hechos con el `frozen-b3.json` de la toma. Ejecutar `gallery` de nuevo quita esas vistas del manifiesto; repetir después `consolidated`.
- La toma de revisión completa tarda 53 minutos. Si el equipo se suspende, continúa al despertar.
- Maestros: `set-01`, `set-02` y `set-04`, diseños anteriores; `set-03`, incompleto; `set-05`, primera entrega, descartada por el reflejo escalonado y el borde mordido; `set-06`, los candidatos revisados; `set-07`, v023 y F2 reconstruidos con el generador final.
- Tomas: de `take-01` a `take-03`, calibración; `take-04`, interrumpida; `take-05`, revisión de `set-05`, descartada; `take-06`, revisión final. Diagnósticos: `take-01`, sobre `set-05`; `take-02`, final.

## E.2.1-C.3 · Aleta y paso de rueda traseros

Estudio de 0.5.6-E.2.1-C.3, cerrado con R2, corregida junto a la puerta y consolidada en v025. [Informe](../documentation/AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md) · [Galería](../previews/rear-fender-refinement/README.md). Reutiliza `fender.py`, `bumper.py`, `flank.py` y `hood.py` de `studies/`, sin modificarlos.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
rear="$REPU_ASSETS_ROOT/landing/automobile/validation/rear-fender-refinement"
python3 -B $studies/rear_arch.py masters
python3 -B $studies/rear_arch.py render set-NN --quality calibration --kinds mesh frozen
python3 -B $studies/rear_arch.py render set-NN --quality review
python3 -B $studies/rear_arch_ablation.py take-NN
python3 -B $studies/rear_arch_report.py "$rear/takes/take-NN" "$rear/diagnosis/take-NN"
python3 -B $studies/rear_arch_report.py "$rear/takes/take-NN" "$rear/diagnosis/take-NN" gallery
# Corrección del moteado y consolidación
python3 -B $studies/rear_arch.py masters --designs v024 r2 r2c
python3 -B $studies/rear_arch_mottle.py set-NN take-08
python3 -B $studies/rear_arch.py render set-NN --quality review --subjects v024 r2 r2c --reference take-08
python3 -B $studies/rear_arch_report.py "$rear/takes/take-NN"
python3 -B $studies/rear_arch_report.py "$rear/takes/take-NN" "$rear/diagnosis/take-NN" correction
python3 -B $studies/rear_arch_report.py "$rear/takes/take-NN" vNNN consolidated
```

- `REPU_REAR_FENDER_DESIGN` elige un diseño de `rear_fender.REAR_FENDERS` (`r1`, `r2`, `r3`, `r2c`). Sin ella se construye `v025`, el aprobado, con la geometría de `r2c`: la superficie de R2 y la diagonal girada junto a la puerta. `v024` reproduce la aleta anterior y hay que fijarlo para repetir los estudios anteriores a C.3. `body_shell['rearFenderDesign']` anota el diseño, salvo en v024. `build_automobile.py` rechaza la variable.
- `scripts/rear_fender.py` usa el método de `fender.py`, con sus mismas funciones, entre dos juntas: la de la puerta trasera y la del parachoques. Tras esta última hay una banda de unión de 55 mm donde la chapa nueva se encuentra con la actual.
- La junta entre aleta y parachoques es ahora la constante `body.BUMPER_SEAM`, con los mismos valores.
- El paso trasero fija la anchura máxima del carro en su parte baja, que es del parachoques. Si una propuesta la cambiara, `settle` escalaría el carro entero.
- `rear_fender.diagonals` marca las caras de la jaula densa en el atributo `turned_diagonal` y añade un modificador de Geometry Nodes del mismo nombre, antes de la simetría. Solo parte caras: no mueve ni añade vértices. Una exportación debe aplicar los modificadores para conservarlo.
- `rear_arch_report.py` cuenta además los anillos cerrados de la cebra, el hundimiento del borde del paso y el moteado.
- `--reference` enlaza las imágenes de una toma completa anterior para las versiones ya calculadas. Exige que la luz congelada sea idéntica byte a byte.
- `consolidated` necesita antes los renders del maestro en `validation/vNNN/frozen-b3`, hechos con el `frozen-b3.json` de la toma. Ejecutar `gallery` de nuevo quita esas vistas del manifiesto; repetir después `consolidated`.
- La toma de revisión completa tarda unos 66 minutos; la de la corrección, 14; la ablación, 4, y el diagnóstico del moteado, 2.
- Maestros: `set-01`, solo v024; de `set-02` a `set-05`, diseños anteriores; `set-06`, primera entrega, descartada porque el borde de R2 y R3 se hundía junto al parachoques; `set-07`, primera prueba de la corrección; `set-08`, los candidatos revisados y v024 reconstruido; `set-09` y `set-10`, pruebas de la corrección; `set-11`, la corrección revisada; `set-12`, v024, R2 y v025 reconstruidos con el generador final.
- Tomas: `take-01`, diagnóstico de v024; de `take-02` a `take-05` y `take-07`, calibración; `take-06`, revisión de `set-06`, descartada; `take-08`, revisión final de las tres propuestas; `take-09`, revisión de la corrección. Diagnósticos: `take-01`, sobre `set-06`; `take-02`, final; `take-03`, prueba del moteado sobre `set-10`; `take-04`, final del moteado.

## E.2.1-C.4 · Parachoques trasero

Estudio de 0.5.6-E.2.1-C.4, en revisión. [Informe](../documentation/AUTOMOBILE-B-REAR-BUMPER-E2-1-C4.md) · [Galería](../previews/rear-bumper-refinement/README.md). `rear_end*.py` reutiliza los programas `rear_arch*.py` de C.3 con otra zona, otras cámaras y v025 como control.

```bash
export REPU_ASSETS_ROOT="$HOME/Projects/Repu-Assets"
studies=design/landing/automobile/scripts/studies
rear="$REPU_ASSETS_ROOT/landing/automobile/validation/rear-bumper-refinement"
python3 -B $studies/rear_end.py masters
python3 -B $studies/rear_end.py render set-NN --quality calibration --kinds mesh frozen
python3 -B $studies/rear_end.py render set-NN --quality review
python3 -B $studies/rear_end_ablation.py take-NN
python3 -B $studies/rear_end_report.py "$rear/takes/take-NN" "$rear/diagnosis/take-NN"
python3 -B $studies/rear_end_report.py "$rear/takes/take-NN" "$rear/diagnosis/take-NN" gallery
```

- `REPU_REAR_BUMPER_DESIGN` elige un diseño de `rear_bumper.REAR_BUMPERS` (`rb1`, `rb2`, `rb3`). Sin ella se construye `v025`, el parachoques vigente. `body_shell['rearBumperDesign']` anota el diseño, salvo en v025. `build_automobile.py` rechaza la variable.
- `scripts/rear_bumper.py` trabaja sobre la planta desarrollada: `s`, distancia desde el centro; `z`, altura; `h`, avance. El diseño se evalúa exacto en cada punto y solo la corrección que lo une a sus vecinos se resuelve en una rejilla de 10 mm.
- Los contornos de la placa, la moldura y el difusor de cada diseño salen de `rear_bumper.piece`. El del portón es ahora la constante `body.HATCH`, con los mismos valores.
- `inset` ajusta el borde del paso de cada diseño para que la anchura máxima sea la de v025. Si cambia, `settle` escala el carro entero y mueve paneles aprobados: comprobar `guards` en `metrics.json` antes de una toma de revisión.
- La toma de revisión completa tarda unos 47 minutos; la ablación, 3; el informe, 1 y medio.
- Maestros: `set-01`, primeros candidatos; `set-02` a `set-04`, rechazados por el validador por longitud o anchura; `set-05` a `set-07`, pruebas de la esquina; `set-08`, primera entrega, descartada porque la anchura movía paneles aprobados hasta 0,24 mm; `set-09`, los candidatos revisados y v025 reconstruido.
- Tomas: `take-01` a `take-04`, calibración; `take-05`, revisión de `set-08`, descartada; `take-06`, solo mediciones de `set-09`; `take-07`, revisión final. Diagnósticos: `take-01`, interrumpido; `take-02`, final.

## D.4 · Validación técnica y artística · v020

**Aprobada por el propietario el 2026-12-23.** v020 es el maestro de arcilla aprobado y cierra 0.5.6-D. Su SHA-256 es `7416db9263dd6846dd35ee6a5ebc7a53f86c94e1911e6c45177fa95ac45cef42` y no debe modificarse; las fases siguientes lo abren sin guardar. `python3 -B design/landing/automobile/scripts/studies/acceptance.py v020` renderiza en arcilla las doce combinaciones de 01, 02 y 07 con las cuatro familias, y la silueta con alfa de esas cámaras y de las cuatro vistas planas. Escribe en `validation/acceptance/$v/take-NN` de la raíz externa y tarda un minuto y medio. Está en una subcarpeta para no alterar la huella del generador.

| Criterio de D | Resultado en v020 |
|---|---|
| Ruedas apoyadas | Error de contacto de 0,0 mm en las cuatro |
| Sin cortes en ningún encuadre | 54 de 54, medidos sobre los píxeles de la silueta. Margen mínimo a la zona segura de 6,5 px (07 en 320 × 568) |
| Titular calculado sin tocar el carro | 54 de 54. Separación mínima de 17,1 px (02 en 320 × 568). Falta la tipografía real, en F |
| Anclaje visible y libre en 01 y 07 | Rayo libre en las doce cámaras. Punta encendida en las ocho tomas nocturnas narrativas |
| Silueta frente a la lámina | Coincidencia de área de 94,6 % en perfil, 94,4 % de frente, 93,9 % por detrás y 89,7 % en planta |
| Recuperación | Reconstruido en memoria desde el commit `e8fad2f`, coincide con el maestro en los 247 objetos (mallas, cámaras, luces y vacíos), normales incluidas |

**Cómo leer la silueta.** Cada vista se normaliza a su propia caja, así que el porcentaje mide el dibujo y no la proporción. La proporción difiere por contrato: largo entre alto es 2,86 frente a 2,56 en la lámina, y rueda entre largo 16,4 % frente a 18,8 %. En `sheet-silhouettes.png` el azul es solo del modelo y el rojo solo de la lámina.

**Juicio artístico.** El carro se reconoce como la propuesta B en perfil y en tres cuartos delantero. Diferencias que quedan: cola más recogida sobre el parachoques, esquinas traseras más cuadradas en planta, cabina algo más ancha de frente y retrovisores redondeados. Ninguna impide pasar a materiales.

**Condiciones abiertas.** En 568 × 320 con controles ampliados se necesita flujo normal (`--stress`). La refracción de los vidrios se revisa en E.3. El respaldo fuera del equipo sigue el [procedimiento de arquitectura §10](../documentation/AUTOMOBILE-B-ARCHITECTURE.md) y aún no se ha ejecutado.

### Mejoras del validador al cerrar D.4

Cambios acotados en `studies/acceptance.py`. No rediseñan la validación.

- **Separación del titular.** `headline_clearance` exige, con valores sin redondear, que la distancia entre la caja de la silueta y la caja corregida del titular alcance el `gapPx` del contrato, además de no solaparse. No hay tolerancia de rasterización: la caja de píxeles ya es conservadora (alfa > 8 incluye el antialiasing exterior), así que una tolerancia solo ocultaría fallos. Peor caso en v020: 17,1 px frente a 12,8 px exigidos en 02 a 320 × 568.
- **Anclaje.** El pico de 7 × 7 se complementa con una máscara de la pieza emisiva (`light_running_left`, render con las demás mallas como holdout). En estado ON, el máximo debe caer sobre la pieza dilatada, su media superar 180 y al menos la mitad de los píxeles brillantes del contexto deben pertenecerle. El ancla debe quedar a 2,5 px o menos de la pieza. El rayo geométrico se mantiene. `ANCHOR_STATES` deja preparados OFF y FAILED_START como contrato; se implementan en E.4.
- **Trazabilidad cinematográfica.** La toma D.3 ya no se elige por ser la última. `verify_take` comprueba nombre y ruta, `study.json`, versión y SHA-256 del maestro, el SHA de cada una de las ocho imágenes y la huella de cámaras. `--cinematic-take take-NN` fija una toma y se verifica antes de renderizar. Sin ella se usa la más reciente que pase, y el manifiesto lista las rechazadas con su motivo.
- **Pruebas negativas.** `acceptance.py v020 --self-test [--take take-NN]` no abre Blender y ejecuta 23 casos sobre copias temporales: separación insuficiente sin solape, solape, toma de otro maestro (v019), imagen alterada, cámara incompatible, toma inexistente y, por vista, un reflejo especular fuera de la pieza y una máscara desplazada.

| Toma de aceptación | Resultado |
|---|---|
| `take-03` | Completa. Selección automática de D.3 `take-01`. 54 de 54 encuadres y 8 de 8 anclajes |
| `take-04` | Incompleta y marcada en `incomplete.json`: una toma explícita inexistente se rechazaba después de renderizar. Corregido |
| `take-05` | Completa con `--cinematic-take take-01` explícita |


## Cristales corregidos · v020

Maestro aprobado el 2026-12-22. `fair` en `panels.py` ajusta una superficie cúbica a cada paño (parabrisas, luneta y un paño por costado) y sombrea el vidrio con sus normales. No mueve vértices. Comparadas pieza a pieza con v019, las 247 mallas, cámaras, luces y vacíos coinciden en geometría y posición, y solo cambian las normales de los ocho vidrios. Los triángulos no varían en ninguna batalla.

`checks.py` mide cuánto gira el sombreado por centímetro de vidrio, al 95 % del área, y exige al menos un 30 % menos que la misma malla sin corregir. El criterio es relativo porque cada vidrio tiene su propia curva. El control rechaza v019.

| Paño | Sin corregir, igual que v019 | v020 |
|---|---:|---:|
| Parabrisas | 0,85 °/cm | 0,19 °/cm |
| Luneta | 1,18 °/cm | 0,62 °/cm |
| Costados | 1,85 °/cm | 1,03 °/cm |

La medición de la junta con la puerta fija ya consta en `geometry.json` de v020: 12,12 mm en la extendida y −28,86 mm en la estándar.

**Límite.** La malla conserva su forma y se aparta del ajuste hasta 18 mm en la luneta. Con vidrio opaco no se aprecia. Al hacerlo translúcido en E hay que comprobar la refracción.

## D.3 · Comparación cinematográfica · v019, toma 02

Aprobada el 2026-12-22. `python3 -B design/landing/automobile/scripts/cinematic_study.py v019` abre el maestro aprobado sin guardarlo, construye la batalla estándar en memoria y viste ambas con la misma escena nocturna de `cinematic.py`. Cada ejecución crea `validation/cinematic/$v/take-NN` en la raíz externa, con originales, láminas `sheet-*`, registros y `study.json`. Tarda unos tres minutos.

- **Qué se fija.** El estudio compara luces, cámaras, materiales, ruedas y ajustes de render entre batallas y falla si algo difiere. También comprueba la huella del maestro, que ningún vértice se mueva al vestir la escena, el anclaje visible en 01, 02 y 07 y el trazado en la RTX 5050.
- **Qué es provisional.** Pintura azul grafito satinada, cristal opaco, pavimento húmedo y nueve luces de área. Los materiales y los estados de luz definitivos pertenecen a E. El entorno pertenece a F.
- **Vistas.** Extendida: 01, 02 y 07 en escritorio y móvil, 01 en tableta y horizontal compacto, perfil, tres cuartos trasero, detalle del paso trasero y el ángulo de la lámina conceptual. Estándar: 01, perfil y tres cuartos trasero.

**Defecto encontrado en los cristales.** En v019 cada vidrio copia la piel y hereda la curva de los montantes. En arcilla no se aprecia. Con reflejos, los bordes salen ondulados y dentados (toma 01). El estudio ajusta una superficie cúbica por paño y corrige solo las normales, en memoria. La malla se aparta de ese ajuste hasta 9,4 mm en el parabrisas, 17,1 mm en los costados y 18,2 mm en la luneta. La corrección permanente está en [v020](#cristales-corregidos--v020).

**Diferencias con el concepto.** El reflejo del parabrisas sigue siendo un arco y no una diagonal recta. La esquina delantera y las puertas son más redondas, por lo que los brillos resultan más anchos. Los retrovisores son menores. La pintura no tiene grano metálico y el filo de luz del techo es más tenue.

## D.1.1 · Pasos de rueda · v013

Las imágenes y el manifiesto de v013 están en el commit `6edc4aa`. Aprobada el 2026-12-22. Los scripts exactos se conservan en `validation/v013/source`. Se conserva la batalla extendida para aislar el cambio de superficie.

**Diagnóstico en v010.** Sobre el maestro reabierto se midieron 67 secciones por pieza después de evaluar modificadores. El perfil independiente mantenía su cara interior en |X| = 871 mm. A Z = 198 mm, el lateral posterior a 1 mm del corte (Y = 1811 mm) ya se recogía a 686,23 mm. Esa diferencia transversal de 184,77 mm corresponde a una distancia mínima de 70,35 mm desde el borde interior hasta la piel. En los arcos delanteros el borde penetraba en el lateral. Se localizaron 66 centros de cara por lado delante y 60 detrás a menos de 0,01 mm de otra superficie paralela (valor absoluto del producto de normales mayor que 0,99999). Es un riesgo de solapamiento, sin atribuir cada mancha a un fallo del búfer de profundidad.

**Construcción.** La opción A elimina cuatro molduras y dos faldones separados. `wheel_arch.py` da forma al lateral, al hombro y al faldón en la jaula de `body_shell`. La transición quíntica recoge más la esquina trasera. Los negativos de 96 intervalos siguen la piel subdividida mediante rayos. Forman un borde de radio variable de 3 a 6 mm y el retorno hasta la pared en |X| = 605 mm. La unión de microaristas tiene umbral de 20 µm antes de reflejar. Los retornos comparten aristas con la piel, sin salto entre piezas ni necesidad de un revestimiento adicional. Se conserva el radio de referencia de 415 mm como estación del relieve. La subida lateral en corona desde esa estación hasta R = 369 mm es de 8,14–8,20 mm. Estas decisiones de superficie son provisionales.

**Iteraciones.** En v011 la luz rasante reveló marcas en el labio y el remate trasero invadía el hueco. En v012 se ajustaron la salida tangencial y la profundidad del remate. Una cuerda del remate todavía atravesaba la esquina inferior. El barrido nuevo lo detectó en X = −690 mm y Z = 222 mm. En v013 se apoyaron también las secciones intermedias en la piel. La parte expuesta sobresale entre 7,99 y 9,26 mm en Y sobre 1046 muestras por batalla fuera del bisel, con al menos 2 mm exigidos a cada lado de la superficie de apoyo. La cara oculta se encastra intencionalmente. Las pruebas aisladas con límite de tiempo devolvieron resultados antes de agotarse al cerrar el audio. La ejecución oficial completa de v013 terminó con código cero.

| Batalla | Margen de junta a R = 415 | Margen longitudinal del remate al paso | Vértices evaluados | Caras | Triángulos |
|---|---:|---:|---:|---:|---:|
| Extendida | 66,14 mm | 53,30 mm | 93 274 | 90 914 | 186 292 |
| Estándar | 21,10 mm | 101,46 mm | 93 308 | 90 934 | 186 360 |

**Controles.** 98 objetos y 80 mallas por vehículo, 40 978 vértices y 81 700 triángulos de base. `arch_checks.py` recorre las caras de la piel, comprueba conectividad, duplicación por coordenadas a 1 µm y cruces entre caras sin vértices comunes. Rechaza una isla estanca y una cara duplicada añadidas en memoria, además de los seis casos de separación o doble piel registrados en v010. Sin interferencias de neumáticos en las dos batallas, sin aristas abiertas ni errores de orientación detectados. Se conservaron los 108 controles de recorte y las comprobaciones del anclaje.

- Por rueda se inspeccionan 129 secciones de arco y 24 por rama baja, en tres profundidades. En 4248 lecturas la desviación máxima frente a 360 mm fue de 0,0483 mm, consistente con la flecha de una cuerda de 1,875°. El límite de 0,1 mm admite la discretización y la unión de microaristas. Holgura superior de 35 mm. Profundidad lateral mínima de retorno de 162,99 mm detrás y 207,60 mm delante, superior a la reserva de 125 mm. Es profundidad del hueco, no espesor de chapa.
- Máximas variaciones de X de 5,67 mm entre estaciones de arco separadas 8,84 mm y 8,09 mm por 4 mm longitudinales en el giro del parachoques. Los límites de 9 y 10 mm permiten la pendiente pronunciada de las esquinas y detectan saltos de escala centimétrica. No certifican continuidad G1 o G2.
- A igualdad de estudio desaparecen las prolongaciones y las franjas oscuras repetidas. El faldón se integra con el labio. El relieve es más discreto que en la lámina artística B. En la vista inferior ampliada queda una pequeña marca triangular de sombreado en el pie trasero. Revisar ese punto y la tensión del hombro con el propietario. La estándar solo se evaluó geométricamente.

**Reproducción.** Conservar `validation/wheel-arches/v010/study.json`, sus originales, `baseline.json`, registros y maestro bajo `$REPU_ASSETS_ROOT/landing/automobile/`. Si falta el estudio al restaurar una estación, recuperar el maestro y el manifiesto de producción v010 y ejecutar una sola vez `python3 -B design/landing/automobile/scripts/arch_study.py v010`. El diagnóstico usa el maestro guardado sin sobrescribirlo. Para una versión extendida nueva ejecutar `python3 -B "$tool" all --inspect-only`. Si se ejecutan las etapas por separado, después de los ocho renders ejecutar `python3 -B design/landing/automobile/scripts/arch_study.py "$v"` antes de `previews`. El estudio compara doce vistas por versión, incluida una derecha y otra rasante. Exige igualdad de ajustes y de hash del script. La galería comparativa requiere la extendida y el estudio anterior.

Se comprobó dos veces `python3 -B "$tool" previews --version v013`. La segunda ejecución conservó también las fechas de modificación. La sustitución de ambas galerías, manifiestos y portada es conjunta. Se rechazaron cambios locales simulados, un archivo desconocido y una huella de estudio alterada. Las ocho vistas pesan 153 018 bytes y las siete parejas 270 544 bytes. Se revisaron los PNG y los WebP decodificados. Los registros de Cycles confirman RTX 5050 Laptop GPU con OptiX para las 12 vistas anteriores, las 12 corregidas y las ocho habituales. Los estudios completos y las versiones intermedias permanecen fuera de Git.

## Registro histórico de D.1 · 22 de diciembre de 2026

Se ejecutó el lote con `python3 -B "$tool" all --inspect-only`. Construye, reabre, valida, renderiza y calcula huellas de los derivados en memoria, sin sustituir la galería. Tras revisar los ocho PNG se ejecutó dos veces `python3 -B "$tool" previews --version v010`. La segunda ejecución reprodujo los hashes sin cambiar el contenido local. La [galería](../previews/README.md) y su [manifiesto](../previews/clay/manifest.json) son el inventario de imágenes. En la estación se usa `$HOME/Projects/Repu-Assets` como raíz.

**Alcance de v010.** Un maestro editable de batalla extendida y la estándar construida en memoria. Escena de 126 objetos, 104 en el automóvil, 86 mallas de vehículo. El archivo abrió sin bibliotecas enlazadas ni rutas de recursos externos. Las mallas compartidas cuentan una vez por objeto. Se conservan 35 biseles, 35 modificadores de normales ponderadas, una subdivisión, dos diferencias booleanas y una simetría. En cada variante se contrastaron 53 magnitudes, las caras por índices, áreas, aristas, orientación y contacto de neumáticos con estructura. Sin incidencias en esos controles. No se certifica estanqueidad del ensamblaje completo, continuidad de reflejos ni ausencia de toda intersección entre piezas montadas.

| Geometría del vehículo | Vértices | Caras | Triángulos | Margen junta trasera |
|---|---:|---:|---:|---:|
| Base común | 42 028 | 40 958 | 83 776 | — |
| Extendida evaluada | 89 992 | 88 246 | 179 704 | 66,1 mm |
| Estándar evaluada | 90 010 | 88 238 | 179 740 | 21,1 mm |

Margen radial medido en YZ sobre vértices de la junta frente al relieve de 415 mm. La estándar deja menos espacio a la puerta. En la extendida, el retroceso del eje resta 60 mm de espacio para el retorno del parachoques. Mantener fija la posición del piloto y revisar su unión al hombro antes de escoger. La longitud evaluada es 4180,008 mm. El máximo error bilateral medido en piezas auxiliares fue 0,1465 mm frente a 0,2 mm permitidos. Los pivotes y las coronas quedaron dentro de 0,1 mm. La compensación de 4 mm de la jaula posterior absorbe el efecto de subdivisión.

**Óptica.** Seis poses, cuatro familias, 54 recortes por batalla con 18 tamaños y tres hitos. Error máximo de registro del maestro de 3,67 × 10⁻⁷ UV. Las siluetas evaluadas caben sin solapamiento con las cajas corregidas de texto hipotético. Quedan pendientes HTML, reservas de dispositivo y la comparación cinematográfica. La prueba de estrés de C.1 mantiene la alternativa en flujo normal en 568 × 320.

El rayo exacto en el vértice límite puede no devolver cara en 01 escritorio y 02 móvil y sus familias secundarias. Ninguna pieza intercepta el trayecto. El segundo rayo a 1 % del primer tramo y las 15 muestras interiores de la firma por cámara alcanzan `light_running_left`. En una inspección adicional del maestro se muestrearon cuatro rectas desde (0,42 m, Y, 0,02 m), con Y de −2,36, −2,65, −3 y −3,4 m, hasta 0,1 mm antes del punto. Los cuatro segmentos quedaron libres. También los nueve rayos de cada pose 01/07 hacia una cuadrícula de 20 × 20 mm situada 15 mm delante de la punta. Esta inspección puntual imprimió los resultados y Blender anunció su cierre. El proceso aislado agotó después el tiempo de salida con una advertencia de audio. El validador del lote oficial terminó con código cero. La trayectoria animada queda pendiente.

**Producción.** Cycles OptiX en RTX 5050 Laptop GPU confirmado en los ocho logs. AgX, salida sRGB, exposición 0, semilla 17, hasta 40 muestras y cuatro rebotes. Construcción de 0,856 s y validación de 2,271 s. Los ocho procesos de render sumaron 21,092 s, de los cuales Cycles informó 8,463 s de render. El pico parcial de memoria de sistema registrado al sincronizar fue 46,48 MiB. Quedan sin medir la VRAM máxima, el pico completo del proceso y cualquier coste web. Los WebP a calidad 92 suman 154 506 bytes frente a 6 948 242 de PNG. El error RMS por imagen va de 0,71 a 0,86 niveles RGB. Los fondos uniformes y los grises explican pesos inferiores a 100 KiB. Al abrirlos se conservan la postura, las sombras y el escalón óptico, sin inversión ni bandas evidentes.

**Lectura visual.** La línea de techo, el pilar C, las palas direccionales y la firma escalonada identifican B aun sin emisión. El frontal se distingue en móvil. La referencia tiene más tensión longitudinal en el capó y un corte de cintura más preciso. En arcilla quedan ondulaciones en la unión del faro al guardabarros y en la esquina del piloto. El volumen inferior del portón se lee pesado. Las ruedas parecen más pequeñas que en la lámina artística y la corona mantiene los 35 mm nominales. Conservar esa variable durante la comparación. D.2 deberá revisar continuidad, retornos de arcos, cristal con espesor y soportes de óptica. No se ha aprobado el aspecto final.

**Trazabilidad.** Los intentos externos v001–v009 registran construcción, errores o pruebas parciales. Se corrigieron manijas fuera de envolvente, biseles asimétricos, lectura uniforme de la arcilla, interrupciones de firma y encuentro de faldón y junta posterior. La versión v010 se conserva como referencia anterior. Los ensayos temporales con otra raíz comprobaron selección y reapertura de la estándar. El aislamiento impedía acceder a OptiX y completar el cierre de audio. La elección del denoiser se aplazó al render. Las pruebas temporales no sustituyen un respaldo verificado.
