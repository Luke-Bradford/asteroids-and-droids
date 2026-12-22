import type {
  CameraId,
  ContainerId,
  DoorId,
  DroidId,
  ItemKind,
  OreKind,
  RoomId,
  TerminalId,
} from '../sim/ids';
import type { RejectReason } from '../sim/types';

// Names shown to the player. Rules never read these.

export const TERMINAL_LABELS: Record<TerminalId, string> = {
  breakerPanel: 'BREAKER PANEL',
  bridgeConsole: 'BRIDGE CONSOLE',
  smelterTerminal: 'SMELTER',
  fabricatorTerminal: 'FABRICATOR',
  logDroidBay: 'DECK LOG',
  logStores: 'STORES LOG',
  logLaunchBay: 'BAY LOG',
};

export const ROOM_LABELS: Record<RoomId, string> = {
  droidBay: 'Droid bay',
  corridor: 'Corridor',
  breakerRoom: 'Breaker room',
  stores: 'Stores',
  bridge: 'Bridge',
  launchBay: 'Launch bay',
  forge: 'Forge',
  gantry: 'Gantry',
  asteroid: 'Asteroid',
  beyond: 'Unknown',
};

export const DOOR_LABELS: Record<DoorId, string> = {
  droidBayDoor: 'Droid bay door',
  breakerDoor: 'Breaker room door',
  storesDoor: 'Stores door',
  bridgeDoor: 'Bridge door',
  launchBayDoor: 'Launch bay door',
  forgeDoor: 'Forge door',
  airlock: 'Airlock',
  bulkhead: 'Sealed bulkhead',
};

export const DROID_LABELS: Record<DroidId, string> = {
  maint1: 'M-1 MAINTENANCE',
  miner1: 'K-1 MINING',
};

export const ITEM_LABELS: Record<ItemKind, string> = {
  fuse: 'coupling fuse',
  powerCell: 'power cell',
  plate: 'iron plate',
  servo: 'bulkhead servo',
};

export const ORE_LABELS: Record<OreKind, string> = {
  ironOre: 'iron ore',
  slag: 'slag',
};

export const CONTAINER_LABELS: Record<ContainerId, string> = {
  lockerA: 'Locker A',
  lockerB: 'Locker B',
};

export const CAMERA_LABELS: Record<CameraId, string> = {
  camCorridor: 'CAM 1 CORRIDOR',
  camStores: 'CAM 2 STORES',
  camLaunchBay: 'CAM 3 LAUNCH BAY',
  camForge: 'CAM 4 FORGE',
  camBridge: 'CAM 5 BRIDGE',
  camDroidMaint1: 'M-1 EYE',
  camDroidMiner1: 'K-1 EYE',
};

/** What the droid reports when an action is refused. */
export const REJECT_MESSAGES: Record<RejectReason, string> = {
  outOfReach: 'Out of reach',
  noPower: 'No power',
  insufficientSupply: 'Insufficient supply',
  blocked: 'Blocked',
  notOutsideRated: 'Unit not rated for vacuum',
  noHands: 'No manipulators on this unit',
  noCutter: 'No cutter on this unit',
  handFull: 'Hands full',
  handEmpty: 'Nothing held',
  wrongItem: 'Wrong part',
  notFunctional: 'Unit not responding',
  networkOffline: 'Network offline',
  hopperFull: 'Hopper full',
  hopperEmpty: 'Hopper empty',
  depleted: 'Worked out',
  nothingToDo: 'Nothing to do',
  alreadyDone: 'Already done',
  invalid: 'Fault',
};

/** Shown when the mouse cannot be captured, as over Remote Desktop. */
export const DRAG_LOOK_NOTICE = 'Mouse capture not working here. Hold left button and drag to look';

export const CONTROLS_HELP: readonly [string, string][] = [
  ['W A S D', 'move'],
  ['Mouse', 'look. In drag mode, hold the left button'],
  ['Arrow keys', 'look'],
  ['E', 'use, take, fit. Hold to cut'],
  ['Q', 'put down what is held'],
  ['Esc', 'system menu, or unplug from a terminal'],
];

/** Room names short enough to fit on the bridge's deck map. */
export const ROOM_MAP_LABELS: Record<RoomId, string> = {
  droidBay: 'BAY',
  corridor: 'CORRIDOR',
  breakerRoom: 'PWR',
  stores: 'STORES',
  bridge: 'BRIDGE',
  launchBay: 'LAUNCH',
  forge: 'FORGE',
  gantry: '',
  asteroid: 'ROCK',
  beyond: '',
};
