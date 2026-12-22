import type { CellKind, Deck } from '../sim/types';

/** Facing angles. See `forward` in sim/nav: 0 faces north (-z). */
export const NORTH = 0;
export const SOUTH = Math.PI;
export const WEST = Math.PI / 2;
export const EAST = -Math.PI / 2;

/**
 * Deck C of the mining ship, with the asteroid it is holding station beside.
 * `#` hull or wall, `.` floor, `~` outside (walkable only by outside-rated droids),
 * `D` a door cell, space is void.
 *
 *            1111111111222222222
 *  01234567890123456789012345678
 */
export const DECK_MAP: readonly string[] = [
  '######################       ', //  0
  '######################       ', //  1
  '##############......##       ', //  2  bridge
  '#####....#####......##       ', //  3  droid bay | bridge
  '#####....#...#......##       ', //  4  droid bay | breaker room | bridge
  '#####....#...#......##       ', //  5
  '#####....#...#......##       ', //  6
  '######D####D####D#####       ', //  7
  '#..D.................#       ', //  8  beyond | bulkhead | corridor
  '######D#####D####D####   ~~  ', //  9
  '#####....#.....#.....#  ~~~~ ', // 10  stores | forge | launch bay
  '#####....#.....#.....#  ~~~~~', // 11
  '#####....#.....#.....D~~~~~~~', // 12  airlock, gantry, asteroid
  '#####....#.....#.....#  ~~~~~', // 13
  '######################  ~~~~ ', // 14
  '######################   ~~  ', // 15
  '######################       ', // 16
];

const KIND_BY_CHAR: Record<string, CellKind> = {
  '#': 'wall',
  '.': 'floor',
  D: 'floor',
  '~': 'outside',
  ' ': 'void',
};

function parseCells(map: readonly string[]): CellKind[][] {
  return map.map((row) => [...row].map((ch) => KIND_BY_CHAR[ch] ?? 'void'));
}

export const DECK: Deck = {
  width: DECK_MAP[0]?.length ?? 0,
  height: DECK_MAP.length,
  cells: parseCells(DECK_MAP),
  rooms: {
    droidBay: { x0: 5, z0: 3, x1: 8, z1: 6 },
    corridor: { x0: 4, z0: 8, x1: 20, z1: 8 },
    breakerRoom: { x0: 10, z0: 4, x1: 12, z1: 6 },
    stores: { x0: 5, z0: 10, x1: 8, z1: 13 },
    bridge: { x0: 14, z0: 2, x1: 19, z1: 6 },
    launchBay: { x0: 16, z0: 10, x1: 20, z1: 13 },
    forge: { x0: 10, z0: 10, x1: 14, z1: 13 },
    gantry: { x0: 22, z0: 12, x1: 23, z1: 12 },
    asteroid: { x0: 24, z0: 9, x1: 28, z1: 15 },
    beyond: { x0: 1, z0: 8, x1: 2, z1: 8 },
  },
  doors: {
    droidBayDoor: { cell: { x: 6, z: 7 }, power: 'none', initial: 'open' },
    breakerDoor: { cell: { x: 11, z: 7 }, power: 'none', initial: 'open' },
    bridgeDoor: { cell: { x: 16, z: 7 }, power: 'doors', initial: 'closed' },
    storesDoor: { cell: { x: 6, z: 9 }, power: 'doors', initial: 'closed' },
    forgeDoor: { cell: { x: 12, z: 9 }, power: 'doors', initial: 'closed' },
    launchBayDoor: { cell: { x: 17, z: 9 }, power: 'doors', initial: 'closed' },
    airlock: { cell: { x: 21, z: 12 }, power: 'launchBay', initial: 'closed' },
    bulkhead: { cell: { x: 3, z: 8 }, power: 'servo', initial: 'closed' },
  },
  // Terminals, lockers and machines are wall-mounted: `cell` is the wall cell they
  // sit in and `facing` points out of the wall toward the room. They are only ever put
  // on walls with no room behind them, so nothing can be used through a wall.
  terminals: {
    breakerPanel: { cell: { x: 11, z: 3 }, facing: SOUTH, circuit: null },
    bridgeConsole: { cell: { x: 16, z: 1 }, facing: SOUTH, circuit: 'bridge' },
    smelterTerminal: { cell: { x: 11, z: 14 }, facing: NORTH, circuit: 'smelter' },
    fabricatorTerminal: { cell: { x: 13, z: 14 }, facing: NORTH, circuit: 'fabricator' },
    logDroidBay: { cell: { x: 7, z: 2 }, facing: SOUTH, circuit: null },
    logStores: { cell: { x: 7, z: 14 }, facing: NORTH, circuit: null },
    logLaunchBay: { cell: { x: 18, z: 14 }, facing: NORTH, circuit: null },
  },
  containers: {
    lockerA: { cell: { x: 4, z: 11 }, facing: EAST, holds: { fuse: 1 } },
    lockerB: { cell: { x: 4, z: 12 }, facing: EAST, holds: { powerCell: 1 } },
  },
  cameras: {
    camCorridor: { cell: { x: 20, z: 8 }, facing: WEST },
    camStores: { cell: { x: 8, z: 10 }, facing: Math.PI * 0.75 },
    camLaunchBay: { cell: { x: 16, z: 10 }, facing: -Math.PI * 0.75 },
    camForge: { cell: { x: 14, z: 10 }, facing: Math.PI * 0.75 },
    camBridge: { cell: { x: 19, z: 6 }, facing: Math.PI * 0.25 },
    camDroidMaint1: { droid: 'maint1' },
    camDroidMiner1: { droid: 'miner1' },
  },
  fixtures: {
    coupling: { x: 12, z: 3 },
    smelterIntake: { x: 10, z: 14 },
    smelterTray: { x: 12, z: 14 },
    fabricatorTray: { x: 14, z: 14 },
    bulkheadMount: { x: 3, z: 8 },
    feedWall: { x: 16, z: 1 },
  },
  droidStarts: {
    maint1: { cell: { x: 6, z: 4 }, facing: SOUTH, kind: 'maintenance', functional: true },
    miner1: { cell: { x: 19, z: 11 }, facing: WEST, kind: 'mining', functional: false },
  },
};
