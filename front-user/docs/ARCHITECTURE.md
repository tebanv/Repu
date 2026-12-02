# Arquitectura del frontend

Cómo está organizado el front y qué reglas no se deben romper. Los flujos paso a paso están en [DATAFLOW.md](./DATAFLOW.md), la ubicación de los archivos en [FOLDER_STRUCTURE.md](./FOLDER_STRUCTURE.md) y el backend en [BACKEND.md](./BACKEND.md).

## 1. Capas

```text
UI (componentes) ── lee con selectores ──► Stores Zustand
      │                                         ▲
      │ dispara acciones                        │ actualiza
      ▼                                         │
    Stores ───────── llaman ──────► Servicios (src/services/) ──► red
```

- Los componentes renderizan; la lógica de negocio vive en stores y servicios.
- Cada dominio tiene una sola fuente de verdad, y los componentes se suscriben con selectores específicos.
- La UI y los stores no conocen SDKs ni detalles de red. Solo usan tipos de `src/types/`.
- La traducción entre backend y dominio vive solo en `src/services/`.

## 2. Stores

| Store | Responsabilidad | Persistencia |
|---|---|---|
| `authStore` | Caché de UI de la sesión ([AUTHENTICATION.md](./AUTHENTICATION.md) §6) | `auth-storage` |
| `locationStore` | Coordenadas, permisos y ciclo de vida del GPS | — |
| `filterStore` | Categorías activas, sin lógica de filtrado | — |
| `storesStore` | `masterStores` (zona cargada), `stores` (filtradas) y selección | — |
| `cartStore` | Caché optimista del carrito de `ms-orders` | `cart-storage` (v3, con cambios pendientes), TTL de 24 h |
| `orderStore` | Pedidos reales de `ms-orders` con seguimiento simulado, máximo 20 | `order-storage` |
| `toastStore` | Notificaciones, máximo 4 visibles | — |
| `landingStore` | Hitos discretos de la landing: sonido, ciudad, carro encendido, formulario abierto, "¿Tu local?" encendidos (§8) | — |

## 3. Servicios

| Servicio | Backend | Estado |
|---|---|---|
| `httpClient.ts` | Transporte común hacia los microservicios | Vigente |
| `authService.ts` | `ms-auth` + `ms-users` | Vigente |
| `api.ts` | `ms-companies`, `ms-products`, `ms-categories` (lecturas públicas); adaptadores en [PLAN-CATALOGO.md](./PLAN-CATALOGO.md) §3 | Vigente |
| `supabaseClient.ts` | Sin consumidores | Se retira en el paso 8 del plan |
| `cartService.ts` | `ms-orders` (carrito); API de cantidad absoluta sobre la API actual ([PLAN-PEDIDOS.md](./PLAN-PEDIDOS.md) §2.2) | Vigente |
| `addressService.ts` | `ms-users` (direcciones), con precarga de 30 s en memoria | Vigente |
| `orderService.ts` | `ms-orders` (checkout idempotente y cancelación) | Vigente |
| `geocodingService.ts` | Mapbox Search v6, solo por acción explícita del usuario | Vigente |
| `geolocationService.ts` | `navigator.geolocation` | Vigente |
| `leadService.ts` | Ninguno todavía: formulario "Vender con Repu" de la landing. Valida trampa y tiempo mínimo y responde `LEAD_NOT_CONFIGURED`; nunca finge un envío. Arma el enlace de WhatsApp | Marcador (§8) |

## 4. Módulo de mapa

- **`MapContainer`** es el orquestador. Inicializa Mapbox una sola vez (`dark-v11`), centra el mapa con la ubicación y decide cuándo pedir tiendas.
- **`StoresLayer`** es presentacional. Separa dos efectos: recrear marcadores cuando cambia la lista y actualizar solo la selección cuando cambia `selectedStoreId`.
- **`LocationControlProvider`** centraliza los permisos; `LocationButton` y `LocationPermissionModal` solo presentan.
- **`PageLayout`** muestra lista y anuncios en desktop, y `InfoPanel` (tarjeta de tienda o anuncios) en móvil.

