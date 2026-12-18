# automobile-B — Arquitectura del modelo, presupuestos y entrega web

**Fase 0.5.6-C · 17 de diciembre de 2026 · Propuesta pendiente de aprobación.**
Este documento decide (como propuesta) cómo llega el automóvil B a la web
antes de modelarlo. **Ninguna cifra de este documento es una medición.**
Los presupuestos se validan en 0.5.6-D (arcilla), 0.5.6-F (encuadres) y
0.5.6-G (pesos, memoria y fps reales).

Documentos relacionados:

- Brief, dimensiones, anclaje y puntos de referencia: [AUTOMOBILE-B-DESIGN.md](./AUTOMOBILE-B-DESIGN.md).
- Plan de la landing: [PLAN-REDISEÑO_LANDING.md](../../../../docs/PLAN-REDISEÑO_LANDING.md). Tecnologías en §11, rendimiento en §13 y etapa 0.5.6 en §14.
- Cámaras: [automobile-B-cameras.json](../blueprints/automobile-B-cameras.json).

---

## 1. Opciones de entrega

| Opción | Descripción |
|---|---|
| **A** | **Prerenders por capas.** Cycles produce imágenes AVIF/WebP por capa (carro apagado, luces, sombras, reflejos, máscaras). El navegador las superpone con CSS (opacidad y modos de mezcla) dentro del teatro sticky actual. |
| **B** | **GLB en tiempo real.** Modelo glTF binario dibujado con WebGL y una librería (Three.js o similar), con luces y materiales en el navegador. |
| **C** | **Híbrido.** Prerenders por capas para 01 y 07, que son planos fijos con acontecimientos de luz. El mismo `.blend` maestro es la fuente única de todo lo demás. Para 02 (inicio del ascenso) se usa un movimiento resuelto con prerenders y, solo si se aprueba y se mide, un GLB ligero en el nivel avanzado. |

### 1.1. Comparación

La valoración es cualitativa: más estrellas, mejor. Las cifras son órdenes
de magnitud por confirmar en 0.5.6-G.

| Criterio | A · Prerenders | B · GLB en tiempo real | C · Híbrido |
|---|---|---|---|
| Fidelidad visual | ★★★ Cycles con trazado de rayos, reflejos y luz física | ★★ Depende del mapa de entorno; sin trazado de rayos, la pintura oscura pierde riqueza | ★★★ en 01 y 07; ★★ en el tramo GLB opcional |
| Movimiento de cámara | ★ Solo parallax y recortes; un vuelo exige secuencias pesadas | ★★★ Libre | ★★ Libre solo donde se aprueba el GLB; en el resto, parallax |
| Transferencia por escena | 400–740 KB en móvil (§9) | Librería ≈ 130–180 KB gz + GLB ≈ 70–300 KB + entorno ≈ 100–200 KB, más texturas | Como A en 01 y 07; el GLB se paga una vez, solo en el nivel avanzado |
| Coste de JS | Casi nulo: CSS y el controlador actual | Alto: librería, cargador, bucle de render y gestión de contexto | Nulo en los niveles esencial y estándar; alto solo en el avanzado |
| Decodificadores | Ninguno: AVIF y WebP nativos | Meshopt (≈ 5–10 KB) o Draco (cientos de KB sin comprimir); KTX2 exige un transcodificador WASM | Ninguno en 01 y 07; meshopt solo con GLB |
| Tiempo de decodificación | Decodificación de imágenes, que el navegador hace fuera del hilo principal | Parseo del GLB, subida a GPU, compilación de shaders y PMREM: picos en el hilo principal | Como A, salvo el tramo GLB |
| Memoria GPU | Una textura por capa compuesta (≈ 20–26 MiB por escena, §9.3) | Búferes (≈ 0,3–1,2 MiB) + texturas + entorno prefiltrado + destinos de render | Como A; GLB solo si está activo |
| RAM | Imágenes decodificadas (igual que la GPU) | Librería, escena y copias de búfer | Como A |
| Energía y calentamiento | Bajo: la composición CSS solo trabaja al cambiar | Alto: un bucle a 60 fps mantiene la GPU activa | Bajo; el GLB se pausa fuera de vista |
| Compatibilidad móvil | ★★★ Toda imagen moderna | ★★ WebGL2 casi universal, con pérdidas de contexto y GPU débiles | ★★★ |
| Tiempo de desarrollo | Medio: render, recorte y composición | Alto: escena, materiales PBR web, iluminación, rendimiento | Medio-alto, el tramo GLB es opcional |
| Mantenimiento | Cada cambio de diseño obliga a volver a renderizar | Cambios en vivo, pero con una librería que actualizar | Dos salidas desde una sola fuente |
| Accesibilidad | Imagen con `alt` y texto en HTML; con movimiento reducido basta un fotograma | `canvas` sin semántica; necesita alternativa | Como A; el GLB es decorativo y opcional |
| Recuperación ante fallos | Una imagen que no llega deja el fondo y el texto | Pérdida de contexto, shaders que fallan o memoria agotada | Si falla el GLB, se cae al prerender |
| Dependencia nueva | No | Sí: Three.js o similar, que la §11 no permite por defecto | Solo en el tramo opcional, con aprobación propia |

