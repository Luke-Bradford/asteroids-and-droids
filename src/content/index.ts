import type { Content } from '../sim/types';
import { DECK } from './deck';
import { DIRECTIVES } from './directives';
import { LOGS } from './logs';

export const CONTENT: Content = {
  deck: DECK,
  circuits: {
    lighting: { cost: 1, label: 'Deck lighting' },
    doors: { cost: 1, label: 'Door servos' },
    network: { cost: 1, label: 'Camera and droid network' },
    bridge: { cost: 2, label: 'Bridge console' },
    launchBay: { cost: 2, label: 'Launch bay and airlock' },
    smelter: { cost: 2, label: 'Smelter' },
    fabricator: { cost: 2, label: 'Fabricator' },
  },
  supply: { emergency: 3, repaired: 5 },
  droidKinds: {
    maintenance: { hands: true, outside: false, cutter: false },
    mining: { hands: false, outside: true, cutter: true },
  },
  // Deposits are outcrops on the rim of the asteroid: their cell is not walkable.
  deposits: {
    dep1: {
      cell: { x: 24, z: 9 },
      yields: 'ironOre',
      units: 3,
      spectrum: { Fe: 0.72, Si: 0.12, Mg: 0.1, Ni: 0.06 },
    },
    dep2: {
      cell: { x: 27, z: 9 },
      yields: 'slag',
      units: 3,
      spectrum: { Fe: 0.1, Si: 0.7, Mg: 0.15, Ni: 0.05 },
    },
    dep3: {
      cell: { x: 28, z: 10 },
      yields: 'ironOre',
      units: 3,
      spectrum: { Fe: 0.64, Si: 0.18, Mg: 0.08, Ni: 0.1 },
    },
    dep4: {
      cell: { x: 28, z: 14 },
      yields: 'ironOre',
      units: 3,
      spectrum: { Fe: 0.81, Si: 0.08, Mg: 0.05, Ni: 0.06 },
    },
    dep5: {
      cell: { x: 24, z: 15 },
      yields: 'slag',
      units: 3,
      spectrum: { Fe: 0.15, Si: 0.66, Mg: 0.14, Ni: 0.05 },
    },
  },
  recipes: { smeltSeconds: 3, fabricatePlates: 3, fabricateSeconds: 5 },
  hopperCapacity: 3,
  reach: 1.6,
  defaultFeeds: ['camCorridor', 'camLaunchBay', 'camForge', 'camDroidMaint1'],
  logs: LOGS,
  directives: DIRECTIVES,
};
