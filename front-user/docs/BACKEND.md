# Backend real: mapa operativo y contratos

Backend que vive en `../Backend/` y cómo lo consume el front. Las rutas y reglas de seguridad de este documento se verificaron contra el código el 2026-11-04, incluidos los commits integrados desde `main`.

- **Fuente de verdad:** código de los microservicios, `Arq-Infra/Repo-DB-2.sql` y `Arq-Infra/Repu.postman_collection.json`. No hay OpenAPI publicado; no inventar endpoints ni campos.
- **Por qué esta arquitectura:** [ADR-002](./ADR-002-BACKEND-MICROSERVICES.md).
- **Sesión y cookie:** [AUTHENTICATION.md](./AUTHENTICATION.md).
- **Tablas:** [DATA_MODEL.md](./DATA_MODEL.md).
- **Estado de integración:** [ROADMAP.md](./ROADMAP.md) §1.

## 1. Topología

```text
Navegador ──► Traefik (:80, solo HTTP) ── mismo host ──► front-user (:3000)
                 ├── /ms-auth            → ms-auth
                 ├── /ms-users           → ms-users
                 ├── /ms-companies       → ms-companies
                 ├── /ms-products        → ms-products
                 ├── /ms-categories      → ms-categories
                 ├── /ms-orders          → ms-orders
                 └── /ms-manage-payment  → ms-manage-payment
                          │
                          ├── PostgreSQL 16 + PostGIS (schema `repu`)
                          └── Redis 7 (caché de sesiones)
```

Cada ruta real es `/{APPLICATION_NAME_MS_*}` + la ruta del router. Con los valores esperados, por ejemplo, `/ms-auth/api/auth/login`.

## 2. Validación de sesión por servicio

| Servicio | Cómo valida |
|---|---|
| `ms-auth` | Es la autoridad: Redis y PostgreSQL |
| `ms-users` | Directo contra `sesiones_usuario` en PostgreSQL; no llama a `ms-auth` |
| `ms-companies`, `ms-products`, `ms-categories`, `ms-orders` | Introspección contra `ms-auth` con `X-Auth-Service-Token` |
| `ms-manage-payment` | No se encontró validación de sesión en su código (ver §7) |

## 3. Rutas

Las rutas de `ms-auth` y de sesión se detallan en [AUTHENTICATION.md](./AUTHENTICATION.md) §3.

### `ms-users`

| Método | Ruta | Acceso |
|---|---|---|
| `GET`, `PATCH` | `/api/users/profile` | Sesión |
| `GET`, `POST` | `/api/users/addresses` | Sesión. `POST` exige `name`, `fullAddress`, `city`, `location { latitude, longitude }` |
| `PATCH`, `DELETE` | `/api/users/addresses/{addressId}` | Sesión; `DELETE` es soft delete |
| `POST` | `/api/users/password-recovery`, `/api/users/password-reset` | Público |
| `PATCH` | `/api/users/{userId}/status` | Sesión + `ADMIN` |

### Catálogo

| Servicio | Método | Ruta | Acceso |
|---|---|---|---|
| `ms-companies` | `GET` | `/api/companies?lat&lng&radiusKm` | **Público**. `radiusKm` es entero en km y exige `lat` y `lng` |
| `ms-companies` | `GET` | `/api/companies/{slug}` | **Público**. Consulta la tienda por slug; hoy no filtra `activo` |
| `ms-companies` | `POST` | `/api/companies` | `ADMIN`, `DISTRIBUIDOR` |
| `ms-companies` | `PATCH` | `/api/companies/{companyId}`, `/status` | Sesión; `/status` exige `ADMIN` o `DISTRIBUIDOR` |
| `ms-products` | `GET` | `/api/catalog/products?companyId&categoryId&attributes` | **Público** |
| `ms-products` | `POST`, `PATCH` | `/api/catalog/products`, `/{productId}`, `/{productId}/status` | Por rol (ver §7) |
| `ms-categories` | `GET` | `/api/catalog/categories` | **Público** |
| `ms-categories` | `POST`, `PATCH` | `/api/catalog/categories`, `/{categoryId}`, `/{categoryId}/status` | `ADMIN`, `ANALISTA` |

