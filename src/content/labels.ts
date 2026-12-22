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
