# REPU — Rediseño cinematográfico de la landing page
## Dirección creativa, experiencia inmersiva e implementación por fases

> **Estado al 14 de diciembre de 2026.** Fase 0 completada. La Fase 1
> está pendiente de autorización explícita. El rediseño aún no se ha implementado.
>
> **Decisión confirmada.** Toda la historia transcurre en una única ciudad
> simulada de inspiración colombiana. Se retirará el selector Bogotá/Medellín
> en la Fase 6. Esta decisión se limita a la representación de la ciudad
> en la historia. Se conservan las opciones del formulario de comercios
> y las referencias a la cobertura del servicio.

Actúa como un equipo multidisciplinario compuesto por un director creativo
digital, un diseñador senior de producto, un director de arte especializado
en 3D estilizado, un creative developer y un ingeniero frontend especializado
en experiencias interactivas de alto rendimiento.

Combina criterio artístico, narrativa visual, diseño de movimiento, experiencia
de usuario, accesibilidad y excelencia técnica.

Quiero construir una experiencia digital memorable para Repu, con una identidad
visual propia, sofisticada, poco convencional, minimalista, futurista e inmersiva.

El resultado debe aspirar al nivel de dirección artística y ejecución de una
experiencia digital internacional de primer nivel.

No quiero una plantilla de landing SaaS ni una colección de efectos visuales
sin propósito.

Cada decisión debe tener una intención narrativa, visual o funcional.

---

# 1. CONTEXTO DEL PROYECTO

Repositorio: tebanv/Repu
Rama de trabajo: echava
Directorio autorizado: front-user/
Ruta objetivo: landing pública /

Repu es una plataforma de delivery de baterías, llantas y repuestos
automotrices que conecta conductores con comercios cercanos.

La historia principal de la landing representa una situación cotidiana:

Un automóvil deja de funcionar por falta de batería.

El conductor encuentra mediante Repu una batería compatible disponible
en un comercio cercano, realiza el pedido, el establecimiento lo prepara,
un domiciliario lo entrega y el automóvil vuelve a encender.

Esta historia debe comunicar el valor del producto tanto para conductores
como para comercios.

Existe una primera implementación funcional que debes estudiar antes de
tomar decisiones.

Verifica mediante Git que estás trabajando en la rama echava, respetando
las minúsculas.

Si estás en otra rama, detente e informa antes de hacer modificaciones.

Revisa el estado actual del repositorio y respeta cualquier cambio local
preexistente.

Lee las instrucciones aplicables de AGENTS.md, README.md y la documentación
relevante del proyecto.

Limita todas las modificaciones a front-user/ y a los archivos necesarios
para la experiencia pública de la landing.

No modifiques el backend, contratos, bases de datos, autenticación ni otras
pantallas de la aplicación.

No hagas commits, push, pull requests, cambios de rama, despliegues ni
operaciones destructivas sin autorización expresa.

Utiliza pnpm y respeta las convenciones existentes del proyecto.

---

# 2. REGLA FUNDAMENTAL DE EJECUCIÓN POR FASES

Este proyecto se desarrollará de manera incremental.

NO implementes todas las fases de una sola vez.

Al retomar el trabajo, consulta el estado al inicio del documento y la §18.
Ejecuta únicamente la fase autorizada.

Al finalizar cada fase:

1. Detén la implementación.
2. Presenta lo realizado y los resultados.
3. Explica las decisiones relevantes.
4. Identifica problemas o limitaciones.
5. Indica qué necesito revisar visualmente.
6. Propón el trabajo de la siguiente fase.
7. Espera mi aprobación explícita antes de continuar.

Una aprobación de una fase autoriza únicamente la siguiente fase indicada.

No interpretes una pregunta, observación o solicitud de explicación como
autorización para avanzar.

Si solicito ajustes durante una fase, resuélvelos dentro de esa fase.

Mantén un registro breve del progreso, las decisiones artísticas y los
pendientes para poder continuar incluso si cambia el contexto de conversación.

A partir de la primera fase de implementación, puedes mantener ese registro
en docs/LANDING_REDESIGN.md, respetando las convenciones documentales del
proyecto.

No avances por cumplir un cronograma si el resultado visual de una fase
todavía presenta problemas importantes.

La calidad de la experiencia tiene prioridad sobre la cantidad de escenas
implementadas.

---

# 3. VISIÓN CREATIVA

Concepto narrativo:

"DE LA OSCURIDAD AL MOVIMIENTO"

La página comienza sin energía.

A medida que el usuario avanza y descubre cómo funciona Repu, la experiencia
recupera progresivamente su energía hasta alcanzar el 100 % de carga y
conseguir que el automóvil vuelva a encender.

La energía debe convertirse en el hilo conductor de toda la landing.

Debe manifestarse mediante:

- Electricidad.
- Iluminación.
- Pulsos de luz.
- Reflejos.
- Movimiento.
- Activación de elementos.
- Transformaciones espaciales.
- Cambios de intensidad y color.
- Evolución de la tipografía.
- Sonido contextual cuando esté habilitado.

La energía debe viajar entre elementos y conectar acontecimientos.

El visitante debe sentir que su desplazamiento provoca que la historia avance.

La página debe comenzar contenida, silenciosa y misteriosa, y ganar
progresivamente intensidad visual hasta alcanzar un momento de resolución.

Después del clímax, debe recuperar la calma para presentar las acciones
principales del producto.

---

# 4. DIRECCIÓN ARTÍSTICA OBLIGATORIA

La dirección seleccionada es 3D ESTILIZADO PREMIUM.

Busca un equilibrio entre:

- Diseño automotriz contemporáneo.
- Ilustración tridimensional sofisticada.
- Minimalismo cinematográfico.
- Futurismo elegante.
- Materiales físicamente creíbles.
- Identidad tecnológica.
- Ambientes urbanos nocturnos.
- Composición editorial experimental.
- Profundidad espacial.
- Iluminación cuidadosamente dirigida.

El universo visual debe tener personalidad propia y sentirse diseñado
específicamente para Repu.

## 4.1. Materiales

Explora materiales como:

- Metal satinado.
- Pintura automotriz oscura.
- Cristal ahumado.
- Caucho.
- Plásticos técnicos.
- Superficies ligeramente reflectantes.
- Pavimento con humedad sutil.
- Iluminación ambiental indirecta.

Los materiales deben ayudar a reconocer los objetos incluso en condiciones
de poca iluminación.

El automóvil, la batería, la moto y el establecimiento deben pertenecer al
mismo universo artístico.

Evita el aspecto low-poly genérico, infantil o excesivamente caricaturesco.

Evita también el hiperrealismo fotográfico innecesario.

## 4.2. Paleta

Conserva la esencia visual de Repu.

Utiliza inicialmente como referencia:

- Azul noche profundo: #020617.
- Azul negro: #050A16.
- Azul grafito: #0F172A.
- Cian eléctrico: #22D3EE.
- Violeta: #8B5CF6.
- Púrpura: #C084FC.
- Magenta: #E879F9.
- Blanco frío: #F1F5F9.