### `ms-orders`

Todas exigen sesión, salvo el health check. Los prefijos son inconsistentes: copiar las rutas tal como están.

| Método | Ruta |
|---|---|
| `GET`, `DELETE` | `/api/cart` |
| `POST` | `/api/cart/items` |
| `PUT` | `/api/cart/items/{productId}` |
| `GET` | `/cart` (*legacy*) |
| `POST` | `/cart/items` (*legacy*) |
| `DELETE` | `/cart/items/{itemId}` |
| `GET` | `/orders/active` |
| `GET` | `/api/orders` |
| `POST` | `/api/orders/checkout` |
| `GET` | `/api/orders/{orderId}` |
| `POST` | `/api/orders/{orderId}/cancel` |
| `GET` | `/api/orders/{orderId}/live-stream` (SSE) |
| `GET` | `/tracking/order/{orderId}` |
| `POST` | `/api/companies/{companyId}/orders/{orderId}/accept` |
| `POST` | `/companies/{companyId}/orders/{orderId}/reject`, `/ready` |

### `ms-manage-payment`

| Método | Ruta |
|---|---|
| `GET` | `/payments/id/{id}`, `/payments/reference/{reference}`, `/payments/status/{status}` |
| `PUT` | `/payments/{id}/status/{status}` |
| `POST` | `/wompi/tokenize`, `/wompi/payments`, `/wompi/checkout/prepare`, `/wompi/webhook` |
| `GET` | `/wompi/payments/{wompiId}` |

## 4. Roles

`COMPRADOR | DISTRIBUIDOR | DOMICILIARIO | ANALISTA | ADMIN`, según el `CHECK` de `usuarios.rol_sistema`. El autorregistro solo admite los tres primeros. El mapeo al front está en [AUTHENTICATION.md](./AUTHENTICATION.md) §5.

## 5. Variables de entorno (Compose)

| Variable | Uso |
|---|---|
| `PUBLIC_HOST` | Host de Traefik |
| `APPLICATION_NAME_MS_*`, `SERVER_PORT_MS_*` | Base path y puerto de cada servicio |
| `POSTGRES_*` | PostgreSQL/PostGIS |
| `REDIS_*` | Caché de sesiones |
| `AUTH_SERVICE_TOKEN` | Secreto de `X-Auth-Service-Token`; nunca llega al navegador |
| `SESSION_COOKIE_NAME`, `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_ALLOW_INSECURE_HTTP` | Cookie de sesión |
| `CORS_ALLOWED_ORIGINS_MS_*` | Orígenes exactos, sin espacios (el `split` no hace `trim`) |
| `MAIL_*` | Recuperación de contraseña |

Las variables del front están en el [README](../README.md).

## 6. Ejecución

Desde la raíz del repositorio:

```bash
docker compose -f docker-compose-infra.yaml up -d --build
docker compose -f docker-compose-apps.yaml up -d --build
docker logs -f repu_ms_auth
```

Más comandos en `Arq-Infra/Comandos_Docker.md`. Con `pnpm dev`, el navegador usa los `rewrites` de Next, definidos en `next.config.js` con las variables de origen del [README](../README.md). Cubren `/ms-auth`, `/ms-users`, `/ms-companies`, `/ms-products`, `/ms-categories` y `/ms-orders`; `ms-manage-payment` se agrega con su corte.

## 7. Gaps y pedidos al backend

**Bloquean el corte de catálogo**

> Verificado contra `origin/main` el 2026-11-04. Lo marcado como resuelto ya está en el código; lo pendiente sigue bloqueando el corte.

