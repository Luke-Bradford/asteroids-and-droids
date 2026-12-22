import { FEED_SLOT_COUNT, ITEM_KINDS, type ItemKind } from '../ids';
import { cellOf, distance, inReach } from '../nav';
import { terminalLive } from '../power';
import type { Cell, Content, GameState, ItemCounts, RejectReason, TakeSource } from '../types';
import { accept, active, capabilities, draft, reject, type Handlers } from './common';

function removeOne(counts: ItemCounts, kind: ItemKind): void {
  counts[kind] = Math.max(0, (counts[kind] ?? 0) - 1);
}

function firstKind(counts: ItemCounts): ItemKind | null {
  return ITEM_KINDS.find((kind) => (counts[kind] ?? 0) > 0) ?? null;
}

/**
 * Check that the active droid is holding the item a fitting needs and is beside it.
 * Returns the reason it cannot, or null when it can.
 */
export function fittingProblem(
  state: GameState,
  content: Content,
  where: Cell,
  needs: ItemKind,
): RejectReason | null {
  if (!inReach(state, content, state.activeDroid, where)) return 'outOfReach';
  const hand = active(state).hand;
  if (hand === null) return 'handEmpty';
  if (hand !== needs) return 'wrongItem';
  return null;
}

function takeFrom(state: GameState, content: Content, from: TakeSource): GameState | RejectReason {
  const droidId = state.activeDroid;
  if ('container' in from) {
    const cell = content.deck.containers[from.container].cell;
    if (!inReach(state, content, droidId, cell)) return 'outOfReach';
    if ((state.containers[from.container][from.item] ?? 0) <= 0) return 'nothingToDo';
    const next = draft(state);
    removeOne(next.containers[from.container], from.item);
    if (!next.seenContainers.includes(from.container)) next.seenContainers.push(from.container);
    next.droids[droidId].hand = from.item;
    return next;
  }
  if ('tray' in from) {
    if (!inReach(state, content, droidId, content.deck.fixtures[from.tray])) return 'outOfReach';
    const kind = firstKind(state.trays[from.tray]);
    if (kind === null) return 'nothingToDo';
    const next = draft(state);
    removeOne(next.trays[from.tray], kind);
    next.droids[droidId].hand = kind;
    return next;
  }
  const item = state.floorItems[from.floorIndex];
  if (item === undefined) return 'nothingToDo';
  if (distance(active(state).pos, item.pos) > content.reach) return 'outOfReach';
  const next = draft(state);
  next.floorItems.splice(from.floorIndex, 1);
  next.droids[droidId].hand = item.kind;
  return next;
}

export const itemHandlers: Handlers<
  | 'openContainer'
  | 'take'
  | 'drop'
  | 'installFuse'
  | 'repairDroid'
  | 'transfer'
  | 'setFeed'
  | 'viewFeeds'
> = {
  openContainer(state, command, content) {
    const cell = content.deck.containers[command.container].cell;
    if (!inReach(state, content, state.activeDroid, cell)) return reject('outOfReach');
    if (state.seenContainers.includes(command.container)) return accept(state);
    const next = draft(state);
    next.seenContainers.push(command.container);
    return accept(next);
  },

  take(state, command, content) {
    if (!capabilities(state, content).hands) return reject('noHands');
    if (active(state).hand !== null) return reject('handFull');
    const outcome = takeFrom(state, content, command.from);
    return typeof outcome === 'string' ? reject(outcome) : accept(outcome);
  },

  drop(state) {
    const droid = active(state);
    if (droid.hand === null) return reject('handEmpty');
    const next = draft(state);
    next.floorItems.push({ kind: droid.hand, pos: { ...droid.pos } });
    next.droids[state.activeDroid].hand = null;
    return accept(next);
  },

  installFuse(state, _command, content) {
    const problem = fittingProblem(state, content, content.deck.fixtures.coupling, 'fuse');
    if (problem !== null) return reject(problem);
    if (state.couplingRepaired) return reject('alreadyDone');
    const next = draft(state);
    next.couplingRepaired = true;
    next.droids[state.activeDroid].hand = null;
    return accept(next);
  },

  repairDroid(state, command, content) {
    const where = cellOf(state.droids[command.droid].pos);
    const problem = fittingProblem(state, content, where, 'powerCell');
    if (problem !== null) return reject(problem);
    if (state.droids[command.droid].functional) return reject('alreadyDone');
    const next = draft(state);
    next.droids[command.droid].functional = true;
    next.droids[state.activeDroid].hand = null;
    return accept(next);
  },

  transfer(state, command, content) {
    const terminal = content.deck.terminals[command.terminal];
    if (!inReach(state, content, state.activeDroid, terminal.cell)) return reject('outOfReach');
    if (!terminalLive(state, content, command.terminal)) return reject('noPower');
    if (!state.breakers.network) return reject('networkOffline');
    if (command.to === state.activeDroid) return reject('alreadyDone');
    if (!state.droids[command.to].functional) return reject('notFunctional');
    const next = draft(state);
    next.activeDroid = command.to;
    next.progress.transferred = true;
    return accept(next);
  },

  setFeed(state, command, content) {
    const validSlot =
      Number.isInteger(command.slot) && command.slot >= 0 && command.slot < FEED_SLOT_COUNT;
    if (!validSlot) return reject('invalid');
    const terminal = content.deck.terminals.bridgeConsole;
    if (!inReach(state, content, state.activeDroid, terminal.cell)) return reject('outOfReach');
    if (!terminalLive(state, content, 'bridgeConsole')) return reject('noPower');
    if (!state.breakers.network) return reject('networkOffline');
    const next = draft(state);
    next.feedSlots[command.slot] = command.camera;
    if (command.camera === 'camLaunchBay') next.progress.launchCamViewed = true;
    return accept(next);
  },

  /** The player looks at the feed monitors. Seeing the launch bay shows them the fallen droid. */
  viewFeeds(state, _command, content) {
    const terminal = content.deck.terminals.bridgeConsole;
    if (!inReach(state, content, state.activeDroid, terminal.cell)) return reject('outOfReach');
    if (!terminalLive(state, content, 'bridgeConsole')) return reject('noPower');
    if (!state.breakers.network) return reject('networkOffline');
    if (state.progress.launchCamViewed || !state.feedSlots.includes('camLaunchBay')) {
      return accept(state);
    }
    const next = draft(state);
    next.progress.launchCamViewed = true;
    return accept(next);
  },
};
