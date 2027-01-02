# Changelog

## ⚠️ PENDIENTE — Rotar claves expuestas
- El commit `dad7e6e` (`test(front-user)`) subió `front-user/.env.local` a `echava` para pruebas en servidor.
- **Verificado en local (2026-11-01):** el commit `dad7e6e` ya no existe, `git log --all -- front-user/.env.local` no devuelve nada y `.env.local` está ignorado. No se verificó el remoto ni sus forks o cachés.
- **Falta:** rotar `NEXT_PUBLIC_MAPBOX_TOKEN`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` y la contraseña de base de datos que circuló por chat. Reescribir el historial no invalida una clave ya expuesta, y desde el repositorio no se puede comprobar si ya se rotaron.

## 2027-01-01 — Landing · Parachoques trasero del automóvil B, 0.5.6-E.2.1-C.4

- **En revisión.** Tres propuestas sobre v025: RB1 Refined Minimalism (recomendada), RB2 Sculpted Balance y RB3 Architectural Rear. v025 no cambia y v026 no se ha creado. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-REAR-BUMPER-E2-1-C4.md) · [Galería](../design/landing/automobile/previews/rear-bumper-refinement/README.md).
- El volumen de v025 cae 125 mm hacia las esquinas y el flanco conserva el anillo antiguo del paso. Las tres propuestas corrigen ambas cosas y resuelven la continuidad con la aleta R2. A cambio, la zaga queda más oscura con B3; en las cámaras de la landing el cambio no se ve.
- Nuevo `rear_bumper.py` con diseños con nombre (`REPU_REAR_BUMPER_DESIGN`, solo para estudios); por defecto reproduce v025. `build_automobile.py` rechaza la variable. Nuevos `studies/rear_end.py`, `studies/rear_end_ablation.py` y `studies/rear_end_report.py`, sobre los programas de C.3, que ahora admiten otra zona y dan los mismos resultados.

## 2027-01-01 — Landing · Maestro v025 del automóvil B, cierre de 0.5.6-E.2.1-C.3

- El propietario aprobó R2, Sculpted Stability, con una corrección local del moteado junto a la puerta trasera. Consolidada en el maestro v025 (SHA-256 `0a7e865b…efd4`). v020–v024 no cambian. [Detalle](../design/landing/automobile/documentation/AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md#15-consolidación-en-v025).
- El moteado venía de la diagonal con que se parten las caras, no de la forma ni de las normales. `rear_fender.py` la gira en una franja junto a la puerta, sin mover ni añadir vértices. El moteado baja de 0,48 a 0,14 niveles de 255.
- Frente a v024, R2 mejora el barrido vertical y el recorrido próximo, y empeora el arco horizontal de cámara.
- `v025` es la aleta trasera por defecto; `v024`, `r1`, `r2` y `r3` quedan como diseños con nombre. Nuevo `studies/rear_arch_mottle.py`. La continuidad con el flanco del parachoques trasero queda como dependencia prioritaria de C.4, sin autorizar.

## 2026-12-31 — Landing · Aleta y paso de rueda traseros del automóvil B, 0.5.6-E.2.1-C.3

- Tres propuestas sobre v024: R1 Integrated Precision, R2 Sculpted Stability (recomendada) y R3 Monolithic Shoulder. v024 no cambia. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-REAR-FENDER-E2-1-C3.md) · [Galería](../design/landing/automobile/previews/rear-fender-refinement/README.md).
- La luz partida sobre la rueda trasera nace del anillo casi plano del paso, como en el delantero. R2 y R3 la unen en el tres cuartos trasero; en las cámaras de la landing el cambio apenas se nota. El flanco del parachoques conserva el anillo y queda para C.4.
- Nuevo `rear_fender.py` con diseños de aleta trasera con nombre (`REPU_REAR_FENDER_DESIGN`, solo para estudios); por defecto reproduce v024. `build_automobile.py` rechaza la variable. Nuevos `studies/rear_arch.py`, `studies/rear_arch_ablation.py` y `studies/rear_arch_report.py`.

## 2026-12-31 — Landing · Maestro v024 del automóvil B, cierre de 0.5.6-E.2.1-C.2

- El propietario aprobó F2, Sculpted Flow, consolidado en el maestro v024 (SHA-256 `2fa54b4a…5b80`), con la misma geometría que el candidato revisado. v020–v023 no cambian. [Detalle](../design/landing/automobile/documentation/AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md#14-consolidación-en-v024).
- `fender.py` usa ese diseño por defecto y conserva `v023`, `f1`, `f2` y `f3` como diseños con nombre. La galería incluye las vistas de v024 y su comparación con F2. E.2.1-C.3, C.4 y D siguen sin autorizar.

## 2026-12-31 — Landing · Aleta y paso de rueda delanteros del automóvil B, 0.5.6-E.2.1-C.2

- Tres propuestas sobre v023: F1 Precision Continuity, F2 Sculpted Flow (recomendada) y F3 Architectural Tension. v023 no cambia. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-FRONT-FENDER-E2-1-C2.md) · [Galería](../design/landing/automobile/previews/fender-refinement/README.md).
- El gancho de luz sobre la rueda nace del anillo casi plano del paso, no de la luz, el material ni las normales. Las tres propuestas lo eliminan. A cambio, el relieve del arco delantero queda en 3–5 mm y el trasero sigue en 9,5.
- Nuevo `fender.py` con diseños de aleta con nombre (`REPU_FENDER_DESIGN`, solo para estudios). `build_automobile.py` rechaza la variable. Nuevos `studies/fender.py`, `studies/fender_ablation.py` y `studies/fender_report.py`.
- Trayectorias magnéticas: solo dos líneas radiales atraviesan la carrocería; la bajada al suelo está libre. Las muescas de la toma de C.1 no justifican reabrir la geometría.

## 2026-12-30 — Landing · Maestro v023 del automóvil B, cierre de 0.5.6-E.2.1-C.1

- El propietario aprobó P2, Sculpted Precision, consolidado en el maestro v023 (SHA-256 `7e34a583…6903`). Solo se diferencia del candidato revisado en el fondo de la toma, muestreado a 15 mm para quitar los escalones del reflejo. v020, v021 y v022 no cambian. [Detalle](../design/landing/automobile/documentation/AUTOMOBILE-B-BUMPER-E2-1-C1.md#13-consolidación-en-v023).
- `front.py` usa ese diseño por defecto y conserva `p2` y el frontal de v022 como diseños con nombre. E.2.1-C.2, C.3, C.4 y D siguen sin autorizar.

## 2026-12-30 — Landing · Parachoques delantero del automóvil B, 0.5.6-E.2.1-C.1

- E.2.1-C dividida en C.1–C.4. Tres candidatos de parachoques delantero sobre v022: P1 Precision Refinement, P2 Sculpted Precision (recomendado) y P3 Magnetic Monolith. v022 no cambia. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-BUMPER-E2-1-C1.md) · [Galería](../design/landing/automobile/previews/bumper-refinement/README.md).
- La banda difusa del frontal la crea la luz `b3_front_wrap`; su altura, sus bordes y su final dependen de la geometría. A v022 le faltaba un quiebro inferior y giraba de golpe hacia la esquina.
- Nuevo `front.py` con diseños de frontal con nombre (`REPU_FRONT_DESIGN`, solo para estudios). `build_automobile.py` rechaza la variable. Nuevos `studies/bumper.py`, `studies/bumper_ablation.py` y `studies/bumper_report.py`.

## 2026-12-30 — Landing · Maestro v022 del automóvil B, cierre de 0.5.6-E.2.1-B

- El propietario aprobó D2, Sculpted Tension, consolidado en el maestro v022 (SHA-256 `c9dc29fb…5362`). Coincide con el candidato revisado. v020 y v021 no cambian. [Detalle](../design/landing/automobile/documentation/AUTOMOBILE-B-FLANK-E2-1-B.md#12-consolidación-en-v022).
- `surface.py` usa D2 por defecto y conserva el costado de v021 como diseño con nombre. E.2.1-C y D siguen sin autorizar.

## 2026-12-24 — Landing · Puertas y estribo del automóvil B, 0.5.6-E.2.1-B

- **En revisión.** Tres candidatos sobre v021: D1 Continuous Flow, D2 Sculpted Tension (recomendado) y D3 Minimal Sculpture. v021 no cambia y v022 no se ha creado. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-FLANK-E2-1-B.md) · [Galería](../design/landing/automobile/previews/flank-refinement/README.md).
- S4 (anillos en puertas y estribo): nace del resalte del estribo y del valle de las puertas. La luz y la rugosidad solo cambian su contraste. Los tres candidatos los eliminan.
- El desplazamiento de `cut_shut_front` entre v020 y v021 no es una regresión: la junta siguió a la chapa y conserva dibujo, anchura y profundidad.
- `surface.py` y `wheel_arch.py` admiten diseños de costado con nombre (`REPU_FLANK_DESIGN`, solo para estudios); por defecto reproducen v021. `build_automobile.py` rechaza la variable. Nuevos `studies/flank.py`, `studies/flank_ablation.py` y `studies/flank_report.py`.

## 2026-12-24 — Landing · Superficie del capó del automóvil B, 0.5.6-E.2.1-A

- E.1.1 cerrada con B3, Magnetic Graphite, como dirección de iluminación. E.2.1 dividida en cuatro subfases. **E.2.1-A cerrada:** entre H1 Conservative Refinement y H2 Sculpted Precision, el propietario aprobó H2, consolidado en el maestro v021 (SHA-256 `1c6f599e…25b3`). v020 no cambia.
- `surface.py` admite diseños de capó con nombre (`REPU_HOOD_DESIGN`, solo para estudios); por defecto usa H2 y conserva el de v020. `build_automobile.py` rechaza esa variable. `studies/hood.py`, `studies/hood_ablation.py` y `studies/hood_report.py`: maestros experimentales, luz B3 congelada y verificada, diagnóstico de superficies, ablación y láminas. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-HOOD-E2-1-A.md) · [Galería](../design/landing/automobile/previews/hood-refinement/README.md).
- S1 (gancho junto al parabrisas): nace del flanco hundido y del nervio que terminaba en seco. No depende de las normales ni del material.
- E.1.1: revisión de `refinement_report.py` registrada aparte en [report-revision-2.json](../design/landing/automobile/previews/lighting-refinement/report-revision-2.json). El manifiesto histórico no cambia.

## 2026-12-23 — Reglas para agentes · Backend de solo lectura

- [AGENTS.md](../AGENTS.md): ningún agente modifica `../Backend/` sin una petición expresa del usuario. Los problemas encontrados se documentan en [BACKEND.md](./BACKEND.md) §7.

## 2026-12-23 — Landing · Refinamiento de la iluminación del automóvil B, 0.5.6-E.1.1

- E.1 cerrada con B, Magnetic Pulse, como base artística. **E.1.1 en revisión:** B1 Refined, B2 Deep Graphite y B3 Magnetic Graphite. Solo cambia la luz; v020, materiales y cámaras no se tocan.
- `studies/refinement.py`, `studies/refinement_report.py` y configuraciones en `studies/refinement/`: contribución por fuente, comprobación de rayos, aislamiento del cian, métricas por región y simulación de baja legibilidad. [Informe](../design/landing/automobile/documentation/AUTOMOBILE-B-LIGHTING-E1-1.md) · [Galería](../design/landing/automobile/previews/lighting-refinement/README.md).
- S4 (puertas) sube a P1 y S1 (capó) se confirma como geometría. E.2.1 y E.2.2 propuestas, sin autorizar.

## 2026-12-23 — Landing · Cierre de 0.5.6-D y exploración de iluminación E.1 del automóvil B

- **D.4 aprobada.** v020 es el maestro de arcilla aprobado e inmutable (SHA-256 `7416db92…ef42`). Decisiones consolidadas en el [diseño](../design/landing/automobile/documentation/AUTOMOBILE-B-DESIGN.md): batalla 2.680 mm, largo 4.180 mm, 225/45 R19 de Ø685 mm con 35 mm de holgura, normales de cristales, cámaras y anclaje. La batalla estándar queda solo como referencia de control.
- `studies/acceptance.py`: separación del titular contra el `gapPx` del contrato sin redondeo, anclaje con máscara de la pieza emisiva y contrato OFF/FAILED_START/ON, toma D.3 verificada por versión, SHA del maestro, imágenes y cámaras, `--cinematic-take` y `--self-test` con 23 pruebas negativas. [Detalle](../design/landing/automobile/scripts/README.md#mejoras-del-validador-al-cerrar-d4).
- Procedimiento de respaldo del maestro y sus evidencias en [arquitectura §10.1](../design/landing/automobile/documentation/AUTOMOBILE-B-ARCHITECTURE.md). Documentado, no ejecutado.
- 0.5.6-E dividida en E.1–E.5 con aprobaciones independientes. Solo E.1 autorizada.
- **E.1.** `studies/lighting.py`, `studies/lighting_report.py` y configuraciones en `studies/lighting/`: tres propuestas (A Silent Graphite, B Magnetic Pulse, C Midnight Sculpture) con materiales provisionales idénticos, 39 renders artísticos, diagnóstico de superficies, métricas con máscaras y 15 láminas. [Informe y defectos](../design/landing/automobile/documentation/AUTOMOBILE-B-LIGHTING-E1.md) · [Galería](../design/landing/automobile/previews/lighting/README.md). Pendiente de elección del propietario.

## 2026-12-22 — Landing · Validación del automóvil B, 0.5.6-D.4

- `studies/acceptance.py` contrasta v020 con la lámina y con los 54 encuadres sobre píxeles. [Resultados, juicio y condiciones](../design/landing/automobile/scripts/README.md#d4--validación-técnica-y-artística--v020). Aprobada el 2026-12-23.

## 2026-12-22 — Landing · Comparación cinematográfica del automóvil B, 0.5.6-D.3

- `cinematic_study.py` y `cinematic.py`: ambas batallas de v019 con pintura oscura provisional y luz, cámaras, materiales y ruedas idénticos. [Método, hallazgos y límites](../design/landing/automobile/scripts/README.md#d3--comparación-cinematográfica--v019-toma-02). Aprobada por el propietario.
- Los reflejos revelan cristales ondulados en v019. [v020](../design/landing/automobile/scripts/README.md#cristales-corregidos--v020) los corrige sin mover la malla, con un control automático. Maestro aprobado y galería de Git renovada.

## 2026-12-22 — Landing · Piel nueva del automóvil B, 0.5.6-D.2

- D.1.1 aprobada. La carrocería se rehace con una jaula que sigue las líneas de carácter, huecos reales y piezas que heredan la curvatura. [Construcción, mediciones y límites](../design/landing/automobile/scripts/README.md#d2--piel-nueva--v019) de v019 en ambas batallas.
- Rueda 225/45 R19 elegida por el propietario tras la prueba con `wheel_study.py`. Contrato geométrico v3 en JSON, plano y validadores.
- Tira de luz diurna empotrada en el faro y paralela a su superficie, con control automático de hundimiento y visibilidad.
- Frente y costado aprobados. Cola rehecha y aprobada como base: pilotos empotrados, repisa, alerón, luneta, juntas y difusor.
- v019 aprobada: reflejos continuos en el paso delantero, capó y repisa con más relieve, ópticas con fondo, tornillos, dibujo de neumático y limpialuneta.
- Sin tope rígido de triángulos en el maestro. [Presupuesto orientativo y mediciones](../design/landing/automobile/documentation/AUTOMOBILE-B-ARCHITECTURE.md#3-presupuesto-geométrico).
- [Galería de Git](../design/landing/automobile/previews/README.md) renovada. El estado de aprobación consta solo en el plan.
- Batalla `extendedWheelbase` de 2,68 m elegida y registrada en el contrato (`selectedVariant`).
- Corregida la comparación de batallas: la junta de la puerta trasera se mide también fija. La estándar invade el relieve 28,86 mm. [Método](../design/landing/automobile/scripts/README.md#d2--piel-nueva--v019).

## 2026-12-22 — Landing · Pasos de rueda del automóvil B, 0.5.6-D.1.1

- Integrados los cuatro retornos y el faldón en la carrocería. Ajustado el remate inferior trasero. [Mediciones y regresiones](../design/landing/automobile/scripts/README.md) en ambas batallas con el contrato v2 intacto.
- Galería v013, en el commit `6edc4aa`, con ocho vistas y siete comparaciones con v010. Maestros, originales y registros de Cycles externos. Revisión artística y selección de batalla pendientes.

## 2026-12-22 — Carrito: `cartService` migrado a la API nueva de `ms-orders`

- Integrado `origin/main` (`21f9c23`), que corrige los puntos 1–3 de C6. Verificados contra PostgreSQL ([BACKEND.md](./BACKEND.md) §7).
- `cartService` usa `PUT /api/cart/items/{productId}` (C1), `GET /api/cart` (C2) y `DELETE /api/cart` (C3). Se eliminan el *shim* `DELETE` + `POST`, la caché de carritos conocidos y `markServerCartConverted`: fijar una cantidad es una sola petición y reintentar no duplica.
- Vaciar comprueba antes que el carrito activo sea de esa tienda, porque `DELETE /api/cart` borra el que haya.
- `cartStore`: sin carrito local, `syncWithServer` adopta el del servidor (otro dispositivo). Llega sin slug ni nombre de tienda; se completan al agregar un producto de esa tienda.
- Nuevos hallazgos del backend: el checkout falla si PostGIS no está en el `search_path` (P3), y P2 sigue pendiente.
- Falta el smoke en servidor, que requiere desplegar `21f9c23` o posterior.

## 2026-12-22 — Landing · Automóvil B en arcilla, 0.5.6-D.1

- Aprobados los datos v2, el enfoque híbrido y la raíz externa `REPU_ASSETS_ROOT`. [Generador paramétrico y resultados](../design/landing/automobile/scripts/README.md) de la versión v010 en Blender oficial, con las dos batallas medidas tras evaluar modificadores.
- Ocho originales de la batalla extendida con registro de Cycles en OptiX y [galería WebP](../design/landing/automobile/previews/README.md) para revisión artística. Las imágenes se mantienen fuera de la aplicación.
- [Plan §§14 y 18](./PLAN-REDISEÑO_LANDING.md) y [hoja de ruta](./ROADMAP.md) actualizados. Siguen pendientes la aprobación estética, D.2–D.4 y la decisión de batalla.

## 2026-12-21 — Landing · Auditoría 0.5.6-C.1 del automóvil B

- [Revisión independiente](../design/landing/automobile/documentation/AUTOMOBILE-B-TECHNICAL-REVIEW.md) de referencias, geometría, composición y presupuestos de C. Los PNG se conservan intactos.
- Plano y JSON v2 con vía exacta, bajos separados, una firma anclada y dos batallas para comparar en arcilla. Seis poses reutilizadas en cuatro familias.
- [Validación en Python estándar](../design/landing/automobile/validation/README.md) con pruebas negativas en memoria. Actualizados diseño, arquitectura propuesta y [plan](./PLAN-REDISEÑO_LANDING.md) §§14 y 18.
- En revisión. D sin iniciar. Sin Blender, recursos de producción, cambios de configuración ni integración web.

## 2026-12-17 — Landing: fase 0.5.6-C, arquitectura del automóvil B

- Nuevos documentos en `front-user/design/landing/automobile/documentation/`:
  - `AUTOMOBILE-B-DESIGN.md`: brief, dimensiones de trabajo, discrepancias entre las vistas de referencia, anclaje óptico y puntos de referencia.
  - `AUTOMOBILE-B-ARCHITECTURE.md`: comparación de prerenders, GLB e híbrido (recomienda el híbrido con condiciones), jerarquía de objetos, triángulos por nivel de detalle, materiales, capas, compresión, presupuestos de transferencia y memoria, niveles adaptativos y almacenamiento.
- Nuevos planos en `blueprints/`: `automobile-B-orthographic.svg` (perfil, planta, frente y posterior a la misma escala) y tres JSON de dimensiones, puntos de referencia y cámaras.
- Correcciones y hallazgos:
  - Se corrige el lado del sistema de coordenadas: con +Z arriba y frente en −Y, la izquierda del conductor es +X.
  - Las vistas de referencia no son coherentes entre sí; las cotas del JSON gobiernan.
- El [plan](./PLAN-REDISEÑO_LANDING.md) §14 y §18 registran el estado.
- Todo es propuesta pendiente de aprobación: no hubo Blender, modelos, renders ni mediciones de rendimiento. Sin cambios en `src/` ni `public/`.

## 2026-12-17 — Nombres en inglés y referencias del automóvil B

- Nueva regla en [AI_GUIDELINES.md](./AI_GUIDELINES.md) §1 (regla 11): archivos, carpetas y recursos nuevos con nombre en inglés; la documentación sigue en español. Los nombres existentes no se renombran sin solicitud.
- El [plan](./PLAN-REDISEÑO_LANDING.md) §14 apunta a la carpeta real `front-user/design/landing/automobile/` (antes `automovil`, propuesta), registra las referencias del propietario en `references/` y usa `public/landing/automobile/` para las exportaciones. El objeto de anclaje de Blender pasa a llamarse `optical_anchor`.
- `FOLDER_STRUCTURE` documenta `front-user/design/`.
- Solo documentación.

## 2026-12-17 — Landing: producción del automóvil en siete subfases

- El [plan](./PLAN-REDISEÑO_LANDING.md) §14 agrega la etapa 0.5.6, dividida en las subfases A–G: diseño industrial, vistas maestras, arquitectura y presupuesto del modelo, construcción en Blender, carrocería y materiales, validación cinematográfica y exportación web. Cada subfase tiene trabajo, entregables y criterios de aceptación, y requiere aprobación propia.
- La Fase 1 pasa a integrar en la escena 01 el automóvil producido; ya no incluye su diseño ni sus materiales.
- El formato de entrega (renders por capas, GLB o híbrido), el versionado de los `.blend` y la ubicación de los recursos se deciden en 0.5.6-C.
- Solo documentación: también `ROADMAP` §4.1.

## 2026-12-17 — Blender con aceleración NVIDIA

- Se documentó en [AGENTS.md](../AGENTS.md#blender-gpu) qué instalación usar en todas las tareas de Blender y cómo verificar el uso de la GPU en Cycles. El plan de la landing enlaza la instrucción en la §11.

## 2026-12-14 — Plan de rediseño de la landing pública

- El [plan](./PLAN-REDISEÑO_LANDING.md) recoge los resultados de la Fase 0, los criterios de aceptación y la propuesta del prototipo del automóvil, pendiente de aprobación.
- Se acordó una sola ciudad simulada para la historia. La retirada del selector queda prevista para la Fase 6 y conserva las opciones del formulario de comercios.
- Solo se actualizó documentación. La auditoría incluyó una revisión en Firefox y 47 pruebas aprobadas en cuatro archivos.

## 2026-12-09 — Segunda revisión de C6 de `ms-orders`

### Contexto
- Backend informó que los pendientes estaban corregidos. Se trajo `origin/main` (`f285c8b`) a `echava`: solo cambia el despliegue de `ms-products`; `ms-orders` sigue igual que en `d1a51fd`.
- **Solo lectura de código:** no se compiló ni se ejecutaron las pruebas de Java.

### Cambios documentales
- `BACKEND.md` §7: C6 sigue abierto. Los puntos 1 y 2 bloquean la migración del front, el 3 se pide en la misma entrega y el 4 y el 5 pasan a opcionales. Se agregan criterios de cierre.
- **Decisión:** el front no cambia para esquivar defectos del backend.

### Sin cambios de código
- No se tocó `src/` ni `Backend/`.

## 2026-12-01 — Landing: titulares superpuestos en iPhone

### Problema
En Safari y Chrome de iPhone (los dos usan WebKit), "Tu ciudad se enciende" se veía desde el inicio de la escena de la moto, encima de "Sale con el domiciliario del local". En escritorio (Chrome) se veía bien.

### Causa probable
El commit `fe05d1c` dio a ese titular, a la oferta y a la ciudad una segunda animación ligada a otra escena (la llegada) para apagarlos o hacer el zoom. Dos animaciones con timelines distintos en un mismo elemento; WebKit dejaba el titular en su estado final. No se pudo reproducir aquí: el WebKit de Playwright no arranca en este equipo por librerías del sistema faltantes.

### Cambios implementados
1. Una sola animación por elemento en toda la landing. El zoom de la llegada pasa a una capa propia (`.lx-dive`) dentro de la ciudad.
2. El titular, la oferta, el selector de ciudad y los locales se apagan al final de la escena 5 (97–100 %), con su misma animación, en lugar de al empezar la llegada.
3. Sale `ARRIVAL_PHASE.uiOut`, que ya no se usa. Docs: `ARCHITECTURE` §8.

### Pendiente
- Confirmar en un iPhone real.

## 2026-12-01 — Landing: llegada con zoom en lugar de los cables

### Cambios implementados
1. **Mapa de la moto sin "Vender con Repu":** el botón repetía el del cierre. Quedan la oferta, la lista de espera y los puntos "¿Tu local?".
2. **Sale la escena de los cables y el logo** (antes 6–7): bornes, pinzas con física, chispa, logo dibujado y la frase "La batería llega a donde se te apagó el carro". Con ella salen `SceneTerminals.tsx`, `engine/rope.ts`, `art/logoPaths.ts`, sus sonidos (pinza, imán, silencio) y su CSS (~280 líneas).
3. **Nueva escena 7, la llegada** (`SceneArrival`, 110 svh, sin texto): la cámara vuela hacia el carro al que llegó la moto, el pin del carro se vuelve el pin de Repu y la cámara lo atraviesa. Ahí el carro arranca (sonido, vibración, batería al 100 %), una luz cian → violeta se abre y se apaga sobre el fondo del cierre, y el cierre sube con su propio zoom. Detalle en [ARCHITECTURE.md](./ARCHITECTURE.md) §8.
4. **Batería:** ahora llega a 100 % al arrancar el carro en la llegada (`ARRIVAL_PHASE.ignite`), no con la chispa. Store: `spark`/`cables` → `ignited`.
5. **Paradas:** 18. La llegada no tiene: un gesto desde la última parada de la ciudad recorre el zoom y deja en el cierre. El desplazamiento de la rueda dura hasta 1,5 s para que el zoom se alcance a ver.
6. **`RepuPin`** (`art/RepuPin.tsx`): el ícono del login, compartido por la portada y la llegada.
7. **Corrección:** en pantallas anchas el contenido del cierre quedaba pegado a la izquierda. La grilla heredaba `justify-content: space-between` de `.lx-stage`; ahora tiene `place-content: center`.
8. **Tests:** batería y paradas adaptadas a la llegada (212/212). Docs: `ARCHITECTURE` §8, `FOLDER_STRUCTURE`, `TESTING`, `ROADMAP` (sale el pendiente del logo vectorial, que ya no se usa).

### Medido (Chromium, CPU 4x)
- **Llegada:** 57–59 fps en 375 px y 57–60 fps en 1440 px, sin frames > 50 ms.
- **Ciudad:** 57 fps en 375 px; 56–57 fps en 1440 px tras la primera pasada.
- **Paradas:** una por gesto de rueda (6 golpes de 400 px) en las 17 transiciones, en 375 px y 1440 px.
- **Respaldo y movimiento reducido:** sin la llegada y sin errores.

## 2026-12-01 — Landing: portada nueva, sonido por defecto y paradas del scroll

### Cambios implementados
1. **Portada:** sin "Esta página arranca descargada", sin los botones de sonido ni "Mejor con sonido". Ahora el ícono (pin + rayo) y el "REPU" del login, sobre un campo de limaduras como el del login pero quieto (no sigue al puntero ni al dedo): las agujas dibujan los arcos entre un borne + y un borne − a los lados del nombre, y una banda de luz los recorre de + a −. Abajo, "Desliza para conocernos" (táctil) o "Haz scroll para conocernos" (puntero), que también es un enlace a la primera parada.
2. **Sonido activado por defecto;** se apaga con el botón de la esquina superior izquierda. Arranca en el primer toque, clic o tecla (los navegadores no permiten audio antes de un gesto así, y el scroll no cuenta); mientras espera, el botón muestra un anillo que respira.
3. **Paradas del scroll:** 20 paradas (`SNAP_BEATS`) donde cada escena ya mostró lo suyo. Tacto y teclado usan snap nativo obligatorio con `scroll-snap-stop: always`; la rueda y el trackpad pasan por `scrollStepper` (un gesto = una parada, con la inercia ignorada). Arquitectura en [ARCHITECTURE.md](./ARCHITECTURE.md) §8.
4. **Rangos de las ventajas** movidos a `landingWorld.ts` (`SHOP_PERK_RANGES`, `ROUTE_PERK_RANGES`): las escenas y las paradas usan los mismos valores.
5. **Imagen Open Graph** como PNG estático (`opengraph-image.png` + `.alt.txt`). Con `opengraph-image.tsx` dentro de un grupo de rutas, los tipos que genera `next dev` (Next 16.3 canary) lo validaban como route handler y `pnpm type-check` fallaba después de correr `pnpm dev`; el build de producción no tenía el problema.
6. **Tests:** +4 de paradas (212/212). Docs: `ARCHITECTURE` §8, `FOLDER_STRUCTURE`, `TESTING`.

### Medido (Chromium, CPU 4x)
- **Portada quieta:** la primera versión redibujaba todas las agujas en cada cuadro: 32,1 fps en 375 px y 18,3 en 1440 px. Con la capa en reposo cacheada y solo la banda de luz por cuadro a 30 Hz: 59,8 fps / peor 33 ms y 56,5 fps / peor 34 ms, sin frames > 50 ms. Fuera de pantalla no dibuja.
- **Paradas:** antes de `scrollStepper`, un giro fuerte de rueda saltaba hasta 7 paradas de una vez. Después: una parada por gesto en las 19 transiciones, hacia abajo y hacia arriba, en 375 px y 1440 px.

### Pendiente
- El deslizamiento táctil fuerte no se pudo probar aquí: el Chromium sin interfaz no ejecuta gestos táctiles sintéticos. Hay que probarlo en un teléfono real ([TESTING.md](./TESTING.md) §3).

## 2026-12-01 — Landing pública en `/` y mapa en `/mapa`

### Cambios implementados
1. **Rutas:** el mapa pasa de `/` a `/mapa` (`git mv` de `(main)/page.tsx`). `proxy.ts` protege `/mapa` y deja `/` fuera del `matcher`. Login, checkout, tienda, pedido y tracking navegan a `/mapa`. `not-found` sigue enlazando a `/`.
2. **Landing "La página sin batería"** en el grupo `(landing)`: estática, sin sesión, red, cookies ni analítica. Arquitectura en [ARCHITECTURE.md](./ARCHITECTURE.md) §8; flujo en [APP_FLOW.md](./APP_FLOW.md) §2.
3. **Logo redibujado:** `logoPaths.ts` (~3,8 KB, 441 puntos) en vez del SVG de 684 KB, con ojo, guiño y sonrisa separados para animarlos.
4. **Formulario de comercios:** `leadService` (marcador sin endpoint), `leadValidation`, tipos `lead.ts`. Sin envío real: responde "aún no se reciben" y ofrece WhatsApp.
5. **Open Graph:** imagen estática para compartir (hoy `opengraph-image.png`, ver la entrada siguiente); `metadataBase` desde `NEXT_PUBLIC_SITE_URL`.
6. **Entorno:** `NEXT_PUBLIC_SITE_URL` y `NEXT_PUBLIC_WHATSAPP_NUMBER` en `.env.example` (sin valores) y como `ARG`/`ENV` del `Dockerfile`.
7. **Tests:** +31 (`landingWorld`, `leadValidation`, `leadService`, `matcher` con `/mapa`). 208/208.
8. **Docs:** `APP_FLOW`, `AUTHENTICATION` §6–7, `ARCHITECTURE` §2, §3 y §8, `FOLDER_STRUCTURE`, `ROADMAP` §4.1, `TESTING`, `README`.

### Rendimiento medido
Chromium headless (Playwright 1.65), CPU 4x por CDP, build de producción. Cada escena se recorre con scroll continuo; se mide el intervalo entre frames (`requestAnimationFrame`). Equipo: Intel Haswell con su GPU integrada; la composición fue por SwiftShader (GPU por software, peor caso). Corrida con el equipo en reposo:

| Escena | 375 px: fps prom. / peor frame | 1440 px: fps prom. / peor frame | Frames > 50 ms |
|---|---|---|---|
| 0 Compuerta | 60 / 17 ms | 60 / 17 ms | 0 |
| 1 Carro varado | 60 / 17 ms | 60 / 17 ms | 0 |
| 2 Pin y pedido | 60 / 17 ms | 54,8 / 50 ms | 0 |
| 3 Local | 60 / 17 ms | 56,9 / 33 ms | 0 |
| 4–5 Ruta y ciudad | 59,2 / 33 ms | 53 / 50 ms | 0 |
| 6–7 Arrastre y chispa | 59 / 100 ms* | 59,8 / 33 ms | 1* / 0 |
| 8 Cierre | 60 / 17 ms | 60 / 17 ms | 0 |

\* El frame de 100 ms coincide con una captura de pantalla de Playwright; sin capturas, la chispa en 375 px no tuvo ningún frame > 40 ms en dos corridas.

- **Bytes de la primera carga:** 363 KB transferidos (comprimidos), incluidos el CSS global de Tailwind y las fuentes del layout raíz que comparte toda la app. El formulario y Framer Motion no se descargan hasta abrirlo.
- **Variación:** con otras aplicaciones usando CPU/GPU, la misma build bajó a 20–40 fps en 1440 px. Los números de la tabla son de la corrida con el equipo en reposo (carga ~0,7–2).

### Simplificaciones hechas por medición
- **Canvas de cables:** se redibujaba en cada frame aunque la escena 6 no estuviera a la vista (el IntersectionObserver ve como "visibles" todas las escenas del teatro). Ahora depende de la escena en curso y se detiene a los 2,5 s sin interacción.
- **Escenas lejanas fuera del árbol de render** (`display:none` según `data-scene`, con margen de una escena): menos animaciones recalculadas por frame. Con este cambio y el anterior, medidos juntos, la escena 4–5 en 375 px pasó de 32,8 a 49,2 fps.
- **Ciudad como imagen:** el canvas de 1500×2100 dentro del plano 3D animado costaba ~20 fps (sin él, 59,6); se convierte en `<img>` (blob local) tras dibujarlo. 375 px: ~40 → ~58 fps.
- **Se probó y se descartó** quitar `preserve-3d` del plano: Chrome crea una superficie intermedia y la escena bajó ~10 fps.

### Correcciones encontradas en la revisión visual
- En 375 px, las pinzas en reposo quedaban bajo los botones de sonido y *Saltar*: el plano macro de la batería baja de 3,6x a 2,6x y la pinza nunca sube de la barra superior.
- El título "Conecta los bornes." seguía visible sobre el logo encendido (la animación de opacidad ganaba a la regla estática); se oculta con `visibility`.
- En escritorio, el estante de la escena 3 tapaba el titular: el local baja y su tamaño se limita por el alto. El pin de la escena 2 y el LED de la tablet siguen naciendo en el mismo punto.
- Respaldo (`io`, `rm`, sin JS): las escenas 3 y 4–5 superponían texto, arte y nombres de locales. Ahora cada escena es un póster en flujo (titular → ilustración → texto), y los locales se proyectan sobre el tamaño de la ilustración.
- Sin JavaScript, la escena 6 quedaba sin salida (no se pueden conectar los cables): se muestra ya encendida.

### Decisiones
- `eslint.config.mjs` no se tocó (decisión del usuario); el código nuevo se revisó con una configuración temporal fuera del repo.
- La lista de espera muestra "N" hasta tener la cifra real (decisión del usuario).
- Ideas propias aprobadas: la linterna (escena 1), la letra que "se carga" (peso y ancho por escena) y la sonrisa del logo como arco de la chispa.

### Pendiente
- Lo que falta antes de publicar está en [ROADMAP.md](./ROADMAP.md) §4.1 (endpoint del formulario, número de WhatsApp, oferta, política de privacidad, lista de espera, nombres de ejemplo, promesa de seguimiento en vivo).
- QA manual en Firefox, Safari y lectores de pantalla ([TESTING.md](./TESTING.md) §3).

## 2026-12-01 — Errores propios del front en carrito y checkout

### Cambios implementados
1. **`STORE_CONFLICT`:** ya no se descarta el pendiente; `flushSync` deja de responder `ok` con un carrito que el servidor no tiene.
2. **`flushSync`:** cuenta también los vaciados sin confirmar (`pendingClearStoreIds`).
3. **`INSUFFICIENT_STOCK`:** ajusta a lo disponible, avisa y reenvía; `CartStockError` lleva la cantidad absoluta. `maxQuantity` (C4) alimenta `stockSnapshot`.
4. **Checkout:** si la sincronización cambia productos, cantidades o precios, se detiene para que el usuario los revise (`cartChanged`).
5. **Docs:** `BACKEND.md` §3 y §6, `ARCHITECTURE.md` §2, `DATAFLOW.md` y `TESTING.md`.

### Decisión
- Sin compensar C6: la migración a C1–C3 espera al backend, como ya estaba documentado.

## 2026-11-19 — Revisión de C1–C3 de `ms-orders` contra el código

### Contexto
- Se verificó contra `../Backend/ms-orders` (`d1a51fd`, 2026-11-08), `Arq-Infra/Repo-DB-2.sql`, `Arq-Infra/migrations/` y la colección Postman v2.
- **Solo lectura de código:** no se compiló, no se ejecutaron las pruebas de Java y no se comprobó el servidor desplegado.

### Hallazgos
1. C1 (`PUT /api/cart/items/{productId}`), C2 (`GET /api/cart` sin `companyId`, con índice único parcial por usuario) y C3 (`DELETE /api/cart`) están implementados. C4 también (`available`, `maxQuantity` y `409 INSUFFICIENT_STOCK` con `details.available`). C5 no.
2. K3 está resuelto para el carrito (`COMPRADOR`); el checkout no se verificó. Los prefijos de K4 siguen sin unificar.
3. Nuevo C6 con seis defectos del backend (el más grave: no se puede quitar un producto desactivado y un carrito vacío sigue atado a la tienda).

### Cambios documentales
- `BACKEND.md` §7: estado de C1–C5, nuevo C6 y notas en K3 y K4.
- `PLAN-PEDIDOS.md`, `ROADMAP.md` y `DATAFLOW.md`: alineados con ese estado.
- **Decisión:** los defectos se corrigen en el backend; el front no los compensa. La migración de `cartService.ts` a C1–C3 espera a C6.

### Sin cambios de código
- No se tocó `src/` ni `Backend/`.

## 2026-11-05 — Documentación alineada con el corte de catálogo

### Contexto
- Varios documentos seguían describiendo el estado anterior al commit `5b5b99f`.

### Cambios
1. **`ROADMAP.md`:** fila de catálogo actualizada (front cortado, falta smoke y retiro de Supabase); se quitó el pendiente de `src/data/products.ts`.
2. **`APP_FLOW.md` paso 9:** el envío es la tarifa de la tienda o "por confirmar"; se retiró la regla de $80.000 / $6.000. Los detalles se enlazan a `PLAN-CATALOGO.md` en vez de repetirse.
3. **`BACKEND.md` §6:** los `rewrites` cubren cinco servicios y se remite a `next.config.js` y al README.
4. **`AI_GUIDELINES.md` §1.7, §2.4 y §2.5:** sin estado duplicado; el estado por dominio se remite a `ROADMAP.md`.
5. **`FOLDER_STRUCTURE.md`:** se quitó `src/data/` y se corrigió la nota de `services/`.
6. **`PLAN-CATALOGO.md` paso 4 y `AGENTS.md`:** textos de envío y de Supabase actualizados.

### Código
- Se eliminó `src/data/products.ts` (sin consumidores). `pnpm type-check` sin errores.

## 2026-11-05 — Checkout real contra `ms-orders` (`PLAN-PEDIDOS` pasos 7–9)

### Cambios implementados
1. **`src/services/orderService.ts`:**
   - `checkoutOrder`, con la clave de idempotencia como `X-Request-ID`, y `cancelServerOrder`.
   - Adaptador `OrderResponse` → dominio (UUID, `number`, ítems, dirección, totales en COP).
   - `describeCheckoutError`, que traduce cada código a una recuperación.
2. **`src/lib/checkoutAttempt.ts`:** clave por intento en `sessionStorage`, con la huella `(tienda, dirección, notas)`.
3. **`src/services/geocodingService.ts`:** Mapbox Search v6, inversa y directa, solo por acción del usuario y sin cookies.
4. **`src/services/addressService.ts`:** precarga con caché de 30 s (`loadAddresses`, `prefetchAddresses`, `invalidateAddresses`).
5. **`orderStore`:**
   - `createOrder` crea el pedido en el servidor y le agrega la capa de seguimiento simulada.
   - Un reintento no duplica el pedido.
   - `cancelOrder` es asíncrona y cancela primero en `ms-orders`.
   - `CreateOrderPayload` ahora lleva `addressId`, `customerNotes` e `idempotencyKey`.
   - `Order.number` es nuevo.
6. **Checkout (`/checkout`):**
   - `flushSync` antes de confirmar.
   - Dirección de `ms-users`: la seleccionada o una nueva, que se crea una sola vez.
   - Errores por código.
   - Al confirmar, `resetAfterCheckout` en lugar de `clearCart`.
   - El envío queda "por confirmar" hasta K2.
7. **UI (cambio visual aprobado por el usuario):**
   - `DeliveryAddressCard` se rediseñó: lista seleccionable de direcciones guardadas, formulario "nueva dirección" con "Usar mi ubicación" e instrucciones para el repartidor.
   - Mantiene el estilo actual y está verificado en 390 px y 1280 px.
   - El número del pedido se muestra como `#123` en la confirmación, el drawer de pedidos y el seguimiento.