Puedes ajustar estos valores cuando exista una justificación artística.

Asigna una intención a cada familia de colores.

Cian:
Usuario, ubicación, energía, recuperación y destino.

Púrpura:
Comercio, preparación, activación y disponibilidad.

Magenta:
Movimiento, conexión y desplazamiento del pedido.

Blanco frío:
Información principal y momentos de máxima claridad.

Los colores luminosos deben aparecer con moderación.

Utiliza la oscuridad como parte activa de la composición.

## 4.3. Iluminación

Diseña la iluminación como si estuvieras dirigiendo una escena cinematográfica.

Considera:

- Luz principal.
- Luz de contorno.
- Reflejos ambientales.
- Sombras de contacto.
- Oclusión ambiental.
- Profundidad atmosférica.
- Iluminación localizada.
- Contraste entre zonas activas e inactivas.

Cada escena debe tener un protagonista visual reconocible.

Evita iluminar todos los elementos al mismo tiempo.

## 4.4. Composición

Prefiere composiciones deliberadas y asimétricas cuando la escena lo permita.

Utiliza:

- Primer plano.
- Plano medio.
- Fondo.
- Espacio negativo.
- Puntos de fuga.
- Cambios de escala.
- Objetos parcialmente fuera del encuadre cuando tenga sentido.
- Profundidad mediante capas.
- Perspectiva y movimiento de cámara.

La pantalla no tiene que estar llena de elementos para sentirse inmersiva.

La composición debe funcionar incluso si se observa como un fotograma
estático.

---

# 5. REFERENCIAS Y LÍMITES ESTÉTICOS

La dirección artística debe ser completamente original y propia de Repu.

Puedes inspirarte conceptualmente en la dirección de arte de experiencias
automotrices premium, diseño industrial, presentaciones cinematográficas
de producto y experiencias digitales experimentales.

Evita especialmente:

- Plantillas SaaS convencionales.
- Bento grids sin propósito narrativo.
- Tarjetas flotantes repetitivas.
- Glassmorphism aplicado indiscriminadamente.
- Degradados gigantes utilizados como sustituto de una escena.
- Partículas aleatorias sin relación con la historia.
- Fondos de estrellas genéricos.
- Neón excesivo.
- Interfaces cyberpunk saturadas.
- Efectos glitch gratuitos.
- Elementos flotando permanentemente.
- Animaciones idénticas en todas las secciones.
- Ilustraciones genéricas hechas únicamente con rectángulos y círculos.
- Iconos gigantes utilizados como sustitutos de objetos tridimensionales.
- Textos que aparecen siempre desde abajo con el mismo fade.
- Exceso de botones y elementos decorativos.
- Movimiento constante que impida observar una escena.
- Estética reconocible como una landing generada automáticamente por IA.

Quiero que cada escena tenga una dirección artística reconocible.

Si un elemento existe únicamente para decorar y perjudica la composición,
considera eliminarlo.

---

# 6. ANÁLISIS DE LA IMPLEMENTACIÓN EXISTENTE

Antes de rediseñar, estudia especialmente los siguientes archivos y
verifica si siguen siendo los responsables de cada comportamiento:

src/app/(landing)/page.tsx
src/app/(landing)/layout.tsx
src/app/(landing)/landing.css

src/components/landing/Landing.tsx
src/components/landing/LandingController.tsx

src/components/landing/art/Car.tsx
src/components/landing/art/Moto.tsx
src/components/landing/art/RepuPin.tsx
src/components/landing/art/Scenery.tsx

src/components/landing/scenes/Gate.tsx
src/components/landing/scenes/GateField.tsx
src/components/landing/scenes/Flashlight.tsx
src/components/landing/scenes/StoryScenes.tsx
src/components/landing/scenes/SceneCity.tsx
src/components/landing/scenes/CityCanvas.tsx
src/components/landing/scenes/CityControls.tsx
src/components/landing/scenes/SceneArrival.tsx
src/components/landing/scenes/SceneClosing.tsx

src/components/landing/engine/scrollBus.ts
src/components/landing/engine/scrollStepper.ts
src/components/landing/engine/audio.ts
src/components/landing/engine/haptics.ts

src/lib/landingContent.ts
src/lib/landingWorld.ts
src/store/landingStore.ts

Estudia también las pruebas existentes y la documentación de arquitectura.

La implementación actual ya cuenta con:

- Animaciones dirigidas por scroll mediante CSS.
- Escenas sticky.
- Timelines calculados.
- SVG originales.
- Canvas para el campo magnético.
- Canvas para la ciudad.
- Cámara con perspectiva.
- Un indicador de batería.
- Gestión de audio.
- Vibración.
- Movimiento reducido.
- Modos de respaldo.
- Paradas de scroll.
- Formulario para comercios.
- Acciones de entrada al producto.

Evalúa qué merece conservarse.

No reemplaces una arquitectura funcional únicamente por utilizar una
tecnología diferente.

Tienes libertad para reconstruir componentes visuales completos cuando
exista una mejora clara en la experiencia.

## 6.1. Resultados de la Fase 0

La auditoría se realizó en la rama `echava`, sobre la compilación local
existente. Se inspeccionó la landing en Firefox 159 con los nueve tamaños
de la §12 y en horizontal a 844 × 390. Se probaron el primer gesto de rueda
simulado y su reversa, el salto al cierre, la apertura del formulario sin
enviar datos y el respaldo `?respaldo=1`. Pasaron las 47 pruebas de
`landingWorld`, `leadValidation`, `leadService` y `proxy`.

| Comprobado en el navegador | Fase de revisión |
|---|---|
| Entre el titular y el recuadro del automóvil quedaron 343 px en 390 × 844 y 424 px en 430 × 932. | 1 |
| Al inicio del tramo del automóvil, la portada ya había salido y el vehículo aún era invisible. | 2 |
| Un botón «¿Tu local?» con opacidad cero aceptó el foco durante el recorrido de la moto. | 5–6 |
| Hubo nombres de locales fuera de pantalla en móvil, también en el respaldo. En escritorio se cruzaron el titular y los nombres. En 844 × 390 se superpusieron el titular y la oferta. | 6 |
| En modo `sda` el relleno permaneció vacío mientras avanzaba el porcentaje. Al 44 % del tramo de llegada ya se leía 100 %, antes del encendido previsto al 45 %. | 7 |
| Al volver al automóvil después de saltar al cierre se conservaron el 100 % y «Ya prendió». | 7–8 |

Quedan por verificar en esta revisión Safari, el tacto en teléfonos reales,
lectores de pantalla, movimiento reducido, navegación sin JavaScript y
métricas de rendimiento. Las dimensiones simuladas permiten revisar
la composición, pero no reproducen las barras móviles ni los gestos físicos.

## 6.2. Implicaciones para la implementación

