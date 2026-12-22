// Test support only. Nothing in the game imports this file.
import {
  CIRCUIT_IDS,
  CONTAINER_IDS,
  DEPOSIT_IDS,
  TRAY_IDS,
  type CircuitId,
  type DirectiveId,
  type DoorId,
  type DroidId,
  type ItemKind,
} from './ids';
import { cellKind, cellOf, centre, findPath } from './nav';
import { currentDirective, IRON_NEEDED } from './objectives';
import { createInitialState } from './state';
import { advance, applyCommand } from './step';
import type { Cell, Command, Content, DroidState, GameState, Result, Vec2 } from './types';

/** The state from an accepted command; throws with the reason when it was rejected. */
export function must(result: Result): GameState {
  if (!result.ok) throw new Error(`command rejected: ${result.reason}`);
  return result.state;
}

/** The rejection reason, or null when the command was accepted. */
export function reasonOf(result: Result): string | null {
  return result.ok ? null : result.reason;
}

/** A copy of the state with a droid standing at the centre of a cell. */
export function at(state: GameState, droid: DroidId, cell: Cell): GameState {
  const next = structuredClone(state);
  next.droids[droid].pos = centre(cell);
  return next;
}

/** A walkable cell directly beside a target cell, for standing at wall-mounted things. */
export function standCell(content: Content, target: Cell): Cell {
  const neighbours: Cell[] = [
    { x: target.x, z: target.z + 1 },
    { x: target.x, z: target.z - 1 },
    { x: target.x + 1, z: target.z },
    { x: target.x - 1, z: target.z },
  ];
  for (const n of neighbours) {
    const kind = cellKind(content, n);
    if (kind === 'floor' || kind === 'outside') return n;
  }
  throw new Error(`no walkable cell beside ${target.x},${target.z}`);
}

export function deepFreeze<T>(value: T): T {
  if (value !== null && typeof value === 'object' && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const inner of Object.values(value)) deepFreeze(inner);
  }
  return value;
}

export const CHECKPOINTS = [
  'wake',
  'power',
  'bridge',
  'secondDroid',
  'mine',
  'make',
  'door',
] as const;
export type Checkpoint = (typeof CHECKPOINTS)[number];

/** The directive a solver stops at to leave the game just after each step of the slice. */
const STOP_AT: Record<Checkpoint, DirectiveId | null> = {
  wake: 'findBreakers',
  power: 'accessBridge',
  bridge: 'checkFeeds',
  secondDroid: 'scan',
  mine: 'make',
  make: 'fitServo',
  door: null,
};

export interface SolveOptions {
  stopAt?: DirectiveId;
  maxCommands?: number;
  fitFuse?: boolean;
}

/**
 * Plays the slice the way a careful player would, using only commands for the active
 * droid, and throws if it is ever refused or runs out of moves. It decides what to do
 * from the current state alone, so it can be started from any state.
 */
class Solver {
  commands = 0;

  constructor(
    public state: GameState,
    private readonly content: Content,
    private readonly maxCommands: number,
  ) {}

  private get deck(): Content['deck'] {
    return this.content.deck;
  }

  private get me(): DroidState {
    return this.state.droids[this.state.activeDroid];
  }

  do(command: Command): void {
    if (++this.commands > this.maxCommands) throw new Error('solver ran out of commands');
    const result = applyCommand(this.state, command, this.content);
    if (!result.ok) {
      throw new Error(
        `solver refused: ${command.type} -> ${result.reason} (directive ${currentDirective(this.state)})`,
      );
    }
    this.state = result.state;
  }

  wait(seconds: number): void {
    if (++this.commands > this.maxCommands) throw new Error('solver ran out of commands');
    this.state = advance(this.state, seconds, this.content);
  }

  walkTo(cell: Cell): void {
    const path = findPath(this.state, this.content, this.state.activeDroid, cell);
    if (path === null) {
      throw new Error(`solver: ${this.state.activeDroid} has no path to ${cell.x},${cell.z}`);
    }
    for (const step of path) this.do({ type: 'move', pos: centre(step), facing: 0 });
  }