1. **`ms-companies` — tienda por slug: resuelto (2026-11-04).** `GET /api/companies/{slug}` es público (`RouterRest` + `permitAll`). No se pide ruta por id: el checkout usará el slug del carrito. Tampoco por id de producto: `fetchProductById` no tiene consumidores.
   - **Una categoría por tienda:** `id_categoria` admite un solo valor, así que una tienda que vende baterías y llantas solo aparece en un filtro del mapa.
   - **Categorías por tienda: parcial.** `empresas.id_categoria` y `CompanyResponse.categoryId` ya existen, pero solo devuelven un UUID: no hay nombre ni lista. Falta definir el mapeo a `Store.categories` (`battery|tire|spare|shop`) y resolver el nombre contra `ms-categories`.
   - **Filtro `activo`: pendiente.** `findNearest` y `findAll` siguen sin filtrar empresas activas; `findBySlug` tampoco.
1b. **`ms-products` — SKU y marca: resuelto (2026-11-04).** `sku` pasó a `String`, se eliminó el `Integer.valueOf` y `productos.marca` se expone como `brand`.
   - **Filtro `activo`: pendiente.** `searchProducts` sigue sin filtrar productos activos.
1c. **Datos: parcial.** `Repo-DB-2.sql` no trae seed. En el servidor hay 7 empresas de prueba, casi todas de comida, y una de baterías (`baterias-la-42-…`) con productos. Falta un catálogo de autopartes representativo con categorías cuyos nombres incluyan `bateria`, `llanta`, `repuesto` o `taller` ([PLAN-CATALOGO.md](./PLAN-CATALOGO.md) §3).
   - Confirmado en el servidor (2026-11-04): el listado devuelve empresas inactivas.

**Seguridad**
2. **TLS:** Traefik solo expone el entrypoint `web` (HTTP). Bloquea la cookie `Secure` en producción.
3. **`ms-manage-payment`:** no tiene `SecurityWebFilterChain` ni filtro de sesión, y el Compose no le pasa `AUTH_SERVICE_TOKEN`. Hay que revisarlo antes de integrarlo; incluye la ruta `PUT /payments/{id}/status/{status}`.
3a. **`ms-products`, escritura:** `SecurityConfig` permite `COMPRADOR` en `POST /api/catalog/products`, `PATCH /api/catalog/products/{productId}` y `PATCH /api/catalog/products/{productId}/status`. El handler y el caso de uso no verifican que el producto, o el `companyId` del body, pertenezcan a la empresa del usuario: cualquier comprador puede crear productos activos para cualquier tienda, editar los de otra tienda y activar o desactivar productos ajenos. Al pasar de `BUYER` a `COMPRADOR` se conservó el permiso, cuando debía retirarse; `BUYER` no existía en `rol_sistema`, así que antes el permiso estaba muerto.
3b. **`ms-companies`:** la respuesta pública de `GET /api/companies` y `GET /api/companies/{slug}` incluye `taxId` y `ownerUserId`.
3c. **`ms-companies`, edición de datos:** `PATCH /api/companies/{companyId}` solo exige `authenticated()` y `updateCompanyDetails` no recibe ni valida al actor; cualquier usuario autenticado puede editar los datos de cualquier empresa. `PATCH /api/companies/{companyId}/status` sí valida propietario o `ADMIN`, así que ese caso está cubierto.
4. **Parámetros del sistema:** en `ms-auth` basta con tener sesión; no exigen `ADMIN`.
5. **Login:** sin rate limit ni lockout documentados.

**Consistencia**
6. **Roles en `ms-products`: nombres alineados (2026-11-04), pero el permiso de escritura para `COMPRADOR` sigue abierto (ver 3a).** `SecurityConfig` ya usa `DISTRIBUIDOR` y `COMPRADOR`, alineado con `rol_sistema`.
7. **Postman y `ms-orders`:** la colección usa `/ms-orders/api/companies/.../orders/...`, pero `reject` y `ready` están sin `/api` en el router. Verificar antes de usarlas.
8. **Postman y `ms-companies`:** la colección usa `GET /ms-companies/companies?...`; el router define `/api/companies`.
9. **`ms-users` valida en BD y el resto vía `ms-auth`:** vigilar desincronización entre Redis y PostgreSQL.

