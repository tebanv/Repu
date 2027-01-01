# automobile-B — Arquitectura de producción y presupuestos

**0.5.6-D.1 · 22 de diciembre de 2026 · Arquitectura híbrida aprobada.** Los presupuestos de web siguen siendo metas. Las mediciones de arcilla se documentan en el [procedimiento del generador](../scripts/README.md). El [diseño](./AUTOMOBILE-B-DESIGN.md) gobierna geometría, la [revisión](./AUTOMOBILE-B-TECHNICAL-REVIEW.md) registra la auditoría y el [plan](../../../../docs/PLAN-REDISEÑO_LANDING.md) §§9–15 gobierna narrativa y aceptación.

## 1. Entrega y continuidad

Opción C aprobada, con GLB sujeto a validación. Un único maestro paramétrico de Blender, una configuración elegida tras D y Cycles para 01, las vistas de 02 y 07. La misma geometría, materiales, luces y anclaje se versionan juntos. La variante de dispositivo modifica cámara y recorte. Separar las partículas en Canvas 2D o CSS, conservar HTML, teatro sticky, control reversible del progreso y estados discretos del proyecto. Sin motor 3D inicial.

| Estrategia | Aporta | Coste y límite |
|---|---|---|
| A · Imágenes por estados | Reflejos y pintura controlados, salida estática completa | Recortes y archivos por familia. La perspectiva queda fijada en cada toma |
| B · GLB continuo | Órbita y paralaje físico | Dependencia, inicialización, iluminación alternativa, energía, pérdida de contexto y doble mantenimiento de materiales |
| C · A más movimiento selectivo | Funciona de principio a fin sin GLB. Permite comparar un tramo real si mejora la lectura | Exige igualar la transición de color, escala, cámara y profundidad antes de admitir otra salida |

**01 → 02.** El primer instante de 02 hereda exactamente imagen, recorte, cámara y UV de 01. Las poses llamadas `cam_02_start` y `cam_02_start_mobile_variant` son el siguiente hito elevado. Saltar directamente a ellas desplazaría el punto. Dos o tres imágenes permiten un corte motivado por el impulso, con el suelo oculto brevemente por un reflejo o la trama de ubicación. Limitar el movimiento plano a traslaciones y escala pequeñas dentro de la misma perspectiva. Al aparecer techo, caras nuevas o separaciones en profundidad, una deformación CSS falsearía el ascenso.

Para un vuelo continuo comparar una secuencia corta muestreada desde un recorrido real, vídeo con búsqueda y reversa medidos o GLB diferido. Interpolar posición y objetivo con arranque y salida suaves, recalcular la base ortonormal con vertical mundial, proyectar el anclaje y los contactos en cada muestra. Usar posiciones de imagen continuas y registrar tiempos y UV. Probar paradas intermedias, inversión y salto rápido. Si se ven dobles contornos, saltos de paralaje o retraso al buscar, conservar el corte por continuidad. Decidir en Fase 3 con coste completo. El respaldo muestra el mismo automóvil y después el mapa de ejemplo. La posición no pide GPS.

## 2. Maestro y derivado opcional

### 2.1. Fuente de autoría (`.blend` maestro)

```text
automobile_b                       (vacío raíz, en el origen)
├── body
│   ├── body_shell                 carrocería, panel único con cortes de puertas
│   ├── body_trim                  plásticos técnicos: parachoques inferiores, marcos
│   ├── body_mirror_left / body_mirror_right
│   └── body_details               manijas, alerón, limpiaparabrisas, placa sin texto
├── glass
│   ├── glass_windshield
│   ├── glass_side                 ventanas laterales y luneta
│   └── glass_lamp_covers          tapas de faros y pilotos
├── wheels
│   ├── wheel_front_left_pivot     vacío en frontLeftWheelCenter (dirección)
│   │   └── wheel_front_left       rodadura con rin izquierdo
│   ├── wheel_front_right_pivot …  (lo mismo para las cuatro)
│   └── wheel_sources              referencias a tire, rim_left, rim_right y brake_disc
├── lighting
│   ├── light_running_left / light_running_right   mallas emisivas de la luz diurna
│   ├── light_head_left / light_head_right         proyectores
│   ├── light_tail_left / light_tail_right
│   └── light_dashboard                            pantalla del tablero
├── interior
│   ├── interior_dashboard
│   ├── interior_seats
│   └── interior_steering
└── anchors
    ├── optical_anchor             vacío, en opticalAnchor (izquierda, +X)
    └── hardpoint_*                vacíos de referencia, opcionales, fuera de la exportación
```

Colecciones aparte, **fuera** de `automobile_b`:

- `cameras`: `cam_01_desktop`, `cam_01_mobile`, `cam_02_start`, `cam_02_start_mobile_variant`, `cam_07_desktop`, `cam_07_mobile`.
- `environment`: suelo húmedo, iluminación y entorno.
- `render_helpers`: capturadores de sombra y planos de reflejo.

