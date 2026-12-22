// Test support only. Nothing in the game imports this file.
import type { DroidId } from './ids';
import { cellKind, centre } from './nav';
import type { Cell, Content, GameState, Result } from './types';

/** The state from an accepted command; throws with the reason when it was rejected. */
export function must(result: Result): GameState {
  if (!result.ok) throw new Error(`command rejected: ${result.reason}`);
  return result.state;
}

/** The rejection reason, or null when the command was accepted. */
export function reasonOf(result: Result): string | null {
  return result.ok ? null : result.reason;
}

/** A copy of the state with a droid standing at the centre of a cell. */
export function at(state: GameState, droid: DroidId, cell: Cell): GameState {
  const next = structuredClone(state);
  next.droids[droid].pos = centre(cell);
  return next;
}

/** A walkable cell directly beside a target cell, for standing at wall-mounted things. */
export function standCell(content: Content, target: Cell): Cell {
  const neighbours: Cell[] = [
    { x: target.x, z: target.z + 1 },
    { x: target.x, z: target.z - 1 },
    { x: target.x + 1, z: target.z },
    { x: target.x - 1, z: target.z },
  ];
  for (const n of neighbours) {
    const kind = cellKind(content, n);
    if (kind === 'floor' || kind === 'outside') return n;
  }
  throw new Error(`no walkable cell beside ${target.x},${target.z}`);
}

export function deepFreeze<T>(value: T): T {
  if (value !== null && typeof value === 'object' && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const inner of Object.values(value)) deepFreeze(inner);
  }
  return value;
}
