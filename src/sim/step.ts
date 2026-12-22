import { reject, type Handler } from './rules/common';
import { itemHandlers } from './rules/items';
import { advanceMachines, miningHandlers } from './rules/mining';
import { worldHandlers } from './rules/world';
import type { Command, CommandType, Content, GameState, Result } from './types';

const HANDLERS: { [K in CommandType]: Handler<K> } = {
  ...worldHandlers,
  ...itemHandlers,
  ...miningHandlers,
};

/** Apply one player command. Never changes the state it is given. */
export function applyCommand(state: GameState, command: Command, content: Content): Result {
  const handler = HANDLERS[command.type] as Handler<CommandType> | undefined;
  if (handler === undefined) return reject('invalid');
  return handler(state, command as never, content);
}

/**
 * Let time pass. Nothing drains or expires; only powered machines make progress.
 * Returns the same state object when nothing changed.
 */
export function advance(state: GameState, seconds: number, content: Content): GameState {
  return advanceMachines(state, seconds, content);
}
