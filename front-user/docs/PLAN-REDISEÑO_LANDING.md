# REPU — MAGNETIC WORLD
## Dirección creativa, experiencia inmersiva e implementación por fases

> **Estado al 31 de diciembre de 2026.** Fase 0 completada. La 0.5.5
> sigue documentada para revisión. La auditoría 0.5.6-C.1 revisa la
> propuesta de C y los planos que consolidan A y B. Ver §14 y §18.
> **0.5.6-D cerrada.** D.4 aprobada el 2026-12-23 con el maestro de arcilla
> v020, batalla extendida de 2.680 mm y rueda de 19″. **0.5.6-E dividida en
> E.1–E.5**. E.1 y E.1.1 cerradas: B3 Magnetic Graphite es la dirección de
> iluminación aprobada. E.2.1-A y E.2.1-B cerradas: el maestro vigente es
> v025, con el capó H2, el costado D2, el parachoques delantero P2, la
> aleta delantera F2 y la trasera R2. E.2.1-C se divide en C.1–C.4; C.1, C.2 y C.3 cerradas, C.4 en revisión.
> Ninguna otra entrega está autorizada. La apariencia
> definitiva del carro no está aprobada. Aprobados la arquitectura
> híbrida y el almacenamiento externo. Sin implementación ni mediciones web.
> La Fase 1 requiere G aprobada.
>
> **Referencia vigente.** El propietario aprobó la opción C para la narración
> y la opción B para el automóvil. El guion de la §9 sustituye el storyboard
> preliminar y la distribución de beneficios de la Fase 0. Se conservan su
> auditoría (§6), sus restricciones y las decisiones técnicas compatibles.
> La aprobación editorial no certifica las capacidades del servicio (§10.6).
>
> **Una sola ciudad simulada**, de inspiración colombiana. En la Fase 6 se
> retirará el selector Bogotá/Medellín de la historia. Se conservan las
> opciones del formulario y el espacio para cobertura, sujeto a verificación.

**Guía de lectura**