8. **`CartDrawer`:** al abrirse con productos precarga `/checkout` y las direcciones.
9. **Pruebas:**
   - Nuevas: `orderService` (12), `geocodingService` (3) y `checkoutAttempt` (5).
   - `orderStore`: 9 → 14.
   - Suite: 165/165 en 17 archivos.

### Verificación
- `pnpm test` 165/165, `pnpm type-check` sin errores y `pnpm build` correcto.
- Captura visual de `DeliveryAddressCard` (lista, nueva dirección y carga) en 390 px y 1280 px, con una página temporal de preview que no se versiona.
- **No verificado contra el servidor:** queda para el smoke (paso 10).

## 2026-11-05 — Carrito sincronizado con `ms-orders` (`PLAN-PEDIDOS` pasos 4–6)

### Cambios implementados
1. **`src/services/addressService.ts` + `src/types/address.ts`:** `listAddresses`, `createAddress` y `pickDefaultAddress` contra `ms-users`. El checkout los usará en el paso 9.
2. **`src/lib/syncQueue.ts`:** cola con *coalescing* por clave (400 ms), ejecución en serie y `flush()`.
3. **`src/services/cartService.ts`:** API de cantidad absoluta (`setServerItemQuantity`, `clearServerCart`, `getServerCart`).
   - Hoy es un *shim* sobre `POST` (suma) y `DELETE` por ítem.
   - Tras un error de red relee el carrito antes de calcular la diferencia, para no duplicar unidades.
   - C1–C3 de `BACKEND.md` §7 solo cambian este archivo.
