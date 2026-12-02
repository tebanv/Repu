/**
 * Contenido de la landing pública (`/`). ÚNICO lugar con textos y constantes
 * editables de la landing: los componentes no llevan copy propio.
 *
 * Reglas de contenido (brief de la landing):
 * - Español de Colombia, cercano y breve: cada línea cabe en una respiración.
 * - Sin testimonios, reseñas, citas ni cifras de clientes inventadas.
 * - Los locales del mapa son de ejemplo y se rotulan como tal.
 */

import type { LeadCity, MerchantType } from '@/types';

/* ------------------------------------------------------------------ */
/* Constantes de negocio editables                                     */
/* ------------------------------------------------------------------ */

/**
 * Oferta de lanzamiento para comercios.
 * TODO(negocio): confirmar porcentaje y días antes de publicar la landing.
 */
export const MERCHANT_LAUNCH_OFFER = {
  commissionPercent: 0,
  days: 30,
} as const;

/**
 * Contador de prueba social: "Comercios en lista de espera: N".
 * TODO(negocio): reemplazar 'N' por el número real (solo el número; nunca
 * nombres ni logos). Mientras sea 'N' se muestra literalmente, por decisión
 * del equipo (2026-12-01); no publicar con 'N'.
 */
export const MERCHANT_WAITLIST_COUNT: number | 'N' = 'N';

/**
 * Política de privacidad.
 * TODO(legal): reemplazar por la URL real de la política de tratamiento de datos.
 */
export const PRIVACY_POLICY_URL = '#politica-de-privacidad';

/** Destino de "Pedir ahora": el mapa de la app (protegido por el guard). */
export const APP_ENTRY_PATH = '/mapa';
export const LOGIN_PATH = '/login';

/**
 * Producto de demostración de la escena 2. Datos técnicos tomados del catálogo
 * mock retirado (`src/data/products.ts`, commit f1b9b04): batería de carro
 * 34D-750. Sin marca: la landing no muestra marcas de terceros.
 */
export const DEMO_BATTERY = {
  name: 'Batería 12 V · grupo 34',
  voltage: '12 V',
  cca: '750 CCA',
  warranty: 'Garantía 24 meses',
  fit: 'Compatible con tu carro',
} as const;

/* ------------------------------------------------------------------ */
/* Ciudades                                                            */
/* ------------------------------------------------------------------ */

export type LandingCity = 'bogota' | 'medellin';

export const LANDING_CITIES: ReadonlyArray<{ id: LandingCity; label: string; scenery: string }> = [
  { id: 'bogota', label: 'Bogotá', scenery: 'Silueta de los cerros orientales sobre la ciudad de noche.' },
  { id: 'medellin', label: 'Medellín', scenery: 'El valle de noche, con un cable aéreo subiendo por la ladera.' },
];

/**
 * Locales de ejemplo del mapa dibujado (escena 5). Nombres FICTICIOS.
 * TODO(legal): verificar en el RUES que ningún nombre coincida con un negocio
 * real de Bogotá o Medellín antes de publicar.
 * `x`/`y` son coordenadas del mundo dibujado (ver landingWorld.ts).
 */
export const SAMPLE_STORES: ReadonlyArray<{ id: string; name: string; x: number; y: number }> = [
  { id: 's1', name: 'Baterías Puente Viejo', x: 270, y: 330 },
  { id: 's2', name: 'Autopartes La Pradera', x: 720, y: 700 },
  { id: 's3', name: 'Llantas El Recodo', x: 500, y: 1080 },
  { id: 's4', name: 'Repuestos Cuatro Esquinas', x: 940, y: 950 },
  { id: 's5', name: 'Baterías Alto Verde', x: 60, y: 700 },
  { id: 's6', name: 'Lubricentro La Loma', x: 500, y: 200 },
];

/** Puntos apagados "¿Tu local?" que abren el formulario de Vender. */
export const OPEN_SPOTS: ReadonlyArray<{ id: string; x: number; y: number }> = [
  { id: 'o1', x: 390, y: 580 },
  { id: 'o2', x: 830, y: 1200 },
  { id: 'o3', x: 170, y: 450 },
];

/* ------------------------------------------------------------------ */
/* Formulario de comercios                                             */
/* ------------------------------------------------------------------ */

export const LEAD_CITY_OPTIONS: ReadonlyArray<{ value: LeadCity; label: string }> = [
  { value: 'bogota', label: 'Bogotá' },
  { value: 'medellin', label: 'Medellín' },
  { value: 'otra', label: 'Otra ciudad' },
];

export const MERCHANT_TYPE_OPTIONS: ReadonlyArray<{ value: MerchantType; label: string }> = [
  { value: 'baterias', label: 'Baterías' },
  { value: 'llantas', label: 'Llantas' },
  { value: 'autopartes', label: 'Autopartes y repuestos' },
  { value: 'lubricentro', label: 'Lubricentro' },
  { value: 'otro', label: 'Otro' },
];

/* ------------------------------------------------------------------ */
/* Copy                                                                */
/* ------------------------------------------------------------------ */

const offerLine = `${MERCHANT_LAUNCH_OFFER.commissionPercent} % de comisión durante ${MERCHANT_LAUNCH_OFFER.days} días`;

