import { describe, expect, test } from 'vitest';
import { CONTENT } from '../content';
import { CIRCUIT_IDS, DROID_IDS, type CircuitId } from './ids';
import { centre, findPath } from './nav';
import { currentDirective } from './objectives';
import { supply } from './power';
import { createInitialState } from './state';
import { CHECKPOINTS, checkpointState, solve, standCell } from './testkit';
import type { GameState } from './types';

const panelStand = standCell(CONTENT, CONTENT.deck.terminals.breakerPanel.cell);

function expectFinished(state: GameState): void {
  expect(currentDirective(state)).toBe('complete');
  expect(state.doors.bulkhead).toBe('open');
}

/** Every set of breakers whose total cost the given supply can carry. */
function breakerCombinations(limit: number): CircuitId[][] {
  const combos: CircuitId[][] = [];
  for (let mask = 0; mask < 1 << CIRCUIT_IDS.length; mask++) {
    const on = CIRCUIT_IDS.filter((_, i) => (mask & (1 << i)) !== 0);
    const cost = on.reduce((sum, id) => sum + CONTENT.circuits[id].cost, 0);
    if (cost <= limit) combos.push(on);
  }
  return combos;
}

function withOnly(state: GameState, on: CircuitId[]): GameState {
  const next = structuredClone(state);
  for (const id of CIRCUIT_IDS) next.breakers[id] = on.includes(id);
  return next;
}

test('the slice can be finished from a fresh start using only commands', () => {
  const { state } = solve(createInitialState(CONTENT), CONTENT);
  expectFinished(state);
});

test('the slice can be finished with supply left at 3', () => {
  const { state } = solve(createInitialState(CONTENT), CONTENT);
  expect(state.couplingRepaired).toBe(false);
  expect(supply(state, CONTENT)).toBe(3);
});

test('the slice can be finished with the fuse fitted', () => {
  const { state } = solve(createInitialState(CONTENT), CONTENT, { fitFuse: true });
  expectFinished(state);
  expect(state.couplingRepaired).toBe(true);
});

test('checkpoints stop at the directive that follows each step', () => {
  const directives = CHECKPOINTS.map((c) => currentDirective(checkpointState(CONTENT, c)));
  expect(directives).toEqual([
    'findBreakers',
    'accessBridge',
    'checkFeeds',
    'scan',
    'make',
    'fitServo',
    'complete',
  ]);
});

describe.each(CHECKPOINTS)('at checkpoint %s', (checkpoint) => {
  const base = checkpointState(CONTENT, checkpoint);

  test('the breaker panel is reachable by every working droid', () => {
    for (const id of DROID_IDS) {
      if (!base.droids[id].functional) continue;
      expect(findPath(base, CONTENT, id, panelStand), id).not.toBeNull();
    }
  });

  test('the slice can still be finished under every breaker combination supply allows', () => {
    const combos = breakerCombinations(supply(base, CONTENT));
    expect(combos.length).toBeGreaterThan(20);
    for (const on of combos) {
      const { state } = solve(withOnly(base, on), CONTENT);
      expect(currentDirective(state), on.join('+') || 'all off').toBe('complete');
    }
  });
});

describe('awkward states can still be finished', () => {
  test('mining droid on the asteroid with a hopper of slag, launch bay and network off', () => {
    const state = withOnly(checkpointState(CONTENT, 'secondDroid'), []);
    state.scan.done = true;
    state.activeDroid = 'miner1';
    state.doors.airlock = 'open';
    state.droids.miner1.pos = centre(standCell(CONTENT, CONTENT.deposits.dep5.cell));
    state.droids.miner1.hopper = { ironOre: 0, slag: 3 };
    expectFinished(solve(state, CONTENT).state);
  });

  test('maintenance droid holding a plate while the player is in the miner, network off', () => {
    const state = withOnly(checkpointState(CONTENT, 'mine'), []);
    state.activeDroid = 'miner1';
    state.smelter.ore -= 1;
    state.droids.maint1.hand = 'plate';
    expectFinished(solve(state, CONTENT).state);
  });

  test('only just enough iron left in the rock, and a plate lying in the corridor', () => {
    const state = withOnly(checkpointState(CONTENT, 'secondDroid'), []);
    state.scan.done = true;
    state.deposits = { ...state.deposits, dep1: 0, dep3: 1, dep4: 1 };
    state.progress.ironDelivered = 1;
    state.floorItems.push({ kind: 'plate', pos: centre({ x: 9, z: 8 }) });
    expectFinished(solve(state, CONTENT).state);
  });

  test('the servo dropped at the far end of the corridor', () => {
    const state = withOnly(checkpointState(CONTENT, 'make'), []);
    state.trays.fabricatorTray = {};
    state.floorItems.push({ kind: 'servo', pos: centre({ x: 20, z: 8 }) });
    state.droids.maint1.hand = 'fuse';
    expectFinished(solve(state, CONTENT).state);
  });
});