**Contrato y datos**
9b. `operationalConfig` es un `Object` sin validar y no define costo de envío; `empresas` no tiene ciudad.
10. Publicar OpenAPI.
11. No hay seed de usuarios en `Repo-DB-2.sql`. Se necesitan usuarios de prueba, incluidos un `ANALISTA` y uno inactivo.
12. Distinguir códigos en login: `400` body inválido, `401` credenciales o usuario inactivo (mismo mensaje), `5xx` infraestructura. Hoy todo responde `401`.
13. Omitir `accessToken` del body para clientes web.
14. Limpiar la cookie cuando se rechaza una sesión inválida, también en `logout`.
15. Refresh de sesión, o extender el `Max-Age` de la cookie, y revocar sesiones al cambiar la contraseña.

**Pedidos (`ms-orders`)**

> Verificado contra el código el 2026-11-05 (`d93e012`); C1–C4 y la parte de carrito de K3 se revisaron de nuevo el 2026-11-19 contra `d1a51fd` (2026-11-08), solo leyendo el código: no se compiló ni se ejecutaron las pruebas de Java, y no se comprobó qué hay desplegado en el servidor. C6 se revisó otra vez el 2026-12-09 sobre `main` (`f285c8b`), también solo leyendo el código: `ms-orders` no cambia desde `d1a51fd`. Plan del front: [PLAN-PEDIDOS.md](./PLAN-PEDIDOS.md). El front no se bloquea por estos puntos: cada ajuste solo cambia `src/services/`.

*Prioridad 1: antes del smoke del checkout*

- **P2. Programar la expiración de reservas.** El checkout reserva inventario (`reservas_inventario`), pero `ExpireInventoryReservationsUseCase` no tiene `@Scheduled` ni otro disparador, así que `ORDER_RESERVATION_TTL` no tiene efecto. Como el pago aún no existe, cada checkout de prueba deja stock bloqueado para siempre y el catálogo se agota solo. Pedido: ejecutarlo periódicamente (por ejemplo, cada minuto con `FOR UPDATE SKIP LOCKED` si hay varias instancias) y definir qué pasa con el pedido al expirar (cancelarlo y registrar el historial).

- **P3. El checkout falla si PostGIS no está en el `search_path`.** `checkoutContext` (`OrderPostgresqlAdapter`) usa `ST_Y`, `ST_X` y `::geometry` sin el prefijo `public.`. Con `POSTGRES_SCHEMA=repu`, la conexión solo ve `repu`, y PostGIS se instala en `public`: la consulta falla con error de SQL (reproducido el 2026-12-22). Las consultas de ubicación del repartidor usan el mismo patrón (sin probar). Pedido: calificar con `public.`, como ya hace `ms-companies`. Alternativa sin código, probada: `POSTGRES_SCHEMA="repu, public"`. Falta confirmar el valor del servidor.

*Prioridad 2: carrito (rendimiento y robustez)*

> **Estado (2026-12-22): C1, C2, C3 y C4 están implementados en `ms-orders` y `cartService.ts` ya los usa; C5 no existe.** Los puntos 1–3 de C6 (`21f9c23`) están verificados contra PostgreSQL. No se comprobó qué versión está desplegada: el front necesita `21f9c23` o posterior.

- **C1. Fijar cantidad absoluta e idempotente (implementado):** `PUT /api/cart/items/{productId}` con `{ companyId, quantity }`, donde `quantity: 0` elimina.
  - Hoy `POST /cart/items` **suma** la cantidad (no es idempotente): un reintento tras un timeout duplica unidades.
  - Para cambiar una cantidad hay que hacer `DELETE` + `POST` (dos viajes, sin atomicidad), y el `DELETE` exige el `itemId` en lugar del `productId` que ya conoce el cliente.
  - Con valor absoluto, el front agrupa una ráfaga de clics en **una** petición y puede reintentar sin riesgo.
