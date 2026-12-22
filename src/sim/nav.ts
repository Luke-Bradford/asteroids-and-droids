import { DOOR_IDS, ROOM_IDS, type DoorId, type DroidId, type RoomId } from './ids';
import type { Cell, CellKind, Content, GameState, Vec2 } from './types';

export function cellOf(pos: Vec2): Cell {
  return { x: Math.floor(pos.x), z: Math.floor(pos.z) };
}

export function centre(cell: Cell): Vec2 {
  return { x: cell.x + 0.5, z: cell.z + 0.5 };
}

export function sameCell(a: Cell, b: Cell): boolean {
  return a.x === b.x && a.z === b.z;
}

/** Unit vector for a facing angle. 0 faces -z (north); positive turns toward -x (west). */
export function forward(facing: number): Vec2 {
  return { x: -Math.sin(facing), z: -Math.cos(facing) };
}

export function distance(a: Vec2, b: Vec2): number {
  return Math.hypot(a.x - b.x, a.z - b.z);
}

export function cellKind(content: Content, cell: Cell): CellKind {
  return content.deck.cells[cell.z]?.[cell.x] ?? 'void';
}

export function roomAt(content: Content, cell: Cell): RoomId | null {
  for (const id of ROOM_IDS) {
    const r = content.deck.rooms[id];
    if (cell.x >= r.x0 && cell.x <= r.x1 && cell.z >= r.z0 && cell.z <= r.z1) return id;
  }
  return null;
}

export function doorAt(content: Content, cell: Cell): DoorId | null {
  for (const id of DOOR_IDS) {
    if (sameCell(content.deck.doors[id].cell, cell)) return id;
  }
  return null;
}

/** Why a droid cannot stand on a cell, or null when it can. */
export function blockReason(
  state: GameState,
  content: Content,
  droid: DroidId,
  cell: Cell,
): 'blocked' | 'notOutsideRated' | null {
  const kind = cellKind(content, cell);
  if (kind === 'wall' || kind === 'void') return 'blocked';
  if (kind === 'outside' && !content.droidKinds[state.droids[droid].kind].outside) {
    return 'notOutsideRated';
  }
  const door = doorAt(content, cell);
  if (door !== null && state.doors[door] === 'closed') return 'blocked';
  return null;
}

export function walkable(state: GameState, content: Content, droid: DroidId, cell: Cell): boolean {
  return blockReason(state, content, droid, cell) === null;
}

/**
 * Shortest four-way path from the droid's cell to a target cell, as the cells to step
 * onto in order (the start is not included). Empty when already there; null when there
 * is no way through.
 */
export function findPath(
  state: GameState,
  content: Content,
  droid: DroidId,
  to: Cell,
): Cell[] | null {
  const start = cellOf(state.droids[droid].pos);
  if (sameCell(start, to)) return [];
  if (!walkable(state, content, droid, to)) return null;
  const key = (c: Cell): number => c.z * content.deck.width + c.x;
  const cameFrom = new Map<number, Cell | null>([[key(start), null]]);
  const queue: Cell[] = [start];
  for (let head = 0; head < queue.length; head++) {
    const current = queue[head] as Cell;
    if (sameCell(current, to)) {
      const path: Cell[] = [];
      let step: Cell | null = current;
      while (step !== null && !sameCell(step, start)) {
        path.push(step);
        step = cameFrom.get(key(step)) ?? null;
      }
      return path.reverse();
    }
    const neighbours: Cell[] = [
      { x: current.x + 1, z: current.z },
      { x: current.x - 1, z: current.z },
      { x: current.x, z: current.z + 1 },
      { x: current.x, z: current.z - 1 },
    ];
    for (const next of neighbours) {
      if (cameFrom.has(key(next)) || !walkable(state, content, droid, next)) continue;
      cameFrom.set(key(next), current);
      queue.push(next);
    }
  }
  return null;
}

/** Whether a droid is close enough to a cell to act on what is there. */
export function inReach(state: GameState, content: Content, droid: DroidId, cell: Cell): boolean {
  return distance(state.droids[droid].pos, centre(cell)) <= content.reach;
}

/** Half the width of a droid, in cell units. */
export const DROID_RADIUS = 0.3;

/**
 * Whether a droid-sized square centred on a position stands only on cells the droid may
 * enter: not overlapping a wall, a closed door, or ground it is not rated for.
 */
export function hasClearance(
  state: GameState,
  content: Content,
  droid: DroidId,
  pos: Vec2,
): boolean {
  for (const dx of [-DROID_RADIUS, DROID_RADIUS]) {
    for (const dz of [-DROID_RADIUS, DROID_RADIUS]) {
      const cell = { x: Math.floor(pos.x + dx), z: Math.floor(pos.z + dz) };
      if (!walkable(state, content, droid, cell)) return false;
    }
  }
  return true;
}