4. **`src/store/cartStore.ts`:**
   - Caché optimista del carrito del servidor. La interfaz pública no cambia: acciones síncronas y mismos `CartActionResult`.
   - Nuevos `pendingSync`, `pendingClearStoreIds` y `syncStatus`.
   - Nuevas acciones `syncWithServer`, `flushSync` y `resetAfterCheckout`.
   - Nuevo hook `useCartSyncStatus`.
   - `CART_STATE_VERSION` 3: los carritos v2 se conservan y se suben.
   - Al expirar por TTL también se vacía el carrito del servidor.
5. **`MainLayoutShell`:**
   - Reconcilia el carrito al confirmar la sesión.
   - El toast usa el título del aviso (`CartNotice.title`): "Producto no disponible", "Tienda no disponible" y "Carrito expirado".
6. **Pruebas:**
   - Nuevas: `syncQueue` (8), `cartService` (15), `addressService` (5) y `cartStoreSync` (11).
   - `cartStore` (+2) ahora simula `cartService`.
   - Suite: 140/140 en 14 archivos.

### Verificación
- `pnpm test` 140/140, `pnpm type-check` sin errores y `pnpm build` correcto.
- Las pruebas detectaron que la cola avisaba "ocupada" antes de registrar el temporizador, y por eso el estado quedaba en `error` en lugar de `syncing`. Corregido.
- **No verificado contra el servidor ni en el navegador:** queda para el smoke (paso 10).

### Pendiente
- Hasta el paso 9, el checkout simulado sigue llamando a `clearCart()`, que también vacía el carrito del servidor. Resuelto en los pasos 7–9.

## 2026-11-05 — Transporte para `ms-orders` y guard optimista (`PLAN-PEDIDOS` pasos 1–3)

### Cambios implementados
1. **`next.config.js` + `.env.example` + `README.md`:** `rewrite` de desarrollo para `/ms-orders` (`ORDERS_API_ORIGIN`, solo servidor).
2. **`src/services/httpClient.ts`:**
   - Opción `requestId` para fijar `X-Request-ID`: el checkout lo usa como clave de idempotencia.
   - Respaldo de UUID v4 válido cuando no hay `randomUUID`; antes generaba `req-…`, que `ms-orders` rechaza con `400`.
   - `HttpError.code`, leído del body `{ code, message }`.
   - Método `put`.
