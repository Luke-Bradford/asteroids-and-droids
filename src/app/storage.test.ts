import { expect, test } from 'vitest';
import { SAVE_KEY, safeStorage } from './storage';

/** The parts of browser storage the game uses, backed by a map. */
function workingStorage(): Storage {
  const data = new Map<string, string>();
  return {
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => void data.set(key, value),
    removeItem: (key: string) => void data.delete(key),
    clear: () => data.clear(),
    key: () => null,
    get length() {
      return data.size;
    },
  };
}

/** Storage as it behaves when full or blocked: every call throws. */
function brokenStorage(): Storage {
  const fail = (): never => {
    throw new DOMException('quota', 'QuotaExceededError');
  };
  return {
    getItem: fail,
    setItem: fail,
    removeItem: fail,
    clear: fail,
    key: fail,
    get length(): number {
      return fail();
    },
  };
}

test('a working store saves and loads under the save key', () => {
  const backing = workingStorage();
  const store = safeStorage(backing);
  expect(store.available).toBe(true);
  expect(store.load()).toBeNull();
  expect(store.save('hello')).toBe(true);
  expect(backing.getItem(SAVE_KEY)).toBe('hello');
  expect(store.load()).toBe('hello');
  store.clear();
  expect(store.load()).toBeNull();
});

test('the availability probe leaves nothing behind', () => {
  const backing = workingStorage();
  safeStorage(backing);
  expect(backing.length).toBe(0);
});

test('a store that throws reports unavailable and never throws', () => {
  const store = safeStorage(brokenStorage());
  expect(store.available).toBe(false);
  expect(store.save('hello')).toBe(false);
  expect(store.load()).toBeNull();
  expect(() => store.clear()).not.toThrow();
});

test('no storage at all behaves the same', () => {
  const store = safeStorage(undefined);
  expect(store.available).toBe(false);
  expect(store.save('hello')).toBe(false);
  expect(store.load()).toBeNull();
  expect(() => store.clear()).not.toThrow();
});