### 1.2. Recomendación: C, con condiciones

**Recomiendo C.** Coincide con la preferencia del propietario, pero la
defiendo por estas razones:

1. 01 y 07 son planos casi fijos. Su valor está en la luz: la luz diurna
   que intenta encender en 01 y el encendido completo en 07. Eso es
   justamente lo que Cycles hace mejor y lo que el tiempo real hace peor
   con pintura oscura de noche.
2. La parte de C que tiene costo (el GLB) queda **fuera del camino
   crítico**. No entra en la carga inicial, no es necesaria para entender
   la historia y puede no publicarse si no cumple el presupuesto.
3. Una sola fuente, el `.blend` maestro, produce prerenders y GLB. Así
   01, 02 y 07 muestran el mismo carro.

**Condiciones de la recomendación:**

- La Fase 1 integra solo prerenders (01). No se instala ninguna librería 3D.
- El tramo GLB de 02 se decide en la Fase 3, con medición real. Exige
  aprobar la dependencia, que la §11 no permite por defecto.
- Hasta entonces, 02 se resuelve con dos o tres fotogramas prerenderizados
  desde `cam_02_start` y su variante móvil, más parallax CSS. Eso es la
  opción A aplicada a 02, sin secuencias de vídeo.
- Si el GLB no cumple §9 en un móvil de gama media, se descarta sin
  afectar el resto de la etapa.

## 2. Jerarquía de objetos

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
│   ├── wheel_front_left_pivot     vacío en frontLeftWheelCenter (gira y dobla)
│   │   └── wheel_front_left       instancia de wheel_assembly
│   ├── wheel_front_right_pivot …  (lo mismo para las cuatro)
│   └── wheel_assembly             fuente: tire + rim + brake_disc (colección instanciada)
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

- `cameras`: `cam_01_desktop`, `cam_01_mobile`, `cam_02_start`, `cam_07_desktop`, `cam_07_mobile`.
- `environment`: suelo húmedo, iluminación y entorno.
- `render_helpers`: capturadores de sombra y planos de reflejo.

**Reglas.**

- **Pivotes de rueda.** Cada pivote es un vacío en el centro de rueda del
  JSON, con +X hacia afuera del carro. La rueda gira sobre su eje local.
  Las delanteras doblan sobre Z local del pivote.
- **Reutilización.** `wheel_assembly` se modela una vez y se instancia
  cuatro veces. Las ruedas derechas son la misma malla girada 180° sobre
  Z, no reflejada, para no invertir normales.
- **Luces separadas.** Cada luz es una malla emisiva con material propio,
  para animarla y renderizarla como capa independiente.
- **Escala aplicada** (1, 1, 1) y rotación aplicada en todas las mallas.
  Los orígenes quedan en el suelo, salvo los pivotes de rueda.

### 2.2. Exportación web (GLB, solo si se aprueba el tramo de 02)

```text
automobile_b
├── body          (body_shell + body_trim + espejos + detalles fusionados por material)
├── glass         (una malla, un material con alfa)
├── wheel_fl / wheel_fr / wheel_rl / wheel_rr   (nodos que comparten una malla)
├── lights        (una malla con primitivas por material emisivo)
├── interior      (bloque oscuro simplificado; vacío en LOD de distancia)
└── optical_anchor (nodo vacío; el GLB conserva su transformación)
```

Draw calls previstos para el carro en HQ:

| Elemento | Draw calls |
|---|---|
| Carrocería (pintura + plástico) | 2 |
| Cristal | 1 |
| Ruedas: neumático, rin grafito y rin mecanizado, instanciadas | 3 (12 sin instancias) |
| Luces: blanca, cian y roja | 3 |
| Interior | 1 |
| **Total** | **10 (19 sin instancias)** |

Presupuesto: **≤ 12 draw calls para el carro y ≤ 30 para toda la escena.**

## 3. Presupuesto de triángulos por nivel de detalle

Cuentas de triángulos tal como se dibujan, con las cuatro ruedas incluidas.
Son **propuestas**. Se miden en 0.5.6-D y 0.5.6-G.

| Componente | Maestro (Cycles) | HQ (web) | Móvil | Distancia |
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
| Triángulos únicos en búfer (ruedas instanciadas) | 220 000 | 26 500 | 11 400 | 3 370 |

Sumas comprobadas:

- Maestro: 120 000 + 32 000 + 48 000 + 30 000 + 8 000 + 8 000 + 24 000 + 10 000 = 280 000.
- HQ: 14 000 + 4 000 + 6 000 + 3 500 + 1 200 + 1 000 + 2 500 + 1 800 = 34 000.
- Móvil: 6 500 + 1 600 + 2 400 + 1 600 + 600 + 400 + 800 + 500 = 14 400.
- Distancia: 2 400 + 1 000 + 0 + 400 + 200 + 120 + 0 + 0 = 4 120.
- Triángulos únicos = total − 3 neumáticos − 3 rines (se guardan una vez y se dibujan cuatro).

**Uso de cada nivel con la opción C.**

- El **maestro** solo existe en Cycles: subdivisión en render, sin límite web.
- **HQ** es el GLB de escritorio del nivel avanzado.
- **Móvil** es el GLB del nivel avanzado en teléfonos.
- **Distancia** cubre el final del ascenso de 02, cuando el carro ocupa
  menos del 15 % del cuadro.
