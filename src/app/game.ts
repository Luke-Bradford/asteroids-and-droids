import type * as THREE from 'three';
import {
  DRAG_LOOK_NOTICE,
  DROID_LABELS,
  ITEM_LABELS,
  ORE_LABELS,
  REJECT_MESSAGES,
} from '../content/labels';
import { resolveMove } from '../input/collision';
import { browserSurface, Controls } from '../input/controls';
import type { Look } from '../render/looks';
import { createCamera, createRenderer, fitToWindow } from '../render/renderer';
import { World } from '../render/world';
import { ORE_KINDS, type TerminalId } from '../sim/ids';
import { centre, findPath, forward } from '../sim/nav';
import { currentDirective } from '../sim/objectives';
import { parseSave, serialize } from '../sim/save';
import { createInitialState } from '../sim/state';
import { advance, applyCommand } from '../sim/step';
import type { Cell, Command, Content, GameState, Result, Vec2 } from '../sim/types';
import { applyScreenColours, Hud } from '../ui/hud';
import { pickInteraction, yawToward, type Interaction } from './interact';
import type { SaveStore } from './storage';

export type Mode = 'walk' | 'terminal' | 'menu';

export interface GameOptions {
  look: Look;
  store: SaveStore;
  content: Content;
}

/** Walking speed, in cells per second. */
export const WALK_SPEED = 2.2;
/** The longest stretch of time one frame may cover. Stops a stalled tab from lurching. */
export const MAX_FRAME_SECONDS = 0.1;
/** How long the cutter must be held on an outcrop to free one unit of ore. */
export const CUT_SECONDS = 1.5;
/** How long the closing message stays up when the slice is finished. */
const END_CARD_MS = 6000;
/** How long a notice the player needs to read stays up. */
const NOTICE_MS = 7000;
/** How often the droid's position is written to the save while walking. */
const POSITION_SAVE_MS = 2000;

/** The running game: owns the state and wires rules, view, input and display together. */
export class Game {
  readonly content: Content;
  readonly world: World;
  readonly camera: THREE.PerspectiveCamera;
  readonly renderer: THREE.WebGLRenderer;
  readonly controls: Controls;
  readonly hud: Hud;
  readonly canvas: HTMLCanvasElement;
  /** The layer terminal screens are drawn into. */
  readonly overlay: HTMLDivElement;

  private current: GameState;
  private currentMode: Mode = 'menu';
  private started = false;
  private readonly store: SaveStore;
  private lastFrameMs = 0;
  private positionDirty = false;
  private lastPositionSaveMs = 0;
  private interaction: Interaction | null = null;
  private frameCount = 0;
  private cutSeconds = 0;
  /** Extra work done each frame by parts added on top of the core loop. */
  private readonly frameHooks: ((seconds: number, nowMs: number) => void)[] = [];
  private readonly stateHooks: ((next: GameState, previous: GameState) => void)[] = [];

  constructor(root: HTMLElement, options: GameOptions) {
    this.content = options.content;
    this.store = options.store;
    root.classList.add('aad');
    applyScreenColours(root, options.look);

    this.canvas = document.createElement('canvas');
    this.overlay = document.createElement('div');
    this.hud = new Hud(options.look);
    root.append(this.canvas, this.overlay, this.hud.element);

    this.renderer = createRenderer(this.canvas, options.look);
    this.camera = createCamera();
    this.world = new World(options.content, options.look);
    this.controls = new Controls(browserSurface(this.canvas));

    this.current = this.load();
    this.faceAs(this.current);

    this.controls.onInteract = () => this.interact();
    this.controls.onEscape = () => this.escape();
    this.controls.onDrop = () => this.drop();
    this.controls.onLockLost = () => {
      if (this.currentMode === 'walk') this.openMenu();
    };
    this.canvas.addEventListener('click', () => {
      if (this.currentMode === 'walk') this.controls.requestLock();
    });
    this.hud.onResume = () => this.resume();
    this.hud.onWipe = () => this.reset();
    this.controls.onCaptureFailed = () => {
      this.hud.flash(DRAG_LOOK_NOTICE, performance.now(), NOTICE_MS);
    };
    this.hud.onToggleLook = () => {
      this.controls.setLookMode(this.controls.lookMode === 'drag' ? 'captured' : 'drag');
      this.hud.setLookMode(this.controls.lookMode);
    };

    this.openMenu();
  }

  get state(): GameState {
    return this.current;
  }

  get mode(): Mode {
    return this.currentMode;
  }

  /** Frames drawn so far. Tests and the frame-rate readout use it. */
  get frames(): number {
    return this.frameCount;
  }

