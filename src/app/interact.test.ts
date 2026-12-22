import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import { centre } from '../sim/nav';
import { createInitialState } from '../sim/state';
import { standCell } from '../sim/testkit';
import type { Cell, GameState } from '../sim/types';
import { pickInteraction, yawToward } from './interact';

const deck = CONTENT.deck;
const fresh = (): GameState => createInitialState(CONTENT);

/** Stand the starting droid beside a target and return the yaw that faces it. */
function facing(state: GameState, target: Cell, stand = standCell(CONTENT, target)): number {
  state.droids.maint1.pos = centre(stand);
  return yawToward(state.droids.maint1.pos, centre(target));
}

/** The corridor cell south of the bridge door. */
const outsideBridge: Cell = {
  x: deck.doors.bridgeDoor.cell.x,
  z: deck.doors.bridgeDoor.cell.z + 1,
};

test('facing a closed powered door offers to open it', () => {
  const state = fresh();
  state.breakers.doors = true;
  const yaw = facing(state, deck.doors.bridgeDoor.cell, outsideBridge);
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.command).toEqual({ type: 'openDoor', door: 'bridgeDoor' });
});

test('facing an unpowered closed door explains why, with nothing to do', () => {
  const state = fresh();
  const yaw = facing(state, deck.doors.bridgeDoor.cell, outsideBridge);
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.command).toBeUndefined();
  expect(found?.prompt).toMatch(/unpowered/i);
});

test('an open door offers nothing', () => {
  const state = fresh();
  const yaw = facing(state, deck.doors.droidBayDoor.cell, { x: 6, z: 6 });
  expect(pickInteraction(state, CONTENT, yaw)).toBeNull();
});

test('facing the breaker panel returns its terminal', () => {
  const state = fresh();
  const yaw = facing(state, deck.terminals.breakerPanel.cell);
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.terminal).toBe('breakerPanel');
  expect(found?.command).toBeUndefined();
});

test('a dead terminal says it has no power and cannot be used', () => {
  const state = fresh();
  state.doors.bridgeDoor = 'open';
  const yaw = facing(state, deck.terminals.bridgeConsole.cell);
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.terminal).toBeUndefined();
  expect(found?.prompt).toMatch(/no power/i);
});

test('a locker is opened first, then offers what it holds', () => {
  const state = fresh();
  const yaw = facing(state, deck.containers.lockerA.cell);
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({
    type: 'openContainer',
    container: 'lockerA',
  });
  state.seenContainers.push('lockerA');
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({
    type: 'take',
    from: { container: 'lockerA', item: 'fuse' },
  });
});

test('holding the fuse at the coupling offers to fit it', () => {
  const state = fresh();
  state.droids.maint1.hand = 'fuse';
  const yaw = facing(state, deck.fixtures.coupling);
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({ type: 'installFuse' });
});

test('at the coupling without the fuse there is a hint and nothing to do', () => {
  const state = fresh();
  const yaw = facing(state, deck.fixtures.coupling);
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.command).toBeUndefined();
  expect(found?.prompt).toMatch(/fuse/i);
});

test('something behind the droid is not offered', () => {
  const state = fresh();
  const yaw = facing(state, deck.terminals.breakerPanel.cell);
  expect(pickInteraction(state, CONTENT, yaw + Math.PI)).toBeNull();
});

test('something out of reach is not offered', () => {
  const state = fresh();
  const panel = deck.terminals.breakerPanel.cell;
  const yaw = facing(state, panel, { x: panel.x, z: panel.z + 3 });
  expect(pickInteraction(state, CONTENT, yaw)).toBeNull();
});

test('the nearer of two things in view wins', () => {
  const state = fresh();
  // Lockers A and B are one above the other on the stores west wall.
  const a = deck.containers.lockerA.cell;
  const b = deck.containers.lockerB.cell;
  state.droids.maint1.pos = { x: a.x + 1.4, z: a.z + 0.6 };
  const yaw = yawToward(state.droids.maint1.pos, { x: a.x + 0.5, z: (a.z + b.z + 1) / 2 });
  expect(pickInteraction(state, CONTENT, yaw)?.command).toMatchObject({ container: 'lockerA' });
  state.droids.maint1.pos = { x: b.x + 1.4, z: b.z + 0.4 };
  expect(pickInteraction(state, CONTENT, yaw)?.command).toMatchObject({ container: 'lockerB' });
});

test('the mining droid at a locker is told it has no hands', () => {
  const state = fresh();
  state.droids.miner1.functional = true;
  state.activeDroid = 'miner1';
  const locker = deck.containers.lockerA.cell;
  state.droids.miner1.pos = centre(standCell(CONTENT, locker));
  const yaw = yawToward(state.droids.miner1.pos, centre(locker));
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.command).toBeUndefined();
  expect(found?.prompt).toMatch(/manipulator/i);
});

test('the broken droid asks for a power cell, and takes one when offered', () => {
  const state = fresh();
  const miner = deck.droidStarts.miner1.cell;
  const yaw = facing(state, miner, { x: miner.x - 1, z: miner.z });
  expect(pickInteraction(state, CONTENT, yaw)?.command).toBeUndefined();
  expect(pickInteraction(state, CONTENT, yaw)?.prompt).toMatch(/power cell/i);
  state.droids.maint1.hand = 'powerCell';
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({
    type: 'repairDroid',
    droid: 'miner1',
  });
});

test('the mining droid at a deposit is offered a held cut', () => {
  const state = fresh();
  state.droids.miner1.functional = true;
  state.activeDroid = 'miner1';
  const deposit = CONTENT.deposits.dep1.cell;
  state.droids.miner1.pos = centre(standCell(CONTENT, deposit));
  const yaw = yawToward(state.droids.miner1.pos, centre(deposit));
  const found = pickInteraction(state, CONTENT, yaw);
  expect(found?.command).toEqual({ type: 'cut', deposit: 'dep1' });
  expect(found?.hold).toBe(true);
});

test('the sealed bulkhead asks for a servo, and takes one when offered', () => {
  const state = fresh();
  const yaw = facing(state, deck.fixtures.bulkheadMount);
  expect(pickInteraction(state, CONTENT, yaw)?.command).toBeUndefined();
  expect(pickInteraction(state, CONTENT, yaw)?.prompt).toMatch(/servo/i);
  state.droids.maint1.hand = 'servo';
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({ type: 'fitServo' });
});

test('an item on the floor at the droid’s feet can be picked up', () => {
  const state = fresh();
  state.floorItems.push({ kind: 'plate', pos: { ...state.droids.maint1.pos } });
  expect(pickInteraction(state, CONTENT, 0)?.command).toEqual({
    type: 'take',
    from: { floorIndex: 0 },
  });
});

test('an item dropped at a locker does not hide what the locker offers', () => {
  const state = fresh();
  state.seenContainers.push('lockerB');
  const yaw = facing(state, deck.containers.lockerB.cell);
  // The droid put the fuse down where it stands, to free its hands for the power cell.
  state.floorItems.push({ kind: 'fuse', pos: { ...state.droids.maint1.pos } });
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({
    type: 'take',
    from: { container: 'lockerB', item: 'powerCell' },
  });
});

test('an item underfoot is offered when what is in front has nothing to do', () => {
  const state = fresh();
  state.seenContainers.push('lockerA');
  state.containers.lockerA = {};
  const yaw = facing(state, deck.containers.lockerA.cell);
  state.floorItems.push({ kind: 'fuse', pos: { ...state.droids.maint1.pos } });
  expect(pickInteraction(state, CONTENT, yaw)?.command).toEqual({
    type: 'take',
    from: { floorIndex: 0 },
  });
});