- Si no se aprueba el tramo GLB, solo se produce el maestro.

**Vértices y memoria de búfer (estimación).**

- **Vértices.** En la GPU, un vértice se duplica en cada costura de UV y
  en cada arista dura. Para una superficie suave con pocas costuras se
  estiman 0,6–0,8 vértices por triángulo único.
- **Atributos.** Posición, normal, UV y tangente:
  - Sin cuantizar: 48 bytes por vértice.
  - Con `KHR_mesh_quantization`: 20 bytes por vértice.
- **Índices.** 6 bytes por triángulo en `uint16`.

| Nivel | Vértices estimados | Búfer sin cuantizar | Búfer cuantizado |
|---|---|---|---|
| HQ | 15 900–21 200 | ≈ 0,92–1,18 MB | ≈ 0,48–0,58 MB |
| Móvil | 6 800–9 100 | ≈ 0,40–0,51 MB | ≈ 0,21–0,25 MB |
| Distancia | 2 000–2 700 | ≈ 0,12–0,15 MB | ≈ 0,06–0,07 MB |

**Transparencias.**

- Solo el cristal se mezcla con alfa. Es una malla de una cara, se ordena
  como un único objeto y no se superpone a sí misma.
- Las tapas de faro son opacas en el GLB: su efecto se resuelve con la
  emisión.
- No hay vegetación ni partículas con alfa en el carro.

## 4. Materiales

Valores iniciales para evaluar en arcilla y en 0.5.6-E.

- **Base Color:** valor sRGB y su equivalente lineal (que es lo que se escribe en Blender y en `baseColorFactor`).
- **Cycles:** Principled BSDF.
- **glTF:** `pbrMetallicRoughness`, con extensiones solo donde se justifican.

| Material | Base Color sRGB → lineal | Metallic | Roughness | Emission (color · fuerza) | Normal | Coat (peso · rugosidad) | Alpha | Transmission |
|---|---|---|---|---|---|---|---|---|
| `mat_body_graphite_blue` | `#1C2633` → (0,012, 0,019, 0,033) | 0,60 | 0,38 | — | Cycles: ruido de escama a escala 0,2 mm, fuerza 0,05. glTF: ninguno | 0,6 · 0,22 | 1 | 0 |
| `mat_glass_smoked` | `#0B0F14` → (0,003, 0,005, 0,007) | 0 | 0,04 | — | — | 0 | Cycles 1 · glTF 0,72 (BLEND) | Cycles 1,0 (IOR 1,5) · glTF 0 |
| `mat_tire_rubber` | `#141516` → (0,007, 0,007, 0,008) | 0 | 0,85 | — | Flanco (opcional): 512 px Cycles · 256 px glTF | 0 | 1 | 0 |
| `mat_rim_graphite` | `#2B3036` → (0,024, 0,030, 0,037) | 1,0 | 0,35 | — | — | 0 | 1 | 0 |
| `mat_rim_machined` | `#B4B9BF` → (0,456, 0,485, 0,521) | 1,0 | 0,22 | — | Cycles: anisotropía 0,5. glTF: ninguna | 0 | 1 | 0 |
| `mat_technical_plastic` | `#17191C` → (0,009, 0,010, 0,012) | 0 | 0,60 | — | Grano opcional de 256 px | 0 | 1 | 0 |
| `mat_interior_dark` | `#0E1012` → (0,004, 0,005, 0,006) | 0 | 0,70 | — | — | 0 | 1 | 0 |
| `mat_led_white` | `#E6EAEE` → (0,791, 0,823, 0,855) | 0 | 0,30 | `#EEF5FF` (0,855, 0,913, 1,0) · apagado 0, encendido 10–25 | — | 0 | 1 | 0 |
| `mat_emission_cyan` | `#0B2A33` → (0,003, 0,023, 0,033) | 0 | 0,30 | `#22D3EE` (0,016, 0,651, 0,855) · apagado 0, intento 1–3, encendido 8–15 | — | 0 | 1 | 0 |
| `mat_emission_red` | `#3A0A0C` → (0,042, 0,003, 0,004) | 0 | 0,35 | `#FF2B2B` (1,0, 0,024, 0,024) · apagado 0, encendido 4–10 | — | 0 | 1 | 0 |

**Notas por material.**

- **Pintura.** El azul grafito se aclara frente al `#0F172A` de la interfaz
  (§4.2 del plan) para que la carrocería se lea de noche por sus reflejos.
  En glTF:
  - La capa transparente (coat) usa `KHR_materials_clearcoat`, solo en HQ.
  - En móvil se omite y la rugosidad baja a 0,32 para compensar.
- **Cristal.**
  - Cycles: transmisión física.
  - glTF: no usa `KHR_materials_transmission`, que exige una pasada extra de render. Usa alfa 0,72 y rugosidad baja.
- **Emisiones.** La fuerza de emisión de Cycles es un multiplicador de la
  escena, no una unidad física. Se calibra contra la exposición fija de §5.3.
  En glTF:
  - Se usa `emissiveFactor` y, si hace falta pasar de 1,0, `KHR_materials_emissive_strength` (valores iniciales de 2 a 6).
  - El resplandor (bloom) no se hace en tiempo real. Viene de las capas prerenderizadas.