Riesgo conocido: `MapContainer` concentra inicialización, debounce y umbrales. Conviene extraerlos a hooks cuando lleguen el clustering o el tracking en vivo.

## 5. Módulo de carrito

Reglas implementadas en `cartStore`:

- **Una tienda por carrito:** un producto de otra tienda devuelve `STORE_CONFLICT` sin mutar nada, y la UI pide confirmación.
- **Cantidades:** mínimo 1; el máximo sale de `stockSnapshot` y `maxPerOrder`. Si se excede, devuelve `QUANTITY_CLAMPED`.
- **Dinero:** enteros COP con `Math.round`.
- **Rehidratación:** valida forma y versión (`CART_STATE_VERSION`) y descarta lo corrupto.
- **TTL:** con más de 24 h, o con items sin timestamp, el carrito se vacía y se expone `cartNotice` (`EXPIRED_CART`).
- **Resultados:** las acciones devuelven `{ ok, code, message? }` y la UI decide el feedback.
- **Lectura:** solo con hooks reactivos (`useCartSummary`, `useCartItem`, `useIsSameCartStore`, `useCartNotice`, `useCartHasHydrated`), nunca con getters.

- **Servidor como fuente de verdad:** cada cambio se envía en segundo plano a `ms-orders` y la respuesta se reconcilia. La UI nunca espera a la red; `syncStatus` (`useCartSyncStatus`) indica si hay cambios sin confirmar. El flujo está en [DATAFLOW.md](./DATAFLOW.md) §2.

`stockSnapshot` es referencial; nunca es fuente de verdad al pagar.

## 6. Pedidos

- No existe `activeOrderId`: los pedidos activos se derivan de `orders[]` con `useActiveOrders`, `useActiveOrdersCount` y `useCompletedOrders`.
- La URL decide qué pedido se ve (`/order/[id]`).
- **Creación y cancelación son reales** (`orderService` → `ms-orders`). Estado, avance, repartidor, teléfono, chat, pago y calificación siguen simulados en `orderStore` hasta los cortes de tracking y pagos ([PLAN-PEDIDOS.md](./PLAN-PEDIDOS.md) §2.5).
- El número visible es `#number` (`formatOrderNumber`); los pedidos mock previos al corte conservan su id `REP-…`.

## 7. Guardrails

**Rendimiento**
- `MapSection` está memoizado y el mapa no se recrea por renders del layout.
- `moveend` aplica debounce de 600 ms y umbral de 120 m. Cambiar filtros no genera tráfico de red.
- `AdCarousel` cambia de slide por intervalo; su barra de progreso es una animación declarativa, sin `setState` por frame.
- `InfoPanel` es solo móvil: no se monta en desktop.

**GPS y batería** (`locationStore`)
- `PERMISSION_DENIED` llama a `clearWatch` de inmediato.
- `POSITION_UNAVAILABLE` y `TIMEOUT` conservan las últimas coordenadas, mantienen la escucha y evitan re-renders repetidos.

**Safari iOS** (CTA inferior del carrito)
- No animar `transform` sobre un nodo `fixed`: usar un wrapper `fixed` estático y una capa interna animada.
- Mantener el safe-area separado del color del botón (`mobile-safe-area-screen`, `safe-bottom-pad`) y usar `min-h-screen` + `min-h-[100dvh]` en la vista de tienda.
- No reintroducir hacks globales de scroll.

Los criterios generales para evaluar cambios están en [AI_GUIDELINES.md](./AI_GUIDELINES.md) §4.

## 8. Landing pública (`/`)