El [diseño técnico vigente](./ARCHITECTURE.md) (§8) sirve de
base. La numeración del storyboard y los identificadores actuales del código
son distintos.

| Escena del storyboard | Identificador actual | Componentes principales |
|---|---|---|
| 01 · Portada | `gate` | `Gate`, `GateField`, `RepuPin` |
| 02 · Automóvil | `s1` | `SceneStranded`, `Car`, `Flashlight` |
| 03 · Localización y pedido | `s2` | `ScenePin`, `Car`, `BatteryMini` |
| 04 · Comercio | `s3` | `SceneShop`, `Shop` |
| 05–06 · Ruta y ciudad | `s45` | `SceneCity`, `CityCanvas`, `CityControls`, `Moto` |
| 07 · Llegada | `s7` | `SceneArrival` y la capa `.lx-dive` de `SceneCity` |
| 08 · Decisión | `s8` | `SceneClosing`, `SellButton`, `SellDialogHost` |

Recomiendo conservar el escenario sticky, la pista de scroll, la geometría
de `landingWorld.ts`, el contenido centralizado, el campo magnético y la
conversión del canvas de ciudad en imagen. Mantener una sola animación por
elemento cuando intervengan distintas líneas de tiempo para evitar la
regresión de WebKit descrita en [CHANGELOG.md](./CHANGELOG.md).

La revisión de código identificó tres puntos que las pruebas unitarias
actuales no cubren en el navegador.

- `landingWorld.ts` genera los keyframes `lx-meter`, pero falta asociarlos
  al relleno en `landing.css`. El controlador solo escribe su escala en el
  respaldo. Además, `Math.round` puede adelantar el 100 % visible.
- `LandingController` vuelve a programar el temporizador de 140 ms incluso
  en reposo. Revisar el consumo cuando el usuario se detiene a leer.
- `CityStores` proyecta coordenadas sin comprobar el espacio que ocupa cada
  etiqueta. También calcula el destino de la cámara de llegada. Conservar
  ese cálculo al retirar el selector.

---

# 7. PROBLEMAS ACTUALES QUE DEBEMOS RESOLVER

## Portada

El campo magnético tiene identidad visual, pero su energía no conecta
narrativamente con el automóvil varado.

## Automóvil

El automóvil actual resulta demasiado genérico.

La escena carece de profundidad, entorno, presencia y calidad material.

La linterna controlada mediante el cursor aporta poco valor a la historia
y depende demasiado de una interacción que muchos usuarios no descubrirán.

Quiero eliminar esa interacción y reemplazarla por una composición
cinematográfica que funcione directamente con el scroll.

En móvil existe demasiada distancia entre el automóvil y el titular.

## Pedido

La ficha actual transmite información útil.

Su apariencia puede confundirse con un botón realmente interactivo cuando
forma parte de una demostración animada.

Debe evolucionar hacia una experiencia más integrada con la búsqueda,
la compatibilidad y la disponibilidad del producto.

## Comercio

Es uno de los puntos más débiles de la experiencia actual.

La escena permanece prácticamente inmóvil mientras se suceden varios
mensajes.

La representación del establecimiento es demasiado esquemática.

La batería animada pierde sus características visuales y se convierte
en un rectángulo genérico.

El establecimiento debe transmitir actividad, profundidad y preparación
real de un pedido.

## Ruta

La ruta de la motocicleta es una buena base.

Necesita mayor variedad de perspectiva, profundidad, dirección de cámara
y conexión con los mensajes.

## Ciudad

Existen problemas de superposición entre nombres de establecimientos,
titulares, oferta y controles.

Hay elementos que quedan parcial o totalmente fuera del viewport en móvil.

La escena debe transmitir una ciudad conectada y activa sin saturar al
usuario de etiquetas.

## Llegada

Actualmente la resolución depende principalmente de un acercamiento,
un destello y el indicador al 100 %.

Quiero recuperar visualmente el automóvil del inicio y mostrar de forma
inequívoca que vuelve a funcionar.

## Mensajes

Los beneficios se presentan de forma repetitiva utilizando una transición
similar y una ubicación prácticamente idéntica.

Debemos distribuirlos a lo largo de la historia y relacionarlos con los
acontecimientos que explican.

---

# 8. PRINCIPIOS DE DIRECCIÓN DE MOVIMIENTO

Cada escena debe responder cuatro preguntas:

1. ¿Qué está ocurriendo?
2. ¿Qué provoca el scroll del usuario?
3. ¿Qué aprende o comprende el visitante?
4. ¿Qué elemento conecta con la siguiente escena?

Diseña las secuencias considerando:

- Anticipación.
- Acontecimiento.
- Revelación.
- Pausa de lectura.
- Resolución.
- Transición.

El desplazamiento debe sentirse natural y reversible siempre que la
naturaleza de la escena lo permita.

El usuario debe poder detenerse a observar.

Evita que el scroll se perciba como un control remoto que simplemente
avanza entre diapositivas.

Revisa el sistema actual de scroll-snap y scrollStepper.

Evalúa dónde conviene mantener paradas, dónde permitir desplazamiento
continuo y dónde utilizar secuencias breves controladas por el progreso.

No impongas bloqueos artificiales ni esperas innecesarias.

El movimiento debe variar entre escenas.

Explora:

- Dolly in.
- Dolly out.
- Travelling lateral.
- Ascenso de cámara.
- Descenso de cámara.
- Cambios de perspectiva.
- Transiciones por continuidad de objetos.
- Match cuts.
- Transiciones mediante reflejos.
- Máscaras de luz.
- Cambios de foco.
- Revelación progresiva de profundidad.
- Parallax moderado.
- Transformaciones espaciales coherentes.

Evita utilizar siempre el mismo zoom, fade o desplazamiento vertical.

La cámara debe tener intención y una trayectoria comprensible.

---

# 9. STORYBOARD PROPUESTO

Tienes libertad para mejorar este storyboard si encuentras una solución
más sólida y explicas el motivo antes de implementarla.

## ESCENA 01 — ENERGÍA LATENTE

La portada presenta la identidad de Repu.

El logo se encuentra rodeado por un campo magnético elegante, controlado
y visualmente refinado.

Los bornes positivo y negativo generan una composición reconocible.

El indicador comienza en 0 %.

La animación ambiental debe ser sutil.

Al comenzar a hacer scroll:

- El campo magnético responde.
- Las partículas se organizan.
- La energía se concentra.
- Aparece un impulso eléctrico.
- La cámara se aproxima.
- El impulso intenta avanzar.
- La energía falla.
- La escena entra en penumbra.

Ese fallo debe conectar directamente con el intento fallido de encendido
del automóvil.

El usuario debe sentir que la portada forma parte de la historia.

Conserva una explicación breve y accesible del servicio y una invitación
discreta a desplazarse.

## ESCENA 02 — EL AUTOMÓVIL VARADO

Esta será una de las escenas protagonistas del rediseño.

Crea una composición automotriz nocturna de alta calidad.