  /** Stand on a walkable cell beside a target the active droid can get to. */
  goBeside(target: Cell): void {
    const neighbours: Cell[] = [
      { x: target.x, z: target.z + 1 },
      { x: target.x, z: target.z - 1 },
      { x: target.x + 1, z: target.z },
      { x: target.x - 1, z: target.z },
    ];
    for (const cell of neighbours) {
      if (findPath(this.state, this.content, this.state.activeDroid, cell) !== null) {
        this.walkTo(cell);
        return;
      }
    }
    throw new Error(`solver: nowhere to stand beside ${target.x},${target.z}`);
  }

  /** Make exactly these circuits live, switching others off first to free supply. */
  power(wanted: CircuitId[]): void {
    const turnOff = CIRCUIT_IDS.filter((id) => this.state.breakers[id] && !wanted.includes(id));
    const turnOn = CIRCUIT_IDS.filter((id) => !this.state.breakers[id] && wanted.includes(id));
    if (turnOff.length + turnOn.length === 0) return;
    this.goBeside(this.deck.terminals.breakerPanel.cell);
    for (const id of [...turnOff, ...turnOn]) this.do({ type: 'toggleBreaker', circuit: id });
  }

  openDoor(door: DoorId): void {
    if (this.state.doors[door] === 'open') return;
    const power = this.deck.doors[door].power;
    if (power === 'doors' || power === 'launchBay') this.power([power]);
    this.goBeside(this.deck.doors[door].cell);
    this.do({ type: 'openDoor', door });
  }

  become(droid: DroidId): void {
    if (this.state.activeDroid === droid) return;
    this.power(['network']);
    this.goBeside(this.deck.terminals.breakerPanel.cell);
    this.do({ type: 'transfer', terminal: 'breakerPanel', to: droid });
  }

  emptyHand(): void {
    if (this.me.hand !== null) this.do({ type: 'drop' });
  }

  /** Pick up an item from wherever one is. Returns false when none exists. */
  fetch(kind: ItemKind): boolean {
    if (this.me.hand === kind) return true;
    this.emptyHand();
    for (const id of CONTAINER_IDS) {
      if ((this.state.containers[id][kind] ?? 0) > 0) {
        this.openDoor('storesDoor');
        this.goBeside(this.deck.containers[id].cell);
        this.do({ type: 'openContainer', container: id });
        this.do({ type: 'take', from: { container: id, item: kind } });
        return true;
      }
    }
    for (const id of TRAY_IDS) {
      if ((this.state.trays[id][kind] ?? 0) > 0) {
        this.openDoor('forgeDoor');
        this.goBeside(this.deck.fixtures[id]);
        this.do({ type: 'take', from: { tray: id } });
        return true;
      }
    }
    const floorIndex = this.state.floorItems.findIndex((item) => item.kind === kind);
    if (floorIndex >= 0) {
      this.walkTo(cellOf((this.state.floorItems[floorIndex] as { pos: Vec2 }).pos));
      this.do({ type: 'take', from: { floorIndex } });
      return true;
    }
    return false;
  }

  atBridge(circuits: CircuitId[]): void {
    this.openDoor('bridgeDoor');
    this.power(circuits);
    this.goBeside(this.deck.terminals.bridgeConsole.cell);
  }

  fitFuse(): void {
    this.become('maint1');
    if (!this.fetch('fuse')) throw new Error('solver: no fuse anywhere');
    this.goBeside(this.deck.fixtures.coupling);
    this.do({ type: 'installFuse' });
  }

