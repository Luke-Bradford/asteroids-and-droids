import { describe, expect, test } from 'vitest';
import { CONTENT } from '../content';
import { centre } from './nav';
import { contentFingerprint, parseSave, serialize } from './save';
import { createInitialState } from './state';
import { CHECKPOINTS, checkpointState } from './testkit';

/* eslint-disable @typescript-eslint/no-explicit-any -- these tests corrupt saves on purpose */

/** A valid mid-game save with one thing changed in its raw JSON form. */
function tampered(change: (raw: any) => void): string {
  const raw = JSON.parse(serialize(checkpointState(CONTENT, 'mine')));
  change(raw);
  return JSON.stringify(raw);
}

describe.each(CHECKPOINTS)('a save made at checkpoint %s', (checkpoint) => {
  test('loads back identical', () => {
    const state = checkpointState(CONTENT, checkpoint);
    expect(parseSave(serialize(state), CONTENT)).toEqual(state);
  });
});

test('an untouched save is accepted (the tamper helper starts from a valid save)', () => {
  expect(
    parseSave(
      tampered(() => undefined),
      CONTENT,
    ),
  ).not.toBeNull();
});

describe('a save is rejected when', () => {
  const cases: [string, string][] = [
    ['it is not JSON', '{not json'],
    ['it is truncated JSON', serialize(createInitialState(CONTENT)).slice(0, 200)],
    ['it is JSON but not an object', '[1,2,3]'],
    ['it is null', 'null'],
    ['it is empty', ''],
    ['the version is 2', tampered((raw) => (raw.version = 2))],
    ['there is an unknown circuit', tampered((raw) => (raw.breakers.warpDrive = true))],
    ['a circuit is missing', tampered((raw) => delete raw.breakers.lighting)],
    ['a droid is missing', tampered((raw) => delete raw.droids.miner1)],
    ['there is an unknown top-level field', tampered((raw) => (raw.cheats = true))],
    ['the hopper holds 4', tampered((raw) => (raw.droids.miner1.hopper = { ironOre: 4, slag: 0 }))],
    ['a count is negative', tampered((raw) => (raw.smelter.ore = -1))],
    ['a position is not a number', tampered((raw) => (raw.droids.maint1.pos.x = null))],
    [
      'a number is not finite',
      tampered((raw) => (raw.droids.maint1.pos.x = 7)).replace('"x":7', '"x":1e999'),
    ],
    [
      'a droid is inside a wall',
      tampered((raw) => (raw.droids.maint1.pos = centre({ x: 0, z: 0 }))),
    ],
    [
      'the maintenance droid is on an outside cell',
      tampered((raw) => (raw.droids.maint1.pos = centre({ x: 22, z: 12 }))),
    ],
    [
      'a droid is standing in a closed door',
      tampered((raw) => {
        raw.doors.storesDoor = 'closed';
        raw.droids.maint1.pos = centre(CONTENT.deck.doors.storesDoor.cell);
      }),
    ],
    [
      'breakers are on beyond supply',
      tampered((raw) => {
        for (const id of Object.keys(raw.breakers)) raw.breakers[id] = true;
      }),
    ],
    [
      'the active droid is not functional',
      tampered((raw) => {
        raw.activeDroid = 'miner1';
        raw.droids.miner1.functional = false;
      }),
    ],
    ['the active droid is unknown', tampered((raw) => (raw.activeDroid = 'hal9000'))],
    ['a held item is unknown', tampered((raw) => (raw.droids.maint1.hand = 'lightsaber'))],
    ['a door state is unknown', tampered((raw) => (raw.doors.airlock = 'ajar'))],
    ['there are 5 feed slots', tampered((raw) => raw.feedSlots.push(null))],
    ['a feed shows an unknown camera', tampered((raw) => (raw.feedSlots[0] = 'camMoon'))],
    ['a tagged deposit is unknown', tampered((raw) => raw.scan.tagged.push('dep9'))],
    ['a deposit holds more than it started with', tampered((raw) => (raw.deposits.dep1 = 99))],
    [
      'a floor item is unknown',
      tampered((raw) => raw.floorItems.push({ kind: 'gold', pos: { x: 6.5, z: 4.5 } })),
    ],
    ['a boolean is a string', tampered((raw) => (raw.couplingRepaired = 'yes'))],
    ['a droid changed kind', tampered((raw) => (raw.droids.maint1.kind = 'mining'))],
    // States no play can produce. Some would freeze the game or corrupt later saves.
    [
      'the smelter holds an absurd amount of ore',
      tampered((raw) => (raw.smelter.ore = 9007199254740991)),
    ],
    [
      'the smelter is running with nothing in it',
      tampered((raw) => (raw.smelter = { ore: 0, running: true, progress: 0 })),
    ],
    [
      'smelter progress is beyond one melt',
      tampered((raw) => (raw.smelter = { ore: raw.smelter.ore, running: true, progress: 1e300 })),
    ],
    [
      'an idle machine carries progress',
      tampered((raw) => (raw.fabricator = { plates: 0, running: false, progress: 2 })),
    ],
    [
      'the fabricator is running without enough plates',
      tampered((raw) => (raw.fabricator = { plates: 0, running: true, progress: 0 })),
    ],
    ['a tray holds a billion plates', tampered((raw) => (raw.trays.smelterTray = { plate: 1e9 }))],
    ['iron has appeared from nowhere', tampered((raw) => (raw.smelter.ore += 1))],
    ['iron has vanished', tampered((raw) => (raw.deposits.dep4 -= 1))],
    ['there is a second fuse', tampered((raw) => (raw.droids.maint1.hand = 'fuse'))],
    ['the power cell has vanished', tampered((raw) => (raw.droids.miner1.functional = false))],
    [
      'a droid is wedged against a wall with no room to stand',
      tampered((raw) => (raw.droids.maint1.pos = { x: 5.05, z: 3.5 })),
    ],
    ['a count is fractional', tampered((raw) => (raw.progress.ironDelivered = 2.5))],
  ];

  test.each(cases)('%s', (_name, text) => {
    expect(parseSave(text, CONTENT)).toBeNull();
  });
});

test('the save key changes when the content changes, so old saves are not loaded into a new deck', () => {
  const changed = structuredClone(CONTENT);
  changed.deck.doors.storesDoor.cell = { x: 7, z: 9 };
  expect(contentFingerprint(changed)).not.toBe(contentFingerprint(CONTENT));
  expect(contentFingerprint(structuredClone(CONTENT))).toBe(contentFingerprint(CONTENT));
});