3. **Nuevo `src/proxy.ts`:**
   - Si falta la cookie de sesión, redirige `/`, `/store/*`, `/checkout` y `/order/*` a `/login`, sin llamar al backend.
   - `MainLayoutShell` sigue siendo la validación real.
   - Cierra el pendiente opcional de `AUTHENTICATION.md` §9.
4. **Pruebas:**
   - `httpClient`: 5 nuevas.
   - Nuevo `proxy.test.ts` (12).
   - Suite: 99/99 en 10 archivos.

### Verificación
- `pnpm test` 99/99, `pnpm type-check` sin errores y `pnpm build` correcto; el build detecta el proxy.
- `pnpm start` + `curl`:
  - Sin cookie: `/`, `/checkout`, `/store/x` y `/order/abc` → `307 /login`.
  - `/login` → `200`.
  - Con `repu_session_dev`: `/checkout` → `200`.

### Nota
- La guía de Next 16 nombra el helper de pruebas `unstable_doesProxyMatch`, pero este canary (16.3.1-canary.20) solo exporta `unstable_doesMiddlewareMatch`.

## 2026-11-05 — Plan de carrito y checkout contra `ms-orders`

### Contexto
- Se revisó `Backend/ms-orders` (`d93e012`, igual a `origin/main`) y las direcciones de `ms-users`.
- **Alcance definido con el usuario:** llegar hasta el checkout. Pagos y tracking real quedan fuera, y el seguimiento simulado se conserva.
- Las decisiones de Next.js se tomaron sobre las guías de `node_modules/next/dist/docs/` (16.3).

### Cambios documentales
1. **Nuevo `docs/PLAN-PEDIDOS.md`:**
   - El carrito del servidor es la fuente de verdad, y `cartStore` su caché optimista: cantidades absolutas, agrupación de clics y reconciliación.
   - Fetch directo en lugar de Server Actions, porque Next las despacha en serie.
   - `proxy.ts` como guard optimista.
   - Dirección desde `ms-users` e idempotencia del checkout.
   - Cancelación en el servidor, para liberar las reservas.
   - Pasos y métricas.
2. **`BACKEND.md` §7, nuevo bloque *Pedidos*:** pedidos priorizados y argumentados:
   - P2: expiración de reservas.
   - C1–C5: carrito.
   - K1–K4: checkout.
   - P1, P3, P4 y P7: después.
3. **Enlaces:** `README.md` (índice), `ROADMAP.md` §2.3 y `DATA_MODEL.md` §6.

### Sin cambios de código
- No se tocó `src/`.

## 2026-11-04 — Catálogo contra los microservicios y costo de envío "por confirmar"

### Contexto
- Se ejecutaron los pasos 1 a 6 de `docs/PLAN-CATALOGO.md`: tiendas y productos dejan de leerse desde Supabase.
- La regla de envío (gratis sobre $80.000, $6.000 en otro caso) era una prueba visual temprana. Se retira porque el costo real todavía no se conoce.

### Cambios implementados
1. **`next.config.js` + `.env.example`:** `rewrites` de desarrollo para `/ms-companies`, `/ms-products` y `/ms-categories` (`COMPANIES_API_ORIGIN`, `PRODUCTS_API_ORIGIN`, `CATEGORIES_API_ORIGIN`).
2. **`src/services/api.ts` reescrito sobre `httpClient`:**
   - Adaptadores empresa → `Store` y producto → `Product`.
   - Categorías traducidas por palabra clave del nombre, con caché por sesión.
   - Descarte de inactivos y `stock: 0` como agotado.
   - Radio en km.
   - Las lecturas públicas no cierran la sesión ante un `401`.
   - Se eliminaron `fetchStoreById` y `fetchProductById`.
3. **Checkout:** carga la tienda por el `storeSlug` del carrito.
4. **Costo de envío:**
   - `StoreDeliveryInfo.fee` y `OrderBreakdown.deliveryFee` admiten `null`.
   - `StoreHeader`, `OrderSummaryCard`, `CartDrawer` y `OrderDetailsAccordion` muestran "por confirmar".
   - El total no incluye el envío.
   - Cambio visual aprobado por el usuario.
5. **`cartStore`:** `CART_STATE_VERSION` pasa a 2 y descarta los carritos guardados con ids de Supabase.
6. **Pruebas:** nuevo `api.test.ts` (13) y un caso de migración del carrito. Suite: 82/82 en 9 archivos.

### Verificación
- `pnpm test` 82/82, `pnpm type-check` sin errores y `pnpm build` correcto.
- Lecturas contra el servidor desplegado: listado cercano, tienda por slug (`200`/`404`), categorías y productos responden con la forma que espera el adaptador.
- `pnpm dev` con `rewrites` hacia el servidor: las tres rutas responden `200`.
- **No verificado:** el flujo en navegador (mapa, tienda, carrito y checkout); queda como paso 7 del plan.

### Pendiente
- Paso 7 (smoke en navegador), paso 8 (retirar Supabase) y paso 9 (docs finales).
- Costo de envío real ([ROADMAP.md](./ROADMAP.md) §4).

## 2026-11-04 — Plan del corte de catálogo

### Contexto
- El backend integró la consulta de tienda por slug, `categoryId` en empresas, `sku` como texto, `brand` y la corrección de roles. Se verificó contra el código de `Backend/`.

### Cambios documentales
1. **Nuevo `docs/PLAN-CATALOGO.md`:** funciones afectadas, decisiones, tablas de adaptadores, pasos y pendientes con backend.
2. **`ROADMAP.md` §2.2:** resumido y enlazado al plan.
3. **`BACKEND.md` §7, tres hallazgos nuevos:**
   - `ms-products` permite a `COMPRADOR` crear, editar y cambiar el estado de productos, y no verifica a qué empresa pertenecen.
   - `empresas.id_categoria` admite una sola categoría por tienda.
   - `ms-companies`: `PATCH /api/companies/{companyId}` no valida propiedad; cualquier usuario autenticado puede editar los datos de otra empresa.
4. **`README.md`:** el plan se agregó al índice.

### Sin cambios de código
- No se tocó `src/`.

## 2026-11-04 — Backend de catálogo verificado e integrado

### Contexto
- El backend publicó en `main` los commits `6e411d9`, `9817269` y `a1cd4cc`.
- Se hizo `fetch` y merge de `origin/main` en `echava` (commit `b92ab26`), conservando los cambios locales.

### Verificado contra el código
- **Resuelto:** `GET /api/companies/{slug}` público; `empresas.id_categoria` con FK e índice; `sku` de producto como texto; `marca` expuesta; nombres de roles de `ms-products` alineados con `rol_sistema`.
- **Parcial:** categorías por tienda: solo `categoryId`, sin nombre/lista ni mapeo al enum del front.
- **Pendiente:** filtro de activos en `findAll`, `findNearest` y `searchProducts`; datos de prueba de catálogo; `taxId`/`ownerUserId` siguen en la respuesta pública de companies.
- **Tests:** `ms-products` trae pruebas de SKU/marca; no se añadieron tests de slug/categorías en `ms-companies`.

### Documentación
- `BACKEND.md` §3 y §7 actualizados con el estado verificado.
- `ROADMAP.md` §2.2 desglosa lo resuelto y lo pendiente.

### Sin cambios de código del front
- No se tocó `src/`; el merge solo incorporó backend e infraestructura.

## 2026-11-01 — Documentación contrastada con el código y sin duplicados

### Contexto
- La documentación repetía los mismos temas en varios archivos y había quedado desalineada con el código.
- Se ejecutó `pnpm test` (68/68), `pnpm type-check` (sin errores) y `pnpm build` (correcto). `pnpm lint` sigue fallando por la incompatibilidad con TypeScript 7.

### Organización
1. **Un documento dueño por tema:** la tabla está en `README.md`, y la regla se añadió a `AI_GUIDELINES.md` y `AGENTS.md`.
2. **`PROJECT_GUIDE.md` eliminado:** repetía otros documentos. Sus guardrails y reglas de carrito pasaron a `ARCHITECTURE.md`, y las prioridades a `ROADMAP.md`.
3. **`PLAN-LOGIN-MS-AUTH.md` archivado en `legacy/`:** el plan ya se ejecutó. Los pendientes pasaron a `AUTHENTICATION.md` §9 y los pedidos al backend a `BACKEND.md` §7.
4. **`ROADMAP.md` reducido:** ahora solo tiene estado y pendientes; lo ya hecho está en este changelog.
5. **Recortados:** `README.md`, `APP_FLOW.md`, `ARCHITECTURE.md`, `DATAFLOW.md`, `TESTING.md`, `ADR-002` y `DATA_MODEL.md`.

### Correcciones contra el código
- **Catálogo:** los `GET` de `ms-companies`, `ms-products` y `ms-categories` son públicos; se documentaba que exigían sesión.
- **Rutas:** `BACKEND.md` ahora lista las rutas reales de cada router, incluidos `ms-orders` y `ms-manage-payment`.
- **Gaps nuevos en `BACKEND.md` §7:** falta la ruta de tienda por slug; las categorías por tienda, el `sku`, el filtro de activos y la marca también bloquean el catálogo; `ms-manage-payment` no tiene validación de sesión; `ms-products` usa roles inexistentes (`DISTRIBUTOR`, `BUYER`); `reject` y `ready` de `ms-orders` no coinciden con Postman.
- **`analista`:** se retiró la afirmación de que el front no lo tenía.
- **`APP_FLOW.md`:** se retiraron la búsqueda en catálogo, la ubicación en vivo y las notificaciones, que no existen, y el modelo de datos "objetivo", que no reflejaba los tipos.
- **`DATAFLOW.md`:** el radio lo resuelve el RPC, no un Haversine en `api.ts`.
- **`TESTING.md`:** las casillas marcaban como pendientes pruebas de carrito, pedidos y tiendas que ya existen.
- **`AUTHENTICATION.md`:** se documentó que el evento `storage` siempre está activo, no solo como fallback, y que un error de red al revalidar deja al usuario como no autenticado.
- **Credenciales demo:** se retiraron de la documentación; siguen en `LoginForm.tsx` hasta decidir qué hacer con los chips.

### Código
- Solo comentarios: `src/services/api.ts` y `src/components/auth/LoginForm.tsx` ahora apuntan a los documentos correctos.

## 2026-10-31 — Regla: no hacer `git push` sin solicitud explícita

### Contexto
- En esta sesión se ejecutó un `git push` no solicitado (`3d0f53d`). El commit se conserva tal como está; no se revierte.
- Se documenta la regla para que no vuelva a ocurrir: publicar en el remoto requiere una instrucción explícita del usuario, no un “ok” genérico ni un commit local.

### Cambios implementados
1. **`docs/AI_GUIDELINES.md` §1:** nueva regla 10 que prohíbe `git push` (incluidos `--force` y `--force-with-lease`) sin solicitud explícita; un commit local o una aprobación genérica no autorizan publicar.
2. **`AGENTS.md`:** nuevo invariante que exige propuesta y confirmación antes de cualquier `git push`.

### Sin cambios de código
- No se tocó `src/`; el cambio es exclusivamente documental.

### Archivos impactados
- `docs/AI_GUIDELINES.md`, `AGENTS.md`, `docs/CHANGELOG.md`.

## 2026-10-31 — Smoke de auth en servidor y multi-tab verificados

### Contexto
- Se desplegó el front actual (auth contra `ms-auth`/`ms-users`) en el servidor `167.86.88.151` y se probó el flujo real en navegador, no solo contra contenedores locales.
- El servidor sigue en HTTP y usa la cookie dev `repu_session_dev` (`HttpOnly`, `SameSite=Lax`, sin `Secure`). TLS y `__Host-repu_session` siguen pendientes para producción.

### Verificación ejecutada
- **API:** registro `201`; login `200` + `Set-Cookie: repu_session_dev`; perfil `200`; logout `204`; perfil posterior `401`.
- **UI:** login OK y KO; cookie presente; perfil `200`; redirect a `/`; `auth-storage` con `user` + `isAuthenticated` y sin `accessToken`.
- **Multi-tab:** la sesión persiste entre pestañas y el logout se propaga a las pestañas abiertas.
- **Nota de método:** `Set-Cookie` no es legible desde `response.headers` en JavaScript (es un *forbidden response header*); se validó en DevTools → Cookies y con `curl -i`.
- Conteos de la suite reverificados contra los archivos: **68 tests en 8 archivos**. La suite no se re-ejecutó el 2026-10-31; el resultado 68/68 sigue siendo el del 2026-10-28.

### Pendiente
- QA puntual: borrar la cookie a mano → `/login`, `ANALISTA` → `analista` en UI y usuario inactivo → `401`.
- Chips demo del `LoginForm` (siguen apuntando a Supabase).
- HTTPS/TLS en Traefik y cookie `__Host-repu_session` con `Secure`.
- Limpieza del usuario de prueba creado vía API (`prueba.auth.01@repu.test`; sin credenciales en docs).

### Sin cambios de código
- No se tocó `src/`; los cambios son exclusivamente documentales.

### Archivos impactados
- `README.md`, `docs/AUTHENTICATION.md`, `docs/PLAN-LOGIN-MS-AUTH.md`, `docs/TESTING.md`, `docs/ADR-002-BACKEND-MICROSERVICES.md`, `docs/BACKEND.md`, `docs/ROADMAP.md`, `docs/PROJECT_GUIDE.md`, `docs/ARCHITECTURE.md`, `docs/APP_FLOW.md`, `docs/DATAFLOW.md`, `docs/DATA_MODEL.md`, `docs/CHANGELOG.md`.

## 2026-10-28 — Corrección de erratas documentales: `paymentStatus` y cobertura de `subscribeToAuthChanges`

### Contexto
- Revisión de consistencia de `docs/` detectó dos desajustes entre la documentación y el código: una redacción ambigua sobre `paymentStatus` en `DATAFLOW.md` y un checkbox obsoleto en `TESTING.md` que subestimaba la cobertura real de auth.

### Cambios implementados
1. **`docs/DATAFLOW.md` §7.1:** se separó `status` de `paymentStatus`. Ahora indica que `paymentStatus` es `PAID` solo para `wompi` y `PENDING` en el resto, mientras el `status` inicial es `PAGADO` para `wompi` y `CREADO` para los demás. Coincide con `src/store/orderStore.ts:85-87`.
2. **`docs/TESTING.md` §3.1:** `subscribeToAuthChanges` pasa a cobertura parcial `[x]` por el test de `401` global (`src/services/__tests__/authService.test.ts:214`); queda como pendiente explícito la cobertura de `BroadcastChannel`, el fallback `storage` y el listener `null` → `isLoading=false` en `authStore`.
3. **`docs/legacy/DATA_MODEL-SUPABASE.md` §8:** nota que aclara que `supabase/migrations/` ya no existe en el workspace ni en el índice de git; la serie queda como referencia histórica y el DDL canónico es `Arq-Infra/Repo-DB-2.sql`.

### Sin cambios de código
- No se tocó `src/`; los cambios son exclusivamente documentales.

### Archivos impactados
- `docs/DATAFLOW.md`, `docs/TESTING.md`, `docs/legacy/DATA_MODEL-SUPABASE.md`, `docs/CHANGELOG.md`.

## 2026-10-28 — Verificación de auth, suite ejecutada y estado real del backend

### Contexto
- El código de auth ya estaba migrado a `ms-auth`/`ms-users`, pero la documentación seguía marcando la ejecución de tests y el smoke de auth como pendientes.
- Se levantó una instancia de pruebas con contenedores reales (`ms-auth`, `ms-users`, PostgreSQL/PostGIS y Redis) y se aplicó el DDL `Arq-Infra/Repo-DB-2.sql`.