La jerarquía expresa parentesco, las colecciones organizan fuentes. Excluir prototipos de rueda y ayudantes del render y la exportación. Aplicar escala positiva unitaria a mallas. Conservar las transformaciones de nodos y pivotes. Usar un pivote de dirección Z y un hijo que rueda sobre X común. Para velocidad hacia −Y, ω apunta a +X porque ω × (0,0,−R) cancela la velocidad de avance. Si la base local derecha apunta hacia fuera, invertir el signo de giro local.

**Cinco aspas direccionales.** Girar una rueda 180° en Z expone la cara correcta pero invierte la relación del barrido con el avance. Para igual barrido físico, generar `rim_right` reflejando la forma izquierda en el plano central durante autoría, aplicar la transformación en vértices, invertir orden de caras y recalcular normales y tangentes con su signo tras UV. Verificar cara visible, sombreado y sentido en perfil de cada lado. Sin escala negativa en nodos exportados. Compartir el neumático si la banda es simétrica. Incluir freno en el cupo de rin o suprimirlo en LOD remoto.

### 2.2. Primitivas y llamadas

Si se autoriza GLB, fusionar por material compatible manteniendo pivotes y `optical_anchor`. El conjunto aporta pintura y plástico (2), cristal (1), luces blanca, cian y roja (3), interior (1). Son **7 envíos** solo si cada grupo cabe en una primitiva y una pasada. Adoptar tablero apagado integrado para 02. El vidrio transparente, sombras y materiales extra pueden añadir pasadas.

| Cuatro ruedas HQ | Ruedas | Total por pasada |
|---|---:|---:|
| Cuatro nodos comparten recursos, tres primitivas por rueda | 12 | 19 |
| Instanciación GPU con un solo rin, dos acabados y caucho | 3 | 10 |
| Instanciación GPU, un lote de caucho y dos acabados por cada lateral | 5 | 12 |
| Dos conjuntos completos por lateral que repiten el lote de caucho | 6 | 13 |