- **C2. Carrito activo sin `companyId` (implementado):** `GET /api/cart` debe devolver el carrito activo del usuario. Hoy exige `companyId`, así que en un dispositivo nuevo el front no puede descubrir el carrito.
  - Propuesta: **un carrito activo por usuario** (índice único parcial en `id_usuario WHERE estado = 'ACTIVO'`), alineado con la regla de producto "una tienda por pedido". Deja la lectura en una sola fila indexada y evita carritos huérfanos en otras tiendas.
- **C3. Vaciar (implementado):** `DELETE /api/cart`. Hoy cuesta un `DELETE` por ítem.
- **C4. Disponibilidad en la respuesta del carrito (implementado):** por ítem, `available` y `maxQuantity` (stock disponible). Además, validar `quantity` contra el stock en C1 y responder `409 { code: INSUFFICIENT_STOCK, details: { available } }`.
  - Hoy el carrito acepta cualquier cantidad y el error aparece recién en el checkout.
  - Con esto, el front ajusta la cantidad en el momento en que el usuario la elige.
- **C5. Reemplazo en lote (pendiente: no existe `PUT /api/cart`):** `PUT /api/cart` con `{ companyId, items: [{ productId, quantity }] }` en una sola transacción. Cubre dos casos con **un** viaje en lugar de `n`: subir un carrito local previo y cambiar de tienda.
- **C6. Robustez y rendimiento de C1–C3** (revisión del 2026-11-19, confirmada el 2026-12-09; corrección de código 2026-12-14).

  **Corregidos (2026-12-14) y verificados (2026-12-22)**

  1. **`PUT … quantity: 0`:** elimina el producto del carrito correspondiente sin comprobar si empresa/producto siguen activos ni leer stock. No crea carrito; sin carrito aplicable devuelve `200` con `id: null` y `items: []`. La operación es repetible.
     Se cierra cuando:
     - un producto desactivado que está en el carrito se quita con `PUT 0` y responde `200`;
     - ocurre lo mismo con la empresa desactivada;
     - `PUT 0` sin carrito activo no crea ninguno;
     - repetir el mismo `PUT 0` no da error.
  2. **Carrito vacío y cambio de tienda:** el conflicto aplica solo si el carrito de otra tienda contiene ítems. Al agregar a otra empresa, un carrito vacío anterior se marca `ABANDONADO` antes de crear el nuevo, conservando el índice único de carrito activo. `GET /api/cart?companyId=B` no devuelve `STORE_CONFLICT` cuando el carrito activo de A está vacío.
     Se cierra cuando:
     - después de quitar el último ítem de la tienda A, con `PUT 0` o con `DELETE /cart/items/{itemId}`, agregar de la tienda B responde `200`;
     - en ese estado, `GET /api/cart?companyId=B` no responde `409`;
     - si el carrito de A aún tiene ítems, agregar de B sigue respondiendo `409 STORE_CONFLICT`.

  **En la misma entrega (rendimiento; corregido y verificado)**

  3. **Bloqueos de catálogo:** las validaciones de empresa/producto al modificar el carrito hacen lecturas normales; checkout adquiere locks exclusivos de producto en orden estable por `productId`, y la reserva conserva la actualización condicional de inventario.
     Se cierra cuando:
     - con la transacción de un comprador abierta al agregar un producto, otro comprador agrega el mismo producto sin esperar;
     - dos checkouts simultáneos siguen sin poder vender más unidades de las disponibles.

  **Opcionales (no bloquean)**

  4. **`GET /api/cart` escribe.** `findActive` actualiza `fecha_ultimo_acceso` en cada lectura. Mejora: actualizarlo solo en mutaciones, o con un umbral de tiempo.
  5. **`GET /api/cart` responde `404 CART_NOT_FOUND` sin carrito activo.** `200` con `items: []`, o `204`, sería más limpio, pero el `404` con código estable es aceptable: `cartService.ts` ya lo traduce a "vacío".

  **Verificación (2026-12-22):** se ejecutaron los casos de uso y el adaptador reales de `21f9c23` contra PostgreSQL 16 + PostGIS con `Repo-DB-2.sql`, y se cumplen todos los criterios de los puntos 1–3. El segundo comprador agrega en unos 10 ms con la transacción del primero abierta (antes esperaba a que terminara), 15 rondas de dos checkouts simultáneos no sobrevenden y 25 con los productos en orden inverso no producen *deadlock* (antes sí). No se probó la capa HTTP. Las pruebas fueron temporales: el backend aún debe incorporar las suyas al repositorio.

  Menores: `PUT` se parsea a mano con `JsonNode` (el `POST` usa un DTO), los filtros detectan rutas de carrito con `contains("/cart/")` y `DELETE /api/cart` borra los ítems aunque la migración de carrito único habla de conservarlos.

