# automobile-B — Diseño y contrato geométrico

**Contrato v3 · 22 de diciembre de 2026.** Rueda de 19″ elegida por el propietario y firma apoyada en el faro. El resto procede de 0.5.6-C.1. La dirección B está aprobada. La geometría es de trabajo para la futura prueba de arcilla. La [revisión técnica](./AUTOMOBILE-B-TECHNICAL-REVIEW.md) conserva evidencia, discrepancias y decisiones pendientes. Véanse también la [arquitectura](./AUTOMOBILE-B-ARCHITECTURE.md) y el [plan maestro](../../../../docs/PLAN-REDISEÑO_LANDING.md) §14.

## 1. Autoridad de los datos

- [Concepto](../references/automobile-B-concept.png) y [lámina](../references/automobile-B-views.png) del propietario. El primero dirige personalidad, reflejos y firma. La segunda orienta proporciones locales. Cada vista tiene escala propia.
- [Dimensiones](../blueprints/automobile-B-dimensions.json) v3. `workingSet` reúne entradas comunes. `variants[id]` reemplaza la antigua batalla única. Solo se elige `wheelbase`. Voladizo posterior, eje y punto medio son resultados comprobables. `referenceComparison` conserva observaciones históricas, excluidas del modelado.
- [Puntos](../blueprints/automobile-B-hardpoints.json) v3. Los 22 puntos se expresan en coordenadas del vehículo. Los dos centros posteriores muestran la variante de dibujo. Al elegir otra, resolver siempre su `ySource` antes de colocar ruedas, pivotes y pasos. Las luces dependen de este mismo archivo.
- [Plano](../blueprints/automobile-B-orthographic.svg) y [cámaras](../blueprints/automobile-B-cameras.json) v3. Toda modificación exige sincronizar las proyecciones y ejecutar los [validadores](../validation/README.md). No existe regeneración automática del plano.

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
| Color | Azul grafito oscuro satinado (§4 de la arquitectura). Se lee en penumbra por sus reflejos, no por su color. |
| Cristales | Ahumados y continuos, con el pilar B oscurecido y sin cromados. |
| Techo y cola | Alerón discreto que prolonga el techo. No sobresale de la silueta lateral. |
| Laterales | Línea de hombro continua del faro al piloto, una segunda línea baja que sube hacia atrás y pasos de rueda integrados, sin molduras añadidas. |
| Ruedas | Rines de cinco aspas, 19″, neumático 225/45 R19 (§4). Neumático visible, sin perfil bajo extremo. |
| Espejos y manijas | Espejos convencionales sobre la puerta. Manijas discretas, enrasadas o casi enrasadas. |
| Firma delantera | Luz diurna (DRL) escalonada: tramo exterior alto que baja en un escalón hacia el centro. Su punta interior es el anclaje óptico (§6). |
| Firma posterior | Pilotos horizontales que repiten el escalón del frente, para que delante y detrás se lean como una familia. |
| Interior | Solo lo que se ve desde fuera: tablero, volante y asientos como volúmenes oscuros. El tablero tiene un estado encendido (07). |

## 3. Base y precisión

Blender, metros, mano derecha, origen en el suelo y centro de largo y ancho sin espejos. Frente −Y, posterior +Y, arriba +Z. Mirando al frente, izquierda = arriba × frente = +X. Derecha = frente × arriba = −X. La configuración queda provisionalmente aceptada.

La matriz de filas `[[1,0,0],[0,0,1],[0,-1,0]]` rota −90° alrededor de X. Se obtiene (x,z,−y), con arriba +Y y frente +Z. Su transpuesta es su inversa y el determinante vale +1. Preserva longitud, producto vectorial, orden de caras, normales y simetría lateral. Rodadura alrededor de X y dirección alrededor de Z pasan a X e Y. Aplicar la conversión una sola vez en el exportador con +Y Up. Comparar coordenadas **mundiales** tras recuperar la jerarquía. En cámaras, transformar posición, objetivo y base mundial. Los ejes locales siguen siendo −Z de visión, +Y arriba y +X a la derecha de imagen.

Conservar los decimales de entrada y toda la precisión de cálculo. Las cifras de presentación se redondean solo al escribir etiquetas. Las tolerancias artísticas del JSON representan libertad para reconsiderar una estación en D. Nunca autorizan discrepancias entre copias, dimensiones derivadas o vistas. En puntos mixtos se bloquean los ejes derivados, por ejemplo la altura de la corona y el extremo longitudinal de cada parachoques.

