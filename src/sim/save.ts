import {
  CAMERA_IDS,
  CIRCUIT_IDS,
  CONTAINER_IDS,
  DEPOSIT_IDS,
  DOOR_IDS,
  DROID_IDS,
  FEED_SLOT_COUNT,
  ITEM_KINDS,
  LOG_IDS,
  ORE_KINDS,
  TRAY_IDS,
  type ItemKind,
} from './ids';
import { hasClearance } from './nav';
import { load, supply } from './power';
import type { Content, GameState } from './types';

// A saved game is the only untrusted input the game reads. Everything below treats
// the parsed text as unknown and accepts it only if it is a state the rules could
// have produced in shape and range.

type Raw = Record<string, unknown>;

const MAX_FLOOR_ITEMS = 64;
const DOOR_STATES = ['open', 'closed'] as const;

function isRecord(value: unknown): value is Raw {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function hasExactKeys(value: unknown, keys: readonly string[]): value is Raw {
  if (!isRecord(value)) return false;
  const actual = Object.keys(value);
  return actual.length === keys.length && keys.every((key) => key in value);
}

function isBool(value: unknown): value is boolean {
  return typeof value === 'boolean';
}

function isFiniteNumber(value: unknown): value is number {
  return typeof value === 'number' && Number.isFinite(value);
}

/** A whole number of things: zero or more. */
function isCount(value: unknown): value is number {
  return isFiniteNumber(value) && Number.isInteger(value) && value >= 0;
}

/** A length of time or similar: zero or more, fractions allowed. */
function isAmount(value: unknown): value is number {
  return isFiniteNumber(value) && value >= 0;
}

function isOneOf<T extends string>(value: unknown, options: readonly T[]): value is T {
  return typeof value === 'string' && (options as readonly string[]).includes(value);
}

function isUniqueListOf<T extends string>(value: unknown, options: readonly T[]): boolean {
  return (
    Array.isArray(value) &&
    value.every((item) => isOneOf(item, options)) &&
    new Set(value).size === value.length
  );
}

function isVec2(value: unknown): boolean {
  return hasExactKeys(value, ['x', 'z']) && isFiniteNumber(value.x) && isFiniteNumber(value.z);
}

/** Item counts: any subset of the item kinds, each a count. */
function isItemCounts(value: unknown): boolean {
  if (!isRecord(value)) return false;
  return Object.entries(value).every(([kind, n]) => isOneOf(kind, ITEM_KINDS) && isCount(n));
}

function everyKey(value: unknown, keys: readonly string[], check: (v: unknown) => boolean) {
  return hasExactKeys(value, keys) && keys.every((key) => check(value[key]));
}

function isDroid(value: unknown, id: (typeof DROID_IDS)[number], content: Content): boolean {
  if (!hasExactKeys(value, ['kind', 'pos', 'facing', 'functional', 'hand', 'hopper'])) return false;
  const hopper = value.hopper;
  if (!everyKey(hopper, ORE_KINDS, isCount)) return false;
  const carried = ORE_KINDS.reduce((sum, kind) => sum + ((hopper as Raw)[kind] as number), 0);
  return (
    value.kind === content.deck.droidStarts[id].kind &&
    isVec2(value.pos) &&
    isFiniteNumber(value.facing) &&
    isBool(value.functional) &&
    (value.hand === null || isOneOf(value.hand, ITEM_KINDS)) &&
    carried <= content.hopperCapacity
  );
}

function isMachine(value: unknown, countKey: string): boolean {
  return (
    hasExactKeys(value, [countKey, 'running', 'progress']) &&
    isCount(value[countKey]) &&
    isBool(value.running) &&
    isAmount(value.progress)
  );
}

function isProgress(value: unknown): boolean {
  const flags = ['breakerUsed', 'bridgeAccessed', 'launchCamViewed', 'transferred', 'servoMade'];
  return (
    hasExactKeys(value, [...flags, 'ironDelivered']) &&
    flags.every((flag) => isBool(value[flag])) &&
    isCount(value.ironDelivered)
  );
}

const TOP_LEVEL_KEYS = [
  'version',
  'activeDroid',
  'droids',
  'couplingRepaired',
  'breakers',
  'doors',
  'containers',
  'seenContainers',
  'floorItems',
  'trays',
  'feedSlots',
  'scan',
  'deposits',
  'smelter',
  'fabricator',
  'logsRead',
  'progress',
] as const satisfies readonly (keyof GameState)[];

function hasValidShape(raw: unknown, content: Content): raw is GameState {
  if (!hasExactKeys(raw, TOP_LEVEL_KEYS)) return false;
  const { droids, floorItems, feedSlots, scan, deposits } = raw;
  return (
    raw.version === 1 &&
    isOneOf(raw.activeDroid, DROID_IDS) &&
    hasExactKeys(droids, DROID_IDS) &&
    DROID_IDS.every((id) => isDroid(droids[id], id, content)) &&
    isBool(raw.couplingRepaired) &&
    everyKey(raw.breakers, CIRCUIT_IDS, isBool) &&
    everyKey(raw.doors, DOOR_IDS, (v) => isOneOf(v, DOOR_STATES)) &&
    everyKey(raw.containers, CONTAINER_IDS, isItemCounts) &&
    isUniqueListOf(raw.seenContainers, CONTAINER_IDS) &&
    Array.isArray(floorItems) &&
    floorItems.length <= MAX_FLOOR_ITEMS &&
    floorItems.every(
      (item) =>
        hasExactKeys(item, ['kind', 'pos']) && isOneOf(item.kind, ITEM_KINDS) && isVec2(item.pos),
    ) &&
    everyKey(raw.trays, TRAY_IDS, isItemCounts) &&
    Array.isArray(feedSlots) &&
    feedSlots.length === FEED_SLOT_COUNT &&
    feedSlots.every((slot) => slot === null || isOneOf(slot, CAMERA_IDS)) &&
    hasExactKeys(scan, ['done', 'tagged']) &&
    isBool(scan.done) &&
    isUniqueListOf(scan.tagged, DEPOSIT_IDS) &&
    hasExactKeys(deposits, DEPOSIT_IDS) &&
    DEPOSIT_IDS.every((id) => {
      const left = deposits[id];
      return isCount(left) && left <= content.deposits[id].units;
    }) &&
    isMachine(raw.smelter, 'ore') &&
    isMachine(raw.fabricator, 'plates') &&
    isUniqueListOf(raw.logsRead, LOG_IDS) &&
    isProgress(raw.progress)
  );
}

/** How many of an item exist anywhere a droid could have left one. */
function countItem(state: GameState, kind: ItemKind): number {
  let total = 0;
  for (const id of CONTAINER_IDS) total += state.containers[id][kind] ?? 0;
  for (const id of TRAY_IDS) total += state.trays[id][kind] ?? 0;
  for (const id of DROID_IDS) if (state.droids[id].hand === kind) total += 1;
  for (const loose of state.floorItems) if (loose.kind === kind) total += 1;
  return total;
}

/**
 * Nothing in the game is created or destroyed, only moved and turned into something else.
 * So three sums never change, and a save where they have is not one this game wrote:
 * the iron (as rock, ore, plate, servo, or the fitted bulkhead), the fuse, the power cell.
 */
function mattersConserved(state: GameState, content: Content): boolean {
  const perServo = content.recipes.fabricatePlates;
  const ironDeposits = DEPOSIT_IDS.filter((id) => content.deposits[id].yields === 'ironOre');
  const ironAtStart = ironDeposits.reduce((sum, id) => sum + content.deposits[id].units, 0);
  const ironNow =
    ironDeposits.reduce((sum, id) => sum + state.deposits[id], 0) +
    DROID_IDS.reduce((sum, id) => sum + state.droids[id].hopper.ironOre, 0) +
    state.smelter.ore +
    state.fabricator.plates +
    countItem(state, 'plate') +
    perServo * countItem(state, 'servo') +
    (state.doors.bulkhead === 'open' ? perServo : 0);

  const atStart = (kind: ItemKind): number =>
    CONTAINER_IDS.reduce((sum, id) => sum + (content.deck.containers[id].holds[kind] ?? 0), 0);
  const fusesNow = countItem(state, 'fuse') + (state.couplingRepaired ? 1 : 0);
  const revived = DROID_IDS.filter(
    (id) => state.droids[id].functional && !content.deck.droidStarts[id].functional,
  ).length;
  const cellsNow = countItem(state, 'powerCell') + revived;

  return (
    ironNow === ironAtStart &&
    state.progress.ironDelivered <= ironAtStart &&
    fusesNow === atStart('fuse') &&
    cellsNow === atStart('powerCell')
  );
}

/** A machine is either idle with no progress, or part-way through work it has the input for. */
function machinesPlausible(state: GameState, content: Content): boolean {
  const { smelter, fabricator } = state;
  const { smeltSeconds, fabricatePlates, fabricateSeconds } = content.recipes;
  const smelterOk = smelter.running
    ? smelter.ore > 0 && smelter.progress < smeltSeconds
    : smelter.progress === 0;
  const fabricatorOk = fabricator.running
    ? fabricator.plates >= fabricatePlates && fabricator.progress < fabricateSeconds
    : fabricator.progress === 0;
  return smelterOk && fabricatorOk;
}

/** Checks that need the rules: the state has the right shape, but could play produce it? */
function isConsistent(state: GameState, content: Content): boolean {
  if (!state.droids[state.activeDroid].functional) return false;
  if (load(state, content) > supply(state, content)) return false;
  if (!mattersConserved(state, content) || !machinesPlausible(state, content)) return false;
  return DROID_IDS.every((id) => hasClearance(state, content, id, state.droids[id].pos));
}

/**
 * A short code that changes whenever the deck, recipes or any other content changes.
 * Saves are filed under it, so a save made on one layout is never loaded into another.
 */
export function contentFingerprint(content: Content): string {
  const text = JSON.stringify(content);
  let hash = 5381;
  for (let i = 0; i < text.length; i++) hash = ((hash * 33) ^ text.charCodeAt(i)) >>> 0;
  return hash.toString(36);
}

export function serialize(state: GameState): string {
  return JSON.stringify(state);
}

/** The saved state, or null when the text is not a save this game could have written. */
export function parseSave(text: string, content: Content): GameState | null {
  let raw: unknown;
  try {
    raw = JSON.parse(text);
  } catch {
    return null;
  }
  if (!hasValidShape(raw, content)) return null;
  return isConsistent(raw, content) ? raw : null;
}
