# automobile-B — Revisión técnica independiente 0.5.6-C.1

**21 de diciembre de 2026 · READY WITH CONDITIONS.** Los datos permiten preparar la comparación de volúmenes. El propietario aún debe resolver formato y almacenamiento y autorizar D por separado. Sin Blender, imágenes 3D, GLB, cambios de producto ni mediciones en navegador. Los resultados geométricos son verificables ahora. El juicio sobre postura, material y rendimiento se reserva a las pruebas correspondientes.

## 1. Alcance y procedencia

Rama `echava`, origen `tebanv/Repu`, HEAD y referencia `3c4e636cfad1617f5a075db2424819ad6112233b`. Sin commits intermedios ni cambios locales de partida. Las líneas históricas se refieren a ese commit. Los originales se leyeron y se inspeccionaron visualmente. Se rasterizó el SVG anterior y el revisado con librsvg en una carpeta temporal privada.

| Referencia | Dimensiones | SHA-256 antes y después, idéntico |
|---|---|---|
| [Concepto](../references/automobile-B-concept.png) | 1536 × 1024 | `cbabe40ebef5baba7f001e1790246e9a90d3bc79bd380b21ec9d61665ee09846` |
| [Vistas](../references/automobile-B-views.png) | 1122 × 1402 | `ee1fa527989c8474c3cc49897bf8d80f1d03cb2748468adfb86d3fcd0ecc4f57` |

## 2. Matriz de hallazgos

Los destinos son [dimensiones](../blueprints/automobile-B-dimensions.json), [puntos](../blueprints/automobile-B-hardpoints.json), [SVG](../blueprints/automobile-B-orthographic.svg), [cámaras](../blueprints/automobile-B-cameras.json), [diseño](./AUTOMOBILE-B-DESIGN.md) y [arquitectura](./AUTOMOBILE-B-ARCHITECTURE.md). En cada impacto se indica en orden modelado, lectura visual y web. No se identificó un defecto Critical que obligue a abandonar la base. High habría condicionado la construcción o roto la continuidad.