## 4. Modelo común y comparación controlada

| Cota en m | Valor de trabajo | Naturaleza |
|---|---|---|
| Largo × ancho × alto | 4,18 × 1,80 × 1,46 | Caja para ambas pruebas |
| Voladizo delantero, vías delantera y trasera | 0,86 · 1,55 · 1,54 | Nominales |
| Rueda, ancho, rin | Ø0,685 · 0,225 · 19″ = 0,4826 | Nominales y conversión exacta |
| Radio de neumático y altura del centro | 0,3425 | Sin carga ni deflexión |
| Cara exterior delantera y posterior | 0,8875 · 0,8825 | Semivía + 0,1125 |
| Holgura lateral frente al semiancho máximo | 0,0125 · 0,0175 | Comprobar sección local y giro |
| Altura libre mínima | 0,15 | Bajo central. Labios delantero y trasero estimados a 0,180 y 0,215. Estribo a 0,190 |
| Abertura y relieve exterior | R0,3775 · R0,4325 | Propuesta estática. Coronas a 0,720 y 0,775 |
| Espejos | 1,93 total | Centros a ±0,87. Extremos a ±0,965. Validar contra planta, que sugiere más de 2,1 |

**225/45 R19.** El flanco teórico mide 0,225 × 0,45 = 0,10125. El diámetro comercial calculado es 0,4826 + 2 × 0,10125 = 0,6851. Modelar Ø0,685, con flanco radial de 0,1012. La diferencia de 0,1 mm de diámetro queda explícita. La cota de rin describe el asiento nominal. El reborde visible se evalúa después. Sustituye a 215/45 R18 (Ø0,650) del contrato v2.

| Configuración | Batalla | Voladizo trasero | Centro delantero XYZ | Centro trasero XYZ | Centro de batalla Y |
|---|---|---|---|---|---|
| `standardWheelbase` | 2,62 | 0,70 | ±0,775 / −1,23 / 0,3425 | ±0,770 / 1,39 / 0,3425 | 0,08 |
| `extendedWheelbase` | 2,68 | 0,64 | igual | ±0,770 / 1,45 / 0,3425 | 0,11 |

Usar un solo generador. Con L fijo, Y delantero = −L/2 + voladizo delantero. Y trasero = Y delantero + batalla. Voladizo trasero = L/2 − Y trasero. Cada arco se centra en su rueda. El límite anterior del arco posterior pasa de Y 1,0125 a 1,0725 y el posterior de 1,7675 a 1,8275. Quedan 322,5 o 262,5 mm hasta la cola, 267,5 o 207,5 mm hasta ella desde el relieve. Revisar paso interno, caja del piloto y parachoques. El desplazamiento aumenta el espacio junto a la puerta trasera. En la corta, el relieve se acerca 60 mm a la junta y puede cruzarla. Congelar pilares, junta de referencia, cristales, línea de hombro, faldón, luz y cámara durante la comparación. Recortar el faldón en función del hueco. Después de elegir, resolver la junta y la continuidad bajo luz rasante.