"La página sin batería": una historia con scroll en la que un indicador de batería se carga de 0 a 100 %. Es estática (`○` en el build), sin sesión, sin APIs, sin cookies, sin analítica y sin scripts externos. El grupo `(landing)` carga solo ahí su CSS (`landing.css`, clases `lx-`) y su tipografía display (Anybody, variable en peso y ancho, vía `next/font`). El resto de la app no los descarga.

**Escenas.** Portada (nombre e ícono del login sobre un campo de limaduras entre los bornes + y − de una batería; solo invita a deslizar) → 1 carro varado (linterna) → 2 pedido desde el pin → 3 el local recibe el pedido (ventajas para comercios) → 4 ruta y moto, ventajas para el usuario y selector Bogotá/Medellín → 5 la ciudad se enciende: locales de ejemplo, "¿Tu local?" y la oferta para comercios → 7 la llegada (zoom sin texto, ver abajo) → 8 cierre: *Pedir ahora* (`/mapa`), *Vender con Repu* y *Ya tengo cuenta*. Todo el texto vive en `src/lib/landingContent.ts`; la geometría (ciudad, ruta, rangos por escena, batería por escena) en `src/lib/landingWorld.ts`.

**Teatro + pista.** Las escenas 1–7 se apilan en un escenario `sticky` (`.lx-theater`). Una pista de espaciadores vacíos declara un `view-timeline` por escena; cada elemento anima `transform`/`opacity` dentro del rango de su escena y la escena solo es visible durante el suyo. La moto, la cámara y el medidor usan keyframes calculados en build a partir de la ruta (`buildLandingKeyframesCss`).

**La llegada (escena 7, `SceneArrival`).** Un zoom que une la ciudad con el cierre, solo en `sda`. El escenario de la ciudad se extiende sobre el tramo de la llegada (`contain 0% exit 100%`) y la cámara vuela en una capa propia dentro de la ciudad (`.lx-dive`, `--tl-s7`). **Regla: una sola animación por elemento.** Dos animaciones con timelines distintos en un mismo elemento dejaban, en Safari y Chrome de iPhone, "Tu ciudad se enciende" visible desde el inicio de la ruta, encima de "Sale con el domiciliario del local". Por eso el titular, la oferta, el selector y los locales se apagan al final de su propia escena (97–100 % de `--tl-s45`), justo antes de la llegada. Fases en `ARRIVAL_PHASE`:
- La cámara vuela hacia el carro al que llegó la moto (escala 1 → 7). El punto de fuga es la proyección del carro en pantalla (`--dive-x/--dive-y` en `#lx`), calculada por `CityStores` con la misma cámara que los locales.
- El pin del carro crece hasta ser el pin de Repu (`art/RepuPin.tsx`, el mismo de la portada y el login) y la cámara lo atraviesa.
- 45 % (`ignite`): el carro arranca. `LandingController` dispara sonido, vibración y el anuncio, y la batería llega a 100 %. Una luz cian → violeta se abre desde el carro.
- 65 % (`cover`): un velo oscuro con un rescoldo violeta cubre la ciudad mientras la luz se apaga.
- El cierre sube y su contenido entra con zoom (`--tl-s8`, `entry`).
En el respaldo (`io`, `rm`, sin JS) la llegada no existe (`display: none`): la ciudad pasa al cierre y el carro queda encendido al llegar a él.

**Paradas del scroll** (solo en `sda`). `SNAP_BEATS` (`landingWorld.ts`) fija en cada escena los momentos en que lo que tenía que mostrar ya está completo: titulares, cada ventaja, la ficha antes y después de pedir, la ciudad abierta con la oferta. La llegada no tiene paradas: desde la última parada de la ciudad, un gesto recorre el zoom entero y deja en el cierre. Cada parada es un marcador vacío en la pista con `scroll-snap-align: start` y `scroll-snap-stop: always` (`scroll-snap-type: y mandatory` en `html`), igual que la portada y el cierre.
- **Tacto y teclado:** el snap nativo; un deslizamiento fuerte se detiene en la parada siguiente.
- **Rueda y trackpad:** `engine/scrollStepper.ts`. Un giro fuerte son muchos eventos y cada uno avanzaría una parada, así que la rueda se toma a mano: el primer evento del gesto lleva a la parada siguiente con un desplazamiento animado (480–1500 ms según la distancia, con el snap CSS suspendido mientras dura) y el resto del gesto, inercia incluida, se ignora hasta 220 ms de quietud. Un toque o una tecla interrumpen la animación.

