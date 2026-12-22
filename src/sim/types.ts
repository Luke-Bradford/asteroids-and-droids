import type {
  CameraId,
  CircuitId,
  ContainerId,
  DepositId,
  DirectiveId,
  DoorId,
  DroidId,
  DroidKind,
  ItemKind,
  LogId,
  OreKind,
  RoomId,
  SpectrumLine,
  TerminalId,
  TrayId,
} from './ids';

/** A grid cell. Integers. */
export interface Cell {
  x: number;
  z: number;
}

/** A position in cell units. The centre of cell (x, z) is (x + 0.5, z + 0.5). */
export interface Vec2 {
  x: number;
  z: number;
}

export type CellKind = 'wall' | 'floor' | 'outside' | 'void';
export type DoorPower = 'none' | 'doors' | 'launchBay' | 'servo';
export type DoorState = 'open' | 'closed';

export interface Capabilities {
  hands: boolean;
  outside: boolean;
  cutter: boolean;
}

export interface Rect {
  x0: number;
  z0: number;
  x1: number;
  z1: number;
}

export type ItemCounts = Partial<Record<ItemKind, number>>;

export type CameraDef = { cell: Cell; facing: number } | { droid: DroidId };

export interface Deck {
  width: number;
  height: number;
  /** Indexed cells[z][x]. */
  cells: CellKind[][];
  rooms: Record<RoomId, Rect>;
  doors: Record<DoorId, { cell: Cell; power: DoorPower; initial: DoorState }>;
  terminals: Record<TerminalId, { cell: Cell; facing: number; circuit: CircuitId | null }>;
  containers: Record<ContainerId, { cell: Cell; facing: number; holds: ItemCounts }>;
  cameras: Record<CameraId, CameraDef>;
  fixtures: {
    coupling: Cell;
    smelterIntake: Cell;
    smelterTray: Cell;
    fabricatorTray: Cell;
    bulkheadMount: Cell;
    feedWall: Cell;
  };
  droidStarts: Record<
    DroidId,
    { cell: Cell; facing: number; kind: DroidKind; functional: boolean }
  >;
}

export interface Content {
  deck: Deck;
  circuits: Record<CircuitId, { cost: number; label: string }>;
  supply: { emergency: number; repaired: number };
  droidKinds: Record<DroidKind, Capabilities>;
  deposits: Record<
    DepositId,
    { cell: Cell; yields: OreKind; units: number; spectrum: Record<SpectrumLine, number> }
  >;
  recipes: { smeltSeconds: number; fabricatePlates: number; fabricateSeconds: number };
  hopperCapacity: number;
  reach: number;
  /** What the bridge's four feed monitors show before the player chooses. */
  defaultFeeds: (CameraId | null)[];
  logs: Record<LogId, { terminal: TerminalId; title: string; body: string }>;
  directives: Record<DirectiveId, string>;
}

export interface DroidState {
  kind: DroidKind;
  pos: Vec2;
  facing: number;
  functional: boolean;
  hand: ItemKind | null;
  hopper: Record<OreKind, number>;
}

export interface GameState {
  version: 1;
  activeDroid: DroidId;
  droids: Record<DroidId, DroidState>;
  couplingRepaired: boolean;
  breakers: Record<CircuitId, boolean>;
  doors: Record<DoorId, DoorState>;
  containers: Record<ContainerId, ItemCounts>;
  seenContainers: ContainerId[];
  floorItems: { kind: ItemKind; pos: Vec2 }[];
  trays: Record<TrayId, ItemCounts>;
  feedSlots: (CameraId | null)[];
  scan: { done: boolean; tagged: DepositId[] };
  /** Units remaining in each deposit. */
  deposits: Record<DepositId, number>;
  smelter: { ore: number; running: boolean; progress: number };
  fabricator: { plates: number; running: boolean; progress: number };
  logsRead: LogId[];
  progress: {
    breakerUsed: boolean;
    bridgeAccessed: boolean;
    launchCamViewed: boolean;
    transferred: boolean;
    ironDelivered: number;
    servoMade: boolean;
  };
}

export type TakeSource =
  { container: ContainerId; item: ItemKind } | { tray: TrayId } | { floorIndex: number };

/** Every command acts for the active droid. */
export type Command =
  | { type: 'move'; pos: Vec2; facing: number }
  | { type: 'toggleBreaker'; circuit: CircuitId }
  | { type: 'openDoor'; door: DoorId }
  | { type: 'useTerminal'; terminal: TerminalId }
  | { type: 'readLog'; log: LogId }
  | { type: 'openContainer'; container: ContainerId }
  | { type: 'take'; from: TakeSource }
  | { type: 'drop' }
  | { type: 'installFuse' }
  | { type: 'repairDroid'; droid: DroidId }
  | { type: 'transfer'; terminal: TerminalId; to: DroidId }
  | { type: 'setFeed'; slot: number; camera: CameraId | null }
  | { type: 'viewFeeds' }
  | { type: 'runScan' }
  | { type: 'toggleTag'; deposit: DepositId }
  | { type: 'cut'; deposit: DepositId }
  | { type: 'dumpHopper' }
  | { type: 'startSmelter' }
  | { type: 'loadPlate' }
  | { type: 'startFabricator' }
  | { type: 'fitServo' };

export type CommandType = Command['type'];

export type RejectReason =
  | 'outOfReach'
  | 'noPower'
  | 'insufficientSupply'
  | 'blocked'
  | 'notOutsideRated'
  | 'noHands'
  | 'noCutter'
  | 'handFull'
  | 'handEmpty'
  | 'wrongItem'
  | 'notFunctional'
  | 'networkOffline'
  | 'hopperFull'
  | 'hopperEmpty'
  | 'depleted'
  | 'nothingToDo'
  | 'alreadyDone'
  | 'invalid';

export type Result = { ok: true; state: GameState } | { ok: false; reason: RejectReason };