export const LANDING_COPY = {
  meta: {
    title: 'Repu · Baterías, llantas y repuestos a domicilio en Bogotá y Medellín',
    description:
      'Pide baterías, llantas y autopartes a locales cercanos y recíbelas donde estés, con seguimiento del pedido. Para conductores, motociclistas, mecánicos y comercios de repuestos.',
    tagline: 'La batería llega a donde se te apagó el carro.',
    ogAlt: 'Repu: la batería llega a donde se te apagó el carro.',
  },

  chrome: {
    skip: 'Saltar',
    skipLabel: 'Saltar la animación e ir a las opciones para pedir o vender',
    soundOn: 'Apagar sonido',
    soundOff: 'Encender sonido',
    meterLabel: 'Carga de la página',
    meterAnnounce: (pct: number) => `Batería al ${pct} %`,
  },

  gate: {
    title: 'Repu',
    subtitle: 'Baterías, llantas y repuestos a domicilio en Bogotá y Medellín.',
    line: 'Esta página arranca descargada.',
    hint: 'Dura un minuto. Mejor con sonido.',
    withSound: 'Activar sonido y entrar',
    withoutSound: 'Entrar sin sonido',
  },

  stranded: {
    title: '¿Se te apagó el carro?',
    titleIgnited: 'Ya prendió.',
    hintTouch: 'Toca la pantalla para alumbrar',
    hintPointer: 'Mueve el cursor para alumbrar',
    carAlt: 'Un carro varado de noche, con las luces apagadas.',
  },

  pin: {
    title: 'Pide la batería desde donde quedaste.',
    cta: 'Pedir',
    confirmed: 'Pedido confirmado',
    sceneAlt: 'Un dedo toca la ficha de una batería de 12 V y confirma el pedido sobre un mapa.',
  },

  shop: {
    kicker: 'Para comercios',
    title: 'Un local cerca la tiene lista.',
    tablet: 'Pedido nuevo',
    perks: [
      'Te llegan pedidos digitales, no llamadas perdidas.',
      'Ves en vivo por dónde va tu domiciliario.',
      'Te encuentran los conductores que están cerca.',
      'Tu operación sigue igual: tu local, tu gente, tu moto.',
    ],
    sceneAlt: 'Un local de baterías de noche: entra un pedido en la tablet y las luces se encienden en púrpura.',
  },

  route: {
    kicker: 'Para ti',
    title: 'Sale con el domiciliario del local.',
    perks: [
      'Te lo llevan a donde estés.',
      'Ves tu pedido moverse en el mapa, en vivo.',
      'Solo pides lo que el local tiene disponible.',
      'Solo ves lo que le sirve a tu vehículo.',
    ],
    cityLabel: 'Ciudad',
    sceneAlt: 'Una moto recorre la ciudad dibujada y deja una línea magenta encendida a su paso.',
  },

  lights: {
    title: 'Tu ciudad se enciende.',
    sampleTag: 'Locales de ejemplo',
    openSpot: '¿Tu local?',
    openSpotLabel: 'Encender tu local en el mapa y registrarlo en Repu',
    offer: offerLine,
    // TODO(negocio): ver MERCHANT_WAITLIST_COUNT.
    waitlist: `Comercios en lista de espera: ${MERCHANT_WAITLIST_COUNT}`,
    sell: 'Vender con Repu',
  },

  terminals: {
    title: 'Conecta los bornes.',
    redHint: 'Arrastra el cable rojo al borne +',
    blackHint: 'Ahora el negro al borne −',
    orderHint: 'Primero el rojo, al positivo.',
    redButton: 'Conectar el cable rojo al borne positivo',
    blackButton: 'Conectar el cable negro al borne negativo',
    connectedRed: 'Cable rojo conectado.',
    connectedBlack: 'Cable negro conectado.',
    sceneAlt: 'Primer plano de una batería nueva con sus dos bornes y dos cables, rojo y negro.',
  },

  spark: {
    announce: 'El carro arrancó. Batería al 100 %.',
  },

  closing: {
    question: '¿Pides o vendes?',
    order: 'Pedir ahora',
    orderHint: 'Entra al mapa y elige un local cercano.',
    sell: 'Vender con Repu',
    sellHint: 'Registra tu local de repuestos o baterías.',
    login: 'Ya tengo cuenta',
    cities: 'Bogotá · Medellín',
    privacy: 'Política de privacidad',
  },

  sellForm: {
    title: 'Vende con Repu',
    intro: 'Déjanos tus datos y te contactamos para activar tu local.',
    offer: offerLine,
    storeName: 'Nombre del local',
    city: 'Ciudad',
    whatsapp: 'WhatsApp',
    whatsappHint: 'Celular de 10 dígitos',
    merchantType: 'Tipo de comercio',
    choose: 'Elige una opción',
    consent: 'Autorizo a Repu a tratar mis datos para contactarme sobre el registro de mi local, según la',
    consentLink: 'política de privacidad',
    submit: 'Enviar',
    sending: 'Enviando…',
    whatsappAlt: 'Prefiero escribir por WhatsApp',
    notReady: 'El registro en línea aún no está activo. Escríbenos por WhatsApp y te atendemos.',
    notReadyNoWhatsapp: 'El registro en línea aún no está activo. Vuelve pronto.',
    success: 'Recibimos tus datos. Te escribimos pronto.',
    error: 'No pudimos enviar tus datos. Intenta de nuevo.',
    close: 'Cerrar',
    whatsappMessage: (store: string, city: string, type: string) =>
      `Hola, quiero vender con Repu. Mi local: ${store || '(sin nombre)'}, ${city || 'sin ciudad'}, ${type || 'sin tipo'}.`,
  },

  validation: {
    storeName: 'Escribe el nombre del local (2 a 80 caracteres).',
    city: 'Elige la ciudad.',
    whatsapp: 'Escribe un celular colombiano de 10 dígitos que empiece por 3.',
    merchantType: 'Elige el tipo de comercio.',
    dataConsent: 'Necesitamos tu autorización para contactarte.',
  },
} as const;