*Prioridad 2: checkout*

- **K1. Tienda en `OrderResponse`:** `company { id, name, slug, location }`. Hoy solo llega `companyId` y no hay ruta pública de empresa por id, así que el historial o un pedido abierto en otro dispositivo no puede mostrar la tienda sin consultas extra. `CartResponse` tiene la misma carencia: un carrito descubierto con `GET /api/cart` en otro dispositivo se muestra sin nombre de tienda; pedido: `company { id, name, slug }` también ahí.
- **K2. Cotización con envío calculado en el servidor:** `GET /api/cart/quote?addressId=` (o `addressId` en el `GET` del carrito), con `subtotal`, `shippingCost`, `serviceFee` y `total`, más la validación de cobertura.
  - Hoy el checkout fija `costo_envio`, `costo_servicio`, `impuestos` y `descuentos` en `0`, y no verifica que la dirección esté dentro del radio de la tienda.
  - Con PostGIS ya disponible, distancia y tarifa se calculan en una consulta. Lo que se muestra y lo que se cobra salen del mismo cálculo.
- **K3. Rol en checkout y carrito:** `SecurityConfig` es `permitAll` y el filtro solo exige sesión. Cualquier rol, incluido `DOMICILIARIO`, puede crear carritos y pedidos. Pedido: exigir `COMPRADOR`.
  - **Carrito: resuelto (2026-11-19).** `SessionAuthenticationWebFilter` exige `COMPRADOR` en las rutas de carrito, y `OriginValidationWebFilter` valida `Origin` cuando solo hay cookie.
  - **Checkout: sin verificar;** el filtro solo cubre rutas de carrito.
- **K4. Contrato:**
  - El `Location` del `201` es `/orders/{id}`, pero la ruta real es `/api/orders/{id}`.
  - Unificar los prefijos bajo `/api` (`/cart`, `/orders/active`, `/tracking/...` y `reject`/`ready`). A 2026-11-19, `/api/cart` ya existe y las rutas sin `/api` de carrito se conservan como *legacy*; `/orders/active`, `/tracking/...`, `reject` y `ready` siguen sin prefijo.
  - Devolver `customerNotes`, que se guarda pero no se devuelve.

*Después (pagos y tracking, fuera del alcance actual)*

- **P1. El pago nunca pasa a `PAGADO`.** `AcceptOrderUseCase` lo exige, pero ningún servicio escribe `ordenes.estado_pago`. Se resuelve con la integración de `ms-manage-payment`.
- **P3. Historial de estados en `OrderResponse`** (`historial_estados_orden` ya existe), ETA y repartidor.
- **P4. SSE en memoria.** `OrderEventBus` es un `Sinks.replay().limit(256)` global en un proceso:
  - Con más de una instancia se pierden eventos, y el búfer se comparte entre todos los pedidos.
  - El evento solo trae `estado_orden`.
  - No hay *heartbeat* para proxies con timeout de inactividad.
  - Pedido: un bus compartido (Redis Pub/Sub ya está en la infraestructura), un evento con los cuatro estados y un *heartbeat*.
- **P7. Calificación:** la tabla `resenas` existe, pero no hay endpoint.