  start(): void {
    const tick = (nowMs: number): void => {
      this.frame(nowMs);
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  /** Apply a command through the rules. The only way state changes, besides time passing. */
  dispatch(command: Command): Result {
    const result = applyCommand(this.current, command, this.content);
    if (result.ok) {
      this.setState(result.state);
      if (command.type === 'move') this.positionDirty = true;
      else this.save();
    }
    return result;
  }

  onFrame(hook: (seconds: number, nowMs: number) => void): void {
    this.frameHooks.push(hook);
  }

  onStateChange(hook: (next: GameState, previous: GameState) => void): void {
    this.stateHooks.push(hook);
  }

  setMode(mode: Mode): void {
    if (mode === this.currentMode) return;
    this.currentMode = mode;
    // Whatever was held belongs to the mode that just ended.
    this.controls.clear();
    this.controls.dragEnabled = mode === 'walk';
    this.hud.setWalkingDisplay(mode !== 'terminal');
  }

  openMenu(): void {
    this.setMode('menu');
    this.controls.releaseLock();
    this.hud.setLookMode(this.controls.lookMode);
    this.hud.showMenu({
      started: this.started,
      droidName: DROID_LABELS[this.current.activeDroid],
      canSave: this.store.available,
    });
  }

  resume(): void {
    this.started = true;
    this.hud.hideMenu();
    this.setMode('walk');
    this.controls.requestLock();
  }

  /** Throw the saved game away and start again from the beginning. */
  reset(): void {
    this.store.clear();
    this.setState(createInitialState(this.content));
    this.faceAs(this.current);
    this.started = false;
    this.openMenu();
  }

  /** Plug into a terminal. Filled in by the terminal layer; until then it only registers use. */
  enterTerminal: (terminal: TerminalId) => void = (terminal) => {
    this.dispatch({ type: 'useTerminal', terminal });
  };

  leaveTerminal: () => void = () => undefined;

  /** Walk the active droid along the shortest path to a cell. For tests and debugging. */
  walkTo(cell: Cell): boolean {
    const path = findPath(this.current, this.content, this.current.activeDroid, cell);
    if (path === null) return false;
    for (const step of path) {
      const moved = this.dispatch({ type: 'move', pos: centre(step), facing: this.controls.yaw });
      if (!moved.ok) return false;
    }
    return true;
  }

  /** Walk to a cell beside a target and turn to face it. For tests and debugging. */
  approach(target: Cell): boolean {
    const beside: Cell[] = [
      { x: target.x, z: target.z + 1 },
      { x: target.x, z: target.z - 1 },
      { x: target.x + 1, z: target.z },
      { x: target.x - 1, z: target.z },
    ];
    for (const cell of beside) {
      if (!this.walkTo(cell)) continue;
      const pos = this.me.pos;
      this.controls.yaw = yawToward(pos, centre(target));
      this.controls.pitch = 0;
      return this.dispatch({ type: 'move', pos, facing: this.controls.yaw }).ok;
    }
    return false;
  }

  /** Show a short message in place of the prompt. */
  flash(message: string): void {
    this.hud.flash(message, performance.now());
  }

  // --- the frame ----------------------------------------------------------

  private frame(nowMs: number): void {
    const seconds = Math.min(
      MAX_FRAME_SECONDS,
      this.lastFrameMs === 0 ? 0 : (nowMs - this.lastFrameMs) / 1000,
    );
    this.lastFrameMs = nowMs;

    fitToWindow(this.renderer, this.camera);
    if (this.currentMode === 'walk') {
      this.walk(seconds);
      this.holdAction(seconds);
    } else {
      this.cutSeconds = 0;
      this.cutProgress = null;
    }

    const advanced = advance(this.current, seconds, this.content);
    if (advanced !== this.current) {
      // A machine finishing something is worth saving; mere progress is not.
      const finished =
        advanced.trays !== this.current.trays &&
        JSON.stringify(advanced.trays) !== JSON.stringify(this.current.trays);
      this.setState(advanced);
      if (finished) this.save();
    }

    if (this.positionDirty && nowMs - this.lastPositionSaveMs > POSITION_SAVE_MS) this.save(nowMs);

    this.world.sync(this.current);
    if (this.currentMode !== 'terminal') {
      this.world.setEye(this.camera, this.me.pos, this.controls.yaw, this.controls.pitch);
    }
    for (const hook of this.frameHooks) hook(seconds, nowMs);

    this.world.hideDroid(this.current.activeDroid);
    this.renderer.setRenderTarget(null);
    this.renderer.render(this.world.scene, this.camera);

    this.interaction =
      this.currentMode === 'walk'
        ? pickInteraction(this.current, this.content, this.controls.yaw)
        : null;
    this.hud.update(
      {
        directive: this.content.directives[currentDirective(this.current)],
        droidName: DROID_LABELS[this.current.activeDroid],
        carried: this.carriedText(),
        prompt: this.promptText(),
        actionable: this.interaction !== null && this.canAct(this.interaction),
        cutProgress: this.cutProgress,
      },
      nowMs,
    );

    this.frameCount++;
    if (this.frameCount === 3) window.__aadReady = true;
  }

  /** How far through a held action the player is, 0..1, or null when none is under way. */
  cutProgress: number | null = null;

  /**
   * Held actions, such as cutting: progress builds while the key is held on the target
   * and the command is sent each time it fills. Letting go just stops; nothing is lost.
   */
  private holdAction(seconds: number): void {
    const found = pickInteraction(this.current, this.content, this.controls.yaw);
    if (found?.hold !== true || found.command === undefined || !this.controls.interactHeld) {
      this.cutSeconds = 0;
      this.cutProgress = null;
      return;
    }
    this.cutSeconds += seconds;
    if (this.cutSeconds >= CUT_SECONDS) {
      this.cutSeconds = 0;
      const result = this.dispatch(found.command);
      if (!result.ok) this.flash(REJECT_MESSAGES[result.reason]);
    }
    this.cutProgress = this.cutSeconds / CUT_SECONDS;
  }

  private walk(seconds: number): void {
    this.controls.turnWithKeys(seconds);
    const intent = this.controls.moveIntent();
    const yaw = this.controls.yaw;
    const from = this.me.pos;
    let to: Vec2 = from;
    if (intent.x !== 0 || intent.z !== 0) {
      const ahead = forward(yaw);
      const right = { x: -ahead.z, z: ahead.x };
      const distance = WALK_SPEED * seconds;
      to = resolveMove(this.current, this.content, this.current.activeDroid, from, {
        x: (ahead.x * intent.z + right.x * intent.x) * distance,
        z: (ahead.z * intent.z + right.z * intent.x) * distance,
      });
    }
    if (to !== from || yaw !== this.me.facing) {
      this.dispatch({ type: 'move', pos: to, facing: yaw });
    }
  }

  private interact(): void {
    if (this.currentMode !== 'walk') return;
    const found = pickInteraction(this.current, this.content, this.controls.yaw);
    if (found === null) return;
    if (found.terminal !== undefined) {
      this.enterTerminal(found.terminal);
      return;
    }
    // Held actions are driven by the frame loop, not by the key press.
    if (found.command === undefined || found.hold === true) return;
    const result = this.dispatch(found.command);
    if (!result.ok) this.flash(REJECT_MESSAGES[result.reason]);
  }

  /** Put down whatever is held, where the droid stands. */
  private drop(): void {
    if (this.currentMode !== 'walk') return;
    const result = this.dispatch({ type: 'drop' });
    if (!result.ok) this.flash(REJECT_MESSAGES[result.reason]);
  }

  private escape(): void {
    if (this.currentMode === 'terminal') this.leaveTerminal();
    else if (this.currentMode === 'walk') this.openMenu();
    // In the menu, Escape does nothing: the browser also uses it to release the mouse,
    // and treating that same press as "resume" would close the menu the moment it opened.
  }

  private canAct(found: Interaction): boolean {
    return found.command !== undefined || found.terminal !== undefined;
  }

  private promptText(): string | null {
    const found = this.interaction;
    if (found === null) return null;
    if (!this.canAct(found)) return found.prompt;
    return found.hold === true ? `[hold E] ${found.prompt}` : `[E] ${found.prompt}`;
  }

  private carriedText(): string {
    const me = this.me;
    if (this.content.droidKinds[me.kind].cutter) {
      const total = ORE_KINDS.reduce((sum, kind) => sum + me.hopper[kind], 0);
      const parts = ORE_KINDS.filter((kind) => me.hopper[kind] > 0).map(
        (kind) => `${me.hopper[kind]} ${ORE_LABELS[kind]}`,
      );
      const detail = parts.length > 0 ? `: ${parts.join(', ')}` : '';
      return `Hopper ${total}/${this.content.hopperCapacity}${detail}`;
    }
    return me.hand === null ? '' : `Holding: ${ITEM_LABELS[me.hand]}  [Q] put down`;
  }

  // --- state and saving ---------------------------------------------------

  private get me(): GameState['droids'][keyof GameState['droids']] {
    return this.current.droids[this.current.activeDroid];
  }

  private setState(next: GameState): void {
    const previous = this.current;
    if (next === previous) return;
    this.current = next;
    if (next.activeDroid !== previous.activeDroid) this.faceAs(next);
    if (currentDirective(next) === 'complete' && currentDirective(previous) !== 'complete') {
      this.hud.showEndCard(this.content.directives.complete, END_CARD_MS);
    }
    for (const hook of this.stateHooks) hook(next, previous);
  }

  /** Look the way the active droid's body is facing. Used on load and on transfer. */
  private faceAs(state: GameState): void {
    this.controls.yaw = state.droids[state.activeDroid].facing;
    this.controls.pitch = 0;
  }

  private load(): GameState {
    const text = this.store.load();
    if (text !== null) {
      const saved = parseSave(text, this.content);
      if (saved !== null) return saved;
      // Not a save this game could have written. Discard it and start fresh.
      this.store.clear();
    }
    return createInitialState(this.content);
  }

  private save(nowMs = performance.now()): void {
    this.store.save(serialize(this.current));
    this.positionDirty = false;
    this.lastPositionSaveMs = nowMs;
  }
}
