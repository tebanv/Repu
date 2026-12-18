# Folder Structure

This document describes the main folder and file organization for the project, including comments for each section.

## 0. Repository level

```text
Repu/
├── front-user/                  # Next.js client (this document's src/)
├── Backend/                     # 7 Spring Boot microservices (real backend)
│   ├── ms-auth/                 # Session authority (opaque token, cookie, Redis+PostgreSQL)
│   ├── ms-users/                # Profile, addresses, password recovery
│   ├── ms-companies/            # Companies/stores
│   ├── ms-products/             # Catalog products
│   ├── ms-categories/           # Catalog categories
│   ├── ms-orders/               # Cart, checkout, orders, tracking/SSE
│   └── ms-manage-payment/       # Payments/webhooks
├── Arq-Infra/                   # Infrastructure and contracts
│   ├── Repo-DB-2.sql            # Canonical PostgreSQL/PostGIS DDL (schema repu)
│   ├── Repu.postman_collection.json
│   ├── Guia-Integracion-Sesiones-Ms-Auth.md
│   ├── Comandos_Docker.md
│   └── Apis_Mall_Virtual_V2.yaml  # Legacy scope checklist, not current contract
├── docker-compose-infra.yaml    # Traefik + PostgreSQL/PostGIS + Redis
├── docker-compose-apps.yaml     # Front + 7 microservices
└── Postman/                     # Additional Postman collection
```

`front-user/` also holds its own `Dockerfile` and `docker-compose.yml` for deploying the front alone.

`front-user/design/` holds design sources that are not served or bundled: `landing/automobile/references/` contains the approved car B references (`automobile-B-views.png`, `automobile-B-concept.png`). Their use is defined in [PLAN-REDISEÑO_LANDING.md](./PLAN-REDISEÑO_LANDING.md) §14 (phase 0.5.6). File and folder names are in English ([AI_GUIDELINES.md](./AI_GUIDELINES.md) §1, rule 11).

> What each service does: [BACKEND.md](./BACKEND.md). What each module does: [ARCHITECTURE.md](./ARCHITECTURE.md).

## 1. Frontend (`front-user/src`)