### Verificación ejecutada
- `pnpm test`: **68/68 tests en 8 archivos**.
- `pnpm type-check`: **0 errores**.
- `pnpm build`: **correcto**.
- Smoke de auth contra la instancia de pruebas: registro `201`; login correcto `200` + cookie de sesión (perfil dev: `repu_session_dev`); login incorrecto `401`; perfil `200`; logout `204`; perfil después del logout `401`.
- Esquema `repu` aplicado y consultado: **27 tablas**. `Repo-DB-2.sql` sigue sin seed de usuarios.

### Pendiente
- Repetir el smoke de auth en el servidor desplegado.
- Reemplazar o retirar los chips demo del `LoginForm` (siguen apuntando a seeds de Supabase).
- HTTPS/TLS en Traefik para la cookie `Secure` en producción.
- Cortes de catálogo, pedidos y tracking; OpenAPI del backend.
- QA manual de UI/multi-tab y smoke en servidor.

### Sin cambios de código
- No se tocó `src/` ni `Backend/`; esta entrada registra verificación y actualización documental.

### Archivos impactados
- `docs/CHANGELOG.md`, `docs/AUTHENTICATION.md`, `docs/PLAN-LOGIN-MS-AUTH.md`, `docs/TESTING.md`, `docs/BACKEND.md`, `docs/ROADMAP.md`, `docs/ADR-002-BACKEND-MICROSERVICES.md`, `docs/ARCHITECTURE.md`, `docs/PROJECT_GUIDE.md`, `docs/APP_FLOW.md`, `docs/DATAFLOW.md`, `docs/FOLDER_STRUCTURE.md`, `README.md`.

## 2026-10-27 — Corte de auth del front a `ms-auth`/`ms-users`

### Contexto
- El backend real ya estaba en `Backend/` y la documentación se alineó en el mismo día (ADR-002).
- Faltaba ejecutar el primer corte: reemplazar Supabase Auth en el front por `ms-auth` (sesión) + `ms-users` (perfil).

### Cambios implementados
1. **`src/services/httpClient.ts` (nuevo):** `fetch` relativo con `credentials: 'include'`, `X-Request-ID`, `cache: 'no-store'`, parseo de `{message}`/`{error}`, `HttpError` tipado por status y emisor global `onUnauthorized`. Los endpoints públicos pueden optar por no emitir el evento (`skipUnauthorizedNotification`).
2. **`src/services/authService.ts` (reescrito):** mismas 7 exportaciones; `login` = `POST /ms-auth/api/auth/login` + `GET /ms-users/api/users/profile`; `logout`, `getCurrentUser`, `verifyToken`, `register` (sin iniciar sesión), `requestPasswordReset` (`ms-users`) y `subscribeToAuthChanges` (`BroadcastChannel` + `onUnauthorized` + `visibilitychange` + fallback `storage`). Sin imports de Supabase.
3. **`src/types/auth.ts`:** `UserRole` incluye `analista`; el servicio mapea MAYÚSCULAS del backend → minúsculas y degrada roles desconocidos a `comprador` con warn en dev.
4. **`src/store/authStore.ts`:** comentarios actualizados y el listener de auth ahora también pone `isLoading=false` al recibir `null`; el contrato público (`login`, `logout`, `initialize`, `partialize`) no cambia.
5. **`next.config.js` + `.env.example`:** `rewrites` dev-only de `/ms-auth` y `/ms-users` hacia `AUTH_API_ORIGIN`/`USERS_API_ORIGIN` (vars de servidor); en producción Traefik mantiene same-origin.
6. **Tests:** `httpClient.test.ts` nuevo (8) y `authService.test.ts` reescrito (11) contra `fetch` mockeado. Total escrito: 68 tests en 8 archivos. `authStore.test.ts` conserva sus aserciones.

### Pendiente / limitaciones
- **No se ejecutaron** `pnpm test`, `pnpm type-check`, `pnpm build` ni el smoke de Postman: el entorno de esta sesión no tiene Node/pnpm ni Docker.
- **Chips demo del `LoginForm`** siguen apuntando a seeds de Supabase; deben reemplazarse por usuarios de `repu.usuarios` o retirarse con aprobación.
- **HTTPS en producción** sigue siendo bloqueante para la cookie `Secure`.
- `supabaseClient.ts` se conserva solo para el catálogo (`api.ts`).

### Archivos impactados
- `src/services/httpClient.ts` (nuevo), `src/services/authService.ts`, `src/services/__tests__/httpClient.test.ts` (nuevo), `src/services/__tests__/authService.test.ts`
- `src/types/auth.ts`, `src/store/authStore.ts`, `src/store/__tests__/authStore.test.ts`
- `src/components/layout/MainLayoutShell.tsx`, `src/components/auth/LoginForm.tsx` (comentarios)
- `next.config.js`, `.env.example`
- `docs/AUTHENTICATION.md`, `docs/PLAN-LOGIN-MS-AUTH.md`, `docs/ADR-002-BACKEND-MICROSERVICES.md`, `docs/BACKEND.md`, `docs/ARCHITECTURE.md`, `docs/DATAFLOW.md`, `docs/APP_FLOW.md`, `docs/PROJECT_GUIDE.md`, `docs/ROADMAP.md`, `docs/TESTING.md`, `docs/AI_GUIDELINES.md`, `docs/CHANGELOG.md`, `README.md`, `AGENTS.md`

## 2026-10-27 — Documentación alineada al backend real: microservicios Spring y corte de auth a `ms-auth`

### Contexto
- Se hizo pull del backend real (`Backend/`): siete microservicios Spring Boot WebFlux + Traefik + PostgreSQL/PostGIS + Redis.
- ADR-001 describía Spring como monolito futuro y Supabase como puente vigente; esa narrativa ya no refleja el repositorio y podía inducir a construir sobre Supabase.

### Decisión
- Nuevo `ADR-002-BACKEND-MICROSERVICES.md`: el backend real es el gateway; Supabase queda fuera del camino crítico y su código es legado transitorio solo para catálogo.
- El corte por dominio pasa a **auth → catálogo → pedidos → tracking**. Auth primero se justifica porque `ms-auth` ya está implementado y el catálogo Supabase es de lectura anónima.
- `ms-auth` es la única autoridad de sesión (token opaco, cookie `HttpOnly`); `ms-users` es la fuente del perfil. El web nunca lee/persiste el `accessToken`.
- Se documenta el bloqueante de producción: Traefik del compose solo expone HTTP y la cookie `Secure` no persiste sin TLS.

### Cambios documentales
- Nuevos: `docs/ADR-002-BACKEND-MICROSERVICES.md`, `docs/BACKEND.md`.
- Reescritos: `docs/AUTHENTICATION.md`, `docs/DATA_MODEL.md`, `docs/PLAN-LOGIN-MS-AUTH.md`.
- Actualizados: `docs/ADR-001-BACKEND-SPRING.md` (marcado histórico), `docs/ARCHITECTURE.md`, `docs/APP_FLOW.md`, `docs/DATAFLOW.md`, `docs/FOLDER_STRUCTURE.md`, `docs/PROJECT_GUIDE.md`, `docs/ROADMAP.md` (Fase 10), `docs/TESTING.md`, `docs/AI_GUIDELINES.md`, `README.md`, `AGENTS.md`.
- Nuevo histórico: `docs/legacy/DATA_MODEL-SUPABASE.md` (modelo inglés anterior, preservado).
- `docs/DATA_MODEL.md` pasa a documentar el esquema real `repu` de `Arq-Infra/Repo-DB-2.sql` (tablas en español, FKs, `NUMERIC(15,2)`, roles en MAYÚSCULAS).

### Sin cambios de código
- No se tocó `src/` ni `Backend/`; el front sigue operando con Supabase Auth/catálogo hasta ejecutar `PLAN-LOGIN-MS-AUTH.md`.
- Tests actuales al momento de esta entrada: 61/61; el corte de auth se registra en la entrada siguiente (68 tests escritos).

### Riesgos registrados
- HTTPS en producción (cookie `Secure`) es bloqueante.
- Falta OpenAPI del backend.
- Roles, dinero y estados de orden difieren entre backend y front; los adaptadores viven en `src/services/`.
- No hay seed de usuarios en `Repo-DB-2.sql`; los chips demo actuales no funcionan contra `ms-auth`.

## 2026-10-19 — Decisión de backend: Supabase congelado como puente y Spring Boot como gateway final

### Contexto
- Supabase se adoptó para desbloquear el front sin backend. El desarrollador backend ya está en el equipo y el backend real (Spring Boot, Docker) se integrará en el entorno local; la copia actual de `arquitectura/` está desactualizada.
- Sin una decisión explícita, el “paso intermedio” podía volverse permanente y duplicar trabajo en auth, pedidos y realtime.

### Decisión ([ADR-001](./ADR-001-BACKEND-SPRING.md))
1. Spring Boot en Docker es el gateway final y único; Supabase se congela en el punto actual (PostgreSQL/PostGIS + Auth como puente).
2. No se añaden features nuevas sobre Supabase Auth, Realtime, Edge Functions o Storage, ni cambios de esquema que solo existan en Supabase.
3. El contrato objetivo es OpenAPI 3.1 derivado de `src/types/` + `DATA_MODEL.md`; `arquitectura/Apis_Mall_Virtual_V1.yaml` queda como checklist de alcance.
4. `createOrder` sigue mock hasta los endpoints de pedidos en Spring; el tracking usará SSE/STOMP, no Supabase Realtime.
5. Flyway será el dueño del esquema. `0010`/`0011` y las policies RLS dependientes de `auth.uid()` se retiran o adaptan al cortar la auth.
6. Auth destino: Spring Security/JWT, preferible cookie `httpOnly` + refresh y proxy same-origin. El contrato de `authService`/`authStore` se mantiene.

### Cambios documentales
- Nuevo `docs/ADR-001-BACKEND-SPRING.md`.
- Actualizados `ARCHITECTURE.md`, `ROADMAP.md`, `PROJECT_GUIDE.md`, `APP_FLOW.md`, `DATAFLOW.md`, `DATA_MODEL.md`, `AUTHENTICATION.md`, `TESTING.md`, `FOLDER_STRUCTURE.md`, `AI_GUIDELINES.md`, `README.md`.
- `README.md` y `AGENTS.md` revisados: variables de entorno, convenciones (pnpm/Zero-Coupling/Supabase congelado), mapa de componentes y referencia al ADR.
- Correcciones de estado: catálogo/auth son Supabase real (no mocks); checkout/tracking son mock local; el contrato de datos apunta a Spring.

### Sin cambios de código
- No se tocó `src/`; el front sigue operando igual. El corte se hará por dominio (catálogo → auth → pedidos → realtime) cuando el backend Spring esté disponible en local.

## 2026-10-12 — P1 Auth real Supabase (fin del mock, roles reales, migración 0010)

### Contexto
- `authService.ts` era el último mock de acceso (3 usuarios en memoria); el catálogo ya leía Supabase desde 2026-09-24. La sesión local (`auth-storage`) podía quedar rancia tras expirar el JWT.

### Cambios implementados
1. **Roles reales (sin adaptador):** `UserRole` front = enum DB `comprador|distribuidor|domiciliario|admin` (`src/types/auth.ts`); `'demo'` deja de ser rol (es atajo UX del login contra seeds con rol `comprador`). `mapProfileRow` es asignación directa.
2. **`src/services/authService.ts` real:** `login` vía `signInWithPassword` + fetch `profiles`, `logout` con `signOut` (limpieza local garantizada aun sin red), `getCurrentUser`/`verifyToken` por `getSession`, `register` por `signUp`, `requestPasswordReset` por `resetPasswordForEmail`, nuevo `subscribeToAuthChanges` (Zero-Coupling: el store recibe `User|null`, nunca el SDK).
3. **`src/store/authStore.ts`:** nueva acción idempotente `initialize()` (la sesión vigente manda sobre `auth-storage`; sin sesión se descarta la local) + suscripción única a `onAuthStateChange` (multi-tab, expiración/refresh sin polling). `logout` ahora `async` (fire-and-forget en `AppHeader`, sin cambio visual).
4. **Guard:** `MainLayoutShell` llama a `initialize()` y espera `hasHydrated + !isLoading` antes de decidir (cierra el flash de sesión rancia); `LoginForm` también revalida al entrar a `/login`.
5. **Migración `0010_handle_new_user`:** trigger `on_auth_user_created` crea la fila `profiles` (rol `comprador`) en cada `signUp`. Sin ella el login falla en el fetch (RLS `profiles_owner`).
6. **Tests:** suite 47 → 61 verdes. `authStore.test.ts` reescrito contra servicio mockeado (incl. `initialize` con/sin sesión); nuevo `src/services/__tests__/authService.test.ts` (12: mapeo directo, degradación de rol desconocido a `comprador`, normalización de email, register con `name` para el trigger, subscribe SIGNED_OUT/SIGNED_IN). `type-check` 0 errores en `src/` (persisten los 5 pre-existentes en `worktrees/`).
- Estado operativo (2026-10-12, verificado contra cloud `qewsgjdnuarsyvpnngsn`): `0010` + `0011_handle_new_user_search_path` aplicadas vía `db push` (pooler IPv4) y trigger `on_auth_user_created` confirmado en `auth.users`; 3 seeds verificados de punta a punta (`signIn` + perfil: admin rol `admin`, usuario/demo rol `comprador`); `front-user/.env.local` fuera del índice (`e35a446`, `ignored=True`). Hallazgos del seed: `usuario@test.com` es dominio bloqueado por Supabase y el password mínimo es 6 → seeds finales `usuario@demo.com/user123`, `demo@demo.com/demo123` (actualizados en código/docs/LoginForm); la `0010` inicial abortaba signUps por `search_path` no fijado (corregido en `0011`).
- Resta (rotación, cuando digas): Mapbox + Supabase `anon key` en dashboards + DB password (circuló por chat) + decidir `filter-repo` + force-push sobre `echava`.

### Archivos impactados
- `supabase/migrations/0010_handle_new_user.sql` (nuevo, a nivel de repo)
- `src/types/auth.ts`, `src/services/authService.ts`, `src/store/authStore.ts`
- `src/components/layout/MainLayoutShell.tsx`, `src/components/auth/LoginForm.tsx`
- `src/store/__tests__/authStore.test.ts`, `src/services/__tests__/authService.test.ts` (nuevo)
- `docs/CHANGELOG.md`, `docs/AUTHENTICATION.md`, `docs/DATA_MODEL.md`, `docs/TESTING.md`, `docs/ROADMAP.md`, `docs/PROJECT_GUIDE.md`, `docs/FOLDER_STRUCTURE.md`

## 2026-10-12 — Compose para desplegar el front en servidor

### Cambios implementados
1. **`docker-compose.yml` (nuevo):** servicio `front` (build con `args NEXT_PUBLIC_*` desde `.env`, `image repu-front:latest`, puerto `${PORT:-3000}:3000`, `restart: unless-stopped`, `healthcheck` wget a `/`).
2. **`Dockerfile`:** comentario con flujo Compose recomendado.
- Uso en servidor: `cp .env.example .env` → completar valores → `docker compose up -d --build`.

## 2026-10-12 — Dockerfile de producción para el front (`standalone` + pnpm)