- **Cian.** Es el `#22D3EE` de la paleta del plan, color de energía y
  recuperación. Solo lo usa la luz diurna de la firma delantera.
- **Texturas web.**
  - Entre 256 y 1024 px, nunca 4K.
  - La pintura, los rines y los plásticos se resuelven sin texturas, solo con factores.
  - Las únicas texturas previstas son las normales del flanco y del grano: dos de 256 px.
- **Espacio de color.**
  - Base Color y emisión: sRGB.
  - Normales y máscaras: «Non-Color» en Blender y datos lineales en glTF.

## 5. Capas cinematográficas

### 5.1. Pases de render y archivos del navegador

| | Pases de render (Blender) | Archivos del navegador |
|---|---|---|
| Formato | EXR multicapa de 16 bits, en `design/landing/automobile/` o fuera del repositorio | AVIF o WebP de 8 bits, ya transformados a pantalla (sRGB) |
| Contenido | Pases de la vista (combinado, emisión, sombra, AO, criptomate) y grupos de luz | Una imagen por capa animable, recortada a su caja útil |
| Uso | Componer y derivar las capas | Superponer con CSS |
| Repositorio | No van a `public/` | Van a `public/landing/automobile/` en 0.5.6-G |

Las capas del navegador **se derivan** de los pases, no se renderizan por
separado con otra exposición. Para eso se usan los grupos de luz de
Cycles: `lg_base`, `lg_running`, `lg_head`, `lg_tail` y `lg_dash`.

### 5.2. Inventario de capas

- Las resoluciones corresponden al maestro: móvil 828 × 1932 (9:21) y escritorio 2240 × 960 (21:9).
- La memoria es la de la imagen decodificada en RGBA: ancho × alto × 4 bytes.
- El peso es la transferencia en AVIF para móvil (§9.1).

| Capa | Función | Escena y acontecimiento | Resolución móvil / escritorio | Alfa | Mezcla | Color | Depende de | Grupo | Peso móvil | Memoria móvil / escritorio |
|---|---|---|---|---|---|---|---|---|---|---|
| `car_base_off` | Carro apagado con suelo y entorno inmediato | 01 fondo, 02 inicio, 07 antes del encendido | 828 × 1932 / 2240 × 960 | No | normal | sRGB | — | base | 180–300 KB | 6,10 / 8,20 MiB |
| `running_lights` | Luz diurna y su resplandor | 01 intento fallido (parpadeo), 07 encendido | 828 × 560 / 1024 × 512, recorte | No (fondo negro) | `plus-lighter` | sRGB | `car_base_off` | luces | 10–20 KB | 1,77 / 2,00 MiB |
| `headlights` | Proyectores y haz | 07 encendido | 828 × 900 / 1280 × 640, recorte | No (fondo negro) | `plus-lighter` | sRGB | `car_base_off` | luces | 15–35 KB | 2,84 / 3,12 MiB |
| `dashboard` | Tablero visible por el parabrisas | 01 intento, 07 encendido | 384 × 256 / 512 × 256, recorte | No (fondo negro) | `plus-lighter` | sRGB | `car_base_off` | luces | 5–10 KB | 0,38 / 0,50 MiB |
| `taillights` | Pilotos (solo si se ven en el tres cuartos) | 07 encendido | 256 × 192 / 384 × 256, recorte | No (fondo negro) | `plus-lighter` | sRGB | `car_base_off` | luces | 3–8 KB | 0,19 / 0,38 MiB |
| `contact_shadow` | Sombra de contacto que se puede separar | 02 ascenso (se aleja con el suelo) | 414 × 966 / 1120 × 480, media resolución | Sí, solo luminancia | `multiply` | sRGB | — | sombras | 10–20 KB | 1,53 / 2,05 MiB |
| `wet_ground_reflection` | Reflejo del carro en el pavimento húmedo | 01 y 07, permanente; 02 se desvanece | 828 × 900 / 2240 × 480, recorte inferior | No (fondo negro) | `screen` | sRGB | `car_base_off` | reflejos | 15–30 KB | 2,84 / 4,10 MiB |
| `light_reflection` | Reflejo de las luces encendidas en el suelo | 07 encendido | 828 × 700 / 1600 × 480, recorte | No (fondo negro) | `plus-lighter` | sRGB | `headlights` | reflejos | 15–30 KB | 2,21 / 2,93 MiB |
| `occlusion_mask` | Máscara del carro para ocultar partículas y elementos que pasan detrás | 00→01 impulso, 06/07 | 414 × 966 / 1120 × 480 | Sí | `mask-image` | Non-Color | — | máscaras | 5–12 KB | 1,53 / 2,05 MiB |
| `optical_mask` | Zona del anclaje: halo de llegada del impulso | 00→01, 07 | 256 × 256 / 256 × 256, recorte | Sí | `mask-image` o `screen` | Non-Color | posición del anclaje | máscaras | 2–5 KB | 0,25 / 0,25 MiB |

Totales si todas las capas coinciden en pantalla: **19,6 MiB en móvil y
25,6 MiB en escritorio**. Ver §9.3.

Cada capa responde a un acontecimiento del guion:

- **01:** intento fallido de la luz diurna y del tablero.
- **02:** la sombra y el reflejo se separan en el ascenso.
- **07:** encendido completo.

### 5.3. Halos, alfa y exposición

- **Las luces no llevan alfa.**
  - Se renderizan sobre negro y se suman con `plus-lighter` (o `screen`, donde falte soporte).
  - Así no hay bordes oscuros por alfa premultiplicado ni halos claros por alfa directo mal convertido.
- **Capas con alfa** (sombra y máscaras):
  - Se exportan con alfa directo (sin premultiplicar).
  - La sombra se guarda como luminancia sobre blanco para `multiply`. No usa alfa.
  - Las máscaras son de un solo canal y se usan como `mask-image`.
- **Exposición única.**
  - Todas las capas de un plano salen del mismo archivo, con la misma cámara, la misma transformación de vista (propuesta inicial: AgX con aspecto «Base Contrast», a confirmar en 0.5.6-E) y la misma exposición fija.
  - No se ajusta la exposición por capa.
- **Apagado y encendido coherentes.**
  - La suma en el navegador ocurre en valores de pantalla, no lineales. Por eso «base + luces» no es exactamente el render encendido.
  - En 0.5.6-E se renderiza además `car_full_on_reference` (no se publica) y se compara con la composición del navegador.
  - La diferencia admitida es ΔE < 3 en las zonas iluminadas. Si se supera, la capa de luz se recalcula en Blender como diferencia en pantalla `on − off`, con el negativo recortado a 0.
- **Partículas fuera de las texturas.**
  - El impulso de 00 y los destellos se dibujan en vivo (CSS o Canvas 2D) hacia la posición proyectada del anclaje.
  - Ninguna imagen las incluye, para que funcionen en cualquier encuadre y con movimiento reducido.

## 6. Compresión

### 6.1. Geometría (solo si hay GLB)

| Método | Reducción esperada | Decodificador | Tiempo de decodificación | Recomendación |
|---|---|---|---|---|
| GLB sin comprimir | — | Ninguno | Mínimo | Solo como intermedio |
| `KHR_mesh_quantization` | ≈ 50–60 % del búfer | Ninguno | Nulo | **Sí**, siempre |
| `EXT_meshopt_compression` + cuantización (gltfpack) | Otro 40–70 % antes de Brotli o gzip, que siguen comprimiendo | ≈ 5–10 KB gz (estimado) | Muy bajo, sin WASM pesado | **Recomendado** |
| Draco (`KHR_draco_mesh_compression`) | Mejor proporción en geometría pura | WASM de cientos de KB sin comprimir | Mayor, conviene un worker | No: el ahorro no compensa el decodificador con ≤ 34 000 triángulos |

### 6.2. Texturas

| Formato | Ventaja | Costo | Uso propuesto |
|---|---|---|---|
| KTX2 / Basis (ETC1S o UASTC) | Queda comprimido en la GPU (4–8 veces menos memoria) | Transcodificador WASM de cientos de KB | **No**, con solo dos texturas de 256 px no compensa |
| AVIF | La mejor proporción en imágenes oscuras y con degradados; admite alfa | Decodificación más lenta; codificación costosa (offline) | **Principal** para los prerenders |
| WebP | Decodificación rápida, alfa, soporte universal | 20–30 % más pesado que AVIF en estos casos (estimado) | Respaldo con `image-set()` o `<picture>`, y texturas del GLB con `EXT_texture_webp` |
| PNG | Sin pérdidas | Pesado | Solo como intermedio, nunca publicado |

### 6.3. Imágenes cinematográficas

- **Capas de luz y reflejo** (casi todo negro): se comprimen muy bien en AVIF. Calidad inicial entre 45 y 60, a calibrar en G.
- **Base:** AVIF con calidad de 55 a 65 y submuestreo 4:2:0, para no generar bandas en el cielo.
- **Máscaras:** escala de grises.
- **Comparación total en G.** Se mide el peso del conjunto (AVIF frente a WebP) y el tiempo de decodificación en un móvil de gama media.

### 6.4. Costo total comparado

Cálculo previo a la medición, para el carro en una escena móvil:

| Opción | Transferencia del carro | Decodificadores | Memoria |
|---|---|---|---|
| A / C (prerenders) | 260–470 KB (base 180–300 + luces y máscaras 40–90 + sombras y reflejos 40–80, §9.1) | 0 KB | ≈ 20 MiB |
| B (GLB móvil) | Librería ≈ 130–180 KB gz + GLB ≈ 70–150 KB + entorno ≈ 100–200 KB = **300–530 KB** | meshopt ≈ 5–10 KB | ≈ 8–16 MiB GPU, más el costo continuo de render |

Los pesos se parecen. **La diferencia está en el JS, la energía, el riesgo
y la fidelidad**, no en los kilobytes. La medición real queda para 0.5.6-G.

## 7. Encuadres maestros y viewports

- **Escritorio:** núcleo 16:9 con margen lateral hasta 21:9. La imagen
  maestra mide 2240 × 960.
- **Móvil:** núcleo 9:19,5 con margen vertical hasta 9:21. La imagen
  maestra mide 828 × 1932.