**Elegida `extendedWheelbase`, 2,68 m, por el propietario el 2026-12-22.** Conserva la puerta dibujada con 12,12 mm hasta el relieve. En la estándar la misma junta entra 28,86 mm en él, y evitarlo acorta la puerta 60 mm ([mediciones](../scripts/README.md#d2--piel-nueva--v019)). La estándar queda como referencia de control.

**Decisiones consolidadas al aprobar D.4 el 2026-12-23.**

| Decisión | Valor aprobado |
|---|---|
| Automóvil | B, maestro de arcilla `automobile-b-clay-v020.blend` |
| Configuración | `extendedWheelbase`: batalla 2.680 mm, largo 4.180 mm |
| Rueda | Rin de 19″, neumático 225/45 R19, diámetro exterior nominal 685 mm, holgura radial de 35 mm en el paso |
| Geometría y proporciones | Aprobadas |
| Cristales | Aprobada la corrección de normales de los ocho cristales de v020 |
| Cámaras y `optical_anchor` | Aprobados para esta etapa |

**Maestro vigente desde el 2027-01-01: v025.** Respecto a v020 solo cambian el capó y su encuentro con aletas y faros, según H2 de [E.2.1-A](AUTOMOBILE-B-HOOD-E2-1-A.md) (v021), las puertas y el estribo, según D2 de [E.2.1-B](AUTOMOBILE-B-FLANK-E2-1-B.md) (v022), el parachoques delantero, según P2 de [E.2.1-C.1](AUTOMOBILE-B-BUMPER-E2-1-C1.md) (v023), la aleta y el paso delanteros, según F2 de [E.2.1-C.2](AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md) (v024), y la aleta y el paso traseros, según R2 de [E.2.1-C.3](AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md) (v025). El resto de la tabla se mantiene.

La batalla estándar se conserva solo como referencia histórica y de control. No vuelve a generarse para producción.

La larga era la primera candidata por la postura de la lámina. Ambas conservan el perímetro y el punto óptico. Cambia la posición de la rueda en el encuadre y la masa que se percibe detrás.

## 5. Lectura del plano

Cuatro proyecciones reconstruidas a mano a partir de la lámina y las cotas. Se retiró el trazado automático. Contorno continuo para la envolvente de trabajo, gris azulado para el vidrio estimado, discontinuo para juntas y neumáticos ocultos. Las líneas interiores, pilares, tomas, manijas, espesor del alerón y aristas son guías artísticas. Los trazos se miden por su eje. La lámina principal muestra `extendedWheelbase`. El recuadro compara la posición de las aperturas con la cola fija.

| Vista | Coordenadas SVG de un punto (x,y,z) en m |
|---|---|
| Perfil izquierdo | (5490 + 1000y, 2900 − 1000z) |
| Planta | (5490 + 1000y, 5150 + 1000x) |
| Frente | (1500 + 1000x, 2900 − 1000z) |
| Posterior | (9480 − 1000x, 2900 − 1000z) |

El capó avanza 1,01 m en proyección entre Y −1,97 y −0,96. El parabrisas central sube 0,38 en 0,77 m, cuerda a 26,3° respecto a la horizontal. La curvatura real y el espesor del pilar A afectan esa lectura. Mantener la corona en (0, 0,34, 1,46) y la punta del alerón en (0, 1,57, 1,37). Probar la caída hasta el portón en tres cuartos trasero. El canto del alerón debe seguir siendo fino.

Aperturas estimadas en `glassGuides`. Parabrisas de ancho 1,40 abajo y 1,04 arriba. Luneta de 1,34 a 1,04 con 0,31 de altura proyectada. Ventanas de puertas inscritas en 1,025 × 0,355 y 0,995 × 0,325. Pilar B oscuro con 80 mm entre límites de cajas y cintura a 1,05–1,11. El pilar C debe retener suficiente superficie pintada para conectar hombro y techo. No extruir cajas de vidrio. Revisar en sección el espesor del techo, juntas, alineación de espejos y el tablero en (0, −0,70, 0,95). Volante a +X y asientos como masas oscuras. Confirmar que el cuadro se distingue al activarlo.

## 6. Conexión óptica

`runningLight.startPoint` apunta a `leftRunningLightInnerTip`. El único vacío funcional `optical_anchor` se coloca allí. `opticalAnchor` registra esa igualdad. La polilínea continúa por los otros tres puntos XYZ de la firma. X y Z fijan el dibujo angular de frente. Y es la cara de la tira sobre una superficie paralela a la piel que pasa por el anclaje, y entre puntos la tira sigue esa superficie. En v3 los tres puntos se mueven en Y −4,9, −1,2 y −8,3 mm. El anclaje no cambia. `rearLight` sigue la misma regla y sus cuatro puntos se mueven en Y −2,5, +1,0, −0,3 y +8,7 mm. El escalón se lee bajo el capó, con tramo exterior más alto. Reflejar X para la firma opuesta y los pilotos. Solo la izquierda recibe partículas. No copiar los dos destellos funcionalmente.

Posición exacta de trabajo (0,42, −1,97, 0,72) → (0,42, 0,72, 1,97) en glTF. En D comprobar profundidad de la lente, línea de visión, llegada sobre pavimento y posible oclusión por el borde del faro. Una UV interior al cuadro no demuestra visibilidad. En 01 la conexión falla y en 07 se sostiene. La [arquitectura](./AUTOMOBILE-B-ARCHITECTURE.md) §7 define las cámaras.

## 7. Nombres

Identificadores en inglés, documentación y mensajes en español. Mantener `automobile-B` en los nombres existentes. Nuevos recursos y carpetas en kebab-case, documentos especializados en UPPER-KEBAB-CASE.md, objetos, colecciones, materiales, cámaras y pases en snake_case, propiedades JSON en camelCase. La B artística es independiente de las configuraciones geométricas.