  step(directive: DirectiveId): void {
    switch (directive) {
      case 'findBreakers': {
        this.goBeside(this.deck.terminals.breakerPanel.cell);
        const on = CIRCUIT_IDS.find((id) => this.state.breakers[id]);
        this.do({ type: 'toggleBreaker', circuit: on ?? 'doors' });
        return;
      }
      case 'powerBridge':
        this.openDoor('bridgeDoor');
        this.power(['bridge']);
        return;
      case 'accessBridge':
        this.atBridge(['bridge']);
        this.do({ type: 'useTerminal', terminal: 'bridgeConsole' });
        return;
      case 'checkFeeds':
        this.atBridge(['bridge', 'network']);
        // Put the launch bay on a monitor if it is not already, then look.
        if (!this.state.feedSlots.includes('camLaunchBay')) {
          this.do({ type: 'setFeed', slot: 0, camera: 'camLaunchBay' });
        }
        this.do({ type: 'viewFeeds' });
        return;
      case 'repairMiner':
        if (!this.fetch('powerCell')) throw new Error('solver: no power cell anywhere');
        this.openDoor('launchBayDoor');
        this.goBeside(cellOf(this.state.droids.miner1.pos));
        this.do({ type: 'repairDroid', droid: 'miner1' });
        return;
      case 'transfer':
        this.become(this.state.activeDroid === 'maint1' ? 'miner1' : 'maint1');
        return;
      case 'scan':
        this.atBridge(['bridge']);
        this.do({ type: 'runScan' });
        for (const id of DEPOSIT_IDS) {
          // Read the spectrum the way the reference card says to.
          if (this.content.deposits[id].spectrum.Fe > 0.6 && !this.state.scan.tagged.includes(id)) {
            this.do({ type: 'toggleTag', deposit: id });
          }
        }
        return;
      case 'mine':
        this.mine();
        return;
      case 'make':
        this.make();
        return;
      case 'fitServo':
        this.become('maint1');
        if (!this.fetch('servo')) throw new Error('solver: no servo anywhere');
        this.goBeside(this.deck.fixtures.bulkheadMount);
        this.do({ type: 'fitServo' });
        return;
      case 'complete':
        return;
    }
  }

  private mine(): void {
    this.become('miner1');
    const hopper = this.me.hopper;
    const carried = hopper.ironOre + hopper.slag;
    const enough = hopper.ironOre + this.state.progress.ironDelivered >= IRON_NEEDED;
    if (carried > 0 && (enough || carried >= this.content.hopperCapacity)) {
      this.openDoor('forgeDoor');
      this.goBeside(this.deck.fixtures.smelterIntake);
      this.do({ type: 'dumpHopper' });
      return;
    }
    const target = DEPOSIT_IDS.find(
      (id) => this.content.deposits[id].spectrum.Fe > 0.6 && this.state.deposits[id] > 0,
    );
    if (target === undefined) throw new Error('solver: no iron left to cut');
    this.openDoor('launchBayDoor');
    this.openDoor('airlock');
    this.goBeside(this.content.deposits[target].cell);
    this.do({ type: 'cut', deposit: target });
  }

  private make(): void {
    this.openDoor('forgeDoor');
    const needed = this.content.recipes.fabricatePlates;
    if (this.state.fabricator.plates >= needed) {
      this.power(['fabricator']);
      this.goBeside(this.deck.terminals.fabricatorTerminal.cell);
      if (!this.state.fabricator.running) this.do({ type: 'startFabricator' });
      this.wait(1);
      return;
    }
    this.become('maint1');
    if (this.fetch('plate')) {
      this.goBeside(this.deck.fixtures.fabricatorTray);
      this.do({ type: 'loadPlate' });
      return;
    }
    if (this.state.smelter.ore <= 0) throw new Error('solver: no ore and no plates');
    this.power(['smelter']);
    this.goBeside(this.deck.terminals.smelterTerminal.cell);
    if (!this.state.smelter.running) this.do({ type: 'startSmelter' });
    this.wait(1);
  }
}

export function solve(
  state: GameState,
  content: Content,
  options: SolveOptions = {},
): { state: GameState; commands: number } {
  const solver = new Solver(state, content, options.maxCommands ?? 5000);
  for (;;) {
    const directive = currentDirective(solver.state);
    if (directive === 'complete' || directive === options.stopAt) break;
    if (
      options.fitFuse === true &&
      !solver.state.couplingRepaired &&
      directive !== 'findBreakers'
    ) {
      solver.fitFuse();
      continue;
    }
    solver.step(directive);
  }
  return { state: solver.state, commands: solver.commands };
}

export function checkpointState(content: Content, checkpoint: Checkpoint): GameState {
  const stopAt = STOP_AT[checkpoint];
  const options: SolveOptions = stopAt === null ? {} : { stopAt };
  return solve(createInitialState(content), content, options).state;
}