En los dos, el desplazamiento de óptica (shift) se reescala al maestro,
porque Blender lo mide sobre la dimensión mayor. Los valores están en
`master` de cada cámara.

**Tablet vertical: pendiente.**

- El maestro móvil se recorta demasiado en 3:4.
- Se propone una tercera variante 3:4 en 0.5.6-F.
- Mientras tanto, la tablet vertical usa el maestro móvil con `object-position` ajustado.

**Viewports comprobados por proyección**, sin render:

- Escritorio: 1280 × 720, 1366 × 768, 1440 × 900, 1920 × 1080, 2560 × 1080, 844 × 390 y 1024 × 768.
- Móvil: 320 × 568, 375 × 667, 360 × 800, 390 × 844, 412 × 915 y 430 × 932.

**Resultados:**

- La silueta queda dentro del cuadro en todos.
- El anclaje nunca cae en el área de texto.
- El titular cabe encima del carro en todos los teléfonos.
- El titular **no cabe al lado del carro** en estos casos:

| Cámara | Viewport | Espacio libre a la izquierda del carro |
|---|---|---|
| `cam_01_desktop` | 844 × 390 | 366 px |
| `cam_01_desktop` | 1024 × 768 | 198 px |
| `cam_02_start` | 844 × 390 | 386 px |
| `cam_02_start` | 1024 × 768 | 268 px |
| `cam_07_desktop` | 1440 × 900 | 425 px |
| `cam_07_desktop` | 844 × 390 | 356 px |
| `cam_07_desktop` | 1024 × 768 | 171 px |

En esos casos, el titular va encima del carro o se usa un encuadre propio
(§12.2 del plan). Se valida en 0.5.6-F con fotogramas reales.

## 8. Proyección del anclaje

1. **Valores de diseño.** El JSON de cámaras guarda, por cámara, la
   posición normalizada del anclaje en el cuadro núcleo y en el maestro
   (`opticalAnchorProjection.masterU` y `masterV`).
2. **Manifiesto.** En 0.5.6-G, cada imagen exportada lleva en el
   manifiesto su `cameraId` y la posición del anclaje en esa imagen
   (u, v), calculada desde el `optical_anchor` del `.blend`, no a mano.
3. **Posición en pantalla.** La landing calcula la posición en píxeles con
   la fórmula de `object-fit: cover` (`conventions.projectionToViewport`
   en el JSON), a partir del tamaño del viewport y del `object-position`
   vigente. Se recalcula con ResizeObserver, sin medir el DOM por fotograma.
4. **Por formato.**
   - Escritorio: maestro 21:9.
   - Móvil: maestro 9:21.
   - Tablet horizontal y horizontal baja: maestro de escritorio con texto encima (§7).
   - Tablet vertical: pendiente (§7).
   - Variantes `srcset`: comparten u y v porque son el mismo cuadro escalado.
5. **GLB (nivel avanzado).** La posición sale de proyectar el nodo
   `optical_anchor` con la cámara del navegador, en cada fotograma del
   ascenso.
6. **Partículas** fuera de las texturas, como en §5.3.

## 9. Presupuesto de rendimiento

Objetivos del plan (§13):

- Carga inicial de 800 KB comprimidos y entre 300 y 800 KB por escena.
- LCP < 2,5 s, CLS < 0,1 e INP < 200 ms.
- 60 fps donde sea viable y 30 fps estables en equipos limitados.

**No hay mediciones todavía.**

### 9.1. Escena del carro en móvil

| Parte | Mínimo | Máximo | Composición |
|---|---|---|---|
| Base | 180 KB | 300 KB | `car_base_off` |
| Luces y máscaras | 40 KB | 90 KB | `running_lights` 10–20, `headlights` 15–35, `dashboard` 5–10, `taillights` 3–8, `occlusion_mask` 5–12, `optical_mask` 2–5 |
| Sombras y reflejos | 40 KB | 80 KB | `contact_shadow` 10–20, `wet_ground_reflection` 15–30, `light_reflection` 15–30 |
| Entorno | 120 KB | 220 KB | Fondo de calle y ciudad de la escena, no el carro |
| Auxiliares | 20 KB | 50 KB | Marcadores de baja calidad (LQIP), manifiesto y fotograma para movimiento reducido |
| **Total** | **400 KB** | **740 KB** | Dentro de 300–800 KB |

Comprobación de las sumas:

- Mínimo: 180 + 40 + 40 + 120 + 20 = 400.
- Máximo: 300 + 90 + 80 + 220 + 50 = 740.
- Luces y máscaras, mínimo: 10 + 15 + 5 + 3 + 5 + 2 = 40.
- Luces y máscaras, máximo: 20 + 35 + 10 + 8 + 12 + 5 = 90.
- Sombras y reflejos, mínimo: 10 + 15 + 15 = 40.
- Sombras y reflejos, máximo: 20 + 30 + 30 = 80.

### 9.2. Escena del carro en escritorio

| Parte | Mínimo | Máximo |
|---|---|---|
| Base | 220 KB | 360 KB |
| Luces y máscaras | 50 KB | 100 KB |
| Sombras y reflejos | 50 KB | 90 KB |
| Entorno | 120 KB | 200 KB |
| Auxiliares | 20 KB | 50 KB |
| **Total** | **460 KB** | **800 KB** |

