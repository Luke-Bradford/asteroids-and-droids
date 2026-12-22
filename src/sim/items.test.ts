import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import type { DroidId, ItemKind } from './ids';
import { cellOf } from './nav';
import { supply } from './power';
import { createInitialState } from './state';
import { applyCommand } from './step';
import { at, must, reasonOf, standCell } from './testkit';
import type { Command, GameState } from './types';

const deck = CONTENT.deck;
const byLockerA = standCell(CONTENT, deck.containers.lockerA.cell);
const byLockerB = standCell(CONTENT, deck.containers.lockerB.cell);
const byCoupling = standCell(CONTENT, deck.fixtures.coupling);
const byPanel = standCell(CONTENT, deck.terminals.breakerPanel.cell);
const byConsole = standCell(CONTENT, deck.terminals.bridgeConsole.cell);
const byMiner = { x: deck.droidStarts.miner1.cell.x - 1, z: deck.droidStarts.miner1.cell.z };

const fresh = (): GameState => createInitialState(CONTENT);

function run(state: GameState, ...commands: Command[]): GameState {
  return commands.reduce((s, c) => must(applyCommand(s, c, CONTENT)), state);
}

function holding(state: GameState, droid: DroidId, item: ItemKind): GameState {
  const next = structuredClone(state);
  next.droids[droid].hand = item;
  return next;
}

function minerWorking(state: GameState): GameState {
  const next = structuredClone(state);
  next.droids.miner1.functional = true;
  return next;
}

function breakersOn(state: GameState, ...circuits: ('network' | 'bridge')[]): GameState {
  const next = structuredClone(state);
  for (const c of circuits) next.breakers[c] = true;
  return next;
}

test('the maintenance droid takes the fuse from locker A and fits it, raising supply to 5', () => {
  let state = at(fresh(), 'maint1', byLockerA);
  state = run(
    state,
    { type: 'openContainer', container: 'lockerA' },
    { type: 'take', from: { container: 'lockerA', item: 'fuse' } },
  );
  expect(state.droids.maint1.hand).toBe('fuse');
  expect(state.containers.lockerA.fuse ?? 0).toBe(0);
  expect(state.seenContainers).toEqual(['lockerA']);
  state = run(at(state, 'maint1', byCoupling), { type: 'installFuse' });
  expect(state.couplingRepaired).toBe(true);
  expect(state.droids.maint1.hand).toBeNull();
  expect(supply(state, CONTENT)).toBe(5);
});

test('fitting the fuse twice is refused and does not consume a second fuse', () => {
  let state = run(holding(at(fresh(), 'maint1', byCoupling), 'maint1', 'fuse'), {
    type: 'installFuse',
  });
  state = holding(state, 'maint1', 'fuse');
  const again = applyCommand(state, { type: 'installFuse' }, CONTENT);
  expect(reasonOf(again)).toBe('alreadyDone');
  expect(state.droids.maint1.hand).toBe('fuse');
});

test('repairing the mining droid with the power cell makes it functional', () => {
  let state = holding(at(fresh(), 'maint1', byMiner), 'maint1', 'powerCell');
  state = run(state, { type: 'repairDroid', droid: 'miner1' });
  expect(state.droids.miner1.functional).toBe(true);
  expect(state.droids.maint1.hand).toBeNull();
});

test('repairing a working droid is refused and keeps the power cell', () => {
  const state = holding(minerWorking(at(fresh(), 'maint1', byMiner)), 'maint1', 'powerCell');
  const again = applyCommand(state, { type: 'repairDroid', droid: 'miner1' }, CONTENT);
  expect(reasonOf(again)).toBe('alreadyDone');
  expect(state.droids.maint1.hand).toBe('powerCell');
});

test('fitting the wrong item, or nothing, at the coupling is refused', () => {
  const empty = at(fresh(), 'maint1', byCoupling);
  expect(reasonOf(applyCommand(empty, { type: 'installFuse' }, CONTENT))).toBe('handEmpty');
  const wrong = holding(empty, 'maint1', 'powerCell');
  expect(reasonOf(applyCommand(wrong, { type: 'installFuse' }, CONTENT))).toBe('wrongItem');
});

test('repairing needs a power cell in hand and the droid in reach', () => {
  const far = holding(fresh(), 'maint1', 'powerCell');
  const result = applyCommand(far, { type: 'repairDroid', droid: 'miner1' }, CONTENT);
  expect(reasonOf(result)).toBe('outOfReach');
  const wrong = holding(at(fresh(), 'maint1', byMiner), 'maint1', 'fuse');
  expect(reasonOf(applyCommand(wrong, { type: 'repairDroid', droid: 'miner1' }, CONTENT))).toBe(
    'wrongItem',
  );
});

test('taking with a full hand is refused', () => {
  const state = holding(at(fresh(), 'maint1', byLockerB), 'maint1', 'fuse');
  const result = applyCommand(
    state,
    { type: 'take', from: { container: 'lockerB', item: 'powerCell' } },
    CONTENT,
  );
  expect(reasonOf(result)).toBe('handFull');
});

test('taking something that is not there is refused', () => {
  const state = at(fresh(), 'maint1', byLockerA);
  const result = applyCommand(
    state,
    { type: 'take', from: { container: 'lockerA', item: 'servo' } },
    CONTENT,
  );
  expect(reasonOf(result)).toBe('nothingToDo');
});

test('a dropped item can be picked up again from the floor', () => {
  let state = holding(fresh(), 'maint1', 'fuse');
  state = run(state, { type: 'drop' });
  expect(state.droids.maint1.hand).toBeNull();
  expect(state.floorItems).toHaveLength(1);
  state = run(state, { type: 'take', from: { floorIndex: 0 } });
  expect(state.droids.maint1.hand).toBe('fuse');
  expect(state.floorItems).toHaveLength(0);
});

