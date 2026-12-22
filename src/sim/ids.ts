// Every identifier in the game is defined here, once.

export const ROOM_IDS = [
  'droidBay',
  'corridor',
  'breakerRoom',
  'stores',
  'bridge',
  'launchBay',
  'forge',
  'gantry',
  'asteroid',
  'beyond',
] as const;
export type RoomId = (typeof ROOM_IDS)[number];

export const DOOR_IDS = [
  'droidBayDoor',
  'breakerDoor',
  'storesDoor',
  'bridgeDoor',
  'launchBayDoor',
  'forgeDoor',
  'airlock',
  'bulkhead',
] as const;
export type DoorId = (typeof DOOR_IDS)[number];

export const CIRCUIT_IDS = [
  'lighting',
  'doors',
  'network',
  'bridge',
  'launchBay',
  'smelter',
  'fabricator',
] as const;
export type CircuitId = (typeof CIRCUIT_IDS)[number];

export const DROID_IDS = ['maint1', 'miner1'] as const;
export type DroidId = (typeof DROID_IDS)[number];

export const DROID_KINDS = ['maintenance', 'mining'] as const;
export type DroidKind = (typeof DROID_KINDS)[number];

export const ITEM_KINDS = ['fuse', 'powerCell', 'plate', 'servo'] as const;
export type ItemKind = (typeof ITEM_KINDS)[number];

export const ORE_KINDS = ['ironOre', 'slag'] as const;
export type OreKind = (typeof ORE_KINDS)[number];

export const TERMINAL_IDS = [
  'breakerPanel',
  'bridgeConsole',
  'smelterTerminal',
  'fabricatorTerminal',
  'logDroidBay',
  'logStores',
  'logLaunchBay',
] as const;
export type TerminalId = (typeof TERMINAL_IDS)[number];

export const CAMERA_IDS = [
  'camCorridor',
  'camStores',
  'camLaunchBay',
  'camForge',
  'camBridge',
  'camDroidMaint1',
  'camDroidMiner1',
] as const;
export type CameraId = (typeof CAMERA_IDS)[number];

export const DEPOSIT_IDS = ['dep1', 'dep2', 'dep3', 'dep4', 'dep5'] as const;
export type DepositId = (typeof DEPOSIT_IDS)[number];

export const CONTAINER_IDS = ['lockerA', 'lockerB'] as const;
export type ContainerId = (typeof CONTAINER_IDS)[number];

export const TRAY_IDS = ['smelterTray', 'fabricatorTray'] as const;
export type TrayId = (typeof TRAY_IDS)[number];

export const LOG_IDS = ['log1', 'log2', 'log3', 'log4'] as const;
export type LogId = (typeof LOG_IDS)[number];

export const DIRECTIVE_IDS = [
  'findBreakers',
  'powerBridge',
  'accessBridge',
  'checkFeeds',
  'repairMiner',
  'transfer',
  'scan',
  'mine',
  'make',
  'fitServo',
  'complete',
] as const;
export type DirectiveId = (typeof DIRECTIVE_IDS)[number];

export const SPECTRUM_LINES = ['Fe', 'Si', 'Mg', 'Ni'] as const;
export type SpectrumLine = (typeof SPECTRUM_LINES)[number];

export const FEED_SLOT_COUNT = 4;
