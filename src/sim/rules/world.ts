import { blockReason, cellOf, hasClearance, inReach } from '../nav';
import { load, supply, terminalLive } from '../power';
import type { GameState } from '../types';
import { accept, draft, reject, type Handlers } from './common';

export const worldHandlers: Handlers<
  'move' | 'toggleBreaker' | 'openDoor' | 'useTerminal' | 'readLog'
> = {
  move(state, command, content) {
    const blocked = blockReason(state, content, state.activeDroid, cellOf(command.pos));
    if (blocked !== null) return reject(blocked);
    // Standing on a legal cell is not enough: the droid's body must not overlap a wall.
    if (!hasClearance(state, content, state.activeDroid, command.pos)) return reject('blocked');
    // Runs every frame, so copy only what changes.
    const droid = state.droids[state.activeDroid];
    const next: GameState = {
      ...state,
      droids: {
        ...state.droids,
        [state.activeDroid]: { ...droid, pos: { ...command.pos }, facing: command.facing },
      },
    };
    return accept(next);
  },

  toggleBreaker(state, command, content) {
    const panel = content.deck.terminals.breakerPanel.cell;
    if (!inReach(state, content, state.activeDroid, panel)) return reject('outOfReach');
    const turningOn = !state.breakers[command.circuit];
    if (turningOn) {
      const cost = content.circuits[command.circuit].cost;
      if (load(state, content) + cost > supply(state, content)) {
        return reject('insufficientSupply');
      }
    }
    const next = draft(state);
    next.breakers[command.circuit] = turningOn;
    next.progress.breakerUsed = true;
    return accept(next);
  },

  openDoor(state, command, content) {
    const door = content.deck.doors[command.door];
    if (!inReach(state, content, state.activeDroid, door.cell)) return reject('outOfReach');
    if (state.doors[command.door] === 'open') return reject('alreadyDone');
    // A servo-powered door has no working servo until one is fitted.
    if (door.power === 'servo') return reject('noPower');
    if (door.power !== 'none' && !state.breakers[door.power]) return reject('noPower');
    const next = draft(state);
    next.doors[command.door] = 'open';
    return accept(next);
  },

  useTerminal(state, command, content) {
    const terminal = content.deck.terminals[command.terminal];
    if (!inReach(state, content, state.activeDroid, terminal.cell)) return reject('outOfReach');
    if (!terminalLive(state, content, command.terminal)) return reject('noPower');
    if (command.terminal !== 'bridgeConsole' || state.progress.bridgeAccessed) {
      return accept(state);
    }
    const next = draft(state);
    next.progress.bridgeAccessed = true;
    return accept(next);
  },

  readLog(state, command, content) {
    const terminalId = content.logs[command.log].terminal;
    const terminal = content.deck.terminals[terminalId];
    if (!inReach(state, content, state.activeDroid, terminal.cell)) return reject('outOfReach');
    if (!terminalLive(state, content, terminalId)) return reject('noPower');
    if (state.logsRead.includes(command.log)) return accept(state);
    const next = draft(state);
    next.logsRead.push(command.log);
    return accept(next);
  },
};
