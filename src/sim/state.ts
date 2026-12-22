import {
  CIRCUIT_IDS,
  CONTAINER_IDS,
  DEPOSIT_IDS,
  DOOR_IDS,
  DROID_IDS,
  FEED_SLOT_COUNT,
  type CameraId,
} from './ids';
import { centre } from './nav';
import type { Content, DroidState, GameState } from './types';

function fromIds<K extends string, V>(ids: readonly K[], make: (id: K) => V): Record<K, V> {
  return Object.fromEntries(ids.map((id) => [id, make(id)])) as Record<K, V>;
}

export function createInitialState(content: Content): GameState {
  return {
    version: 1,
    activeDroid: 'maint1',
    droids: fromIds(DROID_IDS, (id): DroidState => {
      const start = content.deck.droidStarts[id];
      return {
        kind: start.kind,
        pos: centre(start.cell),
        facing: start.facing,
        functional: start.functional,
        hand: null,
        hopper: { ironOre: 0, slag: 0 },
      };
    }),
    couplingRepaired: false,
    breakers: fromIds(CIRCUIT_IDS, () => false),
    doors: fromIds(DOOR_IDS, (id) => content.deck.doors[id].initial),
    containers: fromIds(CONTAINER_IDS, (id) => ({ ...content.deck.containers[id].holds })),
    seenContainers: [],
    floorItems: [],
    trays: { smelterTray: {}, fabricatorTray: {} },
    feedSlots: Array.from(
      { length: FEED_SLOT_COUNT },
      (_, slot): CameraId | null => content.defaultFeeds[slot] ?? null,
    ),
    scan: { done: false, tagged: [] },
    deposits: fromIds(DEPOSIT_IDS, (id) => content.deposits[id].units),
    smelter: { ore: 0, running: false, progress: 0 },
    fabricator: { plates: 0, running: false, progress: 0 },
    logsRead: [],
    progress: {
      breakerUsed: false,
      bridgeAccessed: false,
      launchCamViewed: false,
      transferred: false,
      ironDelivered: 0,
      servoMade: false,
    },
  };
}
