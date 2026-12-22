import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import type { CircuitId, DepositId } from './ids';
import { createInitialState } from './state';
import { advance, applyCommand } from './step';
import { at, must, reasonOf, standCell } from './testkit';
import type { Command, GameState } from './types';

const deck = CONTENT.deck;
const byConsole = standCell(CONTENT, deck.terminals.bridgeConsole.cell);
const byIntake = standCell(CONTENT, deck.fixtures.smelterIntake);
const bySmelter = standCell(CONTENT, deck.terminals.smelterTerminal.cell);
const byFabricator = standCell(CONTENT, deck.terminals.fabricatorTerminal.cell);
const byFabTray = standCell(CONTENT, deck.fixtures.fabricatorTray);
const byBulkhead = standCell(CONTENT, deck.fixtures.bulkheadMount);

const byDeposit = (id: DepositId) => standCell(CONTENT, CONTENT.deposits[id].cell);

function run(state: GameState, ...commands: Command[]): GameState {
  return commands.reduce((s, c) => must(applyCommand(s, c, CONTENT)), state);
}

function withBreakers(state: GameState, ...circuits: CircuitId[]): GameState {
  const next = structuredClone(state);
  for (const c of circuits) next.breakers[c] = true;
  return next;
}

/** The mining droid, repaired and in use. */
function asMiner(): GameState {
  const state = createInitialState(CONTENT);
  state.droids.miner1.functional = true;
  state.activeDroid = 'miner1';
  return state;
}

const cut = (deposit: DepositId): Command => ({ type: 'cut', deposit });

test('cutting an iron deposit fills the hopper to 3, then the hopper is full', () => {
  let state = at(asMiner(), 'miner1', byDeposit('dep1'));
  state = run(state, cut('dep1'), cut('dep1'));
  state = run(at(state, 'miner1', byDeposit('dep3')), cut('dep3'));
  expect(state.droids.miner1.hopper).toEqual({ ironOre: 3, slag: 0 });
  expect(reasonOf(applyCommand(state, cut('dep3'), CONTENT))).toBe('hopperFull');
});

test('cutting a silicate deposit yields slag', () => {
  const state = run(at(asMiner(), 'miner1', byDeposit('dep2')), cut('dep2'));
  expect(state.droids.miner1.hopper).toEqual({ ironOre: 0, slag: 1 });
});

test('a deposit is depleted after 3 cuts', () => {
  let state = at(asMiner(), 'miner1', byDeposit('dep4'));
  state = run(state, cut('dep4'), cut('dep4'), cut('dep4'));
  expect(state.deposits.dep4).toBe(0);
  state.droids.miner1.hopper = { ironOre: 0, slag: 0 };
  expect(reasonOf(applyCommand(state, cut('dep4'), CONTENT))).toBe('depleted');
});

test('cutting needs a cutter and needs the deposit in reach', () => {
  const maint = at(createInitialState(CONTENT), 'maint1', byIntake);
  expect(reasonOf(applyCommand(maint, cut('dep1'), CONTENT))).toBe('noCutter');
  const far = at(asMiner(), 'miner1', byDeposit('dep5'));
  expect(reasonOf(applyCommand(far, cut('dep3'), CONTENT))).toBe('outOfReach');
});

test('dumping 2 iron and 1 slag feeds the smelter 2 ore and discards the slag', () => {
  let state = at(asMiner(), 'miner1', byIntake);
  state.droids.miner1.hopper = { ironOre: 2, slag: 1 };
  state = run(state, { type: 'dumpHopper' });
  expect(state.smelter.ore).toBe(2);
  expect(state.progress.ironDelivered).toBe(2);
  expect(state.droids.miner1.hopper).toEqual({ ironOre: 0, slag: 0 });
});

test('dumping an empty hopper is refused', () => {
  const state = at(asMiner(), 'miner1', byIntake);
  expect(reasonOf(applyCommand(state, { type: 'dumpHopper' }, CONTENT))).toBe('hopperEmpty');
});

