export const SAVE_KEY = 'aad.save.v1';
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

export function safeStorage(storage: Storage | undefined): SaveStore {
  const available = probe(storage);
  return {
    available,
    load() {
      try {
        return storage?.getItem(SAVE_KEY) ?? null;
      } catch {
        return null;
      }
    },
    save(text) {
      if (storage === undefined) return false;
      try {
        storage.setItem(SAVE_KEY, text);
        return true;
      } catch {
        return false;
      }
    },
    clear() {
      try {
        storage?.removeItem(SAVE_KEY);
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