Objetivo ≤12 para el automóvil y ≤30 en escena. Las 10 requieren aceptar barrido distinto o reducir materiales. En móvil estudiar dos acabados en un material con atributos por vértice y rugosidad controlada, contabilizando atributo o shader extra. Verificar instanciación efectiva en el cargador y en el contador del renderer, por pasada y con sombras. [InstancedMesh de Three.js](https://threejs.org/docs/pages/InstancedMesh.html) exige agrupar geometrías y materiales compatibles. Compartir accesores ahorra memoria aunque se emitan cuatro órdenes.

## 3. Presupuesto geométrico

**Revisión del 2026-12-22, decidida por el propietario.** El maestro no tiene tope rígido. En la arquitectura híbrida el celular recibe imágenes, así que los triángulos del maestro solo afectan a la estación de autoría.

| Modelo | Triángulos orientativos |
|---|---|
| Arcilla en desarrollo | Hasta 500 000 |
| Maestro cinematográfico | 500 000–1 500 000 |
| Alta definición, si se justifica | Hasta 3 000 000 |
| GLB interactivo móvil, si se aprueba | 20 000–60 000, por medir en G |

Son objetivos sujetos a rendimiento, memoria y calidad visual. Se mantiene la eficiencia: densidad donde cambia la silueta, el reflejo o un borde visible, y mallas abiertas en caras ocultas. Prueba con v018 en la toma 01 de escritorio, 40 muestras, RTX 5050 con OptiX, subiendo solo la subdivisión de la piel:

| Triángulos | Evaluar geometría | Render | Pico de VRAM en uso |
|---:|---:|---:|---:|
| 278 954 | 1,5 s | 8,2 s | 1972 MiB |
| 592 272 | 4,9 s | 11,5 s | 1994 MiB |
| 1 824 782 | 17,5 s | 24,3 s | 2062 MiB |

El pico incluye unos 1110 MiB de otros programas. Es arcilla sin texturas, vidrio ni volumen, que E deberá medir aparte.

La columna Maestro de la tabla siguiente era una propuesta de C y queda como antecedente. Las columnas web son estimaciones previas al rango de 20 000–60 000.

Contar mallas trianguladas tras modificadores, subdivisión al nivel real de render y multiplicidad visible. Las cantidades incluyen las cuatro ruedas.

| Componente | Maestro (Cycles), histórico | HQ (web) | Móvil | Distancia |
|---|---|---|---|---|
| Carrocería | 120 000 | 14 000 | 6 500 | 2 400 |
| Neumáticos (4×) | 32 000 (4 × 8 000) | 4 000 (4 × 1 000) | 1 600 (4 × 400) | 1 000 (4 × 250, con rin en textura) |
| Rines (4×) | 48 000 (4 × 12 000) | 6 000 (4 × 1 500) | 2 400 (4 × 600) | 0 |
| Luces (faros y pilotos) | 30 000 | 3 500 | 1 600 | 400 |
| Cristales | 8 000 | 1 200 | 600 | 200 |
| Espejos (2×) | 8 000 (2 × 4 000) | 1 000 (2 × 500) | 400 (2 × 200) | 120 (2 × 60) |
| Interior | 24 000 | 2 500 | 800 | 0 |
| Detalles | 10 000 | 1 800 | 500 | 0 |
| **Total** | **280 000** | **34 000** | **14 400** | **4 120** |
| Rango pedido | 150 000–350 000 | 25 000–40 000 | 10 000–18 000 | 3 000–6 000 |
| Únicos con un rin común | 220 000 | 26 500 | 11 400 | 3 370 |
| Únicos con rin por lateral | 232 000 | 28 000 | 12 000 | 3 370 |

Se conservan sumas y distribución como topes de diseño. Únicos = evaluados − 3 neumáticos − 2 rines individuales para dos laterales. Distancia presupone rueda genérica con rin integrado sin dirección legible. Si requiere dos mallas sumar 250 únicos. Sin instancias de datos se llega al total evaluado. Priorizar corona, nervios del capó, redondez de neumáticos y borde óptico. Transferir cuota desde frenos ocultos, reversos e interior antes de facetar los reflejos. Comprobar costuras y normales a contraluz. Solo generar LOD si se aprueba el GLB. Probar distancia por debajo del 15 % de ancho visible, con histéresis y comparación del salto.

**Búferes.** Hipótesis de 0,6–0,8 vértices por triángulo único. Contar el índice final después de dividir UV, normales duras, tangentes y límites de material. En float32, 12 + 12 + 8 + 16 = 48 B. Ejemplo alineado con [KHR_mesh_quantization](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_mesh_quantization/README.md) de 8 B de posición int16 con relleno, 4 de normal int8 normalizada con relleno, 4 de UV uint16 y 4 de tangente int8 normalizada. Total 20 B. Verificar escala de decodificación, renormalización y precisión en aristas. Omitir tangentes sin normales mapeadas cuando proceda. Índices uint16, 6 B por triángulo si cada primitiva cabe, 12 B con uint32. Alinear vistas y sumar relleno final, matrices de instancias y atributos extra por separado.

| LOD | Vértices | MiB con 48 B + índices | MiB con 20 B + índices | MiB con 20 B y 1,2 vértices/triángulo |
|---|---:|---:|---:|---:|
| HQ | 16 800–22 400 | 0,929–1,186 | 0,481–0,588 | 0,801 |
| Móvil | 7200–9600 | 0,398–0,508 | 0,206–0,252 | 0,343 |
| Distancia | 2022–2696 | 0,112–0,143 | 0,058–0,071 | 0,096 |

Objetivos de búfer GPU 0,6 / 0,3 MiB en HQ / móvil. El caso de estrés excede ambos. Medir formato residente del cargador, duplicación CPU y GPU y memoria temporal por separado.

## 4. Materiales

En E, Principled BSDF para Cycles. Tabla de arranque, sin medición fotométrica. Colores codificados en sRGB, factores en lineal. Por canal c = byte/255, usar c/12,92 si c ≤ 0,04045 y ((c+0,055)/1,055)^2,4 en otro caso. Valores presentados redondeados. IOR inicial 1,5 para dieléctricos y capa de barniz, comprobar contra entorno. En metal puro domina la respuesta conductora. Sin emisión, transmisión, normal adicional o barniz salvo indicación. Alfa 1 por defecto.

| Material | Base Color sRGB → lineal | Metallic | Roughness | Emission (color · fuerza) | Normal | Coat (peso · rugosidad) | Alpha | Transmission |
|---|---|---|---|---|---|---|---|---|
| `mat_body_graphite_blue` | `#1C2633` → (0,012, 0,019, 0,033) | 0,60 | 0,38 | — | Cycles: ruido de escama a escala 0,2 mm, fuerza 0,05. glTF: ninguno | 0,6 · 0,22 | 1 | 0 |
| `mat_glass_smoked` | `#0B0F14` → (0,003, 0,005, 0,007) | 0 | 0,04 | — | — | 0 | Cycles 1 · glTF 0,72 (BLEND) | Cycles 1,0 (IOR 1,5) · glTF 0 |
| `mat_tire_rubber` | `#141516` → (0,007, 0,0075, 0,008) | 0 | 0,85 | — | Flanco (opcional): 512 px Cycles · 256 px glTF | 0 | 1 | 0 |
| `mat_rim_graphite` | `#2B3036` → (0,024, 0,030, 0,037) | 1,0 | 0,35 | — | — | 0 | 1 | 0 |
| `mat_rim_machined` | `#B4B9BF` → (0,456, 0,485, 0,521) | 1,0 | 0,22 | — | — | 0 | 1 | 0 |
| `mat_technical_plastic` | `#17191C` → (0,009, 0,010, 0,012) | 0 | 0,60 | — | Grano opcional de 256 px | 0 | 1 | 0 |
| `mat_interior_dark` | `#0E1012` → (0,004, 0,005, 0,006) | 0 | 0,70 | — | — | 0 | 1 | 0 |
| `mat_led_white` | `#E6EAEE` → (0,791, 0,823, 0,855) | 0 | 0,30 | `#EEF5FF` (0,855, 0,913, 1,0) · apagado 0, encendido 10–25 | — | 0 | 1 | 0 |
| `mat_emission_cyan` | `#0B2A33` → (0,003, 0,023, 0,033) | 0 | 0,30 | `#22D3EE` (0,016, 0,651, 0,855) · apagado 0, intento 1–3, encendido 8–15 | — | 0 | 1 | 0 |
| `mat_emission_red` | `#3A0A0C` → (0,042, 0,003, 0,004) | 0 | 0,35 | `#FF2B2B` (1,0, 0,024, 0,024) · apagado 0, encendido 4–10 | — | 0 | 1 | 0 |

- **Pintura.** Conservar #1C2633, lineal (0,01161, 0,01938, 0,03310). Valor oscuro con margen de color reducido. Usar fuente grande rasante a lo largo del hombro, relleno neutro suficiente para mostrar capó y arco, borde cian del lado cercano y violeta más débil detrás. Comparar con fondo y suelo en gris y color a exposición fija. Evitar dos bandas de neón simétricas. Evaluar la rugosidad antes que el albedo si el coche desaparece. Probar una variable cada vez, rugosidad 0,32/0,38/0,44, barniz y escama con y sin ruido. Vigilar plasticidad, destellos y aliasing. Metallic 0,60 es una aproximación artística a la pintura multicapa.
- **Cristal.** En Cycles ensayar espesor, absorción y reflejos con tablero apagado y encendido. Una base tan oscura puede ocultarlo. En glTF comparar BLEND 0,72 sin transmisión frente a vidrio opaco con reflejo horneado. Probar caras lejanas, orden de dibujo y tapas. El orden por objeto no garantiza orden de triángulos. Integrar tapas y emisores para evitar que una cubierta opaca los tape.
- **Rines y entorno.** Anisotropía de mecanizado 0,5 solo en autoría, independiente de la normal. Asegurar que flanco, plástico e interior se distingan sin negros recortados. En web empezar con factores, opcionalmente dos mapas de normal de 256². Techo de estudio 1024² por textura. Probar `KHR_materials_clearcoat` en HQ, omitir en móvil y comparar rugosidad 0,32 sin prometer equivalencia.
- **Luz.** Separar diurna, proyector, tablero y pilotos en autoría. Asignar blanco al proyector y tablero, cian al acento óptico y rojo a pilotos. Controlar intensidad del tablero aparte. En glTF usar `emissiveFactor` lineal y evaluar `KHR_materials_emissive_strength` solo si hace falta. No trasladar multiplicadores de Cycles al navegador. Texturas de color y emisión sRGB, máscaras y normales como datos. Evitar doble conversión.

## 5. Pases y reconstrucción de estados

Autoría externa en EXR multicapa lineal de media precisión, cámara y exposición bloqueadas. Conservar combinado, grupos de luz, identificadores y referencias completas apagada, intento, tablero y encendida. Resolver iluminación indirecta, oclusión y reflejos antes de una única transformación AgX hacia la salida sRGB por estado. Verificar el aspecto y la configuración de color en E.

| Pase lógico | Tratamiento en entrega |
|---|---|
| `car_base_off` | Placa opaca completa por cámara con calle, entorno, carro y suelo. Compartir con el instante inicial de 02. Otra cámara en 07 exige otra placa |
| `contact_shadow`, `wet_ground_reflection` | Integrar una vez en la placa. Solo separar en autoría si se recompone el suelo de 02 con perspectiva correcta |
| `dashboard` | Control temporal propio antes de los faros en 07. Admitir recorte de sustitución si cambia una zona pequeña |
| `running_lights`, `headlights`, `light_reflection` | Agrupar en cada estado sincronizado. Incluir el intento débil de 01 y el encendido sostenido de 07, cada uno con su rebote de luz |
| `taillights` | Integrar en el estado si aportan señal directa o indirecta. Omitir descarga independiente si no se distinguen |
| `occlusion_mask` | Solo si pasan partículas por detrás. Alfa explícito, media resolución inicial, revisar bordes |
| `optical_mask` | Mantener en autoría. En web generar halo local desde la UV o integrar en el estado, sin duplicar la contribución |

Preferir reemplazo opaco de la región modificada y opacidad normal aislada. Conservar píxeles del fondo en el borde y ampliar la caja hasta cubrir todo el cambio. Si varias regiones se cruzan, componer el estado acumulado o usar placa completa. Probar el fundido intermedio contra una toma de intensidad parcial. Exportar alfa recto cuando haga falta transparencia, desasociar con cuidado antes de transformar color y extender RGB al borde para filtrar. Comprobar sobre claros y oscuros después de decodificar. Una máscara de luminancia requiere selección explícita de luminancia. Una imagen gris opaca usada por alfa revela todo.

`plus-lighter` puede saturar y pierde diferencias negativas. `screen` depende del fondo y aclara de otra forma. `multiply` vuelve a oscurecer sombras ya horneadas. Reservarlos para ensayos aislados sobre un fondo conocido. Sumar componentes tras AgX no reproduce iluminación lineal. Evitar que la mezcla alcance el HTML.

**Prueba E → F → G.** Comparar `car_full_on_reference` y estados intermedios con captura del navegador al mismo tamaño físico, recorte, fondo y gestión de color, sin texto ni partículas. Registrar también una versión sin compresión. Convertir sRGB a RGB lineal, XYZ D65 y Lab D65, calcular CIEDE2000 (factores 1) por píxel registrado. Informar mediana, p95 y máximo por región fija de carrocería, óptica, tablero, halo, suelo y borde de recorte. Proponer p95 < 3 en cada región no saturada. Informar aparte, sin borrar del informe, píxeles con algún canal ≥250/255 en cualquiera de las imágenes. Comparar área saturada, centroide, pérdida de detalle y luminancia antes del mapeo en el EXR. Revisar franjas de dos píxeles, halos y cambios temporales visualmente al 100 % y ampliados. Si falla, aislar color, recorte y códec por etapas y volver a composición horneada si persiste. El umbral es una propuesta perceptiva pendiente.

## 6. Compresión y coste completo

Comparar AVIF y WebP a igual calidad visual y resolución. Medir bytes de red, solicitudes, tiempo a primera imagen, decodificación, memoria y energía con caché fría y caliente. Ensayar gradientes nocturnos, banda cian fina, transparencia y submuestreo 4:4:4 frente a 4:2:0. El submuestreo puede degradar color fino y no impide bandas. Considerar formato sin pérdida en máscaras si ahorra errores de borde. Una sola elección por familia, densidad y códec con `picture` y tamaños coherentes con el recorte. No iniciar precargas simultáneas de formatos alternativos.

Si procede GLB, comparar binario base, cuantización y Meshopt, luego Draco solo si compensa. Medir la suma de librería, cargador, decodificador JS/WASM, inicialización y compilación, worker, modelo comprimido por HTTP, entorno, texturas, subida GPU y primer fotograma útil. Comprobar UV, nodos vacíos, tangentes y materiales tras reimportar. Dos mapas RGBA8 de 256² son 0,5 MiB o ≈0,67 con mipmaps completos. Aplazar KTX2/Basis mientras su transcodificación no amortice arranque y mantenimiento. Reabrir con entorno grande o reutilización entre escenas. Presupuestar cubo y prefiltrado por separado. Un cubo de seis caras RGBA16F de 256² con mipmaps ronda 4 MiB él solo. Objetivos de texturas GPU 4 MiB móvil y 8 MiB HQ, reducir entorno si excede. Ninguna extensión es obligatoria.

## 7. Cámara y adaptación

El [JSON v3](../blueprints/automobile-B-cameras.json) enlaza seis poses a cuatro familias. La clave antigua `cam_02_start_mobileVariant` se normaliza a `cam_02_start_mobile_variant`. Identificar cada toma por cámara **y** familia. Los dos formatos adicionales reutilizan poses. Probar móvil en vertical W/H < 0,64 y tablet en el resto vertical. En horizontal probar compacta si H < 500 o W/H < 1,55 y escritorio en los demás. Son umbrales iniciales. Verificar límites vecinos, orientación, barra dinámica e insets reales. Si la geometría o el texto no caben, pasar a flujo normal.

| Familia | Maestro y núcleo | Focal | Sensor efectivo maestro mm | Shift maestro X / Y | FOV nominal H / V |
|---|---|---:|---|---|---|
| Escritorio | 2240 × 960, 21:9 y 16:9 | 50 | 47,25 × 20,25 | −0,114286 / 0,022857 | 50,58° / 22,90° |
| Móvil vertical | 828 × 1932, 9:21 y 9:19,5 | 35 | 17,5385 × 40,9231 | −0,011143 / 0,102143 | 28,13° / 60,62° |
| Tablet vertical | 1152 × 1536, 3:4 | 35 | 19,5 × 26 | 0 / 0,09 | 31,13° / 40,75° |
| Horizontal compacta | 1600 × 720, 20:9 y 16:9 | 50 | 57,5 × 25,875 | −0,12 / 0,004 | 59,80° / 29,01° |

Usar el valor calculado sin redondear. La compacta da margen vertical para barras y lateral para la pregunta sin apilarla en 320 px de alto. Tablet requiere menos cielo y más ancho útil. Cambiar `object-position` desplaza el recorte, sin reducir la silueta. Si ni desplazando cabe, cambiar la ventana del sensor antes de cambiar la perspectiva.

Con píxel cuadrado y sin alabeo, F = normalizar(objetivo − posición), R = normalizar(F × arriba), U = R × F. Para el vector al punto V y profundidad D = F·V, sensor W × H, eje ajustado S (ancho en horizontal, alto en vertical) y focal f, calcular

- u = 0,5 + (f R·V / D − shiftX S) / W
- v = 0,5 + (shiftY S − f U·V / D) / H
- Horizonte v = 0,5 + (shiftY S + f tan(inclinación)) / H
- FOV nominal = 2 atan(dimensión / 2f). El ángulo real entre bordes desplazados se calcula por separado en `shiftedSpanDeg`.

Al extender el núcleo se conserva el eje perpendicular y el desplazamiento físico. Usar [cálculo de plano de Blender](https://raw.githubusercontent.com/blender/blender/main/source/blender/blenkernel/intern/camera.cc) como referencia y contrastar en D. La [perspectiva básica de glTF](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#cameras) es simétrica. Exportar las extrínsecas con la conversión del diseño y conservar el desplazamiento en el manifiesto para reconstruir una proyección asimétrica en web. Comprobar puntos en esquinas y UV tras reimportar.

Para viewport w × h e imagen i × j, s = max(w/i,h/j). Aplicar (x,y) = ((w−is)px + uis, (h−js)py + vjs) con fracciones de `object-position`. En lateral intentar borde derecho al 94 %, en vertical centrar lateralmente la envolvente y situar la base al 77 % limitada por medidor y reserva de reflejo. Saturar fracciones entre 0 y 1. Si hay recortes de capas, registrar origen y tamaño en píxeles del maestro y aplicar la misma transformación. Recalcular al redimensionar, al resolver fuente o cambiar barras, sin leer el DOM en cada fotograma. En movimiento real proyectar el nodo en cada muestra. Resultados y limitaciones en la [revisión](./AUTOMOBILE-B-TECHNICAL-REVIEW.md).

## 8. Carga progresiva y memoria

Presupuestos de transferencia en KB decimales comprimidos, memoria en MiB. Objetivos LCP <2,5 s, CLS <0,1 e INP <200 ms. Probar p75 de campo cuando exista muestra y registrar perfiles de laboratorio por separado. Buscar 60 fps (16,7 ms) y 30 estables (33,3 ms) en limitados. Medir tiempos de cuadro, tareas largas, frames perdidos y calentamiento sostenido.

| Arranque frío | HTML y datos | CSS | JS total | Fuentes | Visuales 00 | 01 anticipada | Otros | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Objetivo | 30 | 40 | 250 | 80 | 160 | 90 | 30 | 680 |
| Techo global | | | | | | | | 800 |

Incluir runtime, hidratación, recursos compartidos, solicitudes especulativas y cualquier descarga temprana. El margen de 90 admite una vista previa, difícilmente una placa completa. Evitar duplicar esa transferencia si el campo y el HTML bastan. Con 430 KB comunes quedan 370 para una escena restaurada sin 00. Si supera, servir primero una placa esencial menor. Verificar en G e integración con cascada de red, bytes transferidos y tiempos de decodificación en dispositivo. Evitar desplazamiento reservando proporción y tipografía alternativa desde el HTML.

| Meta por escena 01 o 07 | Placa con entorno | Estados recortados en conjunto | Máscara | Auxiliares | Total |
|---|---:|---:|---:|---:|---:|
| Móvil | 280–400 | 45–150 | 5–20 | 10–30 | 340–600 |
| Escritorio | 340–500 | 60–180 | 5–25 | 10–35 | 415–740 |

Asignar compacta al límite móvil y tablet al de escritorio. Intervalo general 300–800 KB, sin obligación de agotar el mínimo. Conservar excedente para bordes complejos. No sumar un póster alternativo si sustituye toda la versión animada. Cargar exclusivamente la familia elegida. Decidir por proximidad **de progreso**, red y destino, ya que las escenas superpuestas pueden intersectar desde la carga inicial. Priorizar primera vista, después la siguiente, retirar trabajo obsoleto ante salto o giro. En 06 anticipar 07 solo si hay margen. Al restaurar scroll resolver la escena activa antes de precargar. Al saltar a 08 no recorrer descargas intermedias ni anunciar hitos omitidos. Liberar referencias y bucles sin prometer desalojo inmediato de la caché.

### 8.1. Ejemplo de residencia y pico

F = maestro RGBA8 (ancho × alto × 4 / 2²⁰). P = región de sustitución simultánea. D = F + P + F/4 por placa, región y máscara a media resolución lineal. Agrupar o limitar la suma de parches a P. Si la luz alcanza más suelo, medir de nuevo o sustituir la placa entera.

| Familia | P en px | F | D decodificado | D + F con vecina | Sostenido ilustrativo | Pico ilustrativo |
|---|---|---:|---:|---:|---:|---:|
| Móvil | 828 × 900 | 6,10 | 10,47 | 16,57 | 40,77 | 65,18 |
| Compacta | 960 × 480 | 4,39 | 7,25 | 11,65 | 28,78 | 46,36 |
| Tablet | 1152 × 768 | 6,75 | 11,81 | 18,56 | 45,56 | 72,56 |
| Escritorio | 1280 × 640 | 8,20 | 13,38 | 21,58 | 53,42 | 86,23 |

Hipótesis explícita de estrés. D de píxeles CPU + D de texturas GPU sin mipmaps + 2F de buffers de salida + F de composición + F/4 de canvas reducido = 2D + 3,25F. Añadir 4F por vecina decodificada y subida, superficie transitoria y temporal de decodificación. En 00/01 y 07/08 sustituir la vecina por el coste real del campo, en 06/07 contabilizar también canvas y captura de ciudad si coexisten. No mantener ambos motores a resolución completa. Secuenciar destinos si se supera el objetivo de imágenes de 24 MiB móvil o 32 MiB escritorio. Una segunda placa entera con tres maestros y máscara costaría 19,83 o 26,66 MiB solo en imágenes.

El navegador puede compartir, promover o copiar superficies distintas. El ejemplo excluye proceso, DOM, JS, audio, caches previas, GLB y memoria interna del códec más allá de F. Una superficie física de 390 × 844 a DPR 3 ya cuesta 11,30 MiB, y 1920 × 1080 a DPR 2 cuesta 31,64. Sustituir F por los tamaños reales de cada buffer al medir. Limitar canvas por área de píxeles y DPR efectivo ≤2, incluso menos si hace falta. El DPR del compositor no lo controla la página. Las texturas WebGL con mipmaps completos añaden aproximadamente un tercio. Para WebGL sumar profundidad, multisampling, destinos intermedios, entorno, buffers y copias de carga. Iniciar con 40/120 partículas y ≤6/8 superficies promovidas en móvil/escritorio. Cuatro flotantes por partícula serían 640/1920 B, aparte de motor, sprites y superficie. Medir con y sin mezcla, limitar sobrepintado y detener al ocultar o quedar en reposo.

## 9. Accesibilidad y niveles

- Esencial con movimiento reducido, ahorro de datos, fallo o presión de memoria. Póster por escena, narración HTML completa, estados reconocibles y lectura lineal sin vuelos. Descripción accesible de las acciones silenciosas. Sin JS, mantener salto, privacidad y navegación.
- Estándar con placas y regiones por estado. Foco visible, acciones ocultas fuera de tabulación, salto a la pregunta de 08, teclado y contraste del plan §13.1. El indicador deriva del hito de arranque, nunca del progreso de carga. No anticipar el 100 %. Revertir estado al volver sin repetir anuncios.
- Avanzado solo si el movimiento real se aprueba y el presupuesto se confirma en dispositivos. No inferir capacidad de datos ausentes ni del agente de usuario. Degradar ante pérdida de contexto, calentamiento o tiempos sostenidos fuera de presupuesto.
- En 08 aproximar densidad y color del campo al login. Terminar bucles al navegar. Enlaces directos a login y mapa, sin esperas ni decisiones de sesión. Probar salto, restauración, red lenta y regreso según §13.2 del plan.

## 10. Fuentes y recuperación

Raíz externa configurable aprobada. Usar `REPU_ASSETS_ROOT` solo para herramientas locales. Ejemplo de raíz expandida por el operador, `~/Projects/Repu-Assets/`. Sin rutas personales en código ni variable pública. Si falta o apunta al repositorio, detener la generación y explicar cómo configurarla. Dentro de esa raíz usar `landing/automobile/` con `blender/`, `renders/`, `materials/`, `validation/` (capturas, logs, comparaciones pesadas) y `exports/`. D.1 crea solo las ramas necesarias de maestro, renders y validación. Los respaldos independientes siguen pendientes de ejecución; el procedimiento para v020 está en §10.1.

En Git bajo `design/landing/automobile/` conservar referencias, planos, documentación, validadores y `scripts/`. La [galería](../previews/README.md) mantiene un único conjunto WebP con manifiesto para revisión. No importar sus imágenes en la aplicación. En G publicar solo derivados optimizados aprobados en `public/landing/automobile/`, con nombre como `automobile-b-07-headlights-mobile-v1.avif`. Cambiar versión al cambiar contenido. Sin LFS. Revisar en D si conviene una defensa adicional en Git. `*.blend[0-9]` ya incluye `*.blend1`. Si se necesitan sufijos de varias cifras, una sola regla `*.blend[0-9]*` los cubre, aunque acepta cualquier continuación tras el primer dígito.

1. Al cerrar cada hito congelar instantánea externa inmutable y registrar manifiesto ligero en Git cuando se autorice. Incluir versión y fecha, rutas relativas, localizador recuperable sin credenciales, tamaño, SHA-256 de fuentes y dependencias, licencias, revisión de scripts y de planos, variante, semilla, versión de Blender, color, ajuste del render y parámetros del codificador.
2. Mantener dos copias independientes adicionales, una fuera del equipo. Sincronización sola no constituye respaldo. Probar restauración en otra raíz y verificar hashes antes de abrir. Guardar también referencias visuales decisivas y logs de GPU.
3. En otro equipo autorizado recuperar instantánea, configurar la raíz, comprobar herramientas y política GPU de [AGENTS.md](../../../../AGENTS.md), ejecutar validaciones y regenerar con scripts de la revisión. Registrar el dispositivo real de cada render. Si cambian GPU o versiones comparar además visualmente y no exigir igualdad binaria ciega.
4. El manifiesto de salida vinculará `sourceVersion`, `file`, `bytes`, `sha256`, `scene`, `family`, `cameraId`, `layer`, `width`, `height`, `cropRect`, `opticalAnchorUV` y `renderDevice`. Comparar contra referencias antes de sustituir exportaciones. Evitar edición manual de derivados.

### 10.1. Respaldo del maestro aprobado v020 y sus evidencias

Procedimiento recomendado al cerrar D.4 (2026-12-23). Está documentado y no ejecutado: no se hicieron transferencias, no se instaló software, no cambia Git LFS y el maestro no se publica en GitHub. Lo ejecuta el propietario sobre un medio que controle.

**Qué respaldar.** Todo bajo `$REPU_ASSETS_ROOT/landing/automobile/` que sostiene la aprobación:

| Ruta relativa | Contenido |
|---|---|
| `blender/v020/automobile-b-clay-v020.blend` | Maestro aprobado, SHA-256 `7416db9263dd6846dd35ee6a5ebc7a53f86c94e1911e6c45177fa95ac45cef42` |
| `validation/v020/` | `production.json`, `geometry.json`, logs de construcción y validación |
| `renders/v020/` | PNG originales de las vistas de arcilla |
| `validation/cinematic/v020/take-01/` | Toma D.3 usada por la aceptación, con `study.json` |
| `validation/acceptance/v020/take-03/` y `take-05/` | Aceptación completa, automática y explícita |
| `validation/wheel-arches/`, `validation/wheel-size/`, `validation/comparisons/` | Evidencias de decisiones previas |

Las referencias de `design/landing/automobile/references/` y los scripts ya viven en Git; anotar el commit con `git rev-parse HEAD`.

Desde el 2027-01-01 el maestro vigente es v025. Respaldar también, con los mismos pasos, `blender/`, `validation/` y `renders/` de `v021`, `v022`, `v023`, `v024` y `v025`, además de `validation/hood-refinement/`, `validation/flank-refinement/`, `validation/bumper-refinement/`, `validation/fender-refinement/` y `validation/rear-fender-refinement/`.

**1. Inventario con huellas**, desde la raíz externa:

```bash
cd "$REPU_ASSETS_ROOT"
find landing/automobile/blender/v020 landing/automobile/validation/v020 landing/automobile/renders/v020 \
     landing/automobile/validation/cinematic/v020/take-01 landing/automobile/validation/acceptance/v020 \
     -type f -print0 | sort -z | xargs -0 sha256sum > "repu-automobile-v020-$(date +%F).sha256"
```

**2. Copia a un medio independiente** (disco externo montado por el propietario; el destino es un ejemplo):

```bash
dest=/run/media/$USER/BACKUP/Repu-Assets
rsync -a --checksum --relative ./landing/automobile/blender/v020 ./landing/automobile/validation/v020 \
      ./landing/automobile/renders/v020 ./landing/automobile/validation/cinematic/v020/take-01 \
      ./landing/automobile/validation/acceptance/v020 ./repu-automobile-v020-*.sha256 "$dest/"
```

Repetir en una segunda copia fuera del equipo. Sincronizar solo no basta: la copia debe ser de solo lectura o versionada, para que un borrado local no se propague.

**3. Restauración de prueba en otra raíz**, sin tocar la original:

```bash
restore=$(mktemp -d)
rsync -a "$dest/" "$restore/"
(cd "$restore" && sha256sum --check --strict repu-automobile-v020-*.sha256)
REPU_ASSETS_ROOT="$restore" python3 -B design/landing/automobile/scripts/studies/acceptance.py v020 --self-test
```

Abrir el maestro restaurado solo después de que todas las huellas coincidan. La aceptación completa (`acceptance.py v020`) vuelve a renderizar y confirma que el maestro restaurado reproduce la evidencia; registra el dispositivo real como cualquier otra toma.

**4. Registro.** Anotar fecha, medio, número de archivos, tamaño total y resultado de `sha256sum --check` en el manifiesto ligero del hito cuando el propietario lo autorice.
