import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import { centre, findPath, walkable } from './nav';
import { createInitialState } from './state';
import { applyCommand } from './step';
import { at, deepFreeze, must, reasonOf, standCell } from './testkit';
import type { GameState } from './types';

const deck = CONTENT.deck;
const panelStand = standCell(CONTENT, deck.terminals.breakerPanel.cell);
const consoleStand = standCell(CONTENT, deck.terminals.bridgeConsole.cell);
// The corridor cell outside the bridge door.
const outsideBridgeDoor = { x: deck.doors.bridgeDoor.cell.x, z: deck.doors.bridgeDoor.cell.z + 1 };

function withBreaker(state: GameState, circuit: 'doors' | 'bridge'): GameState {
  const atPanel = at(state, 'maint1', panelStand);
  const toggled = must(applyCommand(atPanel, { type: 'toggleBreaker', circuit }, CONTENT));
  return { ...toggled, droids: { ...toggled.droids, maint1: state.droids.maint1 } };
}

test('a path exists from the starting droid to the breaker panel with every breaker off', () => {
  const state = createInitialState(CONTENT);
  const path = findPath(state, CONTENT, 'maint1', panelStand);
  expect(path).not.toBeNull();
  expect(path?.at(-1)).toEqual(panelStand);
});

test('there is no path to the bridge console until the bridge door is opened', () => {
  let state = createInitialState(CONTENT);
  expect(findPath(state, CONTENT, 'maint1', consoleStand)).toBeNull();
  state = withBreaker(state, 'doors');
  state = at(state, 'maint1', outsideBridgeDoor);
  state = must(applyCommand(state, { type: 'openDoor', door: 'bridgeDoor' }, CONTENT));
  expect(findPath(state, CONTENT, 'maint1', consoleStand)).not.toBeNull();
});

test('a powered door will not open with the doors breaker off, and opens with it on', () => {
  let state = at(createInitialState(CONTENT), 'maint1', outsideBridgeDoor);
  const refused = applyCommand(state, { type: 'openDoor', door: 'bridgeDoor' }, CONTENT);
  expect(reasonOf(refused)).toBe('noPower');
  state = withBreaker(state, 'doors');
  state = must(applyCommand(state, { type: 'openDoor', door: 'bridgeDoor' }, CONTENT));
  expect(state.doors.bridgeDoor).toBe('open');
});

test('an opened door stays open and walkable after the doors breaker is turned off', () => {
  let state = at(createInitialState(CONTENT), 'maint1', outsideBridgeDoor);
  state = withBreaker(state, 'doors');
  state = must(applyCommand(state, { type: 'openDoor', door: 'bridgeDoor' }, CONTENT));
  state = withBreaker(state, 'doors');
  expect(state.breakers.doors).toBe(false);
  expect(state.doors.bridgeDoor).toBe('open');
  expect(walkable(state, CONTENT, 'maint1', deck.doors.bridgeDoor.cell)).toBe(true);
});

test('opening a door that is already open is refused as already done', () => {
  const state = at(createInitialState(CONTENT), 'maint1', { x: 6, z: 6 });
  const result = applyCommand(state, { type: 'openDoor', door: 'droidBayDoor' }, CONTENT);
  expect(reasonOf(result)).toBe('alreadyDone');
});

test('the sealed bulkhead cannot be opened as a door', () => {
  let state = withBreaker(createInitialState(CONTENT), 'doors');
  state = at(state, 'maint1', { x: 4, z: 8 });
  const result = applyCommand(state, { type: 'openDoor', door: 'bulkhead' }, CONTENT);
  expect(reasonOf(result)).toBe('noPower');
});

test('moving into a wall is blocked', () => {
  const state = createInitialState(CONTENT);
  const result = applyCommand(
    state,
    { type: 'move', pos: centre({ x: 0, z: 0 }), facing: 0 },
    CONTENT,
  );
  expect(reasonOf(result)).toBe('blocked');
});

test('moving through a closed door is blocked', () => {
  const state = createInitialState(CONTENT);
  const result = applyCommand(
    state,
    { type: 'move', pos: centre(deck.doors.bridgeDoor.cell), facing: 0 },
    CONTENT,
  );
  expect(reasonOf(result)).toBe('blocked');
});

test('the maintenance droid cannot move onto an outside cell', () => {
  const state = createInitialState(CONTENT);
  const gantry = { x: deck.rooms.gantry.x0, z: deck.rooms.gantry.z0 };
  const result = applyCommand(state, { type: 'move', pos: centre(gantry), facing: 0 }, CONTENT);
  expect(reasonOf(result)).toBe('notOutsideRated');
});

test('a move onto open floor updates position and facing', () => {
  const state = createInitialState(CONTENT);
  const next = must(
    applyCommand(state, { type: 'move', pos: { x: 7.2, z: 5.1 }, facing: 1 }, CONTENT),
  );
  expect(next.droids.maint1.pos).toEqual({ x: 7.2, z: 5.1 });
  expect(next.droids.maint1.facing).toBe(1);
});

test('toggling a breaker out of reach is refused', () => {
  const state = createInitialState(CONTENT);
  const result = applyCommand(state, { type: 'toggleBreaker', circuit: 'doors' }, CONTENT);
  expect(reasonOf(result)).toBe('outOfReach');
});

test('applying a command does not change the state it was given', () => {
  const state = deepFreeze(at(createInitialState(CONTENT), 'maint1', panelStand));
  const next = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'doors' }, CONTENT));
  expect(state.breakers.doors).toBe(false);
  expect(next.breakers.doors).toBe(true);
});

test('using the bridge console needs power and records that the bridge was accessed', () => {
  let state = createInitialState(CONTENT);
  state = at(state, 'maint1', consoleStand);
  const dead = applyCommand(state, { type: 'useTerminal', terminal: 'bridgeConsole' }, CONTENT);
  expect(reasonOf(dead)).toBe('noPower');
  state = withBreaker(state, 'bridge');
  state = must(applyCommand(state, { type: 'useTerminal', terminal: 'bridgeConsole' }, CONTENT));
  expect(state.progress.bridgeAccessed).toBe(true);
});

test('reading a log twice records it once', () => {
  const stand = standCell(CONTENT, deck.terminals.logDroidBay.cell);
  let state = at(createInitialState(CONTENT), 'maint1', stand);
  state = must(applyCommand(state, { type: 'readLog', log: 'log1' }, CONTENT));
  state = must(applyCommand(state, { type: 'readLog', log: 'log1' }, CONTENT));
  expect(state.logsRead).toEqual(['log1']);
});

test('a command this build does not handle yet is refused as invalid', () => {
  const state = createInitialState(CONTENT);
  // @ts-expect-error deliberately not a real command
  const result = applyCommand(state, { type: 'selfDestruct' }, CONTENT);
  expect(reasonOf(result)).toBe('invalid');
});

test('a move that would leave the droid overlapping a wall is blocked', () => {
  const state = createInitialState(CONTENT);
  // Inside a floor cell of the droid bay, but closer to its west wall than the droid is wide.
  const result = applyCommand(
    state,
    { type: 'move', pos: { x: 5.05, z: 3.5 }, facing: 0 },
    CONTENT,
  );
  expect(reasonOf(result)).toBe('blocked');
});
