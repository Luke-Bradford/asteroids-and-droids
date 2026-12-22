import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import { createInitialState } from '../sim/state';
import type { GameState } from '../sim/types';
import { DROID_RADIUS, resolveMove } from './collision';

const fresh = (): GameState => createInitialState(CONTENT);

// The droid bay is x 5..8, z 3..6. Its north wall face is at z = 3.
const BAY_NORTH_FACE = 3;

test('moving along open floor arrives exactly', () => {
  const end = resolveMove(fresh(), CONTENT, 'maint1', { x: 6.5, z: 4.5 }, { x: 1, z: 0.5 });
  expect(end.x).toBeCloseTo(7.5, 6);
  expect(end.z).toBeCloseTo(5, 6);
});

test('moving into a wall stops one droid radius short of it', () => {
  const end = resolveMove(fresh(), CONTENT, 'maint1', { x: 6.5, z: 4.5 }, { x: 0, z: -1.4 });
  expect(end.z).toBeCloseTo(BAY_NORTH_FACE + DROID_RADIUS, 2);
  expect(end.z).toBeGreaterThan(BAY_NORTH_FACE + DROID_RADIUS - 1e-9);
  expect(end.x).toBeCloseTo(6.5, 6);
});

test('moving diagonally into a wall slides along it', () => {
  const end = resolveMove(fresh(), CONTENT, 'maint1', { x: 6.5, z: 3.5 }, { x: 1, z: -1 });
  expect(end.x).toBeCloseTo(7.5, 6);
  expect(end.z).toBeCloseTo(BAY_NORTH_FACE + DROID_RADIUS, 2);
});

test('a single 50-cell move toward a wall does not pass through it', () => {
  const north = resolveMove(fresh(), CONTENT, 'maint1', { x: 6.5, z: 4.5 }, { x: 0, z: -50 });
  expect(north.z).toBeCloseTo(BAY_NORTH_FACE + DROID_RADIUS, 2);
  // Along the corridor (z = 8, x 4..20): the east end wall face is at x = 21.
  const east = resolveMove(fresh(), CONTENT, 'maint1', { x: 5.5, z: 8.5 }, { x: 50, z: 0 });
  expect(east.x).toBeCloseTo(21 - DROID_RADIUS, 2);
  expect(east.z).toBeCloseTo(8.5, 6);
});

test('a closed door blocks and the same door open does not', () => {
  const door = CONTENT.deck.doors.bridgeDoor.cell; // (16, 7); the corridor is south of it
  const from = { x: door.x + 0.5, z: door.z + 1.5 };
  const closed = fresh();
  const stopped = resolveMove(closed, CONTENT, 'maint1', from, { x: 0, z: -2 });
  expect(stopped.z).toBeCloseTo(door.z + 1 + DROID_RADIUS, 2);

  const open = fresh();
  open.doors.bridgeDoor = 'open';
  const through = resolveMove(open, CONTENT, 'maint1', from, { x: 0, z: -2 });
  expect(through.z).toBeCloseTo(from.z - 2, 6);
});

test('the maintenance droid is stopped at the edge of outside cells; the miner is not', () => {
  const state = fresh();
  state.doors.airlock = 'open';
  const airlock = CONTENT.deck.doors.airlock.cell; // (21, 12); outside begins at x = 22
  const from = { x: airlock.x - 0.5, z: airlock.z + 0.5 };
  const maint = resolveMove(state, CONTENT, 'maint1', from, { x: 3, z: 0 });
  expect(maint.x).toBeCloseTo(airlock.x + 1 - DROID_RADIUS, 2);
  const miner = resolveMove(state, CONTENT, 'miner1', from, { x: 3, z: 0 });
  expect(miner.x).toBeCloseTo(from.x + 3, 6);
});

test('a droid squeezed against a corner does not move into either wall', () => {
  const corner = { x: 5 + DROID_RADIUS, z: BAY_NORTH_FACE + DROID_RADIUS };
  const end = resolveMove(fresh(), CONTENT, 'maint1', corner, { x: -1, z: -1 });
  expect(end.x).toBeCloseTo(corner.x, 2);
  expect(end.z).toBeCloseTo(corner.z, 2);
});
