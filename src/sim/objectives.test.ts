import { expect, test } from 'vitest';
import { CONTENT } from '../content';
import { currentDirective } from './objectives';
import { createInitialState } from './state';
import type { GameState } from './types';

/** Build a state by changing a fresh one. */
function stateWith(change: (state: GameState) => void): GameState {
  const state = createInitialState(CONTENT);
  change(state);
  return state;
}

/** Each stage builds on the one before, as play does. */
const afterBreaker = (s: GameState) => void (s.progress.breakerUsed = true);
const afterBridgePower = (s: GameState) => (afterBreaker(s), void (s.breakers.bridge = true));
const afterBridge = (s: GameState) => (
  afterBridgePower(s),
  void (s.progress.bridgeAccessed = true)
);
const afterFeeds = (s: GameState) => (afterBridge(s), void (s.progress.launchCamViewed = true));
const afterRepair = (s: GameState) => (afterFeeds(s), void (s.droids.miner1.functional = true));
const afterTransfer = (s: GameState) => (afterRepair(s), void (s.progress.transferred = true));
const afterScan = (s: GameState) => (afterTransfer(s), void (s.scan.done = true));
const afterMining = (s: GameState) => (afterScan(s), void (s.progress.ironDelivered = 3));
const afterMaking = (s: GameState) => (afterMining(s), void (s.progress.servoMade = true));
const afterDoor = (s: GameState) => (afterMaking(s), void (s.doors.bulkhead = 'open'));

test('the directive for a fresh state is findBreakers', () => {
  expect(currentDirective(createInitialState(CONTENT))).toBe('findBreakers');
});

test('powerBridge once a breaker has been used and the bridge is unpowered', () => {
  expect(currentDirective(stateWith(afterBreaker))).toBe('powerBridge');
});

test('accessBridge once the bridge has power', () => {
  expect(currentDirective(stateWith(afterBridgePower))).toBe('accessBridge');
});

test('checkFeeds once the bridge has been accessed', () => {
  expect(currentDirective(stateWith(afterBridge))).toBe('checkFeeds');
});

test('turning the bridge off after accessing it does not send the player back', () => {
  const state = stateWith((s) => (afterBridge(s), void (s.breakers.bridge = false)));
  expect(currentDirective(state)).toBe('checkFeeds');
});

test('repairMiner once the launch bay camera has been viewed', () => {
  expect(currentDirective(stateWith(afterFeeds))).toBe('repairMiner');
});

test('repairing the miner without ever viewing the feed skips checkFeeds', () => {
  const state = stateWith((s) => (afterBridge(s), void (s.droids.miner1.functional = true)));
  expect(currentDirective(state)).toBe('transfer');
});

test('transfer once the miner works', () => {
  expect(currentDirective(stateWith(afterRepair))).toBe('transfer');
});

test('scan once the player has transferred', () => {
  expect(currentDirective(stateWith(afterTransfer))).toBe('scan');
});

test('mine once the asteroid is scanned', () => {
  expect(currentDirective(stateWith(afterScan))).toBe('mine');
});

test('mine continues until 3 iron ore have been delivered', () => {
  const state = stateWith((s) => (afterScan(s), void (s.progress.ironDelivered = 2)));
  expect(currentDirective(state)).toBe('mine');
});

test('make once 3 iron ore have been delivered', () => {
  expect(currentDirective(stateWith(afterMining))).toBe('make');
});

test('fitServo once the servo is made', () => {
  expect(currentDirective(stateWith(afterMaking))).toBe('fitServo');
});

test('complete once the bulkhead is open', () => {
  expect(currentDirective(stateWith(afterDoor))).toBe('complete');
});

// The player is free to skip steps. The directive must follow what they have done,
// not wait for a step they no longer need.

test('complete when the bulkhead is open, even if the bridge was never used', () => {
  const state = stateWith((s) => {
    afterBreaker(s);
    s.droids.miner1.functional = true;
    s.progress.transferred = true;
    s.progress.ironDelivered = 3;
    s.progress.servoMade = true;
    s.doors.bulkhead = 'open';
  });
  expect(currentDirective(state)).toBe('complete');
});

test('fitServo once a servo exists, even if the asteroid was never scanned', () => {
  const state = stateWith((s) => {
    afterTransfer(s);
    s.progress.ironDelivered = 3;
    s.progress.servoMade = true;
  });
  expect(currentDirective(state)).toBe('fitServo');
});

test('make once 3 iron ore are delivered, even if the asteroid was never scanned', () => {
  const state = stateWith((s) => (afterTransfer(s), void (s.progress.ironDelivered = 3)));
  expect(currentDirective(state)).toBe('make');
});

test('mine, not scan, once any iron has been cut without a scan', () => {
  const inHopper = stateWith((s) => (afterTransfer(s), void (s.droids.miner1.hopper.ironOre = 1)));
  expect(currentDirective(inHopper)).toBe('mine');
  const delivered = stateWith((s) => (afterTransfer(s), void (s.progress.ironDelivered = 1)));
  expect(currentDirective(delivered)).toBe('mine');
});

test('transfer when the miner was repaired without ever using the bridge', () => {
  const state = stateWith((s) => (afterBreaker(s), void (s.droids.miner1.functional = true)));
  expect(currentDirective(state)).toBe('transfer');
});
