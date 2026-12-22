import { inReach } from '../nav';
import { terminalLive } from '../power';
import type { Content, GameState, RejectReason } from '../types';
import { accept, active, capabilities, draft, reject, type Handlers } from './common';
import { fittingProblem } from './items';

function hopperLoad(state: GameState): number {
  const hopper = active(state).hopper;
  return hopper.ironOre + hopper.slag;
}

/** Why the active droid cannot work a terminal, or null when it can. */
function terminalProblem(
  state: GameState,
  content: Content,
  terminal: 'bridgeConsole' | 'smelterTerminal' | 'fabricatorTerminal',
): RejectReason | null {
  const cell = content.deck.terminals[terminal].cell;
  if (!inReach(state, content, state.activeDroid, cell)) return 'outOfReach';
  if (!terminalLive(state, content, terminal)) return 'noPower';
  return null;
}

export const miningHandlers: Handlers<
  | 'runScan'
  | 'toggleTag'
  | 'cut'
  | 'dumpHopper'
  | 'startSmelter'
  | 'loadPlate'
  | 'startFabricator'
  | 'fitServo'
> = {
  runScan(state, _command, content) {
    const problem = terminalProblem(state, content, 'bridgeConsole');
    if (problem !== null) return reject(problem);
    if (state.scan.done) return accept(state);
    const next = draft(state);
    next.scan.done = true;
    return accept(next);
  },

  toggleTag(state, command, content) {
    const problem = terminalProblem(state, content, 'bridgeConsole');
    if (problem !== null) return reject(problem);
    if (!state.scan.done) return reject('nothingToDo');
    const next = draft(state);
    const index = next.scan.tagged.indexOf(command.deposit);
    if (index >= 0) next.scan.tagged.splice(index, 1);
    else next.scan.tagged.push(command.deposit);
    return accept(next);
  },

  cut(state, command, content) {
    if (!capabilities(state, content).cutter) return reject('noCutter');
    const deposit = content.deposits[command.deposit];
    if (!inReach(state, content, state.activeDroid, deposit.cell)) return reject('outOfReach');
    if (state.deposits[command.deposit] <= 0) return reject('depleted');
    if (hopperLoad(state) >= content.hopperCapacity) return reject('hopperFull');
    const next = draft(state);
    next.deposits[command.deposit] -= 1;
    next.droids[state.activeDroid].hopper[deposit.yields] += 1;
    return accept(next);
  },

  dumpHopper(state, _command, content) {
    const intake = content.deck.fixtures.smelterIntake;
    if (!inReach(state, content, state.activeDroid, intake)) return reject('outOfReach');
    if (hopperLoad(state) === 0) return reject('hopperEmpty');
    const next = draft(state);
    const hopper = next.droids[state.activeDroid].hopper;
    next.smelter.ore += hopper.ironOre;
    next.progress.ironDelivered += hopper.ironOre;
    // Slag has no use; the intake rejects it.
    hopper.ironOre = 0;
    hopper.slag = 0;
    return accept(next);
  },

  startSmelter(state, _command, content) {
    const problem = terminalProblem(state, content, 'smelterTerminal');
    if (problem !== null) return reject(problem);
    if (state.smelter.running) return reject('alreadyDone');
    if (state.smelter.ore <= 0) return reject('nothingToDo');
    const next = draft(state);
    next.smelter.running = true;
    return accept(next);
  },

  loadPlate(state, _command, content) {
    const tray = content.deck.fixtures.fabricatorTray;
    const problem = fittingProblem(state, content, tray, 'plate');
    if (problem !== null) return reject(problem);
    const next = draft(state);
    next.fabricator.plates += 1;
    next.droids[state.activeDroid].hand = null;
    return accept(next);
  },

  startFabricator(state, _command, content) {
    const problem = terminalProblem(state, content, 'fabricatorTerminal');
    if (problem !== null) return reject(problem);
    if (state.fabricator.running) return reject('alreadyDone');
    if (state.fabricator.plates < content.recipes.fabricatePlates) return reject('nothingToDo');
    const next = draft(state);
    next.fabricator.running = true;
    return accept(next);
  },

  fitServo(state, _command, content) {
    const mount = content.deck.fixtures.bulkheadMount;
    const problem = fittingProblem(state, content, mount, 'servo');
    if (problem !== null) return reject(problem);
    if (state.doors.bulkhead === 'open') return reject('alreadyDone');
    const next = draft(state);
    next.doors.bulkhead = 'open';
    next.droids[state.activeDroid].hand = null;
    return accept(next);
  },
};

/** Run the smelter and fabricator for a stretch of time. They only work while powered. */
export function advanceMachines(state: GameState, seconds: number, content: Content): GameState {
  const smelting = state.smelter.running && state.breakers.smelter;
  const fabricating = state.fabricator.running && state.breakers.fabricator;
  if (!(seconds > 0) || (!smelting && !fabricating)) return state;

  const next = draft(state);
  const { smeltSeconds, fabricatePlates, fabricateSeconds } = content.recipes;

  if (smelting) {
    const smelter = next.smelter;
    smelter.progress += seconds;
    while (smelter.ore > 0 && smelter.progress >= smeltSeconds) {
      smelter.progress -= smeltSeconds;
      smelter.ore -= 1;
      next.trays.smelterTray.plate = (next.trays.smelterTray.plate ?? 0) + 1;
    }
    if (smelter.ore === 0) {
      smelter.running = false;
      smelter.progress = 0;
    }
  }

  if (fabricating) {
    const fabricator = next.fabricator;
    fabricator.progress += seconds;
    if (fabricator.progress >= fabricateSeconds) {
      fabricator.plates -= fabricatePlates;
      fabricator.running = false;
      fabricator.progress = 0;
      next.trays.fabricatorTray.servo = (next.trays.fabricatorTray.servo ?? 0) + 1;
      next.progress.servoMade = true;
    }
  }

  return next;
}