Automóvil original, sin marcas comerciales reconocibles, con un diseño
contemporáneo y una silueta distintiva.

Explora un ángulo de tres cuartos delantero o trasero según la composición.

El vehículo debe tener:

- Volumen creíble.
- Perspectiva coherente.
- Ruedas correctamente integradas.
- Cristales.
- Faros reconocibles.
- Materiales diferenciados.
- Reflejos controlados.
- Sombras de contacto.
- Detalle suficiente para aproximaciones de cámara.
- Presencia visual.

El entorno puede incluir:

- Una calle urbana colombiana de noche.
- Pavimento ligeramente húmedo.
- Bordillos.
- Iluminación distante.
- Arquitectura simplificada.
- Vegetación urbana discreta.
- Señales de profundidad atmosférica.

El entorno debe acompañar al vehículo sin competir con él.

Durante el scroll:

La energía de la portada alcanza el automóvil.

Los faros intentan encenderse.

La iluminación falla.

La cámara realiza un movimiento contenido que revela la situación.

Aparece el titular:

"¿Se te apagó el carro?"

El titular debe estar compuesto dentro del escenario.

En escritorio utiliza el espacio negativo disponible y una composición
preferentemente asimétrica.

En móvil diseña un encuadre propio en el que automóvil y titular se
perciban como una unidad visual.

Elimina la dependencia de la linterna y cualquier instrucción que invite
a utilizarla.

La escena debe comprenderse sin cursor, sonido ni interacciones adicionales.

## ESCENA 03 — LOCALIZACIÓN Y PEDIDO

El automóvil permanece como elemento de continuidad.

La cámara comienza a elevarse.

Descubrimos la calle, los edificios cercanos y la estructura urbana.

El entorno evoluciona hacia una representación cartográfica tridimensional
estilizada.

El automóvil se transforma visualmente en el punto de ubicación del usuario.

Un pulso de energía identifica su posición.

Aparece:

"Pide la batería desde donde quedaste."

La energía explora establecimientos cercanos.

Se revela una batería compatible.

Representa visualmente la búsqueda, la compatibilidad y la disponibilidad.

Integra los beneficios correspondientes dentro de la acción.

La ficha debe conservar información útil del producto.

Si se utiliza una representación de la interfaz de Repu, mantén una
distinción clara entre demostración y controles reales.

La confirmación del pedido origina un impulso luminoso que viaja hasta
el establecimiento seleccionado.

## ESCENA 04 — EL COMERCIO COBRA VIDA

Reconstruye la escena del comercio con una dirección de arte más ambiciosa.

El impulso del pedido llega al establecimiento.

La cámara entra en un entorno con profundidad.

Considera:

- Estanterías en diferentes planos.
- Mostrador.
- Inventario de baterías.
- Tablet o terminal de pedidos.
- Iluminación localizada.
- Detalles de preparación y despacho.
- Materiales coherentes con el resto de la experiencia.

Primera secuencia:

La tablet recibe una notificación.

La iluminación del establecimiento reacciona al pedido.

Aparece el mensaje:

"Te llegan pedidos digitales, no llamadas perdidas."

Segunda secuencia:

La cámara descubre el producto seleccionado.

La batería correspondiente se ilumina.

El producto sale del estante conservando sus detalles y características
visuales.

La batería llega al espacio de preparación.

Tercera secuencia:

El pedido se prepara.

La cámara sigue el producto hacia una caja de transporte.

La caja se integra en la motocicleta del domiciliario.

Aparece:

"Tu operación sigue igual: tu local, tu gente, tu moto."

La motocicleta enciende sus luces y comienza el despacho.

Cada nuevo momento de scroll debe provocar un cambio visual significativo.

Prohíbo resolver esta escena mediante una ilustración estática acompañada
de cuatro textos intercambiables.

## ESCENA 05 — EL PEDIDO EN MOVIMIENTO

La motocicleta comienza su recorrido.

Aprovecha la infraestructura existente de cámara, geometría de rutas,
iluminación y seguimiento.

Evalúa introducir diferentes perspectivas dentro de un recorrido coherente:

- Salida del establecimiento.
- Seguimiento cercano de la motocicleta.
- Desplazamiento lateral.
- Elevación de cámara.
- Descubrimiento del mapa.
- Representación del trayecto completo.

Una línea magenta debe representar el desplazamiento del pedido.

La luz de la motocicleta y la activación progresiva de la ciudad deben
complementar la sensación de movimiento.

Aparece el mensaje de seguimiento cuando el visitante pueda observar
claramente la relación entre la motocicleta y la ruta.

La cámara debe anticipar el movimiento con suavidad.

Evita giros agresivos, vibraciones o cambios de dirección desorientadores.

## ESCENA 06 — LA RED DE REPU

La cámara se aleja progresivamente.

El visitante descubre que su pedido forma parte de una red mayor de
comercios y entregas.

Se encienden diferentes puntos de la ciudad.

Aparecen otras conexiones luminosas de forma selectiva.

La iluminación transforma la ciudad sin convertirla en un mapa saturado.

Aparece:

"Tu ciudad se enciende."

La cámara revela la misma ciudad simulada que se descubrió al elevarse
sobre el automóvil. La calle inicial, el comercio y el trayecto de la moto
deben seguir siendo reconocibles al cambiar de escala.

Construye una silueta urbana propia mediante el relieve, la arquitectura
y la iluminación nocturna. Omite el selector de ciudad y evita atribuir
el trazado a una ubicación geográfica real.

Los establecimientos ficticios deben identificarse como ejemplos.

Reduce el número de etiquetas simultáneas.

Reserva zonas libres para los titulares, información comercial,
controles y elementos interactivos.

Los nombres de los establecimientos nunca deben quedar recortados
ni superponerse con contenido importante.

Mantén la posibilidad de descubrir cómo registrar un comercio.

## ESCENA 07 — LA RECUPERACIÓN DE LA ENERGÍA

Esta escena representa el clímax emocional de la experiencia.

La cámara desciende desde la ciudad.

Reconocemos la misma calle y el mismo automóvil de la escena inicial.

La motocicleta llega.

El pedido se entrega de forma visualmente comprensible.

Una señal de energía recupera progresivamente la iluminación del vehículo.

Se activa el tablero.

Los faros se encienden.

El automóvil arranca.

El indicador alcanza el 100 % en sincronización con ese acontecimiento.

Aparece brevemente:

"Ya prendió."

El entorno responde mediante reflejos y un cambio de iluminación controlado.

La cámara puede aproximarse a uno de los faros y utilizar su luz como
transición hacia el cierre.

El visitante debe reconocer que el problema planteado al comienzo
ha quedado resuelto.

Evita destellos agresivos o secuencias que puedan producir molestias
visuales.

## ESCENA 08 — LA DECISIÓN

Después del momento de máxima intensidad, recupera la calma.

Composición minimalista.

Identidad visual de Repu.

Titular:

"¿Pides o vendes?"

Acciones principales:

- Pedir ahora.
- Vender con Repu.
- Ya tengo cuenta.

Conserva los destinos, flujos y funcionalidades existentes.

La escena debe presentar las acciones con claridad, jerarquía visual
y suficiente espacio.

El indicador de batería puede completar una transformación visual
coherente hacia la acción principal.

No retrases innecesariamente el acceso al producto.

Mantén siempre una forma accesible y visible de saltar la historia.

---

# 10. REDISEÑO DE LOS MENSAJES INFORMATIVOS

Los mensajes deben formar parte de la historia.

Actualmente existen beneficios útiles que se presentan de manera
demasiado repetitiva.

Conserva su significado y plantea una distribución narrativa como la siguiente:

"Te lo llevan a donde estés."
Momento de localización del vehículo.

"Solo ves lo que le sirve a tu vehículo."
Momento de selección de la batería compatible.

"Solo pides lo que el local tiene disponible."
Momento de confirmación de existencias.

"Te encuentran los conductores que están cerca."
Descubrimiento de establecimientos cercanos.

"Te llegan pedidos digitales, no llamadas perdidas."
Notificación del pedido en la tablet del comercio.

"Tu operación sigue igual: tu local, tu gente, tu moto."
Preparación y despacho del pedido.

"Ves en vivo por dónde va tu domiciliario."
Inicio del seguimiento desde la perspectiva del comercio.

"Ves tu pedido moverse en el mapa, en vivo."
Seguimiento desde la perspectiva del conductor.

Valida las promesas comerciales y funcionales contra la documentación
existente.

Si una funcionalidad todavía no está disponible en el producto real,
identifícala y presenta una alternativa de contenido antes de publicar
una promesa incorrecta.

No inventes usuarios, cifras, disponibilidad, testimonios, promociones
ni establecimientos reales.

Revisa especialmente los valores provisionales, los contadores con N
y las ofertas pendientes de confirmación.

Las frases anteriores son propuestas narrativas. Antes de publicarlas,
contrasta su alcance con [APP_FLOW.md](./APP_FLOW.md) y los
[pendientes comerciales de la landing](./ROADMAP.md) (§4.1).
La Fase 0 identificó estas alternativas provisionales.

| Capacidad comprobada o pendiente | Texto propuesto |
|---|---|
| La ficha puede mostrar vehículos compatibles cuando el catálogo los incluye. Falta el filtro automático por vehículo. | «Revisa en la ficha si la batería le sirve a tu carro.» |
| El catálogo informa disponibilidad y el inventario puede cambiar. | «Consulta la disponibilidad antes de pedir.» |
| El seguimiento en vivo sigue simulado. Presentar la ruta como ejemplo y omitir la promesa de rastreo para ambos públicos. | «Así viaja el pedido del local hasta tu carro.» |

## 10.1. Tratamiento tipográfico

Explora una jerarquía que combine:

- Titulares cinematográficos.
- Mensajes contextuales.
- Información técnica integrada.
- Etiquetas discretas.
- Mensajes de resolución.

Conserva el texto como HTML accesible.

Evita incrustar información esencial dentro de imágenes o canvas.

Puedes conservar las tipografías actuales si funcionan con la nueva
dirección artística.

Evalúa especialmente el grado de condensación y el peso de los primeros
titulares.

La tipografía debe tener presencia, sofisticación y legibilidad.

## 10.2. Transiciones

Varía las entradas de texto según la escena.

Puedes explorar:

- Revelación mediante una zona de luz.
- Texto descubierto por el movimiento de cámara.
- Composición parcialmente enmascarada.
- Aparición vinculada a la activación de un objeto.
- Cambios sutiles de escala.
- Transiciones de enfoque.
- Desplazamientos tipográficos breves.
- Contraste progresivo del fondo.
- Movimiento sincronizado con la geometría del entorno.

Evita que la frase se mueva mientras el usuario necesita leerla.

Evita animar letra por letra los mensajes informativos.

Evita exigir una espera de varios segundos antes de que el mensaje
sea completamente legible.

Incluye una zona estable de lectura en el progreso de cada animación.

Los mensajes deben poder comprenderse sin sonido.

---

# 11. ESTRATEGIA DE RECURSOS VISUALES Y TECNOLOGÍA

La experiencia puede utilizar una arquitectura híbrida.

No existe obligación de conservar exclusivamente SVG.

Evalúa para cada recurso:

- SVG original avanzado.
- CSS y transformaciones.
- Canvas 2D.
- Imágenes WebP y AVIF.
- Imágenes transparentes por capas.
- Modelos 3D originales.
- GLB o glTF optimizados.
- Renders tridimensionales prerenderizados.
- Secuencias de imágenes cuando estén justificadas.
- WebGL.
- Three.js o React Three Fiber.
- Shaders discretos.
- Herramientas de animación adicionales si aportan valor real.

Elige cada tecnología por su contribución visual, coste de mantenimiento,
compatibilidad y rendimiento.

No introduzcas Three.js, GSAP u otra dependencia pesada por defecto.

Compara primero las alternativas disponibles.

Considera especialmente una solución híbrida de renders tridimensionales
originales, composición por capas, animaciones CSS y el motor de scroll
existente.

Si se requieren movimientos de cámara tridimensionales complejos,
evalúa modelos 3D reales.

No simules una rotación tridimensional completa mediante la deformación
artificial de una imagen plana.

No conviertas una ilustración SVG básica en el resultado final únicamente
porque sea más sencilla de programar.

Si un recurso necesita una calidad artística que no puedes conseguir
con las herramientas disponibles, comunícalo.

Durante la fase correspondiente:

1. Define el recurso necesario.
2. Explica su función narrativa.
3. Determina el formato adecuado.
4. Define el encuadre y la perspectiva.
5. Especifica iluminación, materiales y transparencia.
6. Indica qué capas deben poder animarse por separado.
7. Prepara un prompt profesional de generación si requiere una herramienta
   externa de imagen o 3D.
8. Define los criterios para integrarlo y optimizarlo.

Si tienes herramientas adecuadas y la fase ha sido aprobada para producir
recursos originales, utilízalas dentro del alcance autorizado.

No descargues recursos protegidos ni utilices modelos, fotografías o
ilustraciones de terceros sin una licencia compatible.

No dependas de URLs externas temporales.

Los recursos finales deben quedar organizados y optimizados localmente.

No utilices placeholders definitivos.

Si necesitas placeholders para validar geometría, composición o movimiento,
identifícalos explícitamente como provisionales.

---

# 12. EXPERIENCIA ESPECÍFICA PARA MÓVIL Y ESCRITORIO

Diseña una misma historia con composiciones adaptadas a cada dispositivo.

No te limites a reducir proporcionalmente una composición de escritorio.

## Escritorio

- Encuadres panorámicos.
- Composiciones asimétricas.
- Mayor espacio negativo.
- Movimientos laterales de cámara.
- Mayor profundidad ambiental.
- Objetos con suficiente presencia visual.
- Tipografía integrada en la composición.