### Contexto
- Sin artefacto de despliegue: el front (Next.js 16.3.1-canary.20 + pnpm 11.22.0) no tenía imagen Docker para servidor.

### Cambios implementados
1. **`next.config.js`:** `output: 'standalone'` para generar `.next/standalone/server.js` autocontenido.
2. **`Dockerfile` (nuevo, multi-stage):** `base` (node:22-alpine + pnpm 11.22.0 vía corepack) → `deps` (`pnpm install --frozen-lockfile`) → `builder` (`ARG NEXT_PUBLIC_MAPBOX_TOKEN/SUPABASE_URL/SUPABASE_ANON_KEY` + `pnpm build`) → `runner` mínimo no-root (`nextjs:nodejs`, solo `standalone` + `public` + `.next/static`, `PORT 3000`, `CMD node server.js`).
3. **`.dockerignore` (nuevo):** excluye `node_modules`, `.next`, `worktrees/`, `.env*` (menos `.env.example`), docs y secretos del contexto.
- Nota: `pnpm build` local falla solo por `TS2300` pre-existente en `worktrees/*` (ajeno a `src/`); en Docker no afecta porque `worktrees/` está excluido del contexto.

### Archivos impactados
- `next.config.js`, `Dockerfile` (nuevo), `.dockerignore` (nuevo)
- `docs/CHANGELOG.md`

## 2026-09-24 — Front lee la BD real: `api.ts` sobre Supabase (fin del mock de catálogo)

### Contexto
- `src/services/api.ts` era mock en memoria (`allStoresData` + `setTimeout`); ahora consulta Supabase cloud (`qewsgjdnuarsyvpnngsn`). Firmas intactas: cero cambios en UI/stores (Zero-Coupling).

### Cambios implementados
1. **Dep + env:** `pnpm add @supabase/supabase-js@2.117.0`; `.env.local` suma `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_ANON_KEY`; nuevo `.env.example` (cierra el pendiente de `AI_GUIDELINES §7`).
2. **Nuevo `src/services/supabaseClient.ts`:** singleton diferido + `isSupabaseConfigured()`; único importador de la lib.
3. **`api.ts` real:** `fetchNearbyStores → rpc('get_nearby_stores')`, `fetchStoreBySlug/ById` y `fetchProductsByStore/ById → from('stores'/'products')` con filtros `is_active`/`is_available`.
4. **Adaptadores DB→dominio (solo `services/`):** `location` EWKB hex → `lat/lng` (PostgREST no devuelve GeoJSON aquí; parser con `DataView`, verificado contra el seed); `delivery_fee → deliveryInfo`, `specs → specs+specifications`, `logo_url/banner_url → logo/banner`. Gaps: `stats.totalOrders` omitido (DB no lo tiene; `StoreHeader` oculta el badge), sin `maxPerOrder/discount/compat` estructurada.
5. **Verificación:** `pnpm test` 47/47; `pnpm type-check` sin errores en `src/` (los 5 errores restantes son pre-existentes en `worktrees/` ajenos); lectura anónima vía REST + RPC verificados contra cloud (4 tiendas + 8 productos).
- Pendiente (fases siguientes): `authService` mock → Supabase Auth, `createOrder` transaccional, Realtime.

### Archivos impactados
- `src/services/api.ts`, `src/services/supabaseClient.ts` (nuevo)
- `package.json`, `pnpm-lock.yaml`, `.env.local`, `.env.example` (nuevo)
- `docs/CHANGELOG.md`, `docs/FOLDER_STRUCTURE.md`, `docs/PROJECT_GUIDE.md`, `docs/ARCHITECTURE.md`, `docs/DATAFLOW.md`

## 2026-09-24 — Validación de migraciones `0001→0009` contra Supabase cloud

### Contexto
- Cierra el pendiente del `CHANGELOG 2026-09-16` ("Validación pendiente: `supabase db push` contra proyecto real").
- Proyecto cloud `qewsgjdnuarsyvpnngsn` (us-east-1), CLI `supabase 2.117.0` vía `pnpm dlx` (sin instalación global).

### Cambios implementados
- `supabase db push --db-url` (Session pooler `:5432`, usuario `postgres.<ref>`): 9/9 migraciones aplicadas en orden.
- Nota operativa: el host directo `db.<ref>.supabase.co` solo resolvía IPv6 en esta red; el Session pooler (IPv4) sí conecta y admite DDL.
- Verificado con `supabase db query`: 4 tiendas seed (Medellín) + 8 productos; `get_nearby_stores(6.2442, -75.5812, 10000)` retorna las 4 ordenadas por distancia.
- Sin cambios de esquema ni de código: validación pura, credenciales fuera del repo.

### Archivos impactados
- `docs/CHANGELOG.md`

## 2026-09-16 — Migraciones Supabase `0001→0009` desde `DATA_MODEL.md`

### Contexto
- DB desde cero (sin Excel). Serie generada 1:1 del contrato: enums, profiles, stores PostGIS, products trigram, addresses, orders, RLS, RPC, seed dev.

### Cambios implementados
- `<raíz>/supabase/migrations/` (a nivel de repo, no bajo `front-user/`): 9 archivos idempotentes (`IF NOT EXISTS` / `ON CONFLICT DO NOTHING` / `DROP POLICY IF EXISTS`).
- Revisión propia: RLS permite alta transaccional del pedido (policies `*_owner_write` con `EXISTS` sobre la orden de la misma transacción); posiciones solo lectura comprador (escritura `service_role`).
- Seed dev: 4 tiendas Medellín + 8 productos con `specs`/compatibilidad. Sin usuarios/pedidos seed (exigen `auth.users` por sign-up).
- Validación pendiente: `supabase db push` contra proyecto real (sin tooling PG local).

### Archivos impactados
- `supabase/migrations/0001_enums.sql` … `0009_seed_dev.sql` (nuevos)
- `docs/CHANGELOG.md`

## 2026-09-16 — Contrato de datos: `docs/DATA_MODEL.md` + auditoría del legado

### Contexto
- Sin Excel: DB desde cero. Antes de migraciones, fijar el contrato.
- Auditoría de `arquitectura/` (backend externo no revisado): cobertura de alcance útil pero DDL no apto (sin PostGIS, telemetría 1Hz relacional, carrito server sin regla una-tienda, dinero decimal, 3 vocabularios de estados, `schema.sql` inexistente en compose, secretos de ejemplo).

### Cambios implementados
- Nuevo `docs/DATA_MODEL.md`: convenciones (EN snake_case, UUID, BIGINT COP, timestamptz, geography, ENUM único), ER slice cliente (profiles/stores/products/addresses/orders/items/historial/posiciones), tabla de mapeo front↔DB para adaptadores, RLS esqueleto, fuera-de-alcance registrado, plan de migraciones `0001→0009`.

### Archivos impactados
- `docs/DATA_MODEL.md` (nuevo)
- `docs/ROADMAP.md`, `README.md`, `docs/CHANGELOG.md`

## 2026-09-16 — Fase A: suite Vitest (47 tests), multi-tab sync y telemetría `cart_expired`

### Contexto
- El carrito —la lógica con más reglas— no tenía un solo test (DoD 7.6 pendiente) y faltaban multi-tab sync (7.2) y telemetría `cart_expired` (7.5).

### Cambios implementados
1. **Setup Vitest (A1.1, `pnpm` exclusivo):** `vitest@5 + @vitest/coverage-v8 + jsdom`, `vitest.config.mts` (ESM, alias `@`, setup `src/test/setup.ts` con localStorage en memoria), scripts `test/test:watch/test:coverage`.
2. **Tests (A1.2/A1.3, 47/47 verdes):** `cartStore` (23: merge, `STORE_CONFLICT`, clamps, `MISSING_STORE_CONTEXT`, redondeo COP, TTL, saneo), `orderStore` (10: `REP-XXXX`, cap 20, cancel/rate, coords), `authStore` (5), `storesStore` híbrido con api mockeada (5), `storageSync` + `analytics` (4).
3. **Fix latente hallado por los tests:** `addItem` usaba `sanitizeStoreContext` genérico y el `id` del producto colisionaba como `storeId`, volviendo inalcanzable `MISSING_STORE_CONTEXT`. Nuevo `sanitizeProductStoreContext` estricto (solo `storeId/slug/name` explícitos); `replaceStoreContext` conserva fallback para objetos tienda. Sin impacto en producción (los callers siempre pasan `storeId`).
4. **QUIRK documentado (no cambiado):** `stock: 0` se normaliza a “sin límite” igual que `null`. Test lo fija como comportamiento actual; regla de agotado pendiente antes del backend.
5. **A2 multi-tab:** `src/lib/storageSync.ts` (`storage` event → `rehydrate`, guarda HMR, no-op SSR) cableado en `cartStore` y `orderStore`.
6. **A2 telemetría:** `src/lib/analytics.ts` (`track('cart_expired', {reason})` en `merge`, dev-only debug, no-op prod).

### Verificación
- `pnpm test` 47/47, `pnpm type-check` 0 errores, `pnpm build` ok.
- `pnpm lint` falla a nivel entorno (pre-existente, no de Fase A): `eslint-config-next@15.2.2` no soporta TS 7.0.

### Archivos impactados
- `vitest.config.mts`, `package.json`, `src/test/setup.ts` (nuevos)
- `src/store/__tests__/{cartStore,orderStore,authStore,storesStore}.test.ts` (nuevos)
- `src/lib/__tests__/{storageSync,analytics}.test.ts` (nuevos)
- `src/lib/analytics.ts`, `src/lib/storageSync.ts` (nuevos)
- `src/store/cartStore.ts`, `src/store/orderStore.ts`
- `docs/TESTING.md`, `docs/ROADMAP.md`, `docs/FOLDER_STRUCTURE.md`, `docs/CHANGELOG.md`

## 2026-09-16 — Consolidación de pruebas en `docs/TESTING.md` y retiro de `TEST_LOGIN.md`

### Contexto
- La matriz de pruebas vivía dispersa entre `ROADMAP §7.6` y el legacy `TEST_LOGIN.md` (rutas `.js`, branding viejo).
- Se crea fuente única de testing con comandos `pnpm`, convenciones Vitest y cobertura para el código actual (auth, híbrido de tiendas, carrito, pedidos, ubicación, toasts, integración UI y QA Safari iOS/multi-tab).

### Cambios implementados
- Nuevo `docs/TESTING.md` (§1 comandos, §2 convenciones, §3 matriz unitaria, §4 integración, §5 QA manual, §6 legado migrado, §7 deuda).
- Eliminado `docs/TEST_LOGIN.md`; lo útil migrado (credenciales mock, `auth-storage`, debugging localStorage).
- `docs/ROADMAP.md`: §7.6 y Fases 8/9/9.6 ahora solo apuntan a `TESTING.md` por fase.
- `README.md`: punteros a `TESTING.md`.

### Archivos impactados
- `docs/TESTING.md` (nuevo)
- `docs/TEST_LOGIN.md` (eliminado)
- `docs/ROADMAP.md`
- `README.md`
- `docs/CHANGELOG.md`

## 2026-08-24 — Fix: label flotante con valores precargados por el navegador (login)

### Contexto
- Con credenciales guardadas, Chrome autocompleta los inputs del login antes de hidratar React; el estado controlado permanece vacío en la ventana inicial y el label nacía centrado sobrepuesto al valor. El submit no se ve afectado (React sincroniza al primer gesto), pero el estado inicial es visualmente incorrecto.

### Causa raíz y guardrail (anti-regresión)
- **Overrides de autofill viven FUERA de `@layer`.** Tailwind v4 usa cascade layers nativas: entre capas gana el orden de declaración (`utilities` > `base`) sin importar la especificidad; el CSS unlayered gana a todas las capas. La regla `input:-webkit-autofill:not(:focus) ~ label` estaba en `@layer base` y perdía contra `top-1/2`/`-translate-y-1/2`/`text-sm` aunque su selector fuera más específico. **Regla de proyecto: cualquier override que compita con utilidades de Tailwind (top, transform, font-size, color...) debe vivir unlayered en `globals.css`, nunca dentro de `@layer base`.**
- Selectores con cobertura webkit + estándar (`:-webkit-autofill` y `:autofill` para Firefox 86+), acotados con `:not(:placeholder-shown)`: Chrome retiene el pseudo-estado de autofill aunque el usuario vacíe el campo, así que sin esta guarda el label quedaría flotado sobre un input vacío. Eliminado el detector por animación (llegaba pre-hidratación y era código muerto).
- Nota estratégica pendiente: si aparece lógica gateada por `email !== ''` (submit deshabilitado, validación reactiva), sincronizar el estado React con `ref.current.value` en montaje; hoy no es necesario porque el envío ya funciona.

### Archivos impactados
- `src/app/globals.css`
- `docs/CHANGELOG.md`

### QA
- Carga fresca con autofill sin interacción → label flotado desde el inicio
- Focus en campo autocompletado → label se mantiene con acento (cian/magenta)
- Vaciar campo y blur → label regresa al centro

## 2026-08-24 — Rediseño del Login: Formulario "Ignición" acoplado al campo magnético

### Contexto
- Transformación visual completa del formulario de login bajo el concepto "Ignición" (el login como arranque de motor): el formulario y el fondo magnético funcionan como un solo instrumento, con coreografía bidireccional formulario↔campo.

### Cambios implementados
1. **Puente form↔campo (`AuthFieldContext.tsx`, nuevo):**
   - Context client que expone `MagneticFieldApi` vía hook `useAuthField()`; `MagneticBackground` provee el valor cuando el motor está activo. Degradación graceful a null (reduced-motion / fallback estático).
2. **Tipografía de sistema:** se añade **Chakra Petch** (display técnico cyberpunk) vía `next/font` en el root layout, mapeada a la utilidad `font-display` en `globals.css`. Inter permanece para cuerpo.
3. **`LoginForm.tsx` refactorizado:**
   - Marca nueva: monograma SVG pin+rayo que se dibuja al cargar (pathLength animado) + wordmark REPU con tracking animado.
   - Campos de línea (sin caja) con label flotante controlado por React y barrido de energía cian/magenta al enfocar.
   - CTA "switch de ignición": borde energizado, barra indeterminada `.animate-ignition` durante carga, línea de éxito animada, estados "Verificando…/Acceso concedido".
   - Coreografía con el campo: focus→`setMood(email|password)`, cada tecla→`pulse()` desde la posición del input, blur→idle, error→turbulencia roja, éxito→onda de alineación + navegación diferida 900ms.
   - Error con shake accesible (`role="alert"`, AnimatePresence), indicador de Caps Lock (keydown `getModifierState`), chips de acceso demo.
4. **Card refinada (`AuthBackground.tsx`):** vidrio más preciso (`bg-[#10162b]/55 backdrop-blur-xl border-white/10 rounded-2xl`) + línea de energía superior en gradiente cian.
5. **Accesibilidad:** labels asociados, `aria-label` en toggles, focus-visible ring en CTA, respeto a reduced-motion para la barra de ignición, contraste verificado sobre el vidrio.

### Archivos impactados
- `src/components/auth/AuthFieldContext.tsx` (nuevo)
- `src/components/auth/LoginForm.tsx` (refactor completo)
- `src/components/auth/MagneticBackground.tsx` (provee contexto)
- `src/components/auth/AuthBackground.tsx`
- `src/app/layout.tsx` (fuentes), `src/app/globals.css` (utilidades)
- `docs/CHANGELOG.md`