| ID · gravedad · origen y tipo | Evidencia anterior y causa probable | Impacto en modelo / imagen / web | Corrección o expectativa y estado |
|---|---|---|---|
| G1 · High · comunicado, confirmado · inconsistencia | Puntos delanteros ±0,78 frente a vía de 1,55. Redondeo a cm. El SVG ya usaba 725 y 2275 | Pivotes desplazados / postura y márgenes / registro de ruedas | ±0,775 exactos. Vía y huellas comprobadas. Corregido |
| G2 · High · comunicado, confirmado · trazado | SVG anterior 230 y 298. Mínimos 29,09 y 28,99 mm. Probable mezcla con neumáticos, sin evidencia del algoritmo original | Bajos imposibles / carro pegado al suelo / sombra y recorte falsos | Reconstrucción separada. Bajo a 150 mm, labios a 180 y 215. Corregido en plano |
| G3 · High · comunicado, confirmado · registro | SVG lateral, punta a (3529,6, 2197,7) y marcador a (3520, 2180). Se trazó aparte | Destino físico ambiguo / impulso desviado / deriva de partículas | Un punto y una polilínea XYZ para tres vistas. Corregido. Oclusión pendiente |
| G4 · Medium · adicional · aritmética | Dimensiones antiguas, rin 0,457, flanco 0,096, Ø0,651 y nota 0,652. Mezcla comercial y nominal | Radio ambiguo / flanco y apoyo / silueta variable | Rin 0,4572. Teórico 0,6507. Modelo 0,650. Corregido |
| G5 · High · adicional · geometría | Ancho de planta ≈1827,13 mm y cara frontal ≈1824,99 frente a 1800. Perfil sobrepasa punta y planta incluye salientes | Estaciones incompatibles / ondulaciones / cajas erróneas | Envolventes acotadas, pasos circulares y simetría. Corregido |
| G6 · Medium · adicional · interpretación | R428 con hueco de 103 mm por tomar 125 px de relieve como abertura | Guardabarros alto / rueda pequeña / se pierde postura a escala móvil | R360 de abertura y R415 de relieve. Propuesta de 35 mm de luz, validar en D |
| G7 · Medium · comunicado · hipótesis artística | Perfil más alto, rueda mayor y cola menor que la normalización. Vistas de distinta escala | Batalla y junta / cola larga / rueda posterior se desplaza | Riesgo confirmado en proporciones, exceso estético sin resolver. Dos configuraciones, elegir tras D |
| G8 · Low · comunicado, descartado · ejes | Frente −Y, arriba +Z. El producto arriba × frente da +X | Un reflejo invertiría caras / cambiaría lado / error en exportación | Conservar base, determinante +1 y una conversión. Verificar GLB en G si existe |
| C1 · High · comunicado · semántica | En 1440 × 900 la reserva invade y existe ancho potencial. Dos predicados sin rectángulo final | Encuadre ambiguo / texto sobre el capó / saltos entre anchos | Se descarta contradicción lógica estricta. Separar reserva, propuesta, espacio y ajuste. Corregido en simulación |
| C2 · High · adicional · composición | 13 tamaños originales, tablet sin ventana y ruedas evaluadas por centros. Envolvente móvil de 07 a 0,32 px del borde en 320 × 568 | Silueta incompleta / rueda al borde / choque con controles | Cuatro familias y cilindros completos. Base corregida, estrés 568 × 320 requiere flujo normal |
| C3 · High · adicional · continuidad | La primera pose elevada ya separaba la cámara de 01 casi un metro en altura. glTF básico tampoco conserva shift | Trayectoria discontinua / salto de escala / anclaje desplazado | Heredar 01 al inicio, conservar desplazamiento fuera del GLB. Validación D/F y Fase 3 |
| C4 · Low · adicional · precisión | `cam_01_desktop` declaraba 8,01 m, distancia real 8,00374. 07 cambiaba azimut pese al resumen de ángulo fijo | Configuración divergente / horizonte variable / píxeles inestables | Derivar desde poses y sensor, comparar testigos. Corregido |
| A1 · High · adicional · presupuesto | Arquitectura anterior §2.2. Diez envíos presuponían una sola rueda y lotes reales | Rin direccional / barrido asimétrico / 19 envíos con nodos simples | Dos rines y lotes separados, prever 12 con instanciación. Medir en G si procede |
| A2 · Medium · adicional · memoria | Búferes omitían segundo rin y sensibilidad a costuras. Tamaños de archivo usados como indicio de coste | Mayor duplicación / riesgo de facetas / exceder GPU | Presupuesto revisado §3. Medir índices y atributos finales |
| A3 · High · adicional · composición | Sombra descrita con y sin alfa, suelo potencialmente doble y suma tras AgX con negativos recortados | Pases ambiguos / halos y negro aplastado / dependencia de mezcla CSS | Estados acumulados, una placa, comparación por regiones §5. Pendiente E–G |
| A4 · High · adicional · estimación | Totales RGBA correctos para diez imágenes, excluían fondo y vecina. Precarga por intersección de planos sticky | Derivados excesivos / tirones / presión de memoria y LCP | Arranque objetivo 680 KB, picos y límites por estado §8. Pendiente en dispositivos |
| A5 · Medium · adicional · hipótesis | Selección obligatoria de códec y tasas sin archivos reales. Tamaño de decodificador aislado | Trabajo prematuro / bandas / coste de inicio | Comparar coste completo en G. GLB opcional |
| A6 · Medium · adicional · material | Vidrio oscuro con transmisión y base de pintura próxima al fondo. Visibilidad asumida sin luz | Reajuste de shader / tablero oculto / lectura desigual | Mantener paleta. Ensayar luz rasante, IOR y vidrio §4 en E |
| A7 · Improvement · adicional · recuperación | Fuentes pesadas propuestas dentro y fuera de Git. Reglas de respaldo redundantes | Versiones dispersas / variantes irrepetibles / caché obsoleta | Arquitectura §10. Raíz externa y restauración propuestas, sin configurar |
| D1 · Low · adicional · estado | [ROADMAP §4.1](../../../../docs/ROADMAP.md#41-landing-pública--antes-de-publicarla), línea 79, dice que ninguna subfase comenzó. Registro anterior a C | Inicio duplicado / referencia obsoleta / planificación errónea | Fuera de alcance, queda pendiente sincronizar. Rige el [plan §18](../../../../docs/PLAN-REDISEÑO_LANDING.md#18-cómo-retomar-el-plan) |

## 3. Comprobación visual y dimensional

En la lámina, al umbralizar la media RGB por debajo de 170 y 205, el perfil ocupa aproximadamente x 58–1068 e y 39–432 px. Los bujes se leen cerca de 278 y 940. La planta abarca aproximadamente 989 px de largo. Las imprecisiones de borde de unos píxeles impiden convertir estos datos en cotas. Para comparar con C se conservan intervalos históricos de 1009 × 395, batalla de 662 y diámetro de 190 px.

| Relación | Lámina aproximada | Estándar | Extendida |
|---|---:|---:|---:|
| Largo / alto | 2,55–2,57 | 2,863 | 2,863 |
| Batalla / largo | 65,6 % | 62,68 % | 64,11 % |
| Voladizo delantero / largo | 21,7 % | 20,57 % | 20,57 % |
| Voladizo posterior / largo | 12,7 % | 16,75 % | 15,31 % |
| Rueda / largo | 18,83 % | 15,55 % | 15,55 % |
| Rueda / alto | 48,10 % | 44,52 % | 44,52 % |

A largo fijo el perfil implicaría Ø0,787 m, a alto fijo Ø0,702. No se sostiene una medida única de 0,75 m ni una inferencia de rin de 21″. El borde visible del rin parece de 155–160 px frente a 190 de goma, más dominante que el asiento nominal de 457,2/650 = 70,34 %. El concepto también enfatiza la cara mecanizada. Comparar la lectura del reborde, sin aumentar rin y neumático a la vez. El producto de las relaciones históricas de planta y frente da (990/418) × (449/372) ≈2,859, compatible con conservar la caja, sin demostrarla.

En la columna x≈277 el relieve aparece hacia y≈215, el hueco oscuro hacia 234 y la goma cerca de 244. Frente al buje a 338, son radios distintos. La transición entre sombra y neumático es incierta. Un intervalo visual de unos 10 px a escala local de 325/95 mm por px sugiere probar 35 mm. La nueva lámina separa abertura, volumen y caucho. Se mantiene el carácter bajo, la entrada trapezoidal, el puente óptico, la cintura ascendente y el quiebre de luz. La silueta sigue siendo más tendida y el pilar C debe sostener el peso visual de la cola. El concepto en perspectiva sirve para evaluar tensión, reflejos y lectura de los cinco radios, sin extraer una distancia focal de la imagen.

**Extremos históricos.** Una unidad SVG equivale a un mm. Solo había transformaciones de texto. Se evaluaron extremos de cada cúbica en t = 0, 1 y raíces reales interiores de la derivada por eje. En frente y posterior las ordenadas de inicio 2868,6 y 2868,7 no eran máximas. Los máximos fueron 2870,911 y 2871,011 con suelo a 2900. En el perfil, X mínima 3396,810 frente a 3400, techo a 1439,85 y cota de bajos sin pieza que la materializara. Las alturas de frente y cola tampoco llegaban al techo común. En planta la base central del parabrisas era 4425,2 frente a 4530, diferencia de 104,8 mm incluso tras el registro declarado.

**Plano revisado.** La planta pasa de 184 cúbicas de perímetro a cuatro y dos rectas. Cada vista transversal sustituye 85 cúbicas por una envolvente común simétrica y piezas inferiores distintas. En perfil se alinean tangentes en morro, capó, arranque del parabrisas y corona, con aristas deliberadas en alerón, labios y arranque del faldón. Sin garantía de continuidad de curvatura de superficies. Se inspeccionó la rasterización revisada y se ajustaron pilotos, esquinas de planta y cotas del recuadro de variantes. El plano vectorial indica estaciones para modelar. La transición 3D entre ellas aún requiere secciones y revisión de reflejos.

**Anclaje.** La distancia lateral errónea era √(9,6² + 17,7²) = 20,136 mm. Tanto el inicio interior como el marcador se proyectan ahora en (3520,2180), (1920,2180) y (3520,5570) en perfil, frente y planta. La propia punta alimenta las tres representaciones. El extremo exterior también se reconocía en diferentes estaciones del perfil y de la planta. Se unificó la trayectoria completa. Comprobar en D que el puente y la lente dejan expuesto el extremo.

## 4. Proyección y composición

Poses originales recalculadas desde posición y objetivo, sin reutilizar los resultados almacenados. Azimut positivo desde −Y hacia +X. Profundidad sobre el eje óptico. El [contrato de cámara](./AUTOMOBILE-B-ARCHITECTURE.md) §7 recoge sensor, ajuste, campos y transformación a pantalla. Los valores de esta sección están redondeados para lectura.

| Cámara | Distancia m | Azimut ° | Inclinación ° | Profundidad m | Horizonte v del maestro principal |
|---|---:|---:|---:|---:|---:|
| `cam_01_desktop` | 8,0037 | 35,996 | −2,363 | 6,6821 | 0,4514 |
| `cam_01_mobile` | 7,0095 | 26,016 | −3,108 | 5,6346 | 0,5557 |
| `cam_02_start` | 8,9177 | 35,984 | −9,358 | 7,5726 | 0,1464 |
| `cam_02_start_mobile_variant` | 7,9427 | 26,007 | −10,886 | 6,5448 | 0,4377 |
| `cam_07_desktop` | 7,6067 | 34,004 | −2,486 | 6,2619 | 0,4461 |
| `cam_07_mobile` | 6,7081 | 24,996 | −3,247 | 5,3277 | 0,5536 |

**Interpretación del caso 1440 × 900.** En C, el área declarada llegaba a 0,34 × 1440 = 489,6 px. La caja empezaba a unos 454 px. Invadía unos 36 px mientras quedaban 454 − 86,4 = 367,6 px antes de descontar separación. Era posible proponer 340 px, pero esa zona nunca se materializaba. En 844 × 390, 366 − 50,64 ≈315 px ya quedaban por debajo de esa hipótesis. En 1024 × 768 había solo 198 px brutos. El umbral único tampoco distinguía la respuesta breve del texto de pedido.

En C.1 la envolvente utiliza estaciones de caja inferior, extremos, habitáculo, espejos, puntos y los dos discos extremos circunscritos de cada rueda. Es una aproximación por volúmenes y puede sobredimensionar el techo o ignorar un futuro saliente. Las posiciones de las ruedas cambian con la batalla. En la muestra la diferencia máxima del borde izquierdo proyectado de la rueda posterior cercana es ≈8,46 px entre variantes, sin cambiar el anclaje. El menor margen adicional dentro de la zona segura es 3,04 px en 320 × 568 para 07. El dato `facesCamera` anterior queda retirado hasta comprobar normales y oclusión.

En 1440 × 900 la caja de 01 pasa a x 392,56–1353,60 e y 250,62–707,16. La propuesta inicial de 72 px de letra a 7,2 em alcanzaría x 604,8. Tras descontar 57,6 de margen y 32 de separación quedan 302,96 px. La caja corregida es (57,60, 404,87)–(360,56, 499,13). Repetir el cálculo con métricas reales antes de aprobar.

**Hipótesis HTML.** Tomar 64 px superiores y 60 inferiores con insets nulos. Los controles actuales parten de 44 px y 12 px de borde superior en [landing.css](../../../../src/app/%28landing%29/landing.css) líneas 200–222. El medidor parte de 14 px inferiores más su propia caja, líneas 274–300. Reservar además 8 px para comienzo del reflejo, insuficientes para garantizar todo el haz. Margen lateral de 4 % con mínimo de 14 px. Separación objetivo de 4 % limitada a 12–32 px. Pregunta «¿Se te apagó» / «el carro?» en dos líneas de hasta 7,2 em, respuesta «Ya prendió.» en una de 6,4 em y reserva de 02 en tres de 9,5 em. Interlínea 1,12. Probar 11 % del ancho en vertical y 5 % en lateral, techo de 84 px, ajustando al espacio. Piso de estudio 24 px y 22 en 02. El texto de 02 entra después del ascenso inicial. La ficha se evaluará con el mapa.

| Familia y tamaño | Anclaje 01 en px | Letra estimada px | Separación px | Reserva inicial cruza 01 |
|---|---:|---:|---:|---|
| Móvil 320 × 568 | 133, 364 | 35,2 | 12,8 | No |
| Móvil 360 × 640 | 149, 411 | 39,6 | 14,4 | No |
| Móvil 360 × 800 | 149, 503 | 39,6 | 14,4 | No |
| Móvil 375 × 667 | 156, 428 | 41,2 | 15,0 | No |
| Móvil 390 × 844 | 162, 544 | 42,9 | 15,6 | No |
| Móvil 412 × 915 | 171, 575 | 45,3 | 16,5 | No |
| Móvil 430 × 932 | 178, 600 | 47,3 | 17,2 | No |
| Compacta 568 × 320 | 340, 159 | 28,4 | 22,7 | No |
| Compacta 667 × 375 | 400, 186 | 33,4 | 26,7 | No |
| Compacta 844 × 390 | 460, 193 | 42,2 | 32 | No |
| Compacta 1024 × 768 | 497, 381 | 34,4 | 32 | Sí |
| Tablet 768 × 1024 | 307, 598 | 84 | 30,7 | Sí |
| Tablet 820 × 1180 | 337, 689 | 84 | 32 | Sí |
| Escritorio 1280 × 720 | 645, 386 | 48,8 | 32 | Sí |
| Escritorio 1366 × 768 | 689, 412 | 52,4 | 32 | Sí |
| Escritorio 1440 × 900 | 656, 483 | 42,1 | 32 | Sí |
| Escritorio 1920 × 1080 | 968, 579 | 75,4 | 32 | Sí |
| Escritorio 2560 × 1080 | 1294, 580 | 84 | 32 | No |

**Resultado de la matriz base.** 18 tamaños × 3 escenas × 2 variantes = 108. Con las nuevas envolventes hay 34 cruces de la reserva histórica, 38 cruces de la propuesta tipográfica sin ajuste y cero de la caja corregida. Son pruebas diferentes. Desplazamiento UV máximo 01/07 por familia de 0,00142 en escritorio, 0,00669 en móvil, 0,01047 en tablet y 0,00132 en compacta. Objetivo <0,05. El [informe ejecutable](../validation/README.md) expone cada rueda y recorte.

**Estrés.** Reservando 91 px arriba y 94 abajo, quedan 135 px de alto en 568 × 320. Seis casos requieren flujo normal, las tres escenas de ambas variantes en ese tamaño. Retirar ornamentos, desacoplar la altura del escenario fijo y permitir desplazamiento natural con el par texto e imagen completo. No apilar dentro del mismo alto fijo. En F comprobar todas las tomas con HTML, Anybody y sustituta, controles, texto ampliado, zoom 200 %, variación de barras, recortes laterales por notch y orientación. Resolver las cajas con medidas reales de texto y máscara de silueta. La distancia visual al techo puede diferir de la calculada.

## 5. Auditoría de costes

- Las sumas evaluadas de C son correctas. El [presupuesto revisado](./AUTOMOBILE-B-ARCHITECTURE.md) §§2–3 cambia únicos y llamadas por la orientación de las aspas. Se conserva una fuente paramétrica.
- En móvil, base 180–300 + luces y máscaras 40–90 + sombras y reflejos 40–80 + entorno 120–220 + auxiliares 20–50 = 400–740 KB. En escritorio 220–360 + 50–100 + 50–90 + 120–200 + 20–50 = 460–800 KB. Son intervalos teóricos, sin margen en el extremo de escritorio. En C el entorno inmediato también figuraba en la base. Se elimina esa ambigüedad.
- Las diez imágenes históricas suman 19,631 y 25,586 MiB RGBA8. Incluyen una sombra asignada a 02 y pilotos condicionales, no un conjunto simultáneo demostrado de 07. Un fondo adicional al tamaño del maestro aumentaría la cuenta a 25,734 y 33,789 MiB, antes de auxiliares. Los originales daban como presupuestos 24 y 32. El nuevo ejemplo de [§8](./AUTOMOBILE-B-ARCHITECTURE.md#8-carga-progresiva-y-memoria) incluye el entorno en la placa y diferencia píxeles, subida y picos de transición.
- Arranque anterior 30 + 40 + 260 + 90 + 180 + 200 = 800 KB. La placa de escritorio de 220–360 KB ya superaba su reserva de 200. El objetivo de 680 deja 120 de margen frente al techo. La viabilidad depende del JS real, la primera placa solicitada y la red del visitante.
- El color #1C2633 se conserva. La conversión anterior era aceptable para presentación. En E verificar con exposición fija. Los pases de autoría no obligan a descargar diez imágenes. Comparar en navegador antes de habilitar mezclas o compresión con pérdida.

## 6. Salida y condiciones para D

Se ejecutaron [pruebas positivas, negativas y de estrés](../validation/README.md). Las 11 mutaciones en memoria fueron detectadas. Ninguna prueba evalúa Blender ni certifica rendimiento. Fuera de alcance queda D1. No se cambiaron las fuentes de la landing ni las instrucciones de Git.

Tras aprobación y prompt independiente, verificar raíz y respaldo, construir ejes y contactos, bloquear bajo y caja, formar capó, habitáculo y cola, abrir huecos y definir pilares, integrar ópticas, tablero y anclaje. Montar cámaras desde datos, suelo y bordillo. Mantener editables batalla, voladizo derivado, vías, radios, hueco, relieve, secciones, pilares, cintura, espejos, ópticas y cámara. Variar solo la batalla. Comparar perfiles y tres cuartos en gris con una luz común. Revisar postura, ruedas, junta trasera, tangencias, caída del portón, altura, contacto, campo de visión y visibilidad de la punta. Guardar registro de dispositivo según AGENTS.md. Elegir la batalla antes de invertir en acabado.