test('dropping with an empty hand is refused', () => {
  expect(reasonOf(applyCommand(fresh(), { type: 'drop' }, CONTENT))).toBe('handEmpty');
});

test('an item is taken from a tray', () => {
  let state = at(fresh(), 'maint1', standCell(CONTENT, deck.fixtures.smelterTray));
  state.trays.smelterTray = { plate: 2 };
  state = run(state, { type: 'take', from: { tray: 'smelterTray' } });
  expect(state.droids.maint1.hand).toBe('plate');
  expect(state.trays.smelterTray.plate).toBe(1);
});

test('the mining droid has no hands and cannot take', () => {
  let state = minerWorking(fresh());
  state.activeDroid = 'miner1';
  state = at(state, 'miner1', byLockerA);
  const result = applyCommand(
    state,
    { type: 'take', from: { container: 'lockerA', item: 'fuse' } },
    CONTENT,
  );
  expect(reasonOf(result)).toBe('noHands');
});

test('transfer needs the network, then moves the player and leaves the old body in place', () => {
  let state = minerWorking(at(fresh(), 'maint1', byPanel));
  const offline = applyCommand(
    state,
    { type: 'transfer', terminal: 'breakerPanel', to: 'miner1' },
    CONTENT,
  );
  expect(reasonOf(offline)).toBe('networkOffline');
  state = run(
    state,
    { type: 'toggleBreaker', circuit: 'network' },
    { type: 'transfer', terminal: 'breakerPanel', to: 'miner1' },
  );
  expect(state.activeDroid).toBe('miner1');
  expect(state.progress.transferred).toBe(true);
  expect(cellOf(state.droids.maint1.pos)).toEqual(byPanel);
});

test('transfer to a broken droid, or to the body already in use, is refused', () => {
  const state = breakersOn(at(fresh(), 'maint1', byPanel), 'network');
  const broken = applyCommand(
    state,
    { type: 'transfer', terminal: 'breakerPanel', to: 'miner1' },
    CONTENT,
  );
  expect(reasonOf(broken)).toBe('notFunctional');
  const same = applyCommand(
    state,
    { type: 'transfer', terminal: 'breakerPanel', to: 'maint1' },
    CONTENT,
  );
  expect(reasonOf(same)).toBe('alreadyDone');
});

test('transfer needs a live terminal in reach', () => {
  const state = breakersOn(minerWorking(at(fresh(), 'maint1', byConsole)), 'network');
  const dead = applyCommand(
    state,
    { type: 'transfer', terminal: 'bridgeConsole', to: 'miner1' },
    CONTENT,
  );
  expect(reasonOf(dead)).toBe('noPower');
  const far = applyCommand(
    state,
    { type: 'transfer', terminal: 'breakerPanel', to: 'miner1' },
    CONTENT,
  );
  expect(reasonOf(far)).toBe('outOfReach');
});

test('setting a feed needs the bridge console and the network', () => {
  const atConsole = at(fresh(), 'maint1', byConsole);
  const feed: Command = { type: 'setFeed', slot: 0, camera: 'camLaunchBay' };
  expect(reasonOf(applyCommand(atConsole, feed, CONTENT))).toBe('noPower');
  const bridgeOnly = breakersOn(atConsole, 'bridge');
  expect(reasonOf(applyCommand(bridgeOnly, feed, CONTENT))).toBe('networkOffline');
  const both = breakersOn(atConsole, 'bridge', 'network');
  const state = run(both, feed);
  expect(state.feedSlots[0]).toBe('camLaunchBay');
  expect(state.progress.launchCamViewed).toBe(true);
});

test('a feed slot outside 0 to 3 is invalid', () => {
  const state = breakersOn(at(fresh(), 'maint1', byConsole), 'bridge', 'network');
  for (const slot of [4, -1, 1.5]) {
    const result = applyCommand(state, { type: 'setFeed', slot, camera: 'camForge' }, CONTENT);
    expect(reasonOf(result), String(slot)).toBe('invalid');
  }
});

test('the feed wall starts on a useful set of cameras, the launch bay among them', () => {
  expect(fresh().feedSlots).toEqual(CONTENT.defaultFeeds);
  expect(CONTENT.defaultFeeds).toHaveLength(4);
  expect(CONTENT.defaultFeeds).toContain('camLaunchBay');
});

test('looking at the feeds with the launch bay on screen records it as seen', () => {
  const state = breakersOn(at(fresh(), 'maint1', byConsole), 'bridge', 'network');
  const next = run(state, { type: 'viewFeeds' });
  expect(next.progress.launchCamViewed).toBe(true);
});

test('looking at the feeds needs the live bridge console and the network', () => {
  const atConsole = at(fresh(), 'maint1', byConsole);
  expect(reasonOf(applyCommand(atConsole, { type: 'viewFeeds' }, CONTENT))).toBe('noPower');
  const bridgeOnly = breakersOn(atConsole, 'bridge');
  expect(reasonOf(applyCommand(bridgeOnly, { type: 'viewFeeds' }, CONTENT))).toBe('networkOffline');
  const far = breakersOn(fresh(), 'bridge', 'network');
  expect(reasonOf(applyCommand(far, { type: 'viewFeeds' }, CONTENT))).toBe('outOfReach');
});

test('looking at feeds that do not include the launch bay records nothing', () => {
  const state = breakersOn(at(fresh(), 'maint1', byConsole), 'bridge', 'network');
  state.feedSlots = ['camCorridor', null, null, null];
  const next = run(state, { type: 'viewFeeds' });
  expect(next.progress.launchCamViewed).toBe(false);
});
