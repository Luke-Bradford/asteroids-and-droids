import type {
  Capabilities,
  Command,
  CommandType,
  Content,
  DroidState,
  GameState,
  RejectReason,
  Result,
} from '../types';

export type Handler<T extends CommandType> = (
  state: GameState,
  command: Extract<Command, { type: T }>,
  content: Content,
) => Result;

export type Handlers<T extends CommandType> = { [K in T]: Handler<K> };

export function reject(reason: RejectReason): Result {
  return { ok: false, reason };
}

export function accept(state: GameState): Result {
  return { ok: true, state };
}

/** A deep copy that a handler may change freely before returning it. */
export function draft(state: GameState): GameState {
  return structuredClone(state);
}

export function active(state: GameState): DroidState {
  return state.droids[state.activeDroid];
}

export function capabilities(state: GameState, content: Content): Capabilities {
  return content.droidKinds[active(state).kind];
}
