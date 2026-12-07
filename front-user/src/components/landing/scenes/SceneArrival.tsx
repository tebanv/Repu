/**
 * Escena 7 — La llegada. Sin texto: un zoom que lleva al cierre.
 *
 * La ciudad de la escena 5 sigue en pantalla (su escenario se extiende sobre
 * este tramo) y la cámara vuela hacia el carro al que llegó la moto
 * (`lx-dive`, en la capa `.lx-dive` de la ciudad). Aquí solo viven las capas que van
 * encima, todas con `transform`/`opacity` ligadas al scroll:
 *
 * 1. El pin del carro se convierte en el pin de Repu y la cámara lo atraviesa.
 * 2. Al cruzarlo el carro arranca (sonido, vibración y batería al 100 %; lo
 *    dispara `LandingController` en `ARRIVAL_PHASE.ignite`) y una luz cian →
 *    violeta se abre desde el carro.
 * 3. Un velo oscuro cubre la ciudad y la luz se apaga en el mismo tono del
 *    cierre, que sube y entra con su propio zoom.
 *
 * El punto de fuga (`--dive-x`, `--dive-y`) es la proyección del carro en
 * pantalla; lo calcula `CityStores` con la misma cámara que los locales.
 * Solo existe con animaciones de scroll; en el respaldo la historia pasa de
 * la ciudad al cierre.
 */

import { LANDING_COPY } from '@/lib/landingContent';
import RepuPin from '../art/RepuPin';
import SceneSection from './SceneSection';

const copy = LANDING_COPY.arrival;

export default function SceneArrival() {
  return (
    <SceneSection id="s7" label={copy.label} description={copy.sceneAlt} className="lx-arrival">
      <span className="lx-arrival-veil" aria-hidden="true" />
      <span className="lx-arrival-light" aria-hidden="true" />
      <span className="lx-arrival-pin" aria-hidden="true">
        <RepuPin gradientId="lx-arrival-grad" className="lx-arrival-icon" strokeWidth={1.6} />
      </span>
    </SceneSection>
  );
}
