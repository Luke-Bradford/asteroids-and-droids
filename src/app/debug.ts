import type { Cell, Command, GameState, Result } from '../sim/types';
import type { Game } from './game';

/** A handle on the running game for browser tests and for poking at it by hand. */
export interface DebugHook {
  state(): GameState;
  dispatch(command: Command): Result;
  /** Walk the active droid to a cell by the shortest path. */
  walkTo(cell: Cell): boolean;
  /** Walk beside a cell and face it, ready to interact. */
  approach(cell: Cell): boolean;
  mode(): string;
  /** Where the terminal screen overlay should be, or null when not at a terminal. */
  screenRect(): DOMRect | null;
  frames(): number;
}

export function installDebugHook(game: Game, screenRect: () => DOMRect | null): void {
  const hook: DebugHook = {
    state: () => game.state,
    dispatch: (command) => game.dispatch(command),
    walkTo: (cell) => game.walkTo(cell),
    approach: (cell) => game.approach(cell),
    mode: () => game.mode,
    screenRect,
    frames: () => game.frames,
  };
  window.__aad = hook;
}