Con 2240 px de ancho, el escritorio llega justo al techo de 800 KB.

- Para viewports de hasta 1440 px se propone una variante de 1600 × 686 en `srcset`.
- La de 2240 px se reserva para pantallas anchas o con DPR alto.

### 9.3. Carga inicial (≤ 800 KB)

| Parte | Presupuesto propuesto |
|---|---|
| HTML | ≤ 30 KB |
| CSS | ≤ 40 KB |
| JS (framework + landing) | ≤ 260 KB, a medir con `pnpm build` en 0.5.6-G (hoy no se midió) |
| Fuentes (WOFF2 con subconjunto) | ≤ 90 KB |
| Recursos visibles de 00 | ≤ 180 KB |
| Reserva para 01 | ≤ 200 KB: marcador de baja calidad (≤ 10 KB) y precarga de `car_base_off` de baja prioridad, solo si cabe |
| Decodificadores | 0 KB: ninguno en la carga inicial |
| **Total** | **≤ 800 KB** |

Comprobación: 30 + 40 + 260 + 90 + 180 + 200 = 800.

**Carga progresiva.**

- Las capas de luz, sombra y reflejo de 01 se piden cuando la escena se acerca. Se usa IntersectionObserver con un margen de una pantalla.
- Las de 07 se piden desde 06.
- El GLB, la librería y meshopt (solo en el nivel avanzado) se piden al final de 01 y nunca bloquean la lectura.
- Si `car_base_off` está en el primer viewport (enlace directo o scroll restaurado), cuenta como carga inicial y desplaza la reserva.

### 9.4. Memoria y composición

| Recurso | Móvil | Escritorio |
|---|---|---|
| Imágenes decodificadas simultáneas | ≤ 24 MiB (ejemplo 07: 19,6) | ≤ 32 MiB (ejemplo 07: 25,6) |
| Capas visibles a la vez | ≤ 8 | ≤ 10 |
| Capas promovidas (`will-change` u opacidad animada) | ≤ 6 | ≤ 8 |
| DPR máximo servido | 2 (828 px cubre 414 px CSS) | 2 |
| Texturas GPU del GLB, con mipmaps | ≤ 4 MiB | ≤ 8 MiB |
| Búferes del GLB | ≤ 0,3 MiB | ≤ 0,6 MiB |
| Draw calls del carro | ≤ 12 | ≤ 12 |
| Partículas simultáneas, fuera de las texturas | ≤ 40 | ≤ 120 |

La memoria de imagen se estima a 4 bytes por píxel, que es lo que ocupa
una imagen decodificada.

Al salir de una escena:

- Se liberan las capas de las escenas lejanas: se quita `src` o se sale del árbol de render.
- No se mantiene en memoria 01 mientras se ve 07, salvo `car_base_off` si es la misma imagen.

## 10. Niveles adaptativos (concepto)

El nivel se elige por capacidades y preferencias, **no por el user agent**.
Es un concepto que se implementa en las fases de integración.

| Nivel | Condición | Carro |
|---|---|---|
| **Esencial** | `prefers-reduced-motion`, `Save-Data`, sin soporte de imagen moderna, o memoria declarada ≤ 2 GB | Un fotograma compuesto por escena (01 apagado, 07 encendido), sin capas animadas. El texto y la historia completos. |
| **Estándar** | Por defecto | Prerenders por capas con transiciones de opacidad. 02 con fotogramas prerenderizados y parallax. |
| **Avanzado** | WebGL2 disponible, `hardwareConcurrency` ≥ 4, memoria ≥ 4 GB si se declara, sin `Save-Data`, y una prueba breve de tiempo por fotograma superada | Estándar + GLB en el ascenso de 02, si se aprueba. Vuelve a estándar ante una pérdida de contexto o una caída de fps sostenida. |

`navigator.deviceMemory` no existe en todos los navegadores. Si falta, el
dato se considera desconocido y no sube de nivel.

El nivel puede bajar durante la sesión, pero nunca subir.

## 11. Almacenamiento y versionado

### 11.1. Fuentes (`design/landing/automobile/`)

| Carpeta | Contenido | Estado |
|---|---|---|
| `references/` | Referencias del propietario, intactas | Existe |
| `blueprints/` | SVG ortogonal y JSON de dimensiones, puntos y cámaras | Existe (0.5.6-C) |
| `documentation/` | `AUTOMOBILE-B-DESIGN.md`, `AUTOMOBILE-B-ARCHITECTURE.md` | Existe (0.5.6-C) |
| `blender/` | `.blend` maestro | Propuesta para 0.5.6-D; no se crea vacía |
| `scripts/` | Scripts de Blender (cámaras desde el JSON, exportación) | Propuesta para 0.5.6-D |
| `materials/` | Texturas fuente y fichas de material | Propuesta para 0.5.6-E |
| `validation/` | Renders de arcilla, fotogramas de 0.5.6-F, logs de Cycles | Propuesta para 0.5.6-D y F |

### 11.2. Exportaciones web (`public/landing/automobile/`): propuesta, no creada

| Carpeta | Contenido |
|---|---|
| `mobile/` | Capas 9:21 |
| `desktop/` | Capas 21:9 y su variante de 1600 px |
| `shared/` | Máscaras y entorno compartidos, `automobile-B-manifest.json` |
| `models/` | GLB, solo si se aprueba el tramo de 02 |

