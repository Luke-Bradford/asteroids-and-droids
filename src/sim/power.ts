import { CIRCUIT_IDS, type TerminalId } from './ids';
import type { Content, GameState } from './types';

/** Units the reactor can deliver right now. */
export function supply(state: GameState, content: Content): number {
  return state.couplingRepaired ? content.supply.repaired : content.supply.emergency;
}

/** Units drawn by the breakers that are on. */
export function load(state: GameState, content: Content): number {
  let total = 0;
  for (const id of CIRCUIT_IDS) {
    if (state.breakers[id]) total += content.circuits[id].cost;
  }
  return total;
}

/** A terminal with no circuit runs off the emergency bus and is always live. */
export function terminalLive(state: GameState, content: Content, terminal: TerminalId): boolean {
  const circuit = content.deck.terminals[terminal].circuit;
  return circuit === null || state.breakers[circuit];
}
