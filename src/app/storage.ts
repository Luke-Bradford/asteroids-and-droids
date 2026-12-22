const SAVE_KEY_PREFIX = 'aad.save.v1';

/** Where a game is saved. The fingerprint keeps saves from one deck out of another. */
export function saveKey(contentFingerprint: string): string {
  return `${SAVE_KEY_PREFIX}.${contentFingerprint}`;
}
const PROBE_KEY = 'aad.probe';

/** Saving that cannot throw. When the browser has no usable storage, play carries on unsaved. */
export interface SaveStore {
  load(): string | null;
  /** True when the text was written. */
  save(text: string): boolean;
  clear(): void;
  readonly available: boolean;
}

function probe(storage: Storage | undefined): boolean {
  if (storage === undefined) return false;
  try {
    storage.setItem(PROBE_KEY, '1');
    storage.removeItem(PROBE_KEY);
    return true;
  } catch {
    return false;
  }
}

export function safeStorage(storage: Storage | undefined, key: string): SaveStore {
  const available = probe(storage);
  return {
    available,
    load() {
      try {
        return storage?.getItem(key) ?? null;
      } catch {
        return null;
      }
    },
    save(text) {
      if (storage === undefined) return false;
      try {
        storage.setItem(key, text);
        return true;
      } catch {
        return false;
      }
    },
    clear() {
      try {
        storage?.removeItem(key);
      } catch {
        // Nothing to clear if storage cannot be reached.
      }
    },
  };
}

/** The browser's storage, or undefined where even asking for it throws. */
export function browserStorage(): Storage | undefined {
  try {
    return window.localStorage;
  } catch {
    return undefined;
  }
}