```text
src/
│
├── app/                              # Next.js App Router main directory (RSC + Server boundaries)
│   ├── (auth)/                       # Route group for authentication pages
│   │   ├── layout.tsx                # Server Component layout delegating to AuthBackground
│   │   └── login/
│   │       └── page.tsx              # RSC login page mounting LoginForm
│   │
│   ├── (landing)/                    # Landing pública en `/` (estática, sin sesión)
│   │   ├── layout.tsx                # Fuente Anybody + landing.css (solo esta ruta) + metadataBase
│   │   ├── page.tsx                  # Metadata/Open Graph y <Landing/>
│   │   ├── landing.css               # Estilos lx-: base/respaldo, capa scroll-driven, llegada, cierre, formulario
│   │   ├── opengraph-image.png       # Imagen para compartir (estática, 1200×630)
│   │   └── opengraph-image.alt.txt   # Texto alternativo de la imagen
│   │
│   ├── (main)/                       # Route group for protected pages
│   │   ├── layout.tsx                # RSC layout delegating to MainLayoutShell (AuthGuard)
│   │   ├── mapa/
│   │   │   └── page.tsx              # RSC map page mounting PageLayout (`/mapa`)
│   │   ├── checkout/
│   │   │   └── page.tsx              # Client checkout page (CheckoutHeader, DeliveryAddressCard, PaymentMethodSelector, OrderSummaryCard)
│   │   ├── order/
│   │   │   └── [id]/
│   │   │       └── page.tsx          # Client order tracking page (OrderTrackingHeader/Map/Timeline, DriverCard, DetailsAccordion, RatingModal)
│   │   └── store/
│   │       └── [slug]/
│   │           └── page.tsx          # Dynamic store catalog RSC page with async params
│   │
│   ├── layout.tsx                    # Root layout (imports globals.css, metadata, viewport)
│   ├── error.tsx                     # Segment error boundary
│   ├── global-error.tsx              # Root global error boundary
│   ├── not-found.tsx                 # 404 Not Found page
│   ├── globals.css                   # Global styles + Tailwind CSS
│   └── favicon.ico                   # Favicon
│
├── components/                       # React UI components
│   ├── auth/                         # Authentication components
│   │   ├── AuthBackground.tsx        # Cyberpunk/atomic interactive background with particles
│   │   ├── MagneticBackground.tsx    # Interactive magnetic-field background (filings follow pointer/touch, idle/email/password moods)
│   │   ├── AuthFieldContext.tsx      # Bridge context emitting LoginForm events to the background engine
│   │   └── LoginForm.tsx             # Login form component with validation
│   │
│   ├── layout/                       # Page structural components
│   │   ├── AppHeader.tsx             # App header with user info and logout
│   │   ├── FilterBanner.tsx          # Category filter bar with animated SVG icons
│   │   ├── InfoPanel.tsx             # Mobile info panel (StoreCard or AdCarousel)
│   │   ├── MainLayoutShell.tsx       # Protected client wrapper with AuthGuard & toast viewport
│   │   ├── MapSection.tsx            # Dynamic wrapper (ssr: false) for MapContainer
│   │   ├── PageLayout.tsx            # Main layout (map + panel/list + header)
│   │   └── StoresList.tsx            # Desktop list of nearby stores
│   │
│   ├── map/                          # Map-specific components
│   │   ├── LocationControlProvider.tsx # Location permission + center-map orchestration
│   │   ├── LocationPermissionModal.tsx # Permission prompt modal UI
│   │   ├── MapContainer.tsx          # Mapbox GL initialization and data orchestration
│   │   ├── StoreMarker.tsx           # Custom marker component
│   │   ├── controls/                 # Map controls components
│   │   │   ├── ZoomControl.tsx       # Futuristic energy-bar zoom slider
│   │   │   └── LocationButton.tsx    # Electric ripple location button
│   │   └── layers/
│   │       └── StoresLayer.tsx       # Renders map markers for current stores
│   │
│   ├── stores/                       # UI components related to stores & catalog
│   │   ├── CartButton.tsx            # Floating cart CTA in store page
│   │   ├── CartDrawer.tsx            # Drawer pre-checkout with swipe-to-delete & reactive totals
│   │   ├── ProductCard.tsx           # Product card in catalog grid
│   │   ├── ProductGrid.tsx           # Responsive product grid
│   │   ├── ProductIcon.tsx           # Animated holographic SVG product icon
│   │   ├── ProductModal.tsx          # Product detail modal + quantity selector
│   │   ├── StoreCard.tsx             # Holographic store info card
│   │   ├── StoreConflictDialog.tsx   # Explicit confirmation dialog for multi-store switch
│   │   ├── StoreHeader.tsx           # Store page header (rating, schedule, delivery info)
│   │   └── StoreView.tsx             # Client catalog view orchestration
│   │
│   ├── checkout/                     # Checkout flow components
│   │   ├── CheckoutHeader.tsx        # Checkout header with back navigation + seal
│   │   ├── DeliveryAddressCard.tsx   # Presentational: saved addresses (radiogroup) or new-address form + delivery notes
│   │   ├── PaymentMethodSelector.tsx # Payment method selector (PaymentMethod type)
│   │   └── OrderSummaryCard.tsx      # Order summary with CartItem/OrderBreakdown
│   │
│   ├── tracking/                     # Order tracking / delivery components
│   │   ├── OrderTrackingHeader.tsx   # Tracking page header
│   │   ├── OrderTrackingMap.tsx      # Mapbox order tracking map
│   │   ├── OrderTimeline.tsx         # Order status timeline
│   │   ├── DriverCard.tsx            # Driver info card (DriverInfo type)
│   │   ├── OrderDetailsAccordion.tsx # Order details accordion (Order type)
│   │   ├── OrderRatingModal.tsx      # Order rating modal (OrderRating type)
│   │   └── ActiveOrdersDrawer.tsx    # Drawer listing active orders
│   │
│   ├── landing/                      # Landing "La página sin batería" (ARCHITECTURE §8)
│   │   ├── Landing.tsx               # Server: estructura, script de modo, teatro + pista
│   │   ├── LandingController.tsx     # Scroll → progreso, porcentaje, aria-live, señales de sonido
│   │   ├── engine/                   # audio (Web Audio), haptics, scrollBus, scrollStepper (rueda: un gesto = una parada)
│   │   ├── art/                      # SVG originales: Car, Moto, Scenery, RepuPin (pin + rayo del login)
│   │   ├── scenes/                   # Gate + GateField (portada), StoryScenes (1–3), SceneCity + CityCanvas + CityControls (4–5), SceneArrival (7, zoom al cierre), SceneClosing (8), Flashlight, SceneSection
│   │   └── ui/                       # Chrome (saltar, sonido, medidor), SellButton, SellDialog(Host)
│   │
│   └── ui/                           # Generic and reusable UI components
│       ├── AdCarousel.tsx            # Commercial banner carousel
│       ├── LoadingIndicator.tsx      # Spinner loading indicator
│       └── ToastViewport.tsx         # Global toast notification viewport
│
├── types/                            # Domain TypeScript contracts and models
│   ├── common.ts                     # Coordinates, GeoBoundingBox, ActionResult
│   ├── auth.ts                       # User, UserRole (comprador|distribuidor|domiciliario|analista|admin), AuthState, LoginCredentials
│   ├── store.ts                      # Store, StoreCategory, StoreSchedule, StoreDeliveryInfo
│   ├── product.ts                    # Product, ProductSpecs, ProductCompatibility
│   ├── cart.ts                       # CartItem, CartSummary, CartNotice, CartActionResult, CartSyncStatus, CartSyncResult
│   ├── address.ts                    # SavedAddress, NewAddressInput (direcciones de ms-users)
│   ├── order.ts                      # PaymentMethod, OrderStatus, DeliveryAddress, OrderBreakdown (Order/DriverInfo/Rating contract for checkout/tracking/orderStore)
│   ├── toast.ts                      # Toast, ToastVariant, ToastPayload
│   ├── lead.ts                       # MerchantLeadInput, LeadCity, MerchantType (formulario de comercios)
│   ├── declarations.d.ts             # CSS & window global ambient declarations
│   └── index.ts                      # Barrel re-export file
│
├── store/                            # Zustand stores for global state management
│   ├── authStore.ts                  # Auth session cache (user + isAuthenticated); uses ms-auth cookie, no token persisted
│   ├── cartStore.ts                  # Caché optimista del carrito de ms-orders (reglas locales, cola de sincronización, reconciliación, hooks)
│   ├── filterStore.ts                # Store for active category filters
│   ├── locationStore.ts              # Store for location, permissions, tracking
│   ├── orderStore.ts                 # Persistent orders store (multi-order, Enfoque B puro)
│   ├── storesStore.ts                # Nearby stores state and selection
│   ├── toastStore.ts                 # Global toast notifications store
│   ├── landingStore.ts               # Hitos discretos de la landing (sonido, ciudad, carro encendido, formulario)
│   └── __tests__/                    # Vitest suites (cartStore, cartStoreSync, orderStore, authStore, storesStore)
│
├── services/                         # Business logic, interaction with external APIs
│   ├── api.ts                        # Catálogo contra ms-companies/ms-products/ms-categories (adaptadores a Store/Product)
│   ├── supabaseClient.ts             # Sin consumidores; se retira en el paso 8 de PLAN-CATALOGO
│   ├── httpClient.ts                 # Transporte HTTP: fetch relativo, credentials include, X-Request-ID (UUID; fijable para idempotencia), HttpError con status/code, onUnauthorized
│   ├── authService.ts                # Auth contra ms-auth (login/logout/register) + ms-users (profile); sin Supabase
│   ├── cartService.ts                # Carrito de ms-orders con API de cantidad absoluta (shim sobre POST/DELETE actuales)
│   ├── addressService.ts             # Direcciones de ms-users (listar, crear, dirección por defecto)
│   ├── orderService.ts               # Checkout idempotente y cancelación en ms-orders; errores → recuperación
│   ├── geocodingService.ts           # Mapbox Search v6 (reverse/forward), solo por acción del usuario
│   ├── geolocationService.ts         # Browser geolocation abstraction
│   ├── leadService.ts                # Formulario de comercios: marcador sin endpoint (LEAD_NOT_CONFIGURED) + enlace de WhatsApp
│   └── __tests__/                    # Vitest suites (api, authService, httpClient, cartService, addressService, orderService, geocodingService, leadService)
│   # Nota: services/ es el único punto de contacto con los microservicios Spring (ADR-002)
│
├── lib/                              # Pure utilities, helpers, constants
│   ├── analytics.ts                  # Minimal telemetry sink (track, dev-only debug)
│   ├── constants.ts                  # Constants (defaults, permission states, common errors)
│   ├── geoUtils.ts                   # Geospatial utility functions (haversine formula)
│   ├── storageSync.ts                # Cross-tab sync via StorageEvent (enableCrossTabSync)
│   ├── syncQueue.ts                  # Cola con coalescing por clave y ejecución en serie (sincronización del carrito)
│   ├── checkoutAttempt.ts            # Clave de idempotencia del intento de compra (sessionStorage + huella)
│   ├── orderFormat.ts                # formatOrderNumber (#123 o id mock)
│   ├── landingContent.ts             # Todo el texto de la landing + constantes editables (oferta, lista de espera, política)
│   ├── landingWorld.ts               # Escenas, batería por escena, ciudad/ruta y keyframes calculados en build
│   ├── leadValidation.ts             # Validación del formulario de comercios (celular colombiano, nombre, consentimiento)
│   └── __tests__/                    # Vitest suites (storageSync, analytics, syncQueue, checkoutAttempt, landingWorld, leadValidation)
│
├── test/
│   └── setup.ts                      # Vitest global setup (in-memory localStorage for node env)
│
├── proxy.ts                          # Optimistic route guard: redirects (main) routes to /login when no session cookie
└── __tests__/                        # Vitest suite for proxy.ts
```
