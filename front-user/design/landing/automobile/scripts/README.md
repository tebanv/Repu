# Automóvil B · Generador de arcilla D.1

Ejecutar desde `front-user/` en la estación de autoría. El controlador usa Python del sistema, Git local, Blender oficial 5.3.0 y Pillow ya disponible para inspección y codificación. El proceso de Blender usa su propio Python, NumPy incluido, BMesh y las funciones de [validación v2](../validation/README.md). No guardar preferencias. Revisar antes el estado del árbol y ejecutar los validadores v2.

```bash
export REPU_ASSETS_ROOT="${REPU_ASSETS_ROOT:-$HOME/Projects/Repu-Assets}"
tool=design/landing/automobile/scripts/build_automobile.py
python3 -B "$tool" build --variant extendedWheelbase
```

El primer renglón indica la versión reservada. Usar ese valor en `v`. Para consultar el maestro actual, usar `v=v010` y omitir la construcción y el render. Cada construcción reserva el siguiente número en las tres ramas externas, incluso si una entrega anterior quedó incompleta.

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
- El manifiesto externo `landing/automobile/validation/$v/production.json` vincula maestro, validación, registros, originales y derivados. Las rutas de producción parten de la raíz externa. El hash del generador cubre el mapa ordenado de hashes de Python y JSON v2. El commit identifica la base del árbol de trabajo. Conservar por separado la revisión exacta de los scripts. Los respaldos de [arquitectura §10](../documentation/AUTOMOBILE-B-ARCHITECTURE.md) siguen pendientes.

## Superficies provisionales

- `body.py` define estaciones transversales en metros, retrocesos de paragolpes, altura de nervaduras, vaciado de puerta, apoyos de cristal, pilares y envolventes ópticas. Son decisiones editables de forma entre puntos de referencia. Las guías de aperturas son aproximados. Las láminas de vidrio en arcilla son opacas. El tablero interior funciona como reserva de volumen.
- `geometry.py` construye anillos, perfiles de neumático y cinco palas con giro coherente al reflejar la geometría en X sin escala negativa. Los pivotes permiten dirección y rodadura. El radio de contacto procede del diámetro nominal. Los cortes booleanos del paso son editables en `render_helpers`.
- `studio.py` conserva la misma clave de área, mundo, suelo y bordillo. Las cámaras narrativas almacenan su resolución en `pixels`. Usar `activate` para cambiar cámara y formato juntos. La escena 02 hereda primero 01. Las cámaras elevadas corresponden al hito siguiente.
- `checks.py` mide mallas evaluadas, topología, solapamientos BVH entre neumáticos y estructura, rayos hacia la firma y recortes de los vértices proyectados. Las cajas incluyen piezas ocultas. El informe no sustituye una prueba de tipografía HTML ni garantiza continuidad de curvatura. Se admiten 2 mm en envolventes suavizadas y 0,1 mm en ruedas y directrices, con error UV menor de 0,000002.

## Registro técnico y artístico · 22 de diciembre de 2026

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

**Trazabilidad.** Los intentos externos v001–v009 registran construcción, errores o pruebas parciales. Se corrigieron manijas fuera de envolvente, biseles asimétricos, lectura uniforme de la arcilla, interrupciones de firma y encuentro de faldón y junta posterior. La versión v010 es el único conjunto vigente. Los ensayos temporales con otra raíz comprobaron selección y reapertura de la estándar. El aislamiento impedía acceder a OptiX y completar el cierre de audio. La elección del denoiser se aplazó al render. Las pruebas temporales no sustituyen un respaldo verificado.