## Móvil

- Encuadres verticales propios.
- Primeros planos más cercanos.
- Jerarquía visual inmediata.
- Menor cantidad de elementos simultáneos.
- Movimientos de cámara más contenidos.
- Textos situados en áreas reservadas.
- Objetos principales reconocibles.
- Controles cómodos para interacción táctil.
- Espacio suficiente para las barras del navegador.
- Compatibilidad con safe areas.
- Comportamiento estable ante cambios de viewport.

Prueba como mínimo:

320 × 568
360 × 800
375 × 667
390 × 844
430 × 932
768 × 1024
1280 × 720
1440 × 900
1920 × 1080

Considera también pantallas horizontales de poca altura.

Ningún elemento importante debe quedar cortado, oculto o superpuesto.

Ningún titular debe quedar visualmente desconectado de su protagonista.

Evita que el texto compita con el automóvil, la motocicleta o
los elementos relevantes de la escena.

Las interacciones fundamentales no deben depender de hover o cursor.

---

# 13. ARQUITECTURA, RENDIMIENTO Y ACCESIBILIDAD

El rediseño debe mantener la aplicación técnicamente sostenible.

Respeta la separación entre:

- Contenido.
- Estado.
- Geometría.
- Escenas.
- Recursos artísticos.
- Motor de animación.
- Sonido.
- Interacción.
- Estilos.
- Pruebas.

Evita componentes monolíticos y archivos de estilos difíciles de mantener.

Mantén una fuente de verdad para la duración, el progreso y los
acontecimientos importantes de las escenas.

Utiliza el progreso del scroll de manera consistente.

Evita renders de React por cada fotograma.

Prioriza transform y opacity para las animaciones compatibles.

Evita:

- Layout thrashing.
- Lecturas y escrituras DOM desordenadas.
- Listeners duplicados.
- Loops activos fuera del viewport.
- Renderizados innecesarios.
- Texturas excesivamente grandes.
- Cargas iniciales de todos los recursos.
- Animaciones que mantengan la GPU activa sin necesidad.
- Canvas sobredimensionados por devicePixelRatio.
- Fugas de memoria.
- Dependencias innecesarias.
- Descargas de recursos de la landing en otras rutas.

Utiliza carga progresiva de recursos según proximidad a las escenas.

Antes de incorporar recursos pesados, valida el presupuesto de carga
inicial, peso por escena, memoria gráfica y complejidad. Como punto de
partida para medir el prototipo se proponen hasta 800 KB de transferencia
inicial comprimida y entre 300 y 800 KB de recursos visuales por escena.
Contabiliza dentro de la carga inicial cualquier recurso de escena que
se descargue al abrir la página. Mide por separado la memoria de las
imágenes decodificadas y las capas simultáneas.

Como objetivos orientativos:

- 60 fps en equipos modernos cuando sea viable.
- Movimiento fluido y estable en dispositivos móviles de gama media.
- LCP inferior a 2.5 segundos en condiciones razonables de prueba.
- CLS inferior a 0.1.
- INP inferior a 200 ms.

Mide cuando las herramientas lo permitan.

No presentes objetivos como resultados verificados.

Mantén una versión funcional con:

- prefers-reduced-motion.
- Navegadores sin soporte completo de scroll-driven animations.
- JavaScript deshabilitado, en la medida compatible con la implementación.
- Dispositivos de capacidad gráfica limitada.
- Navegación mediante teclado.
- Lectores de pantalla.

El contenido esencial debe seguir siendo comprensible sin animaciones.

Conserva el SEO, los metadatos, enlaces y textos reales.

El audio debe respetar la interacción y las preferencias del usuario.

No dependas de la reproducción automática de audio.

No utilices flashes agresivos.

Conserva una vía directa para saltar al cierre.

---

# 14. PLAN DE TRABAJO OBLIGATORIO

## FASE 0 — AUDITORÍA Y DIRECCIÓN CREATIVA

**Completada el 14 de diciembre de 2026.** Los resultados se recogen
en las secciones 6.1 y 6.2. Se conserva el alcance original como referencia.

No modifiques archivos del proyecto durante esta fase.

No implementes código todavía.

No generes recursos visuales todavía.

Objetivos:

1. Verificar rama, estructura, estado de Git y documentación.
2. Analizar la landing existente y su arquitectura.
3. Ejecutarla localmente si el entorno lo permite, evitando modificaciones
   persistentes en archivos del proyecto.
4. Inspeccionar escritorio y móvil.
5. Identificar qué componentes pueden conservarse.
6. Identificar qué componentes deben reconstruirse.
7. Evaluar el motor de scroll actual.
8. Analizar limitaciones de rendimiento.
9. Definir una dirección artística concreta.
10. Desarrollar un storyboard técnico.
11. Proponer la estrategia de recursos visuales.
12. Comparar las alternativas para representar el automóvil.
13. Proponer cómo realizar la transición entre el campo magnético,
    el automóvil y el mapa.
14. Identificar qué recursos requieren herramientas externas.
15. Proponer una arquitectura de implementación incremental.

Entrega un informe con:

A. Diagnóstico del estado actual.
B. Dirección artística recomendada.
C. Elementos que conservarías.
D. Elementos que reemplazarías.
E. Storyboard por escenas con encuadres de escritorio y móvil.
F. Inventario de recursos necesarios.
G. Estrategia tecnológica recomendada y alternativas descartadas.
H. Riesgos técnicos y de rendimiento.
I. Plan de archivos afectados por fase.
J. Criterios de aceptación visual y técnica.
K. Estimación de esfuerzo por fase.
L. Recomendación concreta para iniciar la Fase 1.

Distingue lo verificado en ejecución, lo deducido del código y lo propuesto.

No te limites a repetir mi prompt.

Cuestiona mis ideas cuando encuentres una alternativa mejor.

Cuando existan decisiones artísticas importantes, presenta opciones
comparables y recomienda una con argumentos.

DETENTE AL TERMINAR LA FASE 0.

ESPERA MI APROBACIÓN.

---

## FASE 1 — DEFINICIÓN VISUAL Y PROTOTIPO DEL AUTOMÓVIL

**Propuesta de partida pendiente de aprobación.** Explorar un automóvil
original en tres cuartos delantero, con pintura grafito satinada, cristales
ahumados y reflejos cian sobre pavimento húmedo. En escritorio, situarlo a
la derecha con el titular a la izquierda. En móvil, acercar el plano y
componer el titular junto al vehículo. Probar Anybody con mayor peso y
menor condensación.

Evaluar primero dos fotogramas estáticos, uno por formato. Para el intento
de encendido, probar renders originales con capas independientes de faros,
tablero y reflejos. Si el ascenso posterior exige vistas que no mantienen
la geometría del automóvil, evaluar un modelo 3D antes de producir la serie.