## 2026-08-24 — Fondo de Login Interactivo: Campo Magnético de Limaduras (`MagneticBackground`)

### Contexto
- Rediseño del fondo del login para maximizar impacto visual en usuarios jóvenes con un concepto propio y no trillado: un campo magnético de ~2000 limaduras de hierro que se orientan en tiempo real alrededor de un dipolo invisible que sigue al puntero/dedo. Reemplaza al prototipo de simulación de fluidos WebGL (mismo día, nunca liberado) por ser una técnica reconocible como demo genérico; el nuevo concepto se acopla semánticamente a un formulario "vivo".

### Cambios implementados
1. **Nuevo motor `src/components/auth/MagneticBackground.tsx` (Canvas 2D, sin dependencias):**
   - Rejilla orgánica de limaduras con física de muelle angular amortiguado (inercia y retraso natural); dipolo con seguimiento suave del puntero y deriva ambiental tipo Lissajous cuando no hay interacción.
   - Vórtice en el núcleo cercano al dipolo + oscilación ambiental + estrellas tenues titilantes sobre gradiente espacial profundo.
   - Inversión de polaridad por toque sobre el fondo vacío, propagada en **cascada radial** (cada limadura voltea cuando el frente de onda la alcanza según su distancia).
   - Pulso de onda expansiva con patada angular y boost de brillo al paso del frente.
2. **API semántica para el formulario (`MagneticFieldApi`):** `setMood(idle|email|password|error|loading|success)`, `pulse(x, y)` y `flipPolarity()`. Estados transitorios (error/success) auto-retornan a idle. El acento de color transiciona suavemente entre estados (cian/magenta/púrpura/rojo).
3. **Rendimiento (Heurística A):**
   - Batching de trazado por 4 cubos de tensión (4 strokes por frame para ~2000 líneas); halo extra solo para el cubo más caliente.
   - Render pausado con `visibilitychange`, clamp de `dt`, DPR con cap 2x, rejilla adaptativa táctil/desktop.
4. **Fallbacks y accesibilidad:** `prefers-reduced-motion` → fondo estático; Canvas 2D no disponible → fallback graceful; limpieza estricta de listeners/RAF sin operaciones destructivas de contexto (compatible con remontaje de StrictMode).
5. **Adaptación de `AuthBackground.tsx`:** nuevas props opcionales `overlay` y `showEffects` (retrocompatibles).
6. **Integración:** `(auth)/layout.tsx` monta `MagneticBackground`; card glassmorphism y formulario actual intactos — la conexión form→campo queda lista vía prop `onApi`.

### Archivos impactados
- `src/components/auth/MagneticBackground.tsx` (nuevo)
- `src/components/auth/AuthBackground.tsx`
- `src/app/(auth)/layout.tsx`
- `docs/CHANGELOG.md`
- `src/components/auth/FluidBackground.tsx` (eliminado; prototipo sustituido)

## 2026-08-23 — Soporte Multi-Pedido Concurrente y Panel Lateral `ActiveOrdersDrawer`

### Contexto
- Rediseño arquitectónico de la gestión de pedidos para soportar múltiples órdenes activas concurrentes (ej. compra simultánea en tienda de baterías y tienda de llantas), eliminando el puntero singleton `activeOrderId` y dotando a la interfaz de un panel de navegación lateral interactivo.

### Cambios implementados
1. **Refactorización de `orderStore.ts` (Enfoque B Puro):**
   - Eliminación del puntero `activeOrderId` como fuente de desincronización; las órdenes activas se derivan reactivamente del array de sesión `orders`.
   - Implementación de selectores puros memoizados con `useShallow` de `zustand/react/shallow` (`useActiveOrders`, `useCompletedOrders`), garantizando estabilidad referencial en `getSnapshot` de React 19 y previniendo bucles de re-render.
   - `useActiveOrdersCount()` para suscripción atómica del Header sin re-renders por cambios en coordenadas o detalles.
    - `getOrderById(id)`: Consulta unitaria indexada (acción del store, vía `useOrderStore.getState().getOrderById`).
2. **Creación del Panel Lateral `ActiveOrdersDrawer.tsx`:**
   - Componente drawer Cyberpunk/Dark Neón con Framer Motion.
   - Optimización de ciclo de vida: listener de tecla `Escape` con guarda `if (!isOpen) return undefined` para no registrar listeners globales ociosos en `window` cuando el drawer está cerrado.
   - Sincronización controlada de pestaña activa (*En Curso* e *Historial*).
   - Tarjetas interactivas con radar neón, ETA, resumen de autopartes y navegación rápida.
3. **Punto de Entrada en `AppHeader.tsx`:**
   - Botón *"Pedidos en curso"* con badge dinámico según la cantidad de pedidos activos (`count > 0`).
   - Al pulsar, despliega `ActiveOrdersDrawer` para que el usuario seleccione qué orden inspeccionar sin recargar la página.

### Archivos impactados
- `src/store/orderStore.ts`
- `src/components/tracking/ActiveOrdersDrawer.tsx`
- `src/components/layout/AppHeader.tsx`
- `docs/ROADMAP.md`
- `docs/CHANGELOG.md`

## 2026-08-21 — Blindaje de Ciclo de Vida, Resiliencia de Geolocalización y Optimización de Stores

### Contexto
- Auditoría profunda de ciclo de vida de componentes, gestión de recursos de hardware en dispositivos móviles (GPS) y optimización de renderizado en React 19 / Framer Motion / Zustand.

### Cambios implementados
1. **Resiliencia de Geolocalización y Control de Batería (`src/store/locationStore.ts`):**
   - **Apagado selectivo de hardware:** Ante denegación explícita de permisos (`PERMISSION_DENIED` - Código 1), se cancela de inmediato la escucha con `navigator.geolocation.clearWatch(watchId)` y se libera el identificador para evitar drenado de batería en segundo plano.
   - **Reconexión automática en zonas de sombra (sótanos/túneles):** Ante errores de señal (`POSITION_UNAVAILABLE` o `TIMEOUT`), se preservan las últimas coordenadas válidas y el sensor permanece en escucha pasiva, reactualizando automáticamente el mapa en cuanto el dispositivo recupera satélites al salir al exterior.
   - **Guarda Anti Re-renders:** Filtrado de eventos repetitivos para que Zustand no emita actualizaciones cada 10s mientras el usuario permanezca sin cobertura.
   - **Desbloqueo de reintentos:** Si el usuario reactiva permisos en el candado 🔒 de la barra de direcciones, el botón *"Mi Ubicación"* permite rearmar el rastreo sin bloqueos por estados residuales.
2. **Higiene de Stores y Capacidad Visual (`src/store/orderStore.ts` & `src/store/toastStore.ts`):**
   - Límite de retención en memoria para el historial de órdenes en modo prototipo (`.slice(0, 20)`), garantizando un consumo mínimo de almacenamiento.
   - Cota máxima de 4 notificaciones simultáneas en pantalla (`.slice(-4)`) en `toastStore` con auto-evicción para no saturar la interfaz.
3. **Corrección de Ciclo de Vida de Animaciones en Framer Motion:**
   - `StoreConflictDialog.tsx`: Estructuración con `<AnimatePresence>` envolviendo la condición de visibilidad para permitir la ejecución limpia de la animación de salida (`exit={{ opacity: 0 }}`).
   - `ProductModal.tsx`: Eliminado el uso de `<React.Fragment>` como hijo directo de `<AnimatePresence>`, asignando `motion.div` con `key` explícitas para un desvanecimiento suave al cerrar.
   - `OrderRatingModal.tsx`: Contenedor raíz adaptado a `motion.div` para transiciones fluidas al enviar calificación o pulsar omitir.
4. **Limpieza de Recursos en Controles del Mapa (`src/components/map/controls/ZoomControl.tsx`):**
   - Implementado hook de limpieza en `useEffect` que cancela temporizadores de hover (`hideTimeoutRef`) y elimina listeners globales de arrastre (`mousemove`, `mouseup`, `touchmove`, `touchend`) en caso de desmontaje durante la interacción.
5. **Punto de Re-ingreso al Seguimiento desde Header (`src/components/layout/AppHeader.tsx`):**
   - Botón discreto *"Pedido en curso"* con ícono de motocicleta y pulso reactivo junto al carrito de compras, permitiendo volver a la pantalla `/order/[id]` en cualquier momento manteniendo el mapa principal despejado.

### Archivos impactados
- `src/store/locationStore.ts`
- `src/store/orderStore.ts`
- `src/store/toastStore.ts`
- `src/components/stores/StoreConflictDialog.tsx`
- `src/components/stores/ProductModal.tsx`
- `src/components/tracking/OrderRatingModal.tsx`
- `src/components/map/controls/ZoomControl.tsx`
- `src/components/layout/AppHeader.tsx`
- `docs/ROADMAP.md`
- `docs/CHANGELOG.md`

## 2026-08-19 — Implementación de Fase 9: Tracking en Tiempo Real y Post-Venta (`/order/[id]`)

### Contexto
- Implementación completa de la experiencia de seguimiento en tiempo real y post-venta para la cadena logística de autopartes y repuestos automotrices (Fase 9).

### Cambios implementados
1. **Modelos de Dominio y Tipos (`src/types/order.ts`):**
   - Extensión de `Order` y `CreateOrderPayload` con `storeCoordinates`, `driverCoordinates` y `OrderRating`.
   - Definición de la interfaz `OrderRating` con evaluación independiente de tienda y repartidor (1 a 5 estrellas) y comentarios.
2. **Store de Pedidos (`src/store/orderStore.ts`):**
   - Añadidas acciones `rateOrder` y `updateDriverCoordinates`.
   - Inicialización automática de coordenadas de origen (tienda) y destino (cliente) para un renderizado inmediato y fluido del mapa.
3. **Componentes Modulares de Tracking (`src/components/tracking/`):**
   - `OrderTrackingHeader.tsx`: Cabecera con ID de pedido con copiado rápido, badge de estado reactivo con pulsación neón y tiempo estimado (ETA).
   - `OrderTrackingMap.tsx`: Instancia de Mapbox GL JS (`dark-v11`) con trazado de ruta neón cian/azul, marcadores interactivos para tienda (origen), cliente (destino) y repartidor (moto) con interpolación de desplazamiento y controles flotantes.
   - `OrderTimeline.tsx`: Línea de tiempo interactiva adaptada al ciclo de vida de repuestos (`CREADO` $\rightarrow$ `PREPARANDO` $\rightarrow$ `RECOGIDO` $\rightarrow$ `EN_CAMINO` $\rightarrow$ `ENTREGADO`) con barra de progreso animada (Framer Motion) y simulador rápido de estados.
   - `DriverCard.tsx`: Tarjeta de conductor con nombre, avatar, placa y modelo de la motocicleta, calificación y accesos rápidos para llamada y chat.
   - `OrderDetailsAccordion.tsx`: Acordeón colapsable con desglose completo de piezas compradas, tienda de autopartes, dirección y desglose financiero.
   - `OrderRatingModal.tsx`: Modal post-venta que se despliega automáticamente al pasar a `ENTREGADO` para calificar tienda y domiciliario.
4. **Página Dinámica de Seguimiento (`src/app/(main)/order/[id]/page.tsx`):**
   - Captura del `orderId` con `useParams()`, orquestación de mapa, timeline y cards con layout responsivo optimizado para móvil y desktop.
5. **Conexión de Checkout:**
   - Botón *"Seguir Pedido"* en `checkout/page.tsx` conectado directamente a `/order/[id]`.

### Archivos impactados
- `src/types/order.ts`
- `src/store/orderStore.ts`
- `src/components/tracking/OrderTrackingHeader.tsx`
- `src/components/tracking/OrderTrackingMap.tsx`
- `src/components/tracking/OrderTimeline.tsx`
- `src/components/tracking/DriverCard.tsx`
- `src/components/tracking/OrderDetailsAccordion.tsx`
- `src/components/tracking/OrderRatingModal.tsx`
- `src/app/(main)/order/[id]/page.tsx`
- `src/app/(main)/checkout/page.tsx`
- `docs/ROADMAP.md`
- `docs/CHANGELOG.md`

## 2026-08-19 — Acceso Global al Carrito desde el AppHeader (`AppHeader.tsx`)

### Contexto
- Se habilitó el punto de acceso directo al carrito persistente desde la barra superior de navegación (`AppHeader.tsx`) en todas las vistas protegidas, incluyendo la vista principal del mapa (`/`).

### Cambios implementados
1. **Botón de Carrito con Contador Reactivo en `AppHeader.tsx`:**
   - Icono `ShoppingCart` con badge animado que muestra `itemCount` en tiempo real desde `useCartSummary()`.
   - Visualización opcional del subtotal formateado en COP en pantallas medianas y grandes (`md:`).
   - Estilo cyberpunk con halo cian y compatibilidad con `useCartHasHydrated()` para evitar parpadeos durante la rehidratación.
2. **Montaje e Integración del `CartDrawer.tsx` Global y Rediseño Visual:**
   - Al pulsar el botón del carrito desde el Header se despliega el `CartDrawer`.
   - **Reemplazo de placeholders por `ProductIcon`**: todos los ítems del carrito ahora renderizan el ícono holográfico animado `ProductIcon` con brillo cian, eliminando placeholders rotos.
   - **Optimización de distribución de espacio**: tarjeta con jerarquía clara (título y botón de eliminación en fila superior, controles de cantidad táctiles y subtotal destacado en fila inferior).
   - **Cabecera y Footer mejorados**: indicador de número de ítems, tienda con ícono, desglose de subtotal y CTA con gradiente y flecha `ArrowRight`.
   - **Estado vacío enriquecido**: ilustración holográfica y botón para explorar tiendas.
3. **Actualización de Documentación:**
   - Registro en `docs/ROADMAP.md` y `docs/CHANGELOG.md`.

### Archivos impactados
- `src/components/layout/AppHeader.tsx`
- `src/components/stores/CartDrawer.tsx`
- `src/components/checkout/OrderSummaryCard.tsx`
- `docs/ROADMAP.md`
- `docs/CHANGELOG.md`

## 2026-08-18 — Implementación de Fase 8: Checkout y Simulación de Pedido

### Contexto
- Implementación completa del flujo de compra y cierre de ciclo de pedido (Fase 8).
- Conexión del `CartDrawer` con la nueva vista `/checkout`, captura inteligente de dirección de entrega, selección de métodos de pago y persistencia de pedidos.

### Cambios implementados
1. **Modelos de Dominio y Tipos (`src/types/order.ts`):**
   - Definición de interfaces para `Order`, `PaymentMethod` (efectivo, datáfono, Nequi, Wompi), `DeliveryAddress`, `OrderBreakdown`, `OrderStatus` e `historialEstados`.
2. **Store de Pedidos Persistente (`src/store/orderStore.ts`):**
   - Implementación de Zustand + `persist` en `order-storage` con acciones `createOrder`, `getOrderById`, `cancelOrder` y actualización de estados.