test('the smelter makes one plate per 3 powered seconds and pauses without power', () => {
  let state = withBreakers(at(createInitialState(CONTENT), 'maint1', bySmelter), 'smelter');
  state.smelter.ore = 2;
  state = run(state, { type: 'startSmelter' });
  state = advance(state, 3, CONTENT);
  expect(state.trays.smelterTray.plate).toBe(1);
  expect(state.smelter.ore).toBe(1);
  state = advance(state, 2.5, CONTENT);
  expect(state.trays.smelterTray.plate).toBe(1);

  const unpowered = structuredClone(state);
  unpowered.breakers.smelter = false;
  const waited = advance(unpowered, 60, CONTENT);
  expect(waited.trays.smelterTray.plate).toBe(1);
  expect(waited.smelter.progress).toBe(2.5);

  const repowered = structuredClone(waited);
  repowered.breakers.smelter = true;
  const done = advance(repowered, 0.5, CONTENT);
  expect(done.trays.smelterTray.plate).toBe(2);
  expect(done.smelter).toEqual({ ore: 0, running: false, progress: 0 });
});

test('the smelter will not start without power or without ore', () => {
  const unpowered = at(createInitialState(CONTENT), 'maint1', bySmelter);
  unpowered.smelter.ore = 1;
  expect(reasonOf(applyCommand(unpowered, { type: 'startSmelter' }, CONTENT))).toBe('noPower');
  const empty = withBreakers(at(createInitialState(CONTENT), 'maint1', bySmelter), 'smelter');
  expect(reasonOf(applyCommand(empty, { type: 'startSmelter' }, CONTENT))).toBe('nothingToDo');
});

test('plates are loaded into the fabricator by hand', () => {
  let state = at(createInitialState(CONTENT), 'maint1', byFabTray);
  state.droids.maint1.hand = 'plate';
  state = run(state, { type: 'loadPlate' });
  expect(state.fabricator.plates).toBe(1);
  expect(state.droids.maint1.hand).toBeNull();
  expect(reasonOf(applyCommand(state, { type: 'loadPlate' }, CONTENT))).toBe('handEmpty');
});

test('the fabricator needs 3 plates and 5 powered seconds to make a servo', () => {
  let state = withBreakers(at(createInitialState(CONTENT), 'maint1', byFabricator), 'fabricator');
  state.fabricator.plates = 2;
  expect(reasonOf(applyCommand(state, { type: 'startFabricator' }, CONTENT))).toBe('nothingToDo');
  state.fabricator.plates = 3;
  state = run(state, { type: 'startFabricator' });
  state = advance(state, 4.9, CONTENT);
  expect(state.trays.fabricatorTray.servo ?? 0).toBe(0);
  expect(state.progress.servoMade).toBe(false);
  state = advance(state, 0.2, CONTENT);
  expect(state.trays.fabricatorTray.servo).toBe(1);
  expect(state.fabricator).toEqual({ plates: 0, running: false, progress: 0 });
  expect(state.progress.servoMade).toBe(true);
});

test('fitting the servo opens the bulkhead', () => {
  let state = at(createInitialState(CONTENT), 'maint1', byBulkhead);
  state.droids.maint1.hand = 'servo';
  state = run(state, { type: 'fitServo' });
  expect(state.doors.bulkhead).toBe('open');
  expect(state.droids.maint1.hand).toBeNull();
});

test('fitting a second servo is refused and keeps it in hand', () => {
  const state = at(createInitialState(CONTENT), 'maint1', byBulkhead);
  state.doors.bulkhead = 'open';
  state.droids.maint1.hand = 'servo';
  expect(reasonOf(applyCommand(state, { type: 'fitServo' }, CONTENT))).toBe('alreadyDone');
  expect(state.droids.maint1.hand).toBe('servo');
});

test('scanning needs the live bridge console, and tagging needs a scan', () => {
  const dead = at(createInitialState(CONTENT), 'maint1', byConsole);
  expect(reasonOf(applyCommand(dead, { type: 'runScan' }, CONTENT))).toBe('noPower');
  let state = withBreakers(dead, 'bridge');
  const early = applyCommand(state, { type: 'toggleTag', deposit: 'dep1' }, CONTENT);
  expect(reasonOf(early)).toBe('nothingToDo');
  state = run(state, { type: 'runScan' }, { type: 'toggleTag', deposit: 'dep1' });
  expect(state.scan).toEqual({ done: true, tagged: ['dep1'] });
  state = run(state, { type: 'toggleTag', deposit: 'dep1' });
  expect(state.scan.tagged).toEqual([]);
});

test('time passing changes nothing when no machine is running', () => {
  const state = createInitialState(CONTENT);
  expect(advance(state, 3600, CONTENT)).toBe(state);
});