El componente `Car` también aparece en `ScenePin`. Aislar el prototipo en
`SceneStranded` para conservar la escena de pedido hasta la Fase 3.

Objetivo:

Establecer el lenguaje visual definitivo de Repu mediante una única
escena de calidad excepcional.

No reconstruyas todavía el resto de la landing.

Trabaja exclusivamente en:

- Diseño del automóvil.
- Materiales.
- Iluminación.
- Entorno nocturno.
- Composición de cámara.
- Titular.
- Adaptación móvil.
- Intento fallido de encendido.
- Eliminación de la linterna.
- Recursos y estructura técnica estrictamente necesarios.

Esta escena debe servir como referencia de calidad para todo el proyecto.

Antes de desarrollar una solución costosa o difícilmente reversible,
resuelve conmigo las decisiones de producción artística que lo requieran.

Valida la escena como fotograma estático y en movimiento.

Criterios de aceptación:

- El automóvil tiene identidad y presencia.
- La perspectiva es coherente.
- La iluminación transmite volumen.
- El entorno aporta profundidad.
- El titular funciona en escritorio y móvil.
- No quedan vacíos visuales accidentales.
- La escena se comprende sin audio.
- El resultado deja atrás el aspecto genérico del automóvil anterior.
- El diseño puede extenderse al resto del universo visual.

Entrega evidencia visual comparativa si las herramientas lo permiten.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 2 — PORTADA Y TRANSICIÓN HACIA EL AUTOMÓVIL

Objetivo:

Conectar el campo magnético con el fallo de encendido.

Trabaja en:

- Evolución de Gate.
- Evolución de GateField.
- Concentración de energía.
- Impulso eléctrico.
- Transición espacial.
- Integración con la escena del automóvil.
- Coordinación del sonido.
- Ritmo del primer desplazamiento.
- Ajustes locales del motor de scroll si son necesarios.

No reconstruyas todavía las siguientes escenas.

Comprueba que la portada y el automóvil se perciban como partes de
una misma secuencia.

Revisa el primer desplazamiento en ambos sentidos. El impulso debe
seguir visible hasta que lo recoja el reflejo del automóvil, incluso
si el visitante se detiene entre las dos escenas.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 3 — CÁMARA, MAPA Y PEDIDO

Objetivo:

Transformar la situación del automóvil varado en una búsqueda
de una batería compatible.

Trabaja en:

- Ascenso de cámara.
- Continuidad espacial del automóvil.
- Transformación hacia el mapa.
- Localización del usuario.
- Búsqueda de establecimientos.
- Selección y representación de la batería.
- Compatibilidad.
- Disponibilidad.
- Confirmación del pedido.
- Primeras transiciones narrativas de mensajes.

Define aquí la base reutilizable para el nuevo tratamiento de textos
informativos.

No utilices todavía esa base para reconstruir todas las escenas posteriores.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 4 — RECONSTRUCCIÓN DEL COMERCIO

Objetivo:

Convertir una escena estática en una secuencia de actividad comercial
con profundidad cinematográfica.

Trabaja en:

- Diseño y recursos del establecimiento.
- Recepción del impulso luminoso.
- Notificación de la tablet.
- Activación de la iluminación.
- Movimiento de cámara.
- Selección del producto.
- Preparación.
- Despacho.
- Continuidad visual de la batería.
- Mensajes para comercios.
- Transición hacia la motocicleta.

El establecimiento debe pertenecer al mismo universo artístico aprobado
en la Fase 1.

Cada mensaje debe corresponder a una acción visible.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 5 — MOTOCICLETA, RUTA Y SEGUIMIENTO

Objetivo:

Elevar la calidad de la entrega y convertir el recorrido en una
secuencia con verdadera profundidad.

Trabaja en:

- Calidad visual de la motocicleta.
- Continuidad desde el despacho.
- Perspectivas de seguimiento.
- Movimiento de cámara.
- Geometría de ruta.
- Iluminación del recorrido.
- Línea magenta.
- Cambios de perspectiva.
- Mensajes de seguimiento.
- Rendimiento de la ciudad durante el movimiento.

Conserva los elementos existentes que ya funcionen correctamente.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 6 — CIUDAD SIMULADA Y RED DE COMERCIOS

Objetivo:

Transmitir la escala y el potencial de la red de Repu.

Trabaja en:

- Apertura de cámara.
- Activación progresiva de la ciudad.
- Profundidad ambiental.
- Una sola silueta urbana que mantenga la continuidad con la calle inicial.
- Retirada del selector Bogotá/Medellín y de las variantes visuales por ciudad.
- Conexiones luminosas adicionales.
- Distribución de comercios.
- Composición de nombres.
- Resolución de superposiciones.
- Controles interactivos.
- Presentación de información comercial.
- Puntos de registro para comercios.

Retira `CityPicker`, el estado de ciudad de `landingStore`, `data-city`,
`LANDING_CITIES` y las reglas de estilo exclusivas de las dos variantes.
Conserva `CityStores`, la proyección del automóvil, los puntos «¿Tu local?»
y la apertura del formulario. El campo de ciudad del formulario usa
`LEAD_CITY_OPTIONS` y conserva sus opciones y validación.

### Criterios de aceptación de la escena y su respaldo

- Al alejar la cámara se reconocen el origen, el trayecto y el destino.
- Las etiquetas caben en el área visible y respetan las zonas reservadas
  al titular, la información comercial, el medidor y los controles.
  Cuando falte espacio, reduce la cantidad de nombres simultáneos.
- Los puntos de registro solo reciben foco o pulsaciones cuando son
  visibles y utilizables. Al cerrar el formulario, el foco vuelve al
  elemento que lo abrió.
- Verifica especialmente 320 × 568, 390 × 844, 844 × 390 y 1280 × 720,
  además del recorrido completo de la §12.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 7 — LLEGADA, ENCENDIDO Y CIERRE

Objetivo:

Resolver emocional y funcionalmente la historia.

Trabaja en:

- Descenso desde la ciudad.
- Recuperación del entorno inicial.
- Reutilización del automóvil aprobado en la Fase 1.
- Llegada del pedido.
- Recuperación de la energía.
- Encendido de los faros.
- Arranque.
- Sincronización del indicador al 100 %.
- Resolución del sonido.
- Transición al cierre.
- Presentación de las dos acciones principales.

Verifica la continuidad narrativa desde el primer fotograma hasta el último.

Comprueba justo antes, durante y después del encendido que el número,
el relleno, `aria-valuenow` y el anuncio de arranque coinciden con el
mismo hito. Antes del arranque, el porcentaje visible debe permanecer
por debajo del 100 %. Verifica por separado el salto directo al cierre
y la resolución de la historia en los modos de respaldo.

No alteres los flujos funcionales de pedido, inicio de sesión o registro
de comercios sin autorización específica.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 8 — REFINAMIENTO NARRATIVO Y EXPERIENCIA GLOBAL

Objetivo:

Revisar toda la landing como una experiencia continua.