**Modos** (`data-lx` en `#lx`, fijado por un script en línea antes del primer pintado):

| Modo | Cuándo | Qué se ve |
|---|---|---|
| `sda` | Navegador con `animation-timeline`, `animation-range` y `timeline-scope` | Animaciones dirigidas por scroll, solo en CSS |
| `io` | Sin soporte (Firefox, Safari < 26) o con `?respaldo=1` | Cada escena es un "póster" en flujo normal con transiciones al entrar (IntersectionObserver) |
| `rm` | `prefers-reduced-motion` | Pósters estáticos, sin la llegada |
| (sin atributo) | Sin JavaScript | Pósters, sin la llegada; los controles que requieren JS se ocultan |

**JS solo donde hay interacción.** `LandingController` (un listener de scroll pasivo, agrupado por rAF) publica el progreso en `scrollBus`, escribe el porcentaje, anuncia hitos en `aria-live` y arranca el carro en la llegada. La linterna de la escena 1, los locales "¿Tu local?" y el formulario son lo único interactivo dentro de la historia. Framer Motion se usa solo dentro del formulario, que se carga bajo demanda. El estado de alta frecuencia va por refs y `scrollBus`, no por React ni Zustand.

**Sonido y vibración.** Sintetizados con Web Audio (sin archivos). El sonido está activado por defecto y se apaga con el botón de la esquina superior izquierda. Los navegadores solo permiten arrancar audio dentro de un gesto de activación (toque, clic o tecla; el scroll con rueda o con el dedo no cuenta), así que el `AudioContext` se crea en el primero de esos gestos. Hasta entonces la página está muda y el botón muestra un anillo que respira (`data-audio="waiting"`). El contexto se suspende con la pestaña oculta. `navigator.vibrate` se llama solo si existe.

**Decisiones de rendimiento** (medidas con Chromium, CPU 4x; resultados en [CHANGELOG.md](./CHANGELOG.md) 2026-12-01):
- Portada: fondo, estrellas y agujas en reposo se pintan una vez en una capa aparte; cada cuadro copia esa capa y dibuja solo las agujas que cruza la banda de luz, a 30 Hz, y solo con la portada en pantalla.
- Solo la escena en curso y sus vecinas están en el árbol de render (`display:none` al resto según `data-scene`): las animaciones de escenas lejanas no se recalculan en cada frame.
- La ciudad se dibuja una vez en un canvas y se convierte en `<img>` (blob local): como canvas dentro del plano 3D animado dejaba la escena en ~40 fps; como imagen, en ~58.
- El plano 3D conserva `transform-style: preserve-3d`: sin él Chrome crea una superficie intermedia del tamaño del mundo y la escena cae.
- La llegada solo anima `scale`/`opacity`. El pin se dibuja a 720 px y empieza reducido, así que no se emborrona al crecer; la luz es un disco con degradado de 120 px que escala sin bordes. Medido: 57–60 fps en 375 px y 1440 px.

**Formulario de comercios.** `<dialog>` nativo con `showModal()`. Valida con `validateMerchantLead` (`src/lib/leadValidation.ts`) y envía por `leadService`. Primera barrera anti-bots: campo trampa y tiempo mínimo de llenado; el servidor debe repetirlas cuando exista. La alternativa por WhatsApp usa `NEXT_PUBLIC_WHATSAPP_NUMBER`. Pendientes en [ROADMAP.md](./ROADMAP.md) §4.