3. **Componentes Modulares de Checkout (`src/components/checkout/`):**
   - `CheckoutHeader.tsx`: Cabecera con navegación de retorno y sello de compra segura.
   - `DeliveryAddressCard.tsx`: Formulario de dirección con sugerencia de geolocalización automática por GPS desde `locationStore`, notas para el repartidor y edición flexible.
   - `PaymentMethodSelector.tsx`: Selector interactivo de medios de pago con diseño neón/cyberpunk (Efectivo al recibir, Datáfono, Transferencia QR Nequi/Bancolombia, Wompi en línea).
   - `OrderSummaryCard.tsx`: Resumen detallado de productos con desglose financiero transparente (Subtotal, Costo de domicilio de la tienda, Tarifa de servicio, Total a pagar) y botón de confirmación.
4. **Página Principal de Checkout (`src/app/(main)/checkout/page.tsx`):**
   - Protección de ruta ante carrito vacío con redirección a `/`.
   - Flujo de creación de orden con vaciado del carrito (`clearCart`), feedback por toasts y pantalla de confirmación exitosa con número de pedido e instrucciones.
5. **Conexión de Flujo en Catálogo (`src/components/stores/StoreView.tsx`):**
   - El botón *"Continuar a checkout"* del `CartDrawer` ahora redirige directamente a `/checkout`.

### Archivos impactados
- `src/types/order.ts`
- `src/types/index.ts`
- `src/store/orderStore.ts`
- `src/components/checkout/CheckoutHeader.tsx`
- `src/components/checkout/DeliveryAddressCard.tsx`
- `src/components/checkout/PaymentMethodSelector.tsx`
- `src/components/checkout/OrderSummaryCard.tsx`
- `src/app/(main)/checkout/page.tsx`
- `src/components/stores/StoreView.tsx`
- `docs/ROADMAP.md`
- `docs/CHANGELOG.md`

## 2026-08-18 — Correcciones Post-Migración TypeScript y Flujo de Ubicación No Bloqueante

### Contexto
- Tras la migración completa a TypeScript, se identificaron errores en el ciclo de hidratación SSR, pérdida de sesión en recarga y desconexión en el renderizado de tiendas en Mapbox.
- Además, el modal de solicitud de permisos de geolocalización bloqueaba permanentemente el mapa en caso de denegación o en dispositivos corporativos.

### Cambios implementados
1. **Resolución de Hydration Mismatch en SSR (`AuthBackground.tsx`):**
   - Se reemplazó la generación aleatoria en tiempo de render por una configuración estática determinista de partículas con soporte táctil (`touchstart`, `touchmove`, `touchend`) y de cursor.
2. **Persistencia de sesión y rehidratación asíncrona (`authStore.ts`, `MainLayoutShell.tsx`, `LoginForm.tsx`):**
   - Se añadió `hasHydrated` y `onRehydrateStorage` en `authStore` para evitar falsos negativos en el AuthGuard.
   - `MainLayoutShell` espera a que termine la rehidratación antes de redirigir a `/login`.
   - `LoginForm` redirige automáticamente a `/` si el usuario ya cuenta con sesión activa.
3. **Flujo de Ubicación Minimizable y No Bloqueante (`LocationPermissionModal.tsx`, `MapContainer.tsx`):**
   - Se añadieron controles de minimización (`X` y botón *"Navegar con ubicación por defecto"*).
   - Se implementó una cápsula flotante persistente en la parte superior del mapa `[ 📍 Permitir ubicación ]` para reactivación inmediata del GPS con 1 solo toque.
   - La navegación en el mapa por defecto y la carga de tiendas se mantienen 100% interactivas.
4. **Restauración de Marcadores Mapbox y Filtrado Híbrido (`StoresLayer.tsx`, `storesStore.ts`, `MapContainer.tsx`):**
   - `StoresLayer.tsx` ahora crea e inserta correctamente las instancias `mapboxgl.Marker` usando `createRoot` para los componentes `StoreMarker`.
   - Se restauró la arquitectura de `masterStores` y `applyFilters` en `storesStore.ts` para filtrado en memoria sin peticiones de red adicionales.
   - `MapContainer.tsx` pasa la referencia `map={map}` y sincroniza eventos `moveend` con umbral de 120m y debounce de 600ms.

### Archivos impactados
- `src/components/auth/AuthBackground.tsx`
- `src/types/auth.ts`
- `src/store/authStore.ts`
- `src/components/layout/MainLayoutShell.tsx`
- `src/components/auth/LoginForm.tsx`
- `src/components/map/LocationPermissionModal.tsx`
- `src/components/map/MapContainer.tsx`
- `src/store/storesStore.ts`
- `src/components/map/layers/StoresLayer.tsx`
- `docs/AI_GUIDELINES.md`
- `docs/APP_FLOW.md`
- `docs/CHANGELOG.md`

## 2026-08-18 — Estrategia de transición Supabase → Spring Boot + regla de abstracción (`b29e5d6`)

### Contexto
- El backend pasará de Supabase a Spring Boot; el front debe sobrevivir al cambio sin reescribir la UI.
- Se fija la regla de oro: el frontend solo consume abstracciones (`src/services/`, stores Zustand); ningún componente habla con el backend directamente.

### Cambios implementados
- `docs/ROADMAP.md`: sección de estrategia de transición por etapas.
- `docs/AI_GUIDELINES.md`: regla de abstracción para futuros cambios.

### Archivos impactados
- `docs/ROADMAP.md`
- `docs/AI_GUIDELINES.md`

## 2026-08-17 — Migración total a TypeScript con tipado estricto, Fase 7.7 (`f6172f6`)

### Contexto
- Decenas de archivos `.js` bajo `src/` impedían un `type-check` estricto y contradecían la documentación.

### Cambios implementados
1. Migración completa `.js` → `.tsx`/`.ts` (páginas, layouts, componentes, stores, lib, data).
2. Eliminado `jsconfig.json`; tipado estricto vigente.
3. Nuevos `src/app/error.tsx`, `src/app/global-error.tsx`, `src/app/not-found.tsx`.

### Archivos impactados
- `src/**/*` (`.js` → `.tsx`/`.ts`)
- `jsconfig.json` (eliminado)
- `src/app/error.tsx`, `src/app/global-error.tsx`, `src/app/not-found.tsx` (nuevos)

## 2026-08-17 — Unificación pnpm + consolidación docs + plan Fase 7.7 (`70079af`)

### Contexto
- Tooling mixto npm/pnpm y documentación dispersa; la migración TS necesitaba plan previo.

### Cambios implementados
1. `pnpm` como gestor único (`pnpm-lock.yaml`, `pnpm-workspace.yaml`; `package.json` actualizado).
2. Consolidación de `docs/` (`AI_GUIDELINES.md`, `PROJECT_GUIDE.md`, `ROADMAP.md`, `CONTEXT.md`) y `README.md`.
3. Plan de la Fase 7.7 de TypeScript registrado en el roadmap.

### Archivos impactados
- `package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`
- `docs/AI_GUIDELINES.md`, `docs/PROJECT_GUIDE.md`, `docs/ROADMAP.md`, `docs/CONTEXT.md`
- `README.md`

> **Nota histórica:** las entradas del 2026-04-07 hacia atrás listan rutas `.js` porque son pre-migración Fase 7.7 (`f6172f6`); el código actual es `.tsx`/`.ts` (cero `.js` bajo `src/`).

## 2026-04-07 — Iconografía de producto en lugar de fotos temporales

### Contexto
- La UI del catálogo y del carrito no tendrá fotos reales de producto por ahora.
- El placeholder visual anterior seguía sugiriendo una imagen faltante cuando en realidad el producto debe representarse mediante iconografía.

### Cambios implementados
- Se reemplazó el enfoque de placeholder de imagen por un componente reutilizable `ProductIcon`.
- `ProductCard`, `ProductModal` y `CartDrawer` ahora representan el producto con un SVG animado consistente.
- Se documentó que las fotos reales de producto quedan planeadas para una fase posterior.

### Archivos impactados
- `src/components/stores/ProductIcon.js`
- `src/components/stores/ProductCard.js`
- `src/components/stores/ProductModal.js`
- `src/components/stores/CartDrawer.js`
- `README.md`
- `docs/CONTEXT.md`
- `docs/FOLDER_STRUCTURE.md`
- `docs/ROADMAP.md`
- `docs/CHANGELOG.md`

## 2026-04-06 — Drawer pre-checkout del carrito (Fase 7.4)

### Contexto
- Tras cerrar la Fase 7.3, el carrito ya era la fuente única de verdad del catálogo, pero todavía faltaba una vista editable previa al checkout.
- El roadmap pedía listado de items, controles de cantidad, eliminación, subtotal y CTA, además de estados de vacío/carga/error y accesibilidad mínima.

### Cambios implementados
- Se añadió `src/components/stores/CartDrawer.js` como drawer reactivo del carrito.
- El drawer consume `items`, `subtotal`, `storeName` y `hasHydrated` desde `cartStore`.
- Se conectó `CartButton` para abrir el drawer en lugar del placeholder previo.
- Cada item del drawer permite:
  - aumentar/disminuir cantidad
  - eliminar con botón explícito
  - eliminar con gesto swipe-left en móvil usando Framer Motion
- La lista usa `AnimatePresence` para colapsar visualmente los items al eliminarlos.
- El subtotal ahora se actualiza con transición numérica suave.
- Se añadió estado de error de sincronización local dentro del drawer para fallos de `updateQuantity` o `removeItem`.

### Estado posterior al cambio
- El usuario ya puede revisar y editar el carrito antes del checkout sin salir de la página de tienda.
- La siguiente etapa natural es conectar el CTA del drawer a un flujo real de checkout (Fase 8).

### Archivos impactados
- `src/app/(main)/store/[slug]/page.js`
- `src/components/stores/CartButton.js`
- `src/components/stores/CartDrawer.js`
- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/CHANGELOG.md`
- `docs/CONTEXT.md`
- `docs/FOLDER_STRUCTURE.md`
- `docs/ROADMAP.md`

## 2026-04-03 — Integración UI del carrito persistente (Fase 7.3)

### Contexto
- La base del carrito persistente ya existía en `cartStore`, pero la página de tienda seguía usando un carrito local temporal.
- Faltaba cerrar la fuente única de verdad del catálogo y conectar el feedback de UX para reglas del carrito y expiración por TTL.

### Cambios implementados
- Se eliminó el estado local del carrito en `src/app/(main)/store/[slug]/page.js`.
- La página de tienda ahora enriquece los productos con contexto de tienda y delega las mutaciones a `cartStore`.
- `ProductModal` y el agregado rápido del catálogo ya operan sobre resultados estructurados del store global.
- `CartButton` pasó a consumir `itemCount` y `subtotal` desde selectores reactivos del carrito.
- Se añadió `src/store/toastStore.js` y `src/components/ui/ToastViewport.js` para feedback no bloqueante del carrito.
- Se conectó `cartNotice` al `layout` protegido para mostrar automáticamente el aviso de expiración tras la rehidratación.
- Se añadió `StoreConflictDialog` para confirmar explícitamente el vaciado del carrito cuando el usuario cambia de tienda.

### Estado posterior al cambio
- La UI principal del catálogo ya usa `cartStore` como fuente única de verdad.
- El usuario recibe feedback visible para agregado, actualización, clamp de cantidad, expiración del carrito y conflicto multi-tienda.
- La siguiente etapa natural es la vista editable/drawer del carrito (Fase 7.4).

### Archivos impactados
- `src/app/(main)/layout.js`
- `src/app/(main)/store/[slug]/page.js`
- `src/components/stores/CartButton.js`
- `src/components/stores/ProductModal.js`
- `src/components/stores/StoreConflictDialog.js`
- `src/components/ui/ToastViewport.js`
- `src/store/toastStore.js`
- `README.md`
- `docs/CONTEXT.md`
- `docs/FOLDER_STRUCTURE.md`
- `docs/ROADMAP.md`

## 2026-03-09 — Base del carrito persistente (Fase 7.1)

### Contexto
- Se cerró la etapa de prueba visual donde el carrito vivía solo como estado local temporal en la página de tienda.
- El proyecto necesitaba pasar a una implementación real y persistente, alineada con la Fase 7.1 del roadmap.

### Cambios implementados
- Se creó `src/store/cartStore.js` como store global de carrito con Zustand.
- Se añadió persistencia en `localStorage` con middleware `persist`.
- Se integró `immer` para mutaciones seguras y legibles sobre estructuras anidadas.
- Se implementó contexto de tienda único para bloquear mezcla de tiendas por defecto.
- Se agregaron derivados persistidos del carrito (`itemCount`, `subtotal`) y metadatos (`lastUpdatedAt`, `version`).
- Se migró el patrón de lectura a selectores/hooks reactivos en lugar de getters imperativos dentro del store.

### Hardening del estado
- Se añadió saneo de shape y migración defensiva del estado rehidratado.
- Se implementó expiración automática de carrito por TTL de 24 horas para evitar carritos “zombie”.
- Se añadió `cartNotice` para que la UI pueda avisar al usuario cuando el carrito expire automáticamente.
- Se añadió `hasHydrated` para controlar en la UI cuándo finaliza la rehidratación del store.

### Estado posterior al cambio
- La base del carrito persistente ya existe y está documentada.
- Aún falta conectar la UI de catálogo (`ProductModal`, `CartButton` y página de tienda) al `cartStore` como fuente única de verdad.
- También queda pendiente mostrar automáticamente el aviso de expiración al volver a abrir la app.

### Archivos impactados
- `src/store/cartStore.js`
- `package.json`
- `package-lock.json`
- `docs/ROADMAP.md`
- `docs/CONTEXT.md`
- `docs/FOLDER_STRUCTURE.md`

## 2026-03-06 — Fix definitivo Safari iOS (CTA "Ver carrito")

### Contexto
- Se reabrió una regresión en móvil iOS Safari: al mostrar el botón flotante de carrito aparecía un bloque/"footer" azul debajo del CTA.
- El problema era crítico en Safari por la barra inferior translúcida/dinámica y el comportamiento de capas con elementos `fixed` animados.

### Causa raíz
- Animar con `transform` el mismo nodo que estaba en `position: fixed` provocaba artefactos de composición en Safari iOS.
- Además, era necesario separar visualmente el bloque del CTA del padding de safe-area inferior.

### Cambios implementados
- `CartButton` refactorizado con patrón en dos capas:
	- contenedor externo estático `fixed` (posición + safe-area)
	- contenedor interno animado (solo transición visual)
- Safe-area inferior desacoplado del color del CTA.
- Soporte de viewport dinámico en la página de tienda con `min-h-screen` + `min-h-[100dvh]`.
- Fallback defensivo de safe-area para iOS legacy con `constant(...)` y `env(...)`.

### Limpieza y hardening
- Se validó que no quedaran workarounds globales que degradaran UX:
	- no se aplicó `overscroll-none` global
	- no se dejaron alturas forzadas en el carrito (ej. `h-[120px]`)
- Se removió un archivo accidental no relacionado (`.vscode/settings.json` en la raíz del workspace).

### Archivos impactados
- `src/components/stores/CartButton.js`
- `src/app/(main)/store/[slug]/page.js`
- `src/app/globals.css`
- `docs/CONTEXT.md`
- `docs/ROADMAP.md`

### Validación
- Confirmado por QA manual en dispositivo real: estable en Safari iOS (incluyendo iOS 26.3), sin bloque azul inferior.
- Comportamiento de desktop preservado.

### Guardrails (anti-regresión)
- No animar con `transform` el mismo nodo que tenga `position: fixed` para CTAs inferiores en iOS Safari.
- Mantener separado el padding de safe-area del bloque visual del botón.
- Evitar hacks globales de scroll para resolver problemas locales de composición.