- Para preparar un fotograma, buscar el mismo número 00–08 en el
  [mapa técnico](#62-implicaciones-para-la-implementación), el
  [guion](#9-guion-maestro-y-matriz-de-escenas), la
  [coreografía](#104-coreografía-por-acontecimiento) y los
  [encuadres](#122-matriz-de-encuadres-y-áreas-de-lectura).
- Para decidir qué publicar, consultar la [auditoría editorial](#101-auditoría-de-los-ocho-beneficios)
  y las [condiciones de publicación](#106-verificación-funcional-y-condiciones-de-publicación).
- Para retomar el trabajo, revisar las [fases](#14-plan-de-trabajo-obligatorio),
  la [validación](#15-protocolo-de-validación-visual) y el
  [punto de partida](#18-cómo-retomar-el-plan).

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
Las subfases 0.5.6-A a 0.5.6-G cuentan como fases independientes: aprobar
una autoriza solo la siguiente letra, salvo pausa expresa. La revisión
C.1 no autoriza D. El arranque de D requiere un prompt independiente.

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

## 3.1. Dirección narrativa aprobada · Opción C

**Minimalista, contextual e inmersiva.** El conductor lleva el hilo de
un único pedido. Seguimos la batería incluso cuando la cámara se aleja
del carro. La pregunta del comienzo y la respuesta del final enmarcan
una historia cotidiana de incertidumbre y alivio.

El problema lleva a la ubicación y a la elección de la batería. Al pedirla,
la misma referencia pasa a la tablet del local, del estante a la cajuela
y de la moto al conductor. La cámara se abre para descubrir la red, vuelve
a la calle inicial y deja que el encendido resuelva la pregunta. Solo
entonces se presenta la decisión final. «Saltar» permite tomarla desde
el primer momento, también a quien viene a vender.

Mostrar primero la acción. Reservar palabras para lo que la imagen no
puede precisar, como la compatibilidad o quién despacha. Cuando el local
recibe la solicitud, el visitante sigue viendo qué pasa con su pedido.
Solo se habla directamente al comercio si elige «¿Tu local?» o entra a
«Vender con Repu». El silencio de la ruta deja ver la distancia recorrida.
Toda información esencial tiene un equivalente textual accesible.

## 3.2. Voz y tono

Hablar de tú, con verbos concretos y frases breves. La voz es colombiana,
cercana, tranquila y resolutiva. Decir «carro», «prendió», «domiciliario»,
«local», «pedido», «repuestos» y «batería». Preguntar sin alarmar, orientar
sin apremiar y confirmar solo lo ocurrido. Una interfaz de ejemplo se
identifica antes de mostrar su resultado. En un error, decir qué pasó
y qué opción sigue disponible.

Evitar tecnicismos fuera de la ficha, anglicismos innecesarios, jerga local
forzada, exclamaciones de venta, urgencia artificial y superlativos. Dejar
el futurismo en la imagen. Descartar lemas como «El futuro de la movilidad»,
«Revolucionamos los repuestos», «Una experiencia sin límites», «Conectamos
tus necesidades», «La tecnología que transforma tu camino», «Energía que
mueve tu mundo» y «La revolución automotriz ha comenzado».

## 3.3. Arco de energía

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

**Decisiones artísticas aprobadas para producción futura**

- **Ciudad.** Noche abstracta, arquitectura minimalista y montañas
  topográficas colombianas. Repetir la curva de la calle, el relieve y
  los puntos del trayecto a distintas escalas. La identidad urbana surge
  de esas relaciones, con luz cian y violeta y atmósfera entre planos.
- **Automóvil B.** Conservar la silueta aprobada del hatchback urbano
  compacto de cinco puertas. Evolución visual aproximada del 10–15 %
  en detalles, sin usar esa cifra como cambio de escala. Azul grafito
  oscuro satinado, superficies esculpidas, cristales ahumados, firma
  lumínica propia y rines de cinco aspas. Deportivo sobrio, contemporáneo,
  plausible en Colombia y sin marcas de fabricante. Evitar lujo ostentoso,
  superdeportivo, nave espacial o prototipo extremo. El magnetismo debe
  seguir siendo protagonista.
- **Continuidad 01 ↔ 07.** Usar el mismo punto físico aprobado del conjunto
  óptico frontal, con idéntica relación geométrica y de escala con el carro.
  En 01 el flujo intenta alcanzarlo y falla. En 07 se reconecta y sostiene
  la luz. Las trayectorias curvas sobre el suelo conservan su vínculo con
  ese punto. Registrar su posición en el vehículo y su proyección por cámara
  antes de producir variantes. No inventar un lado ni fijarlo en pantalla.
- **Despacho.** Moto urbana, domiciliario adulto con vestuario oscuro,
  cajuela posterior y estela magnética violeta o magenta. En el vehículo
  de reparto el logo de Repu va exclusivamente en la cara posterior de la
  cajuela. Los laterales quedan libres. Mantener esta regla en cada ángulo.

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
de la matriz original de §12 y en horizontal a 844 × 390. La ampliación
de esa matriz en 0.5.5 queda pendiente de prueba.
Se probaron el primer gesto de rueda simulado y su reversa,
el salto al cierre, la apertura del formulario sin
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

El [diseño técnico vigente](./ARCHITECTURE.md) (§8) es la base.
La Fase 0 numeraba portada, automóvil, pedido y local del 01 al 04.
Desde la 0.5.5 usamos **00–08**. El despacho adquiere su propio momento
narrativo entre local y ruta. La tabla recoge componentes localizados en
`src/components/landing/`. Ninguna fila exige crear una ruta o un componente.

| Guion | Tramo actual | Responsables actuales y punto de continuidad |
|---|---|---|
| 00 · Origen | `gate` | `scenes/Gate`, `GateField`, `art/RepuPin`. El enlace inicial apunta a la primera parada o a `#lx-s1`. |
| 01 · Problema | `s1` | `SceneStranded` en `scenes/StoryScenes`, `art/Car`, `Flashlight`. Aislar aquí el prototipo. |
| 02 · Solución | `s2` | `ScenePin` en `StoryScenes`, el mismo `Car`, `BatteryMini` y `Finger` de `art/Scenery`. |
| 03 · Establecimiento | `s3` | `SceneShop` en `StoryScenes` y `Shop` de `Scenery`. La tablet ya recibe texto. |
| 04 · Despacho | fin de `s3` → inicio de `s45` | De `SceneShop` a `SceneCity` y `art/Moto`. Hoy el titular está en la ruta. Falta el cierre de cajuela. |
| 05 · Ruta | `s45` | `SceneCity`, `CityCanvas`, `Moto`, segmentos y luces de `landingWorld`. |
| 06 · Red | `s45` | `SceneCity`, `CityPicker` y `CityStores` en `scenes/CityControls`. Comparten la proyección con la llegada. |
| 07 · Llegada | `s7` | `SceneArrival`, `RepuPin` y capa `.lx-dive` de `SceneCity`. Hoy solo hay zoom, luz y anuncio, sin titular en esta escena. |
| 08 · Decisión | `s8` | `SceneClosing`, `ui/SellButton`, `SellDialogHost` y `SellDialog`. `ui/Chrome` contiene salto, sonido y medidor. |

`src/app/(landing)/page.tsx` declara metadatos y monta `Landing`.
El layout local carga Anybody y `landing.css`. `Landing.tsx` arma el
escenario, la pista y los modos. `LandingController` coordina
`engine/scrollBus`, `scrollStepper`, audio, vibración y anuncios.
`src/lib/landingContent.ts` concentra los textos, `src/lib/landingWorld.ts`
la geometría y los hitos, y `src/store/landingStore.ts` los estados discretos.
La lectura de 0.5.5 es estática. Las mediciones de §6.1 son históricas.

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

# 9. GUION MAESTRO Y MATRIZ DE ESCENAS

**Guion aprobado, implementación pendiente.** Los textos entre comillas de
cada ficha se conservan literalmente. Las indicaciones opcionales, los
datos ilustrativos y las propuestas pendientes se identifican por separado.
Los encuadres, entradas y salidas son instrucciones para los futuros
fotogramas. Las columnas complementarias están en §§6.2, 10.4 y 12.2.
El criterio de cada ficha se comprobará en su fase. Ninguna ficha acredita
una prueba visual.

## 00 — El origen magnético

- **Objetivo y emoción.** Cualquier visitante reconoce la marca y entiende
  el servicio en el primer vistazo. Curiosidad sin demora.
- **Marca y servicio.** «REPU» y «Baterías, llantas y repuestos a domicilio.»
  En línea independiente, «Bogotá · Medellín» solo con cobertura validada.
- **Orientación.** Evaluar «Desliza para continuar.» en táctil y «Haz scroll para continuar.»
  con puntero. Una sola indicación discreta, utilizable también por teclado.
  «Saltar» lleva a las opciones de 08. Sin lemas adicionales.
- **Plano y enlace.** Los bornes organizan un campo vivo alrededor del
  signo de Repu. Al avanzar, las limaduras se concentran, la cámara se
  acerca y un impulso intenta cruzar la penumbra. Su último reflejo conduce
  al faro de 01 incluso al detenerse entre planos.
- **HTML y verificación.** Marca como encabezado principal, servicio legible
  desde el inicio, enlace real a las opciones. El catálogo existe con
  datos limitados. Las dos ciudades requieren verificación (§10.6).
- **Dependencias y aceptación.** Campo, signo y enlace a la primera parada.
  Con el campo detenido o sin cargar, se entiende qué se pide y se puede
  llegar de inmediato a pedir, vender o iniciar sesión.

## 01 — El problema

- **Objetivo y emoción.** El conductor reconoce su situación al ver el
  carro inmóvil de noche. El silencio tras el fallo crea incertidumbre.
- **Titular único.** «¿Se te apagó el carro?» En móvil, preferir
  «¿Se te apagó» / «el carro?». Sin subtítulos, beneficios, tarjetas
  ni instrucciones de linterna.
- **Plano y enlace.** Tres cuartos delantero del automóvil B. Los reflejos
  del pavimento húmedo, las ruedas integradas, el bordillo y la arquitectura
  distante sitúan el vehículo. El campo intenta alimentar la óptica,
  el tablero y los faros insinúan un arranque y se apagan. El medidor
  sigue en 0 %. El fallo revela la pregunta. Queda el punto para el ascenso.
- **HTML y verificación.** Encabezado y descripción del intento fallido.
  Es una situación ilustrativa. No diagnosticar una avería.
- **Dependencias y aceptación.** Separar óptica, tablero y reflejos del
  entorno. Vincular la aparición al hito de fallo, independiente del sonido.
  Se reconoce el problema sin cursor, gesto extra ni audio. En los dos
  encuadres, pregunta y silueta se leen juntas y el faro queda libre.

## 02 — La solución

- **Objetivo y emoción.** El conductor descubre que puede pedir desde
  donde quedó. La incertidumbre cede a una decisión concreta.
- **Titular.** «Pide la batería desde donde quedaste.» Probar en móvil
  «Pide la batería» / «desde donde quedaste.» según ancho y tipografía.
- **Ficha ilustrativa.** Identificar la demostración antes de «Pedir».
  Después de la acción representada, «Pedido confirmado.» Mostrar nombre,
  voltaje y especificaciones relevantes de una misma batería de 12 V.
  Incluir disponibilidad, compatibilidad y garantía solo con información
  respaldada o rotulada inequívocamente como ejemplo. Sin paradas por atributo.
- **Plano y enlace.** La cámara sube desde el mismo carro. Calle y edificios
  revelan la trama urbana. El punto magnético se convierte en ubicación,
  un pulso descubre el local y la batería elegida se integra en el mapa.
  Al confirmar, el impulso viaja hasta el LED de la tablet.
- **HTML y verificación.** Presentar ficha, acción y resultado como secuencia
  de ejemplo sin foco ni aspecto de botón real. No solicitar GPS, enviar
  datos, anunciar una compra del visitante ni simular un pago. El catálogo
  y el pedido existen fuera de la landing con los límites de §10.6.
- **Dependencias y aceptación.** Conservar geometría, escala de transición
  y referencia del producto en 03. Deben distinguirse el antes y el después
  de pedir, sin sugerir filtro automático ni stock garantizado.

## 03 — El establecimiento

- **Objetivo y emoción.** El conductor ve que su pedido llegó al local.
  La actividad del equipo da confianza y explica la operación al comercio.
- **Sin titular independiente.** En la tablet, «Pedido nuevo». Como línea
  ilustrativa, «1 × Batería 12 V», coherente con 02. Sin apelación comercial.
- **Plano y enlace.** La cámara entra con el impulso. Se enciende la tablet,
  responde la luz violeta y se revela el producto entre estanterías en
  profundidad. La batería conserva bornes, carcasa y detalles al pasar
  al mostrador. El equipo la prepara y el domiciliario la recoge.
- **HTML y verificación.** Notificación y cantidad legibles, asociadas a una
  descripción breve de la preparación. Evitar una alerta de sistema real.
  La operación del comercio es ilustrativa, su aplicación sigue pendiente.
- **Dependencias y aceptación.** Interior por planos, producto identificable,
  tablet con texto HTML y continuidad hacia la caja de transporte. Cada avance
  cambia la acción visible. Se entiende recepción → preparación → recogida
  sin una lista de beneficios ni una ilustración inmóvil.

## 04 — El despacho

- **Objetivo y emoción.** El conductor descubre quién lleva el pedido.
  Breve anticipación antes de salir.
- **Titular único.** «Sale con el domiciliario del local.» Sin reiterar
  el destino ni otras ventajas. Validar la modalidad de despacho (§10.6).
- **Plano y enlace.** La batería queda asegurada, se cierra la cajuela y
  se ve su única marca posterior. La cámara sostiene el encuadre. La moto
  enciende sus luces y nace la estela. Retirar el titular antes de acelerar.
- **HTML y verificación.** Encabezado y descripción de la salida en el
  pedido de ejemplo. No dar por hecho que todos los locales operan así.
- **Dependencias y aceptación.** Encuadre posterior de moto y domiciliario,
  tiempo compartido entre preparación e inicio del recorrido. El cierre de
  la cajuela se reconoce antes de leer y hay un instante de lectura sin
  movimiento de cámara. No duplicar el titular en 05.

## 05 — La ruta

- **Objetivo y emoción.** El visitante sigue el mismo pedido por la ciudad.
  Velocidad, escala y expectativa.
- **Silencio visual narrativo.** Sin titular comercial, tarjetas ni paradas
  para ventajas. «En camino» es opcional. Si el recorrido parece una interfaz
  de seguimiento, identificarlo como ilustración, por ejemplo «Ruta de ejemplo».
  Mantener navegación y accesibilidad.
- **Plano y enlace.** Seguimiento cercano, desplazamiento lateral y ascenso
  suave para revelar el trayecto. La línea magenta crece detrás de la moto.
  Las ventanas responden a su paso. Las laderas quedan al fondo. Anticipar
  curvas sin giros bruscos, vibración ni cambios de rumbo desconcertantes.
- **HTML y verificación.** Describir el viaje ilustrativo del local al carro.
  El seguimiento real sigue pendiente para ambos públicos.
- **Dependencias y aceptación.** Cámara, moto, estela, luces y segmentos
  comparten posición. Se conserva la dirección del viaje sin texto añadido.
  El usuario puede detenerse, avanzar y retroceder sin un bloqueo comercial.

## 06 — La ciudad y la red

- **Objetivo y emoción.** El conductor descubre la escala de la red sin
  perder su pedido. Un comerciante puede explorar una oportunidad.
- **Punto principal.** «¿Tu local?» en un único punto disponible. La luz
  de los demás cuenta cómo se activa la red. Conservar «Locales de ejemplo»
  al mostrar ubicaciones ficticias. Sin titular obligatorio sobre la ciudad.
- **Rama opcional.** Seleccionar el punto revela «Recibe pedidos de conductores cercanos.»
  y «Despacha con tu propio equipo.» La acción «Vender con Repu» abre
  el flujo comercial. El primer gesto explora y el segundo solicita abrir
  el formulario. Ningún diálogo automático. Continuar la historia es
  posible sin seleccionar nada. Se puede llegar a vender desde 00 vía «Saltar».
- **Plano y enlace.** La cámara abre la misma ciudad simulada. Surgirán
  pocas conexiones, sin ocultar la calle, el comercio, la ruta ni el destino.
  Al descender, la energía vuelve al carro. Limitar nombres según espacio.
- **HTML y verificación.** Botón con nombre que incluya «¿Tu local?»,
  estado expandido y relación con la invitación. No anunciar un alta. El
  contacto por formulario aún no se envía y las promesas requieren contraste.
- **Dependencias y aceptación.** Mantener proyección del carro y etiquetas,
  foco y diálogo bajo demanda. Poder abrir, cerrar y retomar el mismo punto
  con teclado o tacto. El punto solo admite interacción mientras sea visible.
  La invitación no tapa el destino ni fuerza una parada nueva.

## 07 — La llegada

- **Objetivo y emoción.** Resolver la pregunta de 01 para el conductor.
  El alivio viene de reconocer su carro y ver que arranca.
- **Único titular.** «Ya prendió.» Sin explicación, beneficios, subtítulos,
  testimonios, tarjetas, lemas ni botones sobre el desenlace. Mantener
  los controles esenciales fuera del centro de la acción.
- **Orden obligatorio.** Seguir esta secuencia sin anticipar la respuesta.
  1. Llega la moto y se entiende la entrega.
  2. La energía se reconecta al mismo punto óptico de 01 y activa el tablero.
  3. Se encienden los faros y arranca el carro.
  4. El indicador alcanza el 100 % a partir de ese hito.
  5. Aparece el titular.
- **Plano y enlace.** Descenso desde la red hasta la calle inicial.
  Recuperar escala y ángulo reconocibles. Dejar respirar la luz sobre el
  suelo antes de llevar su reflejo al campo final, sin destellos agresivos.
- **HTML y verificación.** Describir entrega y encendido una sola vez.
  El desenlace es ilustrativo. No implica instalación, reparación ni
  garantía de arranque.
- **Dependencias y aceptación.** Reutilizar el automóvil B, el anclaje y
  el hito común del medidor. Comprobar la secuencia en ambos sentidos,
  también con movimiento reducido. La frase pertenece aquí, nunca al
  regreso a 01 tras usar «Saltar».

## 08 — La decisión

- **Objetivo y emoción.** Calma y claridad para conductores y comercios.
- **Marca y pregunta.** «REPU» y «¿Pides o vendes?»
- **Acciones.** «Pedir ahora» y «Vender con Repu» como principales.
  «Iniciar sesión» como secundaria. Conservar «Política de privacidad» y
  pie de marca. «Bogotá · Medellín» queda sujeto a validación.
- **Plano y enlace.** Las partículas se reorganizan alrededor de la
  composición. Disminuye la profundidad aparente de la calle y se despeja
  el centro para las acciones. El entorno recupera el campo interactivo.
  La decisión queda disponible también al entrar directamente por el salto.
- **HTML y verificación.** Enlaces al mapa protegido y al login, acción
  de comercio y acceso real a privacidad. Distinguir contacto de activación.
  Los pendientes de cada destino figuran en §10.6.
- **Dependencias y aceptación.** Foco de llegada en la pregunta al saltar,
  orden lógico de acciones y entrega visual al login (§13.2). Sin cuenta
  regresiva, espera obligatoria, promociones ni mensajes motivacionales.

---

# 10. SISTEMA EDITORIAL Y REDISTRIBUCIÓN DE MENSAJES

Las decisiones de §9 prevalecen sobre propuestas anteriores. Si surge una
alternativa mejor, justificarla y obtener aprobación antes de sustituir un literal.
No inventar usuarios, testimonios, cifras, disponibilidad, promociones
ni establecimientos reales.

## 10.1. Auditoría de los ocho beneficios

Origen literal en `LANDING_COPY.shop.perks` (1–4) y `route.perks` (5–8).
Las dos tablas se leen por número. Se retiran las ocho pausas dedicadas.
Se conserva lo útil en la acción, en HTML o en la invitación voluntaria.

| ID | Texto original | Público y beneficio | Problema | Decisión aprobada |
|---|---|---|---|---|
| 1 | Te llegan pedidos digitales, no llamadas perdidas. | Comercio · recepción digital | Cambia de interlocutor y sugiere que no se pierde ningún pedido. | Demostrar la recepción en la tablet. |
| 2 | Ves en vivo por dónde va tu domiciliario. | Comercio · seguimiento | No hay vista comercial operativa verificada. | Reservar la promesa hasta disponer de seguimiento real del comercio. |
| 3 | Te encuentran los conductores que están cerca. | Comercio · descubrimiento | Interrumpe la preparación para vender. | Trasladar al punto opcional de la red. |
| 4 | Tu operación sigue igual: tu local, tu gente, tu moto. | Comercio · autonomía | Generaliza cómo despacha cada local. | Mostrar la salida y acotar la frase al flujo comercial. |
| 5 | Te lo llevan a donde estés. | Conductor · entrega | Repite el pedido y sugiere alcance ilimitado. | Integrar el destino en el pedido y retomarlo al llegar. |
| 6 | Ves tu pedido moverse en el mapa, en vivo. | Conductor · seguimiento | La simulación parece telemetría real. | Mostrar el viaje ilustrativo sin prometer rastreo. |
| 7 | Solo pides lo que el local tiene disponible. | Conductor · inventario | El stock puede cambiar. | Mostrar la disponibilidad en la ficha, sin garantía absoluta. |
| 8 | Solo ves lo que le sirve a tu vehículo. | Conductor · compatibilidad | Atribuye al catálogo un filtro automático. | Mostrar datos de compatibilidad cuando los haya. |

| ID | Destino y representación visual | Representación textual | Estado funcional actual | Validación antes de publicar |
|---|---|---|---|---|
| 1 | 03 · se activa la tablet | «Pedido nuevo» y línea del producto de ejemplo | Pedido real en checkout, recepción del local ilustrada | Confirmar el canal antes de afirmar recepción comercial. |
| 2 | 05 · moto sin panel del local | Solo descripción accesible del viaje de ejemplo | Pendiente de implementación | Exigir prueba de la vista del comercio y aprobación de su alcance. |
| 3 | 06 · se revela un punto entre locales | «Recibe pedidos de conductores cercanos.» | Descubrimiento disponible, captación comercial pendiente | Confirmar zonas, admisión y recepción del negocio. |
| 4 | 03–04 y 06 · recogida y cajuela | «Despacha con tu propio equipo.» en la invitación | Modalidad no verificable como regla general | Confirmar quién reparte y en qué casos. |
| 5 | 02 y 07 · ubicación y entrega en el mismo carro | Titular de 02 y descripción de entrega en 07 | Direcciones disponibles, cobertura sin confirmar | Verificar zonas y restricciones de entrega. |
| 6 | 05 · estela entre origen y destino | «Ruta de ejemplo» cuando corresponda | Avance manual simulado | Validar integración real antes de retomar la promesa. |
| 7 | 02 · dato junto al producto | Disponibilidad informada o de ejemplo | Stock de catálogo, sin garantía en tiempo real | Verificar fuente y vigencia del dato. |
| 8 | 02 · detalle de la batería | Vehículos compatibles solo si figuran en la ficha | Lista opcional, sin filtro automático | Validar referencia y vehículos asociados. |

## 10.2. Resto del inventario y cambios de función

Auditoría de `src/lib/landingContent.ts` y sus consumidores. Las propuestas
de la Fase 0 sobre revisar compatibilidad, consultar disponibilidad y narrar
el trayecto se conservan como intención informativa en 02 y 05. Quedan
sustituidas como frases sueltas por la ficha y el silencio de la ruta.

| Origen actual | Tratamiento futuro |
|---|---|
| `meta`, `page.tsx`, `opengraph-image.alt.txt` | Conservar SEO, título descriptivo, canonical, Open Graph y texto alternativo coherente con el carro. Revisar las ciudades del título y «donde estés, con seguimiento del pedido» de la descripción. Evitar promesas también en tarjetas compartidas. |
| `chrome` | Conservar «Saltar» y su destino explícito, «Apagar sonido» y «Encender sonido» según estado. Revisar la etiqueta y los anuncios del medidor (§13.1). |
| `gate` | «Repu» pasa a «REPU». Separar servicio y ciudades. Las dos variantes «para conocernos» pasan a evaluación como «para continuar». Adaptar la descripción de bornes al plano real. |
| `stranded` | Conservar pregunta y descripción del carro. Retirar «Toca la pantalla para alumbrar» y «Mueve el cursor para alumbrar». Mover `titleIgnited` a 07. |
| `pin` y `DEMO_BATTERY` | Mantener titular y «Pedir» ilustrativo. «Pedido confirmado» lleva punto final. Revisar la descripción del dedo si desaparece. Grupo 34, 12 V y 750 CCA proceden de un ejemplo histórico. «Compatible con tu carro» y «Garantía 24 meses» requieren respaldo. |
| `shop` y `route` | Retirar «Para comercios», «Un local cerca la tiene lista.» y «Para ti». Conservar notificación, mover titular de ruta a 04. Ajustar descripciones de preparación y trayecto. Eliminar «Ciudad» y anuncios de variantes junto con el selector, sin alterar las opciones del formulario. |
| `lights`, `SAMPLE_STORES`, `OPEN_SPOTS` | La iluminación sustituye «Tu ciudad se enciende.». Conservar identificación de ejemplos. De los tres puntos actuales pasar a uno. Retirar «Encender tu local en el mapa y registrarlo en Repu» como nombre accesible. Describir la apertura de información. Omitir oferta y lista de espera. |
| `arrival` | Conservar el sentido de «Llegó la batería» en la descripción accesible. Actualizar el zoom descrito y coordinar «El carro arrancó. Batería al 100 %.» con el titular para evitar duplicados. |
| `closing` | Preservar pregunta y acciones principales. Cambiar «Ya tengo cuenta» por «Iniciar sesión». La ayuda «Entra al mapa y elige un local cercano.» es funcional si hace falta. Retirar «Registra tu local de repuestos o baterías.» mientras no haya registro. Mantener privacidad y validar ciudades. |
| `sellForm` | «Vende con Repu» identifica hoy el diálogo. Alinear con la acción de 08. Sustituir la expectativa de contacto para activar el local por el estado real antes de pedir datos. Retirar la oferta también aquí. Conservar cierre, ciudad, tipo de comercio, nombre, WhatsApp, ayudas, selección y consentimiento con enlace válido. |
| `validation`, `sellForm` y `SellDialog` | Conservar errores específicos de nombre, ciudad, celular, tipo y autorización, asociados al campo. «Sitio web» es la trampa oculta. «Enviar», «Enviando…», error y éxito deben corresponder a operaciones reales. No anunciar recepción ni respuesta próxima sin confirmación. Mantener la variante sin WhatsApp y la alternativa con mensaje prellenado solo si el canal existe. |

## 10.3. Jerarquía tipográfica

| Nivel | Función | Criterio |
|---|---|---|
| 1 · Titular cinematográfico | Pregunta, solución, despacho y resolución. Pregunta final como eje de la decisión. | Presencia y contraste alto en espacio negativo. Una o dos líneas, hasta tres justificadas en móvil pequeño a escala habitual. |
| 2 · Contexto | Tablet, confirmación, estado opcional de ruta y «¿Tu local?» | Breve y próximo al objeto, menor que el titular. El punto interactivo sigue siendo reconocible como botón. |
| 3 · Información funcional | Datos de ficha, garantía, cobertura, ejemplo, ayuda y errores | Legible incluso en el encuadre más pequeño. Evitar perspectiva o decoración que deforme las letras. |
| 4 · Conversión | Pedir, vender e iniciar sesión en 08, venta opcional en 06 | Distinguir acciones reales de la demostración. Orden de lectura, foco visible y nombres claros. |
| 5 · Controles persistentes | Salto, sonido, energía y orientación en la historia | Reservar bordes propios, con acceso inmediato. Separar carga técnica, avance y energía (§13.1). |

Probar Anybody con más peso y menor condensación en 01, manteniendo
la evolución de peso y ancho por escena. Evaluar el texto funcional con
la fuente de lectura y su sustituta. El orden visual no determina por sí
solo el nivel semántico de los encabezados. El zoom tiene prioridad sobre
un número de líneas o una partición concreta.

## 10.4. Coreografía por acontecimiento

| Escena y detonante | Entrada y cámara | Lectura estable | Salida |
|---|---|---|---|
| 00 · organización del campo | Marca ya visible, aumenta el contraste alrededor del signo. | Servicio desde el primer cuadro, sin esperar la animación. | El impulso concentra el campo y conduce al faro. |
| 01 · intento fallido | Una máscara breve descubre la pregunta al caer la luz. | Cámara en reposo, silueta y pregunta juntas después del fallo. | Atenuar al elevarse el plano, sin ocultar el punto óptico. |
| 02 · revelación de ubicación | La apertura de la calle descubre el titular. La ficha entra con un desplazamiento corto. | Primero ubicación y elección legibles, después confirmación en el mismo espacio. | El pulso deja la ficha y llega a la tablet. |
| 03 · activación de tablet | La luz interior sube y aparece la notificación completa. | Mantener letras nítidas hasta identificar el artículo. | La cámara descubre la batería y el mostrador oculta la pantalla. |
| 04 · cierre de cajuela | El encuadre se asienta, el titular gana opacidad. | Texto fijo y logo posterior libres de cruces. | Retirar por contraste antes de acelerar. |
| 05 · silencio visual | La moto toma velocidad sin entrada de titular. | El ojo sigue la estela. El rótulo de ejemplo, si hace falta, permanece fijo. | La cámara asciende sin encadenar mensajes. |
| 06 · activación de locales | Las luces revelan el punto libre al abrir el plano. | Punto estable. Solo por acción aparece la invitación en un área quieta. | Cerrar la invitación o seguir hacia el carro. Evitar dejar foco oculto. |
| 07 · encendido de faros | Tras el 100 %, el reflejo descubre la respuesta con una variación mínima de escala. | Luz contenida, respuesta inmóvil antes del velo. | Las partículas conducen al cierre, sin tapar anticipadamente el texto. |
| 08 · reorganización del campo | Las partículas se apartan del centro, las acciones están disponibles de inmediato. | Sin caducidad, fondo calmo incluso con foco o puntero. | Solo por navegación o retroceso. El diálogo conserva el contexto. |

La cámara puede descubrir u ocultar palabras completas fuera de su ventana
de lectura. Evitar máquina de escribir, letras escalonadas, rebotes,
rotaciones arbitrarias, glitch, resplandor excesivo, vibración, seguimiento
del cursor y desenfoque prolongado. Durante la lectura solo cabe movimiento
ambiental sutil, sin arrastrar texto ni alterar su contraste.

## 10.5. Ritmo, lectura y paradas propuestas

**Pauta inicial para un tramo con titular.** Preparación visual del 0 al
15 %, aparición del 15 al 25 %, lectura estable del 25 al 80 % y salida
del 80 al 100 %. Son proporciones de progreso local, sin equivalencia fija
en segundos. Los acontecimientos de §10.4 mandan sobre esta pauta. En 00 y
08 el texto es inmediato. En 02 se necesitan dos momentos legibles. En 04
la lectura termina antes de acelerar. En 07 empieza tras el arranque.

**Inventario actual.** En `landingWorld.ts`, `SHOP_PERK_RANGES` cubre
40–56, 55–71, 70–86 y 85–100 % de `s3`. `ROUTE_PERK_RANGES` cubre
13–25, 24–37, 36–49 y 48–61 % de `s45`. `perkBeat` lleva los puntos
medios a `SNAP_BEATS`. Las 16 paradas internas excluyen portada y cierre.
La tabla propone **7 momentos de reposo internos** para prototipar.
Los números de la segunda columna describen el código vigente. Las nuevas
posiciones se fijarán por acción visible, sin heredar porcentajes a ciegas.

| Tramo y longitud actual | Paradas actuales (%) | Propuesta de redistribución | Reposos |
|---|---|---|---|
| 00 · portada, 100 svh | Inicio en flujo | Conservar entrada, orientación y salto inmediatos. | Externo |
| 01 · `s1`, 70 svh | 55 | Conservar una vez apagados los faros y revelada la pregunta. | 1 |
| 02 · `s2`, 160 svh | 14, 64, 86 | Fusionar titular y elección legible, conservar confirmación. Hoy el pin aparece hacia el 52 % y la ficha se estabiliza al 64 %. Reubicar la lectura junto a la ficha. | 2 |
| 03 · `s3`, 180 svh | 30 · 48 · 63 · 78 · 92,5 | Reorientar la primera a la tablet activa. Eliminar cuatro paradas de ventajas y acompañar sin interrupción la preparación. | 1 |
| 04 · entrada de `s45` | 7,5 | Trasladar al cierre de cajuela, antes de que arranque la moto. | 1 |
| 05 · ruta de `s45` | 19 · 30,5 · 42,5 · 54,5 | Retirar las cuatro interrupciones. Dejar un recorrido continuo que se pueda detener y revertir. | 0 |
| 06 · red de `s45` | 76, 95 | Fusionar apertura y oferta en la vista ya proyectada con «¿Tu local?» utilizable. La rama comercial no añade desplazamiento obligatorio. | 1 |
| 07 · `s7`, 110 svh | Ninguna | Añadir una pausa de lectura tras el 100 % y antes del velo. | 1 |
| 08 · `s8`, 100 svh | Cierre en flujo | Mantener destino directo y permitir que el contenido crezca. | Externo |

**Condiciones para el prototipo de movimiento.**

- `s45` comparte 420 svh. La moto ya avanza al 4–60 %, la cámara abre al
  62–76 % y los puntos surgen al 76–90 %. El 7,5 % actual llega tarde para
  la cajuela. Reservar un intervalo previo o situar el despacho al final
  de `s3`. Realinear estela, sonido, luces y posición con la misma fuente.
- Borrar solo los cuatro puntos de ruta dejaría 287,7 svh
  entre 7,5 y 76 %. `scrollStepper` podría recorrerlos en un gesto
  (480–1500 ms con 220 ms de quietud). Al fusionar también las paradas
  de ciudad, el salto crecería. Evaluar scroll nativo continuo en 05,
  con entrada y salida interrumpibles en ambos sentidos, y revisar
  el ajuste obligatorio del CSS para tacto y teclado. Recalibrar longitud,
  cámara y tramos antes de decidir si hace falta alguna guía adicional.
- En 07, `ARRIVAL_PHASE.ignite` está al 45 % y `cover` al 65 %. Separar
  la lectura del velo si ese intervalo oculta la respuesta. Un porcentaje
  disponible no demuestra que la frase se alcance a leer.
- Ajustar por longitud, complejidad visual, velocidad de interacción y
  pantalla. Con texto grande, dar más espacio a la ficha y pasar a flujo
  normal si hace falta. Al detenerse, mantener el mensaje completo. Al
  invertir, recuperar el estado correspondiente. En gestos rápidos resolver
  el estado alcanzado sin encolar mensajes ni anuncios. Evitar temporizadores
  de lectura y esperas forzadas. «Saltar» debe interrumpir cualquier avance.
- Revisar en su fase `src/lib/__tests__/landingWorld.test.ts`. Hoy exige
  una parada por ventaja, ninguna en llegada y un máximo de 120 svh entre
  paradas del mismo tramo. Sustituir esas expectativas solo al validar la
  nueva distribución. Conservar orden, reversibilidad, continuidad entre
  tramos y pruebas de batería, ruta y proyección. Medir la duración real
  en dispositivos antes de revisar el presupuesto de recorrido.

## 10.6. Verificación funcional y condiciones de publicación

Contraste documental con [APP_FLOW.md](./APP_FLOW.md) §§1–4,
[ROADMAP.md](./ROADMAP.md) §§1–4.1 y lectura del código de `front-user/`.
**Confirmada** se limita a la conducta identificada aquí. La existencia
de un texto, un dato de prueba o una opción de formulario no acredita
operación comercial en producción. Las alternativas de esta tabla son
**propuestas pendientes**, nunca sustituciones automáticas del guion.

| Afirmación o decisión en conflicto | Clasificación y evidencia | Resolución antes de publicar o alternativa segura |
|---|---|---|
| Servicio de baterías, llantas y repuestos a domicilio | **Parcialmente disponible.** Propuesta documentada y filtros de mapa. Catálogo aún con datos de prueba (§2.2 del roadmap). | Confirmar surtido operativo por zona. Si falta, presentar el recorrido como demostración de Repu. |
| «Bogotá · Medellín» en 00 y 08, título SEO y entrega desde la ubicación | **No verificable con la información disponible.** Las opciones de ciudad y el mapa de ejemplo no prueban cobertura. | Verificar ambas zonas y condiciones con operaciones. Mientras tanto, omitir la línea geográfica y evitar alcance universal en metadatos. |
| Disponibilidad de inventario | **Parcialmente disponible.** `src/services/api.ts` deriva disponibilidad de stock positivo y `ProductModal` muestra unidades. No asegura reserva. | Usar «Consulta la disponibilidad antes de pedir.» o un dato rotulado como ejemplo. Verificar vigencia. |
| Compatibilidad por vehículo | **Parcialmente disponible.** `compatibleVehicles` es opcional en la ficha. No hay filtro automático acreditado. | Mostrar solo la lista disponible. Alternativa «Revisa en la ficha si la batería le sirve a tu carro.» |
| Referencia, especificaciones y garantía de 24 meses | **Ilustrativa** la referencia de `DEMO_BATTERY`. **No verificable con la información disponible** la garantía de venta. | Mantener 12 V coherente entre objetos. Comprobar condiciones por producto o suprimir la garantía y demás datos sin respaldo. |
| «Pedir ahora» y «Iniciar sesión» | **Confirmada** la navegación a mapa protegido y login. | Respetar el control de sesión. No sugerir compra instantánea ni acceso sin iniciar sesión al mapa. |
| «Pedir» y «Pedido confirmado.» en 02 | **Ilustrativa** la interacción. **Confirmada** la creación de pedidos en el checkout de la app según su flujo. Pago simulado. | Anteponer «Pedido de ejemplo» en la demostración. No emitir comprobante, cargo, promesa de pago ni confirmación operativa. |
| Recepción digital y «Recibe pedidos de conductores cercanos.» | **Parcialmente disponible.** Se descubren locales y se crean pedidos. La app de tienda figura como futura. | Verificar recepción efectiva y admisión del local. Alternativa «Conoce cómo vender con Repu.» |
| «Sale con el domiciliario del local.» y «Despacha con tu propio equipo.» | **No verificable con la información disponible.** El repartidor que ve el cliente es simulado. | Validar la modalidad con operaciones. Alternativa «El pedido sale del local.» y omitir la condición de equipo propio si no se confirma. |
| Seguimiento en vivo de conductor y comercio | **Pendiente de implementación.** El pedido avanza manualmente. El front no consume SSE y no se acredita un panel de comercio. | Ruta ilustrativa. Reservar ambas promesas y cualquier equivalente en la descripción SEO hasta verificarlas por separado. |
| «Vender con Repu», registro y contacto | **Confirmada** la apertura del diálogo con JS. **Pendiente de implementación** la recepción de solicitudes. `leadService` devuelve `LEAD_NOT_CONFIGURED` o rechazo sin enviar. | Explicar desde el inicio «El registro en línea aún no está activo.» Ofrecer WhatsApp únicamente con canal configurado y verificado. Si se habilita el envío, identificar el formulario como solicitud de contacto y confirmar solo tras recepción. |
| Activación del comercio | **No verificable con la información disponible.** Ni el punto iluminado ni el diálogo dan de alta al negocio. | Omitir compromisos de activación o plazos. Explicar el siguiente paso solo al confirmarlo. |
| Promoción, comisión del 0 % y periodo de 30 días | **Pendiente de aprobación comercial.** `MERCHANT_LAUNCH_OFFER` alimenta ciudad y diálogo. | Retirar en ambos lugares. No inferir gratuidad de otros servicios. |
| Contador de comercios y nombres del mapa | **No verificable con la información disponible** el contador «N». **Ilustrativas** las ubicaciones. | Sin cifras provisionales ni prueba social inventada. Mantener rótulo de ejemplo, reducir nombres y verificar coincidencias en RUES antes de usarlos. |
| «Ya prendió.», instalación de batería, diagnóstico, reparación y asistencia mecánica | **Ilustrativa** la resolución. Servicios adicionales **no verificables con la información disponible**. | Mostrar la entrega y la recuperación narrativa. Evitar representar una instalación profesional incluida o garantizar resultados. |
| Tiempos y precio de entrega | **No verificable con la información disponible** un compromiso de entrega. El checkout calcula una estimación local y el costo está por confirmar. | Sin plazo garantizado, cifras de rapidez ni promesa de envío gratis. |
| Privacidad y datos de contacto | **Pendiente de implementación** el enlace definitivo. `PRIVACY_POLICY_URL` usa un marcador. | Conservar el acceso en cierre y consentimiento. Validar destino, canal y texto de contacto antes de recoger datos. |

Registrar la resolución de cada conflicto antes de publicar el mensaje
afectado. Si falta evidencia, mantener el literal aprobado en §9 y revisar
con el propietario su omisión o la alternativa propuesta. Los pendientes
funcionales siguen en su [documento de estado](./ROADMAP.md).

---

# 11. ESTRATEGIA DE RECURSOS VISUALES Y TECNOLOGÍA

Para cualquier trabajo con Blender, sigue la [regla de Blender GPU en AGENTS.md](../AGENTS.md#blender-gpu).

El propietario comunica que el entorno 3D fue validado en la fase anterior.
El [historial del 17 de diciembre](./CHANGELOG.md) registra la política
de GPU. No se localizó en `docs/` un informe independiente de rendimiento
o de renders. Esta fase conserva la regla y no vuelve a diagnosticar el
equipo. La GPU de producción artística no es un requisito para el visitante.

**Dependencias para futuros fotogramas.** Con autorización de la fase
correspondiente, partir de la referencia B y su anclaje aprobado, definir
cámaras horizontal y vertical, registrar proyección y área libre para HTML.
Comparar 01 con 07 y el inicio del ascenso de 02 antes de multiplicar
variantes. Encadenar ficha, tablet, estante y cajuela con la misma batería.
Verificar la cara posterior de la moto en 04 y 05. Reutilizar relieve,
calle y destino al abrir 06. Reservar una composición legible de bajo coste
por escena. No producir recursos como parte de la Fase 0.5.5. La producción
del automóvil sigue las subfases 0.5.6-A a 0.5.6-G de la §14.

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

## 12.1. Formatos de validación futura

| Formato | Referencias mínimas | Prioridad de composición |
|---|---|---|
| Móvil pequeño | 320 × 568, 360 × 640, 375 × 667 | Un protagonista, texto próximo, menos etiquetas y espacio para controles. Permitir mayor altura de contenido. |
| Móvil convencional | 360 × 800, 390 × 844 | Lectura vertical conjunta con el objeto, sin huecos dependientes del alto del navegador. |
| Móvil grande | 412 × 915, 430 × 932 | Aprovechar el alto para relieve y suelo, sin separar el titular de la acción. |
| Tablet | 768 × 1024, 820 × 1180 y giro a 1024 × 768 | Mantener unidad vertical o repartir en dos áreas si cabe el texto real. Comprobar tacto. |
| Escritorio | 1280 × 720, 1366 × 768, 1440 × 900, 1920 × 1080 | Composición asimétrica con eje de cámara, espacio negativo y profundidad lateral. |
| Ultrapanorámica | 21:9 y 2560 × 1080 | Extender entorno lateral. Conservar la pareja objeto y mensaje en el centro útil, sin estirar el vehículo. |
| Horizontal baja | 568 × 320, 667 × 375, 844 × 390 | Distribuir en paralelo antes de reducir letra. Si no cabe, permitir flujo vertical y retirar ornamentos. |

## 12.2. Matriz de encuadres y áreas de lectura

En 00–07, reservar esquinas superiores para sonido y salto, franja
inferior para el medidor y márgenes seguros de pantalla. Las reservas
se descuentan del área útil **antes** de ubicar texto y protagonista.
En 08, ceder el centro a las acciones y reservar el pie. Los números
de líneas son orientativos a escala habitual. La última columna detalla
qué proteger también al cambiar la altura disponible o girar la pantalla.

| ID | Móvil vertical · posición, alineación y líneas | Escritorio · espacio libre y acción dominante | Poca altura, giro y riesgo al redimensionar |
|---|---|---|---|
| 00 | Marca centrada, servicio en 1–2 líneas debajo, cobertura aparte. Guía sobre el medidor. | Centro limpio entre bornes, campo activo en los flancos. | Comprimir campo y separar guía de controles. La marca nunca empuja el salto fuera de vista. |
| 01 | Pregunta en 2 líneas, a izquierda justo encima de la silueta. Plano próximo con faro libre debajo. | Titular izquierdo en 1–2 líneas. Carro a la derecha, actividad en óptica y reflejo. | Poner texto al lado. Reencuadrar respecto al techo y al faro, evitando hueco vertical y corte de ruedas. |
| 02 | Titular arriba a izquierda en 2–3 líneas. Ubicación en medio y ficha debajo, fuera del medidor. | Texto a izquierda y mapa a derecha. Ficha en hueco contiguo al pin. | Alternar área de mapa y detalle sin recortar datos. El pin no debe tapar la confirmación. |
| 03 | Sin titular. Tablet próxima al centro, notificación y producto en dos renglones alineados a izquierda. | Tablet en primer plano, estante y mostrador al lado opuesto. Luz detrás del artículo. | Acercar tablet y luego producto, dejando un fondo tranquilo para la lectura. Evitar miniaturizar las letras. |
| 04 | Titular superior a izquierda en 2–3 líneas. Cajuela debajo y logo despejado. | Texto en 1–2 líneas en lateral quieto, moto en tres cuartos posterior. | Separar mensaje y cajuela en dos áreas. No cruzar la letra con el logo o la estela. |
| 05 | Sin titular. Opcional una línea fija en margen libre sobre el medidor. Moto centrada con espacio por delante. | Travelling lateral y relieve en profundidad. Rótulo en borde interior sin cruzar la ruta. | Mantener horizonte, moto y destino. Retirar «En camino» antes de invadir el rótulo de ejemplo. |
| 06 | Punto en área central alcanzable, una línea. Invitación alineada a izquierda en zona libre, 2–3 líneas por mensaje y acción debajo. | Red a un lado y espacio negativo para invitación al otro. Conservar relación entre punto y texto. | Reproyectar etiquetas con sus dimensiones. Quitar nombres antes de solapar punto, destino, acción o controles. Permitir ampliar el contenido. |
| 07 | Una línea próxima al carro, en el área de la pregunta de 01. Energía debajo y fuera de las letras. | Recuperar eje izquierdo y vehículo derecho de 01. El reflejo acompaña la respuesta. | Volver al par lateral de 01. Evitar velo, faro bajo el texto o medidor encima del reflejo. |
| 08 | Marca y pregunta centradas en 1–2 líneas. Acciones apiladas, acceso secundario y privacidad alcanzables. | Centro limpio, dos acciones principales en paralelo si caben. Las partículas quedan en la periferia. | Permitir desplazamiento natural hasta el pie y con teclado virtual. No fijar botones sobre los enlaces. |

**Regla de adaptación para las nueve escenas.** Mantener el momento narrativo
al cambiar las barras dinámicas, la orientación o el tamaño de la ventana.
Recalcular límites de lectura con el área segura y las dimensiones reales
del texto. No reiniciar la historia ni cambiar de parada al llegar la fuente.
En la transición de portada a 01, componer pregunta y carro como un grupo
según la caja visible de la silueta y la altura del texto. El espacio adicional
va al entorno. Evitar fijar sus posiciones por separado mediante distancias
rígidas. Probar fuente de respaldo, tamaño ampliado, zoom al 200 % y cadenas
más largas para futuras traducciones. Admitir redistribución de líneas,
sin elipsis ni recortes de información esencial.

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

## 13.1. Accesibilidad, energía y alternativas de lectura

**Tres conceptos distintos.**

| Concepto | Significado y tratamiento |
|---|---|
| Carga técnica | Disponibilidad de recursos. Solo informar de una espera real que afecte a la tarea. Nunca vincular descargas al indicador del carro. |
| Progreso narrativo | Lugar en la historia. Orientar con encabezados, secciones y la opción de saltar. Si se expone un avance, identificar la escena sin recitar porcentajes de scroll. |
| Energía ilustrativa | Metáfora de recuperación del carro, sin telemetría física. Conservar 0 % en 00–01, progresión durante el pedido y 100 % únicamente al arrancar en la secuencia de 07. |

Hoy `ChargeMeter` tiene `role="meter"` y `chrome.meterLabel` dice «Carga de la página».
`LandingController` actualiza los enteros y anuncia en vivo 25, 50 y 75 %
además del arranque. **Propuesta de nombre pendiente de prueba** para el
medidor. Usar «Energía del carro en la historia». Mantener el valor consultable,
sin convertir cada cambio en anuncio. Priorizar el desenlace una sola vez
si aporta información adicional. Evitar que lector, título y anuncio repitan
lo mismo. Al saltar directamente, llevar el foco a la pregunta de 08 sin
narrar hitos omitidos. Al volver, recuperar la energía del tramo visible,
sin repetir efectos por cada cruce.

El número, el relleno y el valor accesible deben derivarse del mismo hito,
sin redondear a 100 antes de encender. Hoy `batteryAt` mantiene 0 al inicio
y pasa por 20, 38, 70 y 90 % antes del arranque. Son referencias del guion
actual, no mediciones físicas. `ignited` queda activado al llegar al cierre,
incluso por salto. Revisar en las fases 7 y 8 la diferencia entre estado visual
reversible y efectos discretos ya disparados (§6.1).

**Lectura y operación.**

- Entregar el contenido esencial como HTML semántico en orden 00–08.
  Los textos nunca dependen de imagen, textura, GLB, canvas, WebGL, shader
  o video. Para 03 y 05 conservar nombres de sección descriptivos sin
  introducir titulares visibles. Proporcionar descripciones breves de
  acciones significativas en los planos silenciosos. Evitar duplicar una
  descripción visible en una segunda lectura oculta.
- La optimización que oculta escenas distantes no debe cortar la lectura
  secuencial. Prever una lectura lineal accesible independiente de la
  cámara, derivada del mismo contenido. En 02 y 03 revisar las capas
  actuales con `aria-hidden` para incluir confirmación y notificación.
  Ninguna acción de ejemplo entra en el orden de tabulación.
- Mantener «Saltar» como enlace a `#cierre`, con foco en `#cierre-title`
  cuando haya JS. Al ocultarlo en 08, retirar también su foco. Mantener
  controles nativos, nombres coherentes, foco visible sin obstáculos y
  activación por teclado sin depender de arrastre, color o sonido.
  Probar objetivos táctiles cómodos, preferentemente de 44 × 44 px.
- En 06 poder desplegar y cerrar la invitación, seguir sin abrirla y
  volver al punto. Hoy `CityStores` enciende el punto y programa el diálogo
  tras 420 ms la primera vez. Sustituir ese automatismo por la decisión
  explícita de §9. Para el diálogo conservar cierre con Escape, retorno al
  disparador visible, etiquetas, ayuda, consentimiento y foco en el primer
  error. Si no hay envío posible, comunicarlo antes de pedir datos.
- Comprobar contraste sobre el fondo de menor legibilidad de cada secuencia.
  Objetivos mínimos de 4,5:1 para texto normal y 3:1 para texto grande y
  elementos gráficos esenciales. Acompañar luz, audio y vibración con
  estado comprensible. Permitir detener movimiento ambiental persistente.

**Degradación progresiva y equivalencia narrativa.**

| Condición | Resultado requerido |
|---|---|
| Movimiento reducido (`rm`) | Lectura estática, sin vuelos, destellos, parallax ni transiciones obligatorias. Mantener una conclusión explícita en 07 aunque hoy el respaldo la omita. |
| Sin animaciones dirigidas por scroll (`io` o `?respaldo=1`) | Escenas en flujo normal y contenido completo incluso sin transiciones de entrada. |
| Sin WebGL, pérdida de contexto o móvil limitado | Usar encuadres estáticos o capas ligeras. Reducir primero partículas, resolución y planos simultáneos. Detener bucles fuera de vista. |
| Red lenta, error de imagen o fuente | Reservar el espacio del recurso, mantener HTML contrastado y acciones disponibles. Un fallo de carga no debe exigir reintentar para seguir. |
| JS limitado, demorado o desactivado | Permitir leer, saltar, acceder a mapa, login y privacidad por enlaces. Hoy la venta depende de un diálogo dinámico. Prever información comercial en HTML y un contacto confirmado si existe. En su defecto, explicar la indisponibilidad sin botón inerte. |

En cada alternativa comprobar problema, solución, pedido de ejemplo,
recepción, despacho, viaje, invitación opcional al comercio, entrega,
resolución y elección. El usuario debe poder ir al producto antes de
cualquier animación. Preservar la propuesta de venta incluso si el
formulario no está disponible.

## 13.2. Entrega visual desde 08 al inicio de sesión

**Flujo localizado por lectura de código.** `SceneClosing` enlaza directamente
a `LOGIN_PATH` (`/login`). La salida con portal `lx-leaving` pertenece a
«Pedir ahora» hacia `APP_ENTRY_PATH` (`/mapa`). Con JS espera hoy 460 ms
o 120 ms con movimiento reducido. `src/proxy.ts` redirige a `/login` si
falta la cookie en la ruta protegida. La landing permanece pública.
`LoginForm` dirige a `/mapa` tras el éxito o al reconocer sesión autenticada.
No tomar decisiones de sesión desde la landing. Conservar las reglas de
[autenticación](./AUTHENTICATION.md).

En `src/app/(auth)/layout.tsx`, `MagneticBackground` envuelve el contenido
en `AuthBackground`. `(auth)/login/page.tsx` monta `LoginForm`. El campo
es Canvas 2D con limaduras orientadas por un dipolo que sigue puntero o
dedo y deriva en reposo. Un toque en el fondo produce pulso e inversión.
El formulario usa `AuthFieldContext` para comunicar reposo, correo cian,
contraseña magenta, error, carga púrpura y éxito. Con movimiento reducido
o si falla el motor se conserva el fondo base sin simulación magnética.

**Dirección de continuidad para 08.** El último plano de la landing debe
funcionar como antesala del primero de acceso, también si el mapa redirige.

1. Al disiparse el reflejo del faro, llevar las partículas a una deriva
   suave alrededor del centro de la futura tarjeta. Conservar dirección
   y profundidad aparente. Mantener libres pregunta y acciones.
2. Aproximar fondo y densidad al reposo del login antes del clic. Su campo
   usa azul noche `#070d1d` → `#0b1226` → `#060a16`, acento cian y una
   separación nominal de 30 px, 36 px con puntero grueso. `GateField`
   usa 22 o 27 px según ancho. Ajustar en el encuadre final la transición
   de escala y distancia aparente, sin duplicar motores ni cambiar el login.
3. Al activar el enlace, navegar sin añadir esperas. Mantener una base
   oscura compatible con el fondo previo al canvas. Evitar blanco, cambio
   abrupto de luminosidad, salto de escala o reinicio perceptible. El
   formulario toma el control de los estados. No anticipar éxito ni carga.
4. Comparar en navegador el último cuadro, el primer fondo y el campo
   activo tanto por enlace directo como por redirección. Incluir red lenta,
   regreso, acceso con sesión y movimiento reducido. Son dos entornos
   separados. La continuidad es un objetivo perceptivo pendiente de prueba.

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

## FASE 0.5.5 — DIRECCIÓN NARRATIVA, EDITORIAL Y TIPOGRÁFICA

**17 de diciembre de 2026 · Documentación preparada para revisión.**
Se integraron las decisiones del propietario en §§3–4, el mapa técnico en
§6.2 y el guion 00–08 en §9. La §10 sustituye la secuencia de ocho ventajas
por acciones y contexto. Las §§11–13 fijan dependencias de producción,
encuadres, accesibilidad y continuidad con el login.

El alcance fue lectura del repositorio y edición exclusiva de este plan.
Sin implementación, ejecución de Blender, recursos, pruebas de navegador
ni cambios en el producto. Las paradas, encuadres, alternativas comerciales
y nombres accesibles propuestos esperan validación. Criterios en §15.

**Punto de parada.** Revisión del propietario. Esperar un prompt
independiente antes de iniciar cualquier fase posterior.

---

## FASE 0.5.6 — PRODUCCIÓN DEL AUTOMÓVIL B

**Etapa propuesta por el propietario el 17 de diciembre de 2026. En
construcción de volúmenes tras la auditoría 0.5.6-C.1.** Convierte la
dirección B de la §4 en un recurso maestro reutilizable en 01, en el ascenso de 02 y en 07, antes de integrarlo
en la landing en la Fase 1.

| Subfase | Objetivo | Entregable principal |
|---|---|---|
| 0.5.6-A | Diseño industrial y definición visual del automóvil | Brief de diseño, firma lumínica y anclaje óptico aprobados |
| 0.5.6-B | Vistas maestras y referencias geométricas | Planos ortogonales acotados y hoja de puntos de referencia |
| 0.5.6-C | Arquitectura del modelo 3D y presupuesto geométrico | Formato de entrega, jerarquía, capas y presupuestos aprobados |
| 0.5.6-C.1 | Auditoría independiente y refinamiento | Planos v2, pruebas matemáticas y condiciones para D |
| 0.5.6-D | Construcción inicial en Blender | Modelo de volúmenes con cámaras y renders de arcilla |
| 0.5.6-E | Carrocería, iluminación y materiales, en cinco entregas E.1–E.5 | Modelo maestro con superficies, luces y materiales finales |
| 0.5.6-F | Validación cinematográfica en móvil y escritorio | Fotogramas de 01 y 07 por formato, con el titular encima |
| 0.5.6-G | Optimización y exportación web | Recursos optimizados dentro del presupuesto y su manifiesto |

### Reglas comunes de la etapa

- Cada subfase es una fase de la §2. Al terminarla, detenerse, entregar
  con el formato de la §17 y esperar la aprobación de la letra siguiente.
- **Sin cambios en `src/`.** La etapa produce diseño, geometría y recursos.
  La integración en `SceneStranded`, la animación del fallo y la retirada
  de la linterna corresponden a la Fase 1.
- Blender solo según la [regla de Blender GPU](../AGENTS.md#blender-gpu):
  ejecutable oficial, Cycles en la RTX 5050 con OptiX y comprobación de
  `Path tracing on:` en el log de cada render que se entregue.
- Diseño original sin marcas de fabricante, emblemas, parrillas ni firmas
  lumínicas reconocibles. No descargar modelos, texturas ni HDRI sin
  licencia compatible y registrada.
- Todo placeholder lleva la palabra «provisional» en su nombre de archivo.
  No se aprueba una subfase cuya evaluación dependa de uno.
- Las cifras de esta sección (dimensiones, polígonos, pesos) son
  **propuestas para medir**, no resultados.
- **Nombres en inglés.** Archivos, carpetas, objetos y colecciones de
  Blender, capas de render y recursos exportados se nombran en inglés.
  El contenido de la documentación sigue en español
  ([AI_GUIDELINES.md](./AI_GUIDELINES.md) §1, regla 11).
- **Ubicación.** Fuentes no servidas en `front-user/design/landing/automobile/`.
  Las referencias aprobadas por el propietario ya están en `references/`:
  `automobile-B-views.png` (perfil, planta, frente y posterior) y
  `automobile-B-concept.png` (tres cuartos delantero nocturno y estados
  apagado y encendido del faro). Planos y documentación están en
  `blueprints/` y `documentation/` desde 0.5.6-C. C.1 incorpora
  `validation/` para pruebas ligeras. En D se prevé `scripts/` y una raíz
  externa para fuentes pesadas según la arquitectura §10. Exportaciones web en `front-user/public/landing/automobile/`,
  sin consumidores hasta la Fase 1 y sin crear todavía.

### 0.5.6-A — Diseño industrial y definición visual del automóvil

**Objetivo.** Fijar qué es el automóvil B antes de dibujar planos.

**Trabajo.**

- Localizar la referencia B aprobada. Si no está disponible, resolver su
  identificación con el propietario sin inventar detalles (§18).
- Definir proporciones de hatchback urbano compacto de cinco puertas
  plausible en Colombia: relación entre capó, habitáculo y cola, voladizos,
  altura libre y diámetro de rueda.
- Definir el lenguaje de superficies: líneas de carácter, hombros,
  esculpido lateral y transición del techo a la cola. Evolución visual
  del 10–15 % sobre la silueta aprobada, sin cambiar su escala (§4).
- Diseñar la firma lumínica delantera y trasera, el tablero visible desde
  fuera y los rines de cinco aspas.
- **Elegir el punto del conjunto óptico frontal** que une 00, 01 y 07
  (§4, continuidad 01 ↔ 07). Describirlo con palabras y en boceto.
- Fijar la paleta de materiales: azul grafito oscuro satinado, cristales
  ahumados, caucho, metal de rines y plásticos técnicos (§4.1).

**Entregables.** Brief de diseño de una o dos páginas, bocetos o
fotogramas conceptuales del tres cuartos delantero y del perfil, estudio
de la firma lumínica encendida y apagada, y lista de lo que se descarta
(lujo ostentoso, superdeportivo, prototipo extremo).

**Aceptación.** El propietario reconoce la silueta B. La firma lumínica
y el punto óptico están elegidos. El carro no recuerda a un modelo
comercial concreto. Si un boceto requiere una herramienta externa, se
entrega su prompt profesional (§11) y se indica el origen del resultado.

### 0.5.6-B — Vistas maestras y referencias geométricas

**Objetivo.** Traducir el diseño aprobado en geometría verificable.

**Trabajo.**

- Planos ortogonales de perfil, frente, posterior y planta a la misma
  escala, con cotas coherentes entre vistas.
- Tabla de dimensiones: largo, ancho, alto, distancia entre ejes, vías,
  voladizos, diámetro de rueda y altura libre, en metros.
- Hoja de puntos de referencia (hardpoints): centros de rueda, línea de
  cintura, techo, faros, pilotos, tablero y el **anclaje óptico**, con
  coordenadas en el espacio del vehículo (origen en el suelo, centro del
  eje delantero o del vehículo, a decidir y registrar).
- Definir las cámaras de referencia: 01 horizontal, 01 vertical, inicio
  del ascenso de 02 y 07 horizontal y vertical. Registrar posición,
  objetivo, distancia focal y altura respecto al suelo.

**Entregables.** Planos en SVG o PDF vectorial y la hoja de referencia
en un archivo de texto legible (por ejemplo, JSON comentado en Markdown).

**Aceptación.** Las cotas cuadran entre las cuatro vistas. Las cámaras
de 01 y 07 ven el anclaje óptico en la misma relación con el carro.
Las proporciones siguen la silueta aprobada en 0.5.6-A.

### 0.5.6-C — Arquitectura del modelo 3D y presupuesto geométrico

> **Registro del 17 de diciembre de 2026. C.1 actualiza las propuestas.** Las referencias del propietario ya existían. Por eso
> esta subfase consolida también el brief de A y los planos de B, como
> propuesta, para tener una base medible. Entregables:
>
> - [AUTOMOBILE-B-DESIGN.md](../design/landing/automobile/documentation/AUTOMOBILE-B-DESIGN.md):
>   brief, dimensiones, discrepancias entre vistas, anclaje y puntos.
> - [AUTOMOBILE-B-ARCHITECTURE.md](../design/landing/automobile/documentation/AUTOMOBILE-B-ARCHITECTURE.md):
>   formato (recomienda C con condiciones), jerarquía, LOD, materiales,
>   capas, compresión, presupuestos, niveles y almacenamiento.
> - En `design/landing/automobile/blueprints/`: `automobile-B-orthographic.svg`,
>   `automobile-B-dimensions.json`, `automobile-B-hardpoints.json` y
>   `automobile-B-cameras.json`.
>
> Todas las cifras son propuestas o estimaciones. No hay modelo, renders
> ni mediciones de rendimiento. El lado izquierdo del conductor es +X
> (corrección del sistema propuesto); el anclaje es la punta interior de
> la luz diurna izquierda. Para decisiones vigentes consultar C.1 y §18.

**Objetivo.** Decidir cómo llega el carro a la web antes de modelarlo,
porque el formato de entrega fija la topología y el presupuesto.

**Trabajo.**

- **Decisión de formato**, comparando con criterios de §11 y §13:
  1. Renders prerenderizados por capas (AVIF/WebP) y la composición CSS
     actual. Sin dependencia nueva.
  2. GLB en tiempo real. Exige WebGL y una librería, que §11 no permite
     por defecto.
  3. Híbrido: renders para 01 y 07, con el modelo como fuente única de
     las vistas de 02.
  Recomendar una opción con argumentos. Hasta esta decisión no se
  asume ninguna.
- Jerarquía y nombres de objetos: carrocería, cristales, ruedas (para
  girarlas por separado), interior mínimo visible, luces como mallas
  emisivas separadas (luz diurna, faro, tablero, pilotos) y un objeto
  vacío `optical_anchor` en la posición registrada en 0.5.6-B.
- Convenciones: metros, origen en el suelo, ejes de exportación glTF,
  colecciones, materiales PBR y nombres en inglés para objetos,
  colecciones, materiales, capas y archivos.
- Capas de render necesarias para animar por separado en la Fase 1:
  carro base apagado, faros, tablero, pilotos, reflejos en el pavimento
  húmedo y sombra de contacto. Definir transparencia y modo de mezcla.
- Presupuestos propuestos, para medir en 0.5.6-G: triángulos de la
  fuente maestra y de la versión web, resolución de texturas, peso por
  escena dentro de los 300–800 KB de §13 y efecto en la carga inicial
  de 800 KB.
- Versionado de fuentes: tamaño esperado de los `.blend`, Git LFS o
  almacenamiento fuera del repositorio. Lo decide el propietario.

**Entregables.** Documento de arquitectura del modelo con la decisión de
formato, el árbol de objetos, la lista de capas y la tabla de presupuestos.

**Aceptación.** El propietario aprueba el formato y el versionado.
Cada capa corresponde a un acontecimiento del guion (01 fallo, 07
encendido). El presupuesto es compatible con §13.

### 0.5.6-C.1 — Auditoría y preparación geométrica

**21 de diciembre de 2026 · READY WITH CONDITIONS.** Revisar la
[matriz de hallazgos](../design/landing/automobile/documentation/AUTOMOBILE-B-TECHNICAL-REVIEW.md)
y ejecutar las [validaciones](../design/landing/automobile/validation/README.md).
Las referencias se conservan. Se corrigen vía delantera, flanco, bajos,
pasos, contornos y registro de la firma. Una sola conexión en
`optical_anchor`, izquierda +X, conversión a glTF una vez.
El diseño §§3–6 gobierna los puntos y las dos pruebas de batalla con
rin de 19″, elegido en D.2 (contrato v3). El plano muestra primero `extendedWheelbase`.

La arquitectura §§1–10 propone un maestro, placas y estados para 01 y 07,
continuidad de cámara en 02, partículas independientes y GLB opcional
sujeto a mejora demostrable. Cuatro familias, seis poses y 18 tamaños
se simularon sin Blender. Con reservas ampliadas, 568 × 320 necesita
flujo normal. Presupuestar 680 KB de arranque dentro del
techo de §13. Probar en F/G tipografía HTML, perspectiva, oclusión,
color, transferencia y picos de memoria. El propietario aprobó la arquitectura híbrida y las fuentes
externas de [arquitectura §10](../design/landing/automobile/documentation/AUTOMOBILE-B-ARCHITECTURE.md).

### 0.5.6-D — Construcción inicial en Blender

La corrección D.1.1 conserva v010 como referencia. La entrega local v013
incluye ambas batallas medidas y vistas de la extendida. La aceptación
descrita abajo cubre el conjunto de D.

| Etapa | Trabajo | Estado |
|---|---|---|
| D.1 | Maestro paramétrico, medición de ambas batallas y ocho vistas de arcilla de `extendedWheelbase` | [Galería para revisión](../design/landing/automobile/previews/README.md) |
| D.1.1 | Integración de los cuatro pasos de rueda, sus retornos y encuentros con faldón y parachoques | Aprobada el 2026-12-22. La galería v013 queda en el commit `6edc4aa` |
| D.2 | Refinar volúmenes, carrocería, cristales, guardabarros y continuidad. Incluye la prueba de rueda de 19″ | Aprobada el 2026-12-22 en [v019](../design/landing/automobile/scripts/README.md#d2--piel-nueva--v019), con rueda de 19″. [Galería](../design/landing/automobile/previews/README.md) |
| D.3 | Comparación cinematográfica manteniendo fijos luz, cámaras y ruedas | Aprobada el 2026-12-22 con la [toma 02 de v019](../design/landing/automobile/scripts/README.md#d3--comparación-cinematográfica--v019-toma-02). [v020](../design/landing/automobile/scripts/README.md#cristales-corregidos--v020) corrige solo los cristales y es el maestro aprobado |
| D.4 | Validación técnica y artística. La batalla de 2,68 m quedó [elegida](../design/landing/automobile/documentation/AUTOMOBILE-B-DESIGN.md) el 2026-12-22 | Aprobada el 2026-12-23. [v020](../design/landing/automobile/scripts/README.md#d4--validación-técnica-y-artística--v020) es el maestro de arcilla aprobado. Cierra 0.5.6-D |

[Procedimiento y límites de D.1](../design/landing/automobile/scripts/README.md).
Las vistas WebP son para revisión en Git. El maestro, los PNG y las
evidencias completas permanecen bajo `REPU_ASSETS_ROOT`. Ninguna vista
de esta etapa forma parte de la descarga de la aplicación.

**Objetivo.** Validar volumen y proporción antes de invertir en detalle.

**Trabajo.**

- Modelo de volúmenes sobre los planos de 0.5.6-B: carrocería, ruedas,
  cristales y pasos de rueda, con la jerarquía de 0.5.6-C.
- Colocar `optical_anchor` y las cámaras de referencia.
- Suelo y bordillo provisionales para leer escala y contacto.
- Renders de arcilla (material gris, una luz) en Cycles con GPU desde
  cada cámara de referencia y las cuatro familias. Comprobar juntas,
  pasos y registro óptico antes de escoger la batalla.

**Entregables.** Archivo `.blend` de volúmenes, renders de arcilla por
cámara y el log de Cycles con el dispositivo usado.

**Aceptación.** La silueta coincide con la referencia B en el tres
cuartos delantero y en perfil. Las ruedas apoyan en el suelo y no se
cortan en ningún encuadre. El anclaje queda visible y libre en 01 y 07.

### 0.5.6-E — Carrocería, iluminación y materiales

El propietario dividió E el 2026-12-23 en cinco entregas. Cada una tiene
aprobación artística independiente y ninguna empieza sin autorización
expresa. Todas parten del maestro vigente (v025 desde E.2.1-C.3) sin modificarlo; las
que cambien geometría o materiales producen un maestro nuevo con su
propia versión. El objetivo, el trabajo, los entregables y la aceptación
de abajo siguen siendo los de E completa.

| Entrega | Alcance | Estado |
|---|---|---|
| E.1 | Cinematic Lighting & Surface Exploration. Tres propuestas de iluminación con materiales provisionales idénticos, diagnóstico de superficies y defectos clasificados | Resultados técnicos y exploratorios aprobados el 2026-12-23. Base artística: B, Magnetic Pulse. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-LIGHTING-E1.md) |
| E.1.1 | Magnetic Graphite, Cinematic Lighting Refinement. Tres variantes de luz a partir de B, sin tocar geometría, materiales ni cámaras | Cerrada el 2026-12-24. Dirección aprobada: B3, Magnetic Graphite. B1, Refined, queda como referencia secundaria de legibilidad móvil. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-LIGHTING-E1-1.md) |
| E.2.1 | Body Surface Refinement, en cuatro subfases con aprobación propia | En curso. Subfases A y B cerradas |
| E.2.1-A | Capó, nervaduras y base del parabrisas | Cerrada el 2026-12-24. H2, Sculpted Precision, aprobado y consolidado en v021. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-HOOD-E2-1-A.md) |
| E.2.1-B | Puertas y estribo | Cerrada el 2026-12-30. D2, Sculpted Tension, aprobado y consolidado en v022. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-FLANK-E2-1-B.md) |
| E.2.1-C | Parachoques y guardabarros, en cuatro intervenciones con aprobación propia | En curso. C.1, C.2 y C.3 cerradas, C.4 en revisión |
| E.2.1-C.1 | Front Bumper Refinement. Parachoques delantero, conductos, toma y labio | Cerrada el 2026-12-30. P2, Sculpted Precision, aprobado y consolidado en v023 con el fondo de la toma corregido. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-BUMPER-E2-1-C1.md) |
| E.2.1-C.2 | Front Fender and Wheel Arch Refinement. Guardabarros y paso de rueda delanteros | Cerrada el 2026-12-31. F2, Sculpted Flow, aprobado y consolidado en v024. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md) |
| E.2.1-C.3 | Rear Fender and Quarter Panel Refinement. Guardabarros y panel traseros | Cerrada el 2027-01-01. R2, Sculpted Stability, aprobada con una corrección local y consolidada en v025. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md) |
| E.2.1-C.4 | Rear Bumper Refinement. Parachoques trasero | En revisión. Tres propuestas sobre v025; recomendada RB1, Refined Minimalism. [Estudio](../design/landing/automobile/documentation/AUTOMOBILE-B-REAR-BUMPER-E2-1-C4.md) |
| E.2.1-D | Integrated Surface Validation. Validación integrada de la carrocería | Sin autorizar |
| E.2.2 | Automotive Paint Development. Pintura final y capa transparente | Aplazada |
| E.3 | Glass, Wheels & Interior Materials. Cristal con refracción, rines, neumáticos, disco, pinza e interior | Sin autorizar |
| E.4 | Optical Identity & Narrative Light States. Firma, faros, pilotos y los estados apagado, intento fallido y encendido | Sin autorizar |
| E.5 | Cinematic Look Development Validation. Validación conjunta en las cámaras narrativas antes de F | Sin autorizar |

**Objetivo.** Llevar el modelo a la calidad de referencia del proyecto.

**Trabajo.**

- Refinar superficies: líneas de carácter, juntas de paneles, faros y
  pilotos modelados, rines de cinco aspas y neumáticos con flanco.
- Materiales de §4.1: pintura azul grafito satinada, cristal ahumado,
  caucho, metal satinado y plásticos técnicos, legibles con poca luz.
- Iluminación nocturna de estudio para el desarrollo visual: luz
  principal, contorno y ambiente indirecto. Pavimento húmedo provisional
  para revisar reflejos.
- Estados lumínicos como capas: apagado, intento fallido (tablero y faros
  insinúan y se apagan), encendido de 07 con la luz sostenida.

**Entregables.** Archivo `.blend` maestro, renders de desarrollo visual
del tres cuartos delantero, perfil y detalle óptico, y una hoja de
materiales con sus parámetros.

**Aceptación.** El carro tiene identidad y presencia. Los materiales se
reconocen en penumbra. No aparecen marcas. La firma lumínica y el anclaje
coinciden con 0.5.6-A. El resultado deja atrás el carro SVG actual.

### 0.5.6-F — Validación cinematográfica en móvil y escritorio

**Objetivo.** Comprobar que el carro funciona como plano de la historia
y no solo como objeto aislado.

**Trabajo.**

- Renders de 01 en los encuadres de §12.2 con entorno nocturno mínimo:
  bordillo, pavimento húmedo y arquitectura distante.
- Formatos mínimos de §12.1 y matriz completa de 18 tamaños de C.1.
- Superponer el titular real «¿Se te apagó el carro?» en HTML sobre cada
  fotograma, en una página de prueba fuera de la aplicación, e
  inspeccionarla con Playwright. Comprobar área de lectura, contraste
  (§13.1) y zonas reservadas a sonido, salto y medidor.
- Comparar 01 con 07 (misma escala, ángulo reconocible y anclaje) y el
  inicio del ascenso de 02.
- Revisar la posición vertical del carro en móvil frente a la referencia
  móvil aprobada. Tarea registrada en E.1.1, que no modifica cámaras.

**Entregables.** Hoja de contactos por formato y escena, capturas con el
titular superpuesto y una lista de problemas detectados con su corrección.

**Aceptación.** Se cumplen los criterios de la escena 01 de §9 y los de
la Fase 1 que dependen del recurso: perspectiva coherente, volumen,
profundidad, titular legible junto a la silueta y faro libre. Se
distingue lo revisado en imagen de lo deducido. No se afirma una revisión
visual que no se hizo (§15.3).

### 0.5.6-G — Optimización y exportación web

**Objetivo.** Dejar el recurso aprobado listo para integrarlo en la
Fase 1 sin tocar todavía la landing.

**Trabajo.**

- Exportar según el formato elegido en 0.5.6-C: imágenes por capa en
  AVIF y WebP con los tamaños por formato que necesite `srcset`, o GLB
  comprimido con texturas reducidas si se aprobó tiempo real.
- Revisar bordes con transparencia, banding en los degradados nocturnos
  y nitidez del anclaje óptico.
- Medir los pesos contra el presupuesto de §13 y la memoria de las
  imágenes decodificadas.
- Manifiesto del recurso: archivos, dimensiones, pesos y la proyección
  del anclaje óptico en pantalla para cada cámara y formato, listo para
  que la Fase 1 lo lleve a `landingWorld.ts`.
- Registrar licencias y origen de cada recurso.

**Entregables.** Recursos optimizados en la ubicación aprobada, el
manifiesto y la tabla de pesos medidos.

**Aceptación.** Todo cabe en el presupuesto aprobado o la desviación
está justificada y aceptada. No hay artefactos visibles en los formatos
de 0.5.6-F. Ningún archivo de `src/` cambia y ninguna ruta descarga
todavía los recursos.

DETENTE AL TERMINAR CADA SUBFASE Y ESPERA APROBACIÓN.

---

## FASE 1 — DEFINICIÓN VISUAL Y PROTOTIPO DEL AUTOMÓVIL

**Dirección B aprobada (§4). Requiere 0.5.6-G aprobada.** El diseño,
el modelo, los materiales y los recursos del automóvil salen de la etapa
0.5.6. Esta fase los integra en la escena 01 desde tres cuartos delantero
con reflejos cian sobre pavimento húmedo. Usar las composiciones de §12.2
y probar la jerarquía de §10.3. Reservar el anclaje óptico que enlaza
00, 01 y 07, con la proyección registrada en el manifiesto de 0.5.6-G.

Animar el intento de encendido con los estados de faros,
tablero y reflejos preparados en 0.5.6-E y 0.5.6-G. Si al integrar
aparece un problema del recurso, corregirlo en la subfase que lo produjo
antes de compensarlo en CSS.

El componente `Car` también aparece en `ScenePin`. Aislar el prototipo en
`SceneStranded` para conservar la escena de pedido hasta la Fase 3.

Objetivo:

Establecer el lenguaje visual definitivo de Repu mediante una única
escena de calidad excepcional.

No reconstruyas todavía el resto de la landing.

Trabaja exclusivamente en:

- Integración del automóvil producido en 0.5.6.
- Entorno nocturno de la escena.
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
- Confirmación ilustrativa del pedido según §9, escena 02.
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
- Recogida y preparación del despacho.
- Continuidad visual de la batería.
- Notificación contextual en HTML, sin titular ni lista de ventajas.
- Entrega a la motocicleta, reservando el cierre de la cajuela para la Fase 5.

El establecimiento debe pertenecer al mismo universo artístico aprobado
en la Fase 1.

Cada mensaje debe corresponder a una acción visible.

DETENTE Y ESPERA APROBACIÓN.

---

## FASE 5 — DESPACHO, MOTOCICLETA Y RUTA ILUSTRATIVA

Objetivo:

Elevar la calidad de la entrega y convertir el recorrido en una
secuencia con verdadera profundidad.

Trabaja en:

- Calidad visual de la motocicleta.
- Cierre de cajuela y lectura de 04 antes de acelerar.
- Perspectivas de seguimiento de cámara.
- Movimiento de cámara.
- Geometría de ruta.
- Iluminación del recorrido.
- Línea magenta.
- Cambios de perspectiva.
- Silencio narrativo de 05, con identificación de ejemplo cuando corresponda.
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
- Invitación comercial voluntaria desde un único punto disponible.
- Apertura del formulario únicamente mediante «Vender con Repu».

Retira `CityPicker`, el estado de ciudad de `landingStore`, `data-city`,
`LANDING_CITIES` y las reglas de estilo exclusivas de las dos variantes.
Conserva `CityStores`, la proyección del automóvil y el acceso al formulario
mediante «¿Tu local?» y la invitación de 06. El campo de ciudad del formulario usa
`LEAD_CITY_OPTIONS` y conserva sus opciones y validación.

### Criterios de aceptación de la escena y su respaldo

- Al alejar la cámara se reconocen el origen, el trayecto y el destino.
- Las etiquetas caben en el área visible y respetan las zonas reservadas
  al punto, la invitación comercial, el medidor y los controles.
  Cuando falte espacio, reduce la cantidad de nombres simultáneos.
- El punto y la invitación solo reciben foco o pulsaciones cuando son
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
- Lectura de «Ya prendió.» después del 100 %, también en el respaldo.
- Transición al cierre.
- Presentación de la marca, la pregunta y las dos acciones principales.
- Acceso «Iniciar sesión» y continuidad visual según §13.2.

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

Verifica la reversibilidad de §13.1 tras el arranque y el salto. Probar
la propuesta de limitar sonido, vibración y anuncios a una vez por visita.
Comprobar que el controlador quede en reposo cuando el visitante se detenga.
Validar la redistribución de §10.5 con rueda, trackpad, teclado y tacto.

Corrige los problemas descubiertos sin introducir nuevas escenas
o funcionalidades innecesarias.

Evalúa si sobra algún movimiento o repetición. Si hace falta cambiar
una escena o un literal aprobado, presentar el motivo al propietario
antes de modificar el guion.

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

## 15.1. Criterios documentales de la Fase 0.5.5

| Qué revisar en el plan | Evidencia documental |
|---|---|
| Continuidad del mismo pedido y del protagonista | El carro de 01 vuelve en 07. La batería elegida en 02 pasa por 03 y 04. La moto une las dos escalas de la ciudad. |
| Utilidad para los dos públicos | Acceso desde el origen por salto, rama voluntaria en 06 y elección en 08. No se exige adoptar la perspectiva del comercio. |
| Voz, información y silencio | Literales en §9, ocho beneficios trazables en §10.1, inventario auxiliar en §10.2. Sin titular en 03 ni interrupciones comerciales en 05. |
| Motivo de cada entrada y salida | Evento, estabilidad, pausa y transición diferenciados en §§10.3–10.5, con alternativas de encuadre en §12. |
| Honestidad funcional | Conflictos, alternativas pendientes y condición de publicación en §10.6. Separación entre demostración y controles reales. |
| Producción incremental | Mapa técnico de §6.2, dependencias por escena, presupuesto de §13, equivalencia de lectura y enlace al login. Cada fase conserva su límite. |

## 15.2. Pruebas pendientes de implementación

- Comparar los planos 01 y 07 con la referencia aprobada. Comprobar anclaje,
  escala, firma lumínica, legibilidad y orden de llegada. Revisar el mismo
  producto en 02–04 y la ubicación exclusiva del logo posterior.
- Comprobar que la historia se entiende con cámara detenida, sin sonido,
  sin JS y sin aceleración 3D. Recorrerla también sin abrir la invitación.
- Verificar las ventanas de lectura, el silencio de 05 y el control de la
  ruta al invertir el gesto. Medir la pausa del desenlace y probar salto
  desde el primer cuadro, durante una transición y al regresar.
- Revisar todas las dimensiones de §12, giro, barras móviles, fuente de
  respaldo, zoom, contraste, foco, teclado y lector de pantalla. Probar
  errores, cierre y retorno del formulario, sin enviar datos reales.
- Contrastar los dos accesos al login con §13.2 y la promesa del contenido
  compartido con §10.6. Medir carga, memoria y fluidez en móviles medios
  y limitados. Comparar modos completo y reducido antes de aceptar la fase.

Estas comprobaciones quedan abiertas. La revisión documental no acredita
un resultado visual, una métrica de rendimiento ni una capacidad comercial.

## 15.3. Protocolo por fase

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

**Estado de pausa.** La Fase 0.5.5 espera revisión del propietario.
0.5.6-D está cerrada: D.4 se aprobó el 2026-12-23 y v020 fue el maestro aprobado en ese cierre.
E.1 y E.1.1 están cerradas con B3 como dirección de iluminación. E.2.1-A y E.2.1-B están cerradas: el capó H2 se consolidó en v021, y las puertas y el estribo D2 en v022. E.2.1-C.1 está cerrada: el parachoques delantero P2 se consolidó en v023. E.2.1-C.2 está cerrada: la aleta y el paso de rueda delanteros F2 se consolidaron en v024. E.2.1-C.3 está cerrada: la aleta y el paso traseros R2, con el moteado junto a la puerta corregido, se consolidaron en v025, el maestro vigente. E.2.1-C.4 está en revisión: tres propuestas de parachoques trasero, sin aprobar.
Leer §14, informe, diseño y arquitectura en ese orden. Comprobar Git
y ejecutar los dos validadores antes de usar los planos v3.
No ejecutar Blender con este documento como única autorización.

**Decisiones abiertas por momento de trabajo.**

- Elegir entre RB1, RB2, RB3 o conservar v025 en E.2.1-C.4, parachoques
  trasero. Con B3 las tres propuestas dejan la zaga más oscura: decidir si
  alguna escena la enseña y necesita luz propia.
  E.2.1-D, E.2.2, E.3, E.4 y E.5 se autorizan cada una después.
  F y G comprueban legibilidad y coste antes de la integración de Fase 1.
- Al prototipar, validar particiones de línea, indicación de inicio,
  nombre del medidor, siete reposos propuestos, intervalo de 07, entrega
  al login y equivalencia sin animación. Los porcentajes de lectura son
  orientativos. Se mantienen el 0 % inicial y el 100 % al arrancar.
- Antes de publicar, resolver con producto y operaciones las afirmaciones
  de §10.6, el canal comercial y la política de privacidad. Mantener las
  alternativas diferenciadas hasta su aprobación.

Una vez autorizada cada subfase, verifica la rama `echava` y los cambios
locales, y trabaja únicamente en el alcance de esa letra descrito en la
§14. Al terminar, actualiza el estado al inicio del documento y esta
sección. En la Fase 1, revisa la auditoría de la §6 y evalúa la relación
entre titular y automóvil en móvil y escritorio antes de animar el fallo.

La composición debe permitir que el impulso de la portada alcance el
faro en la Fase 2 y que el ascenso hacia el mapa parta del mismo vehículo
en la Fase 3. Reserva esas transiciones para sus fases correspondientes.

Al entregar el prototipo, actualiza el estado al inicio del documento
y esta sección. Detente y espera la aprobación de la siguiente fase.
