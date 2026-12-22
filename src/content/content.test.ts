import { describe, expect, test } from 'vitest';
import {
  CONTAINER_IDS,
  DEPOSIT_IDS,
  DIRECTIVE_IDS,
  DOOR_IDS,
  DROID_IDS,
  LOG_IDS,
  ROOM_IDS,
  TERMINAL_IDS,
} from '../sim/ids';
import { cellKind, centre, distance, roomAt } from '../sim/nav';
import type { Cell } from '../sim/types';
import { DECK_MAP } from './deck';
import { CONTENT } from './index';

function isWalkableKind(cell: Cell): boolean {
  const kind = cellKind(CONTENT, cell);
  return kind === 'floor' || kind === 'outside';
}

function hasWalkableWithinReach(cell: Cell): boolean {
  for (let z = cell.z - 2; z <= cell.z + 2; z++) {
    for (let x = cell.x - 2; x <= cell.x + 2; x++) {
      const other = { x, z };
      if (isWalkableKind(other) && distance(centre(other), centre(cell)) <= CONTENT.reach) {
        return true;
      }
    }
  }
  return false;
}

describe('content', () => {
  test('circuit costs match the spec', () => {
    const costs = Object.fromEntries(
      Object.entries(CONTENT.circuits).map(([id, c]) => [id, c.cost]),
    );
    expect(costs).toEqual({
      lighting: 1,
      doors: 1,
      network: 1,
      bridge: 2,
      launchBay: 2,
      smelter: 2,
      fabricator: 2,
    });
    expect(CONTENT.supply).toEqual({ emergency: 3, repaired: 5 });
  });

  test('every placed thing stands on or beside a walkable cell', () => {
    const placed: [string, Cell][] = [
      ...TERMINAL_IDS.map((id): [string, Cell] => [id, CONTENT.deck.terminals[id].cell]),
      ...CONTAINER_IDS.map((id): [string, Cell] => [id, CONTENT.deck.containers[id].cell]),
      ...DEPOSIT_IDS.map((id): [string, Cell] => [id, CONTENT.deposits[id].cell]),
      ...Object.entries(CONTENT.deck.fixtures),
    ];
    for (const [name, cell] of placed) {
      expect(hasWalkableWithinReach(cell), name).toBe(true);
    }
  });

  test('nothing wall-mounted can be reached from the far side of its wall', () => {
    const mounted: [string, Cell][] = [
      ...TERMINAL_IDS.map((id): [string, Cell] => [id, CONTENT.deck.terminals[id].cell]),
      ...CONTAINER_IDS.map((id): [string, Cell] => [id, CONTENT.deck.containers[id].cell]),
      ...Object.entries(CONTENT.deck.fixtures).filter(([name]) => name !== 'bulkheadMount'),
    ];
    for (const [name, cell] of mounted) {
      const rooms = new Set<string | null>();
      for (let z = cell.z - 2; z <= cell.z + 2; z++) {
        for (let x = cell.x - 2; x <= cell.x + 2; x++) {
          const other = { x, z };
          if (isWalkableKind(other) && distance(centre(other), centre(cell)) <= CONTENT.reach) {
            rooms.add(roomAt(CONTENT, other));
          }
        }
      }
      expect([...rooms], name).toHaveLength(1);
    }
  });

  test('every door cell is a door', () => {
    for (const id of DOOR_IDS) {
      const { cell } = CONTENT.deck.doors[id];
      expect(DECK_MAP[cell.z]?.[cell.x], id).toBe('D');
      const eastWest =
        isWalkableKind({ x: cell.x - 1, z: cell.z }) &&
        isWalkableKind({ x: cell.x + 1, z: cell.z });
      const northSouth =
        isWalkableKind({ x: cell.x, z: cell.z - 1 }) &&
        isWalkableKind({ x: cell.x, z: cell.z + 1 });
      expect(eastWest || northSouth, id).toBe(true);
    }
    const doorCount = DECK_MAP.join('').split('D').length - 1;
    expect(doorCount).toBe(DOOR_IDS.length);
  });

  test('every room rectangle contains at least one walkable cell', () => {
    for (const id of ROOM_IDS) {
      const r = CONTENT.deck.rooms[id];
      let found = false;
      for (let z = r.z0; z <= r.z1; z++) {
        for (let x = r.x0; x <= r.x1; x++) {
          if (isWalkableKind({ x, z })) found = true;
        }
      }
      expect(found, id).toBe(true);
    }
  });

  test('each droid starts inside its stated room', () => {
    const starts = CONTENT.deck.droidStarts;
    expect(roomAt(CONTENT, starts.maint1.cell)).toBe('droidBay');
    expect(starts.maint1).toMatchObject({ kind: 'maintenance', functional: true });
    expect(roomAt(CONTENT, starts.miner1.cell)).toBe('launchBay');
    expect(starts.miner1).toMatchObject({ kind: 'mining', functional: false });
    for (const id of DROID_IDS) {
      expect(cellKind(CONTENT, starts[id].cell), id).toBe('floor');
    }
  });

  test('deposits: three iron, two silicate, readable from their spectra, all on the asteroid', () => {
    const iron = DEPOSIT_IDS.filter((id) => CONTENT.deposits[id].yields === 'ironOre');
    const slag = DEPOSIT_IDS.filter((id) => CONTENT.deposits[id].yields === 'slag');
    expect(iron).toEqual(['dep1', 'dep3', 'dep4']);
    expect(slag).toEqual(['dep2', 'dep5']);
    for (const id of iron) {
      const d = CONTENT.deposits[id];
      expect(d.units).toBe(3);
      expect(d.spectrum.Fe).toBeGreaterThanOrEqual(0.6);
      expect(d.spectrum.Si).toBeLessThanOrEqual(0.2);
    }
    for (const id of slag) {
      const d = CONTENT.deposits[id];
      expect(d.units).toBe(3);
      expect(d.spectrum.Si).toBeGreaterThanOrEqual(0.6);
      expect(d.spectrum.Fe).toBeLessThanOrEqual(0.2);
    }
    for (const id of DEPOSIT_IDS) {
      expect(roomAt(CONTENT, CONTENT.deposits[id].cell), id).toBe('asteroid');
    }
  });

  test('lockers hold one fuse and one power cell', () => {
    expect(CONTENT.deck.containers.lockerA.holds).toEqual({ fuse: 1 });
    expect(CONTENT.deck.containers.lockerB.holds).toEqual({ powerCell: 1 });
    expect(roomNear(CONTENT.deck.containers.lockerA.cell)).toBe('stores');
    expect(roomNear(CONTENT.deck.containers.lockerB.cell)).toBe('stores');
  });

  test('numbers the spec pins', () => {
    expect(CONTENT.hopperCapacity).toBe(3);
    expect(CONTENT.recipes).toEqual({ smeltSeconds: 3, fabricatePlates: 3, fabricateSeconds: 5 });
    expect(CONTENT.reach).toBe(1.6);
    expect(CONTENT.droidKinds).toEqual({
      maintenance: { hands: true, outside: false, cutter: false },
      mining: { hands: false, outside: true, cutter: true },
    });
  });

  test('doors are powered as the design says', () => {
    const doors = CONTENT.deck.doors;
    expect(doors.droidBayDoor).toMatchObject({ power: 'none', initial: 'open' });
    expect(doors.breakerDoor).toMatchObject({ power: 'none', initial: 'open' });
    for (const id of ['storesDoor', 'bridgeDoor', 'launchBayDoor', 'forgeDoor'] as const) {
      expect(doors[id], id).toMatchObject({ power: 'doors', initial: 'closed' });
    }
    expect(doors.airlock).toMatchObject({ power: 'launchBay', initial: 'closed' });
    expect(doors.bulkhead).toMatchObject({ power: 'servo', initial: 'closed' });
  });

  test('terminals draw from the right circuits', () => {
    const t = CONTENT.deck.terminals;
    expect(t.breakerPanel.circuit).toBeNull();
    expect(t.logDroidBay.circuit).toBeNull();
    expect(t.logStores.circuit).toBeNull();
    expect(t.logLaunchBay.circuit).toBeNull();
    expect(t.bridgeConsole.circuit).toBe('bridge');
    expect(t.smelterTerminal.circuit).toBe('smelter');
    expect(t.fabricatorTerminal.circuit).toBe('fabricator');
  });

  test('every directive and log has non-empty copy', () => {
    for (const id of DIRECTIVE_IDS) {
      expect(CONTENT.directives[id].length, id).toBeGreaterThan(0);
    }
    for (const id of LOG_IDS) {
      expect(CONTENT.logs[id].title.length, id).toBeGreaterThan(0);
      expect(CONTENT.logs[id].body.length, id).toBeGreaterThan(0);
    }
    expect(CONTENT.logs.log1.terminal).toBe('logDroidBay');
    expect(CONTENT.logs.log2.terminal).toBe('logStores');
    expect(CONTENT.logs.log3.terminal).toBe('logStores');
    expect(CONTENT.logs.log4.terminal).toBe('logLaunchBay');
    expect(CONTENT.logs.log2.body.toLowerCase()).toContain('fuse');
  });
});

/** The room a wall-mounted thing belongs to: the room of the walkable cell beside it. */
function roomNear(cell: Cell): string | null {
  const neighbours: Cell[] = [
    { x: cell.x + 1, z: cell.z },
    { x: cell.x - 1, z: cell.z },
    { x: cell.x, z: cell.z + 1 },
    { x: cell.x, z: cell.z - 1 },
  ];
  for (const n of neighbours) {
    if (isWalkableKind(n)) return roomAt(CONTENT, n);
  }
  return null;
}