Evalúa:

- Ritmo general.
- Duración relativa de escenas.
- Paradas de scroll.
- Fluidez entre escenas.
- Comprensión del servicio.
- Repetición de movimientos.
- Consistencia artística.
- Tipografía.
- Tiempo de lectura.
- Jerarquía visual.
- Continuidad de objetos.
- Reversibilidad del scroll.
- Interacciones.
- Sonido.
- Acceso directo al producto.
- Movimiento reducido.

Recorre la experiencia completa hacia adelante y hacia atrás.

Define y documenta qué ocurre al volver al inicio después del arranque
o de usar «Saltar». La propuesta es que el estado visual siga al scroll
y que el sonido, la vibración y los anuncios se disparen una sola vez
por visita. Comprueba también que el controlador quede en reposo cuando
el visitante deje de desplazarse.

Corrige los problemas descubiertos sin introducir nuevas escenas
o funcionalidades innecesarias.

Evalúa si sobra alguna escena, movimiento o mensaje.

Simplifica donde sea necesario.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 9 — OPTIMIZACIÓN, PRUEBAS Y CIERRE TÉCNICO

Objetivo:

Dejar la experiencia preparada para una futura publicación.

Realiza las verificaciones disponibles y relevantes.

Incluye:

- pnpm type-check.
- Pruebas unitarias relevantes.
- pnpm test.
- pnpm build cuando el entorno lo permita.
- Lint si la configuración existente lo permite.
- Pruebas de navegador.
- Pruebas responsive.
- Pruebas de scroll.
- Movimiento reducido.
- Navegación por teclado.
- Compatibilidad de navegadores.
- Presupuesto de recursos.
- Carga inicial.
- Uso de memoria.
- Estabilidad visual.
- Limpieza de código obsoleto introducido durante el rediseño.
- Revisión de documentación.
- Revisión de cambios mediante Git.

Actualiza o incorpora pruebas para la geometría, el progreso, los
hitos de energía y los comportamientos importantes que hayan cambiado.

Distingue los errores preexistentes de los causados por el rediseño.

Entrega un informe final con:

1. Resultado del rediseño.
2. Arquitectura final.
3. Archivos modificados.
4. Recursos visuales incorporados.
5. Dependencias añadidas y justificación.
6. Pruebas ejecutadas y resultados.
7. Métricas verificadas.
8. Limitaciones pendientes.
9. Recomendaciones para publicación.
10. Aspectos que requieren validación manual o comercial.

No realices despliegues, commits ni push.

DETENTE AL TERMINAR.

---

# 15. PROTOCOLO DE VALIDACIÓN VISUAL

Durante cada fase de implementación, cuando el entorno lo permita,
ejecuta la landing e inspecciona visualmente el resultado.

Utiliza Playwright, herramientas de navegador o mecanismos equivalentes
disponibles.

No te limites a verificar que el código compile.

Captura los estados relevantes de cada escena para revisión.

Considera como mínimo:

- Inicio.
- Primera transición.
- Punto medio.
- Momento de lectura.
- Resolución.
- Transición siguiente.

Inspecciona también estados intermedios del scroll, puesto que muchos
problemas aparecen entre las posiciones de reposo.

Compara escritorio y móvil.

Busca activamente:

- Objetos deformados.
- Perspectivas inconsistentes.
- Elementos fuera del encuadre.
- Texto recortado.
- Superposición de capas.
- Pantallas vacías accidentales.
- Saltos de cámara.
- Fondos que aparecen tarde.
- Recursos borrosos.
- Cambios bruscos de escala.
- Objetos que desaparecen inexplicablemente.
- Contraste insuficiente.
- Movimiento excesivo.
- Escenas repetitivas.
- Lectura difícil.
- Controles inaccesibles.
- Problemas al retroceder.

Corrige los problemas dentro de la fase correspondiente.

Si no puedes ejecutar la landing o ver el resultado visual, indícalo
claramente.

No afirmes haber revisado visualmente una escena que solo has analizado
mediante código.

No presentes una fase como terminada cuando todavía depende de un recurso
visual provisional imprescindible para evaluar su calidad.

---

# 16. CRITERIOS DE CALIDAD CREATIVA

Antes de presentar cada fase, evalúa honestamente el resultado.

Pregúntate:

¿Esta escena podría pertenecer a cualquier otra marca?

¿Se reconoce que ha sido diseñada específicamente para Repu?

¿Tiene un protagonista visual claro?

¿Tiene profundidad o parece una ilustración plana sobre un fondo?

¿El usuario comprende lo ocurrido incluso sin leer el mensaje?

¿El mensaje aparece en el momento correcto?

¿El movimiento provoca curiosidad por continuar?

¿Existe una razón para cada efecto?

¿Se siente sofisticada o excesivamente recargada?

¿Funciona igual de bien en una pantalla pequeña?

¿Los objetos comparten el mismo lenguaje artístico?

¿La transición conserva la continuidad de la historia?

¿El usuario sigue teniendo control del recorrido?

¿El resultado se acerca realmente a una experiencia digital premium?

Si detectas una solución visual genérica, busca una alternativa mejor
antes de presentarla.

No añadas complejidad para ocultar una composición débil.

No confundas cantidad de efectos con calidad artística.

Quiero una experiencia capaz de sorprender mediante la precisión,
la composición, la dirección de cámara y el cuidado del detalle.

---

# 17. FORMATO DE ENTREGA AL FINALIZAR CADA FASE

Presenta una respuesta organizada con estos apartados:

## Fase completada

## Objetivo

## Decisiones creativas y técnicas

## Resultado visual

## Archivos modificados

## Pruebas realizadas

## Qué debo revisar personalmente

## Limitaciones y pendientes

## Propuesta para la siguiente fase

## Estado

Esperando aprobación para continuar.

Explica los resultados en español.

Sé crítico con tu propio trabajo.

No necesito que estés de acuerdo conmigo en todas las decisiones.
Necesito que ejerzas criterio profesional, presentes argumentos y
defiendas la solución que consideres de mayor calidad.

---

# 18. CÓMO RETOMAR EL PLAN

La siguiente fase pendiente es la **Fase 1, prototipo del automóvil**.
Espera autorización explícita para iniciarla. La actualización del plan
no autoriza cambios de código ni la producción de recursos visuales.

Una vez autorizada, verifica la rama `echava` y los cambios locales.
Revisa la auditoría de la §6 y trabaja únicamente en el alcance de la
Fase 1 descrito en la §14. Evalúa la silueta, la iluminación y la relación
entre titular y automóvil en móvil y escritorio antes de animar el fallo.

La composición debe permitir que el impulso de la portada alcance el
faro en la Fase 2 y que el ascenso hacia el mapa parta del mismo vehículo
en la Fase 3. Reserva esas transiciones para sus fases correspondientes.

Al entregar el prototipo, actualiza el estado al inicio del documento
y esta sección. Detente y espera la aprobación de la siguiente fase.