### 11.3. Nombres de archivo

| Tipo | Patrón | Ejemplo |
|---|---|---|
| Archivo web | `automobile-B-{escena}-{capa}-{formato}-v{n}.{ext}` | `automobile-B-07-headlights-mobile-v1.avif` |
| `.blend` | `automobile-B-master.blend` | Una sola fuente viva, sin copias numeradas en el repositorio |

En los archivos web:

- Escena y capa van en kebab-case. La capa `car_base_off` de Blender se escribe `car-base-off`.
- El sufijo `-v{n}` solo cambia cuando cambia el contenido. Los archivos de `public/` no llevan hash automático, y así se evita servir caché vieja.

### 11.4. `.blend`, respaldos y Git LFS

**Archivos `.blend1`.** Blender guarda copias de respaldo (`.blend1`,
`.blend2`) al lado del `.blend`. Son temporales y no van al repositorio.
Se propone añadir `*.blend1` y `*.blend[0-9]` al `.gitignore`. En esta
fase **no se modifica**: el cambio se hará en 0.5.6-D, con autorización.

**Tamaño esperado del `.blend` maestro.** Con 280 000 triángulos, sin
texturas pesadas, se estiman de 20 a 80 MB, y crece con cada versión
guardada. GitHub advierte desde 50 MB por archivo y rechaza desde 100 MB.

| Opción | Ventajas | Inconvenientes |
|---|---|---|
| **1. Git LFS** | Historial de versiones junto al código | Hay que instalarlo (no está instalado), crear `.gitattributes` y vigilar la cuota de almacenamiento y transferencia de LFS de la cuenta |
| **2. Almacenamiento externo** (unidad compartida o NAS con respaldo) | El repositorio no crece | Los cambios no quedan en Git |
| **3. Git normal** | Nada que instalar | Cada guardado añade un blob completo e irreversible al historial |

En la opción 2:

- El repositorio guarda un `automobile-B-sources.json` con nombre, versión, SHA-256, fecha y ubicación de cada `.blend`.
- Los EXR multicapa se quedan fuera en cualquier opción.

La opción 3 solo es admisible para hitos (D, E y G) y con archivos de
menos de 50 MB.

**Recomendación:** opción 2 durante D–F y opción 1 si el propietario
quiere historial versionado del maestro. **Decide el propietario.**

**Respaldo.** El maestro se copia a una segunda ubicación al cerrar cada
subfase. Los EXR se pueden regenerar desde el `.blend` y no se respaldan.

**Recursos derivados.** Los archivos de `public/` siempre se regeneran
desde el `.blend` y los scripts. Nunca se editan a mano.

**Registro de licencias.** Se propone
`documentation/AUTOMOBILE-B-ASSET-REGISTER.md`, desde que entre el primer
recurso de terceros (HDRI, textura o fuente). Registra:

- Origen y licencia.
- Fecha y responsable.
- Archivos donde se usa.

Hoy no hay recursos de terceros.

**Manifiesto web.** Se propone `shared/automobile-B-manifest.json`, uno
por exportación. Registra por archivo:

- `file`, `scene`, `layer` y `format`.
- `width`, `height`, `bytes` y `sha256`.
- `cameraId` y `opticalAnchorUV`.
- `blendFile` y `blendVersion`.
- `renderDevice`: el `Path tracing on:` del log de Cycles.

## 12. Riesgos y decisiones pendientes

| Riesgo | Efecto | Mitigación |
|---|---|---|
| Las referencias no son coherentes entre vistas | Se modela otro carro | Cotas paramétricas en JSON; arcilla en D antes del detalle |
| El escritorio llega justo a 800 KB por escena | Se sale del presupuesto | Variante de 1600 px y recortes estrictos; medición en G |
| El titular no cabe junto al carro en tablet y horizontal baja | Texto sobre el carro | Texto encima o encuadre propio (§7); fotogramas en F |
| Tablet vertical sin maestro propio | Recorte pobre | Variante 3:4 en F |
| La suma en pantalla no reproduce el render encendido | Las luces cambian de tono | Referencia encendida y ΔE en E (§5.3) |
| GLB con fidelidad inferior a Cycles | Salto visual entre 01 y 02 | Usar el GLB solo en el ascenso, cuando el carro se aleja; si no, prerenders |
| Tamaño de los `.blend` | El repositorio crece | Opción 2 o LFS (§11.4) |

**Decisiones que requieren aprobación del propietario:**

1. Opción C con sus condiciones (§1.2).
2. Árbol de objetos de autoría y de exportación (§2).
3. Presupuesto de triángulos por nivel (§3).
4. Valores iniciales de materiales y color de carrocería `#1C2633` (§4).
5. Inventario de capas, mezclas y método de exposición (§5).
6. Meshopt + cuantización; AVIF con respaldo WebP; sin KTX2 ni Draco (§6).
7. Encuadres maestros 21:9 y 9:21, y variante de tablet vertical (§7).
8. Presupuestos de transferencia, memoria y composición (§9).
9. Niveles adaptativos (§10).
10. Almacenamiento: estructura, nombres, `.blend1` y opción de versionado de los `.blend` (§11).
