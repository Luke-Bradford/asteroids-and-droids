import { ROOM_IDS, type RoomId } from './ids';
import type { Cell, CellKind, Content, Vec2 } from './types';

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
