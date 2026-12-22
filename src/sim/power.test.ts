import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import { TERMINAL_IDS } from './ids';
import { load, supply, terminalLive } from './power';
import { createInitialState } from './state';
import { applyCommand } from './step';
import { at, must, reasonOf, standCell } from './testkit';
import type { GameState } from './types';

function atPanel(): GameState {
  const panel = CONTENT.deck.terminals.breakerPanel.cell;
  return at(createInitialState(CONTENT), 'maint1', standCell(CONTENT, panel));
}

test('starts with supply 3 and load 0', () => {
  const state = createInitialState(CONTENT);
  expect(supply(state, CONTENT)).toBe(3);
  expect(load(state, CONTENT)).toBe(0);
});

test('doors plus bridge fills the budget, a third circuit is refused', () => {
  let state = atPanel();
  state = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'doors' }, CONTENT));
  state = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'bridge' }, CONTENT));
  expect(load(state, CONTENT)).toBe(3);
  const refused = applyCommand(state, { type: 'toggleBreaker', circuit: 'network' }, CONTENT);
  expect(reasonOf(refused)).toBe('insufficientSupply');
  expect(state.breakers.network).toBe(false);
  expect(state.progress.breakerUsed).toBe(true);
});

test('a breaker can always be turned off', () => {
  let state = atPanel();
  state = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'doors' }, CONTENT));
  state = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'bridge' }, CONTENT));
  state = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'bridge' }, CONTENT));
  expect(state.breakers.bridge).toBe(false);
  expect(load(state, CONTENT)).toBe(1);
});

test('supply is 5 once the coupling is repaired', () => {
  const state = { ...createInitialState(CONTENT), couplingRepaired: true };
  expect(supply(state, CONTENT)).toBe(5);
});

test('breaker panel and log terminals are live with every breaker off', () => {
  const state = createInitialState(CONTENT);
  const live = TERMINAL_IDS.filter((id) => terminalLive(state, CONTENT, id));
  expect(live).toEqual(['breakerPanel', 'logDroidBay', 'logStores', 'logLaunchBay']);
});

test('the bridge console is live only with the bridge breaker on', () => {
  let state = atPanel();
  expect(terminalLive(state, CONTENT, 'bridgeConsole')).toBe(false);
  state = must(applyCommand(state, { type: 'toggleBreaker', circuit: 'bridge' }, CONTENT));
  expect(terminalLive(state, CONTENT, 'bridgeConsole')).toBe(true);
});
