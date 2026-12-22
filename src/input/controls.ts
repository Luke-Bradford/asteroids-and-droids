import type { Vec2 } from '../sim/types';

/** The browser pieces the controls listen to. Kept as an interface so tests can stand in. */
export interface ControlSurface {
  /** Fires keydown, keyup and blur. In the browser this is the window. */
  keys: EventTarget;
  /** Fires mousemove. In the browser this is the document. */
  pointer: EventTarget;
  /** Fires pointerlockchange. In the browser this is the document. */
  lockEvents: EventTarget;
  requestLock(): void;
  releaseLock(): void;
  isLocked(): boolean;
  /** The size of the window, to judge whether a movement is plausible. */
  size(): { width: number; height: number };
}

/**
 * How the mouse turns the view. `captured`: the mouse is hidden and any movement turns.
 * `drag`: the cursor stays free and holding the left button turns.
 */
export type LookMode = 'captured' | 'drag';

const MOUSE_SENSITIVITY = 0.0022;
/** Dragging turns further per pixel, since each drag is limited by the size of the window. */
const DRAG_SENSITIVITY = 0.004;
/** Turning speed on the arrow keys, in radians per second. */
const KEY_TURN_SPEED = 1.8;
const PITCH_LIMIT = 1.45;

// Over Remote Desktop, and in some virtual machines, the mouse reports where it is rather
// than how far it moved. When the browser re-centres the hidden cursor, it is put straight
// back, and every movement from then on reads as a jump from the middle of the window.
// No hand moves a mouse a quarter of the window between two events, again and again.
const JUMP_FRACTION = 0.25;
const JUMP_MINIMUM = 150;
const JUMPS_TO_GIVE_UP = 3;
const JUMP_WINDOW_MS = 500;

const MOVE_KEYS: Record<string, Vec2> = {
  KeyW: { x: 0, z: 1 },
  KeyS: { x: 0, z: -1 },
  KeyA: { x: -1, z: 0 },
  KeyD: { x: 1, z: 0 },
};
const INTERACT_KEY = 'KeyE';
const DROP_KEY = 'KeyQ';

/** Keyboard and mouse for walking and looking. Holds no game state. */
export class Controls {
  /** Heading. 0 looks north; turning left increases it. */
  yaw = 0;
  /** Looking up is positive. */
  pitch = 0;
  onInteract: (() => void) | null = null;
  onEscape: (() => void) | null = null;
  onDrop: (() => void) | null = null;
  /** The pointer was released or the window lost focus while it was held. */
  onLockLost: (() => void) | null = null;
  /** Capturing the mouse does not work on this setup, so looking has switched to drag. */
  onCaptureFailed: (() => void) | null = null;
  /** Whether dragging turns the view. On only while the player is walking. */
  dragEnabled = false;

  private readonly held = new Set<string>();
  private wasLocked = false;
  private mode: LookMode = 'captured';
  /** The player picked a mode themselves, so do not change it for them. */
  private modeChosen = false;
  private jumpTimes: number[] = [];
  private cursor: Vec2 | null = null;
  private readonly listeners: [EventTarget, string, EventListener][] = [];

  constructor(private readonly surface: ControlSurface) {
    this.listen(surface.keys, 'keydown', (event) => this.keyDown(event));
    this.listen(surface.keys, 'keyup', (event) => this.held.delete(codeOf(event)));
    this.listen(surface.keys, 'blur', () => this.lost());
    this.listen(surface.pointer, 'mousemove', (event) => this.mouseMove(event));
    this.listen(surface.lockEvents, 'pointerlockchange', () => this.lockChanged());
  }

  /** Where the player wants to go: x is to the right, z is forward. At most length 1. */
  moveIntent(): Vec2 {
    let x = 0;
    let z = 0;
    for (const code of this.held) {
      const direction = MOVE_KEYS[code];
      if (direction !== undefined) {
        x += direction.x;
        z += direction.z;
      }
    }
    x = Math.sign(x);
    z = Math.sign(z);
    const length = Math.hypot(x, z);
    return length > 1 ? { x: x / length, z: z / length } : { x, z };
  }

  get interactHeld(): boolean {
    return this.held.has(INTERACT_KEY);
  }

  get lookMode(): LookMode {
    return this.mode;
  }

  /** The player's own choice of how to look around. It is kept even if it works badly. */
  setLookMode(mode: LookMode): void {
    this.mode = mode;
    this.modeChosen = true;
    this.jumpTimes = [];
    this.cursor = null;
  }

  /** Turn the view with the arrow keys, for a stretch of time. */
  turnWithKeys(seconds: number): void {
    const step = KEY_TURN_SPEED * seconds;
    const pressed = (code: string): number => (this.held.has(code) ? 1 : 0);
    const sideways = pressed('ArrowLeft') - pressed('ArrowRight');
    const upward = pressed('ArrowUp') - pressed('ArrowDown');
    if (sideways !== 0 || upward !== 0) this.turn(sideways * step, upward * step);
  }

  /** Capture the mouse, when that is how the player looks around. */
  requestLock(): void {
    if (this.mode === 'captured') this.surface.requestLock();
  }

  releaseLock(): void {
    this.surface.releaseLock();
  }

  /** Forget every held key. Called whenever the player stops being in direct control. */
  clear(): void {
    this.held.clear();
  }

  dispose(): void {
    for (const [target, type, listener] of this.listeners) {
      target.removeEventListener(type, listener);
    }
    this.listeners.length = 0;
    this.held.clear();
  }

  private listen(target: EventTarget, type: string, listener: EventListener): void {
    target.addEventListener(type, listener);
    this.listeners.push([target, type, listener]);
  }

  private keyDown(event: Event): void {
    const code = codeOf(event);
    const repeat = (event as KeyboardEvent).repeat === true;
    if (code === 'Escape') {
      if (!repeat) this.onEscape?.();
      return;
    }
    this.held.add(code);
    if (code === INTERACT_KEY && !repeat) this.onInteract?.();
    if (code === DROP_KEY && !repeat) this.onDrop?.();
  }

  private turn(yaw: number, pitch: number): void {
    this.yaw += yaw;
    this.pitch = Math.max(-PITCH_LIMIT, Math.min(PITCH_LIMIT, this.pitch + pitch));
  }

  private mouseMove(event: Event): void {
    if (this.mode === 'drag') {
      this.drag(event as MouseEvent);
      return;
    }
    if (!this.surface.isLocked()) return;
    const { movementX = 0, movementY = 0 } = event as MouseEvent;
    if (this.isJump(movementX, movementY)) {
      this.jumped(event.timeStamp);
      return;
    }
    this.turn(-movementX * MOUSE_SENSITIVITY, -movementY * MOUSE_SENSITIVITY);
  }

  /** Turn by how far the cursor has moved across the page while the left button is down. */
  private drag(event: MouseEvent): void {
    const from = this.cursor;
    this.cursor = { x: event.clientX, z: event.clientY };
    const leftHeld = (event.buttons & 1) !== 0;
    if (!this.dragEnabled || !leftHeld || from === null) return;
    this.turn(
      -(event.clientX - from.x) * DRAG_SENSITIVITY,
      -(event.clientY - from.z) * DRAG_SENSITIVITY,
    );
  }

  private isJump(movementX: number, movementY: number): boolean {
    const { width, height } = this.surface.size();
    return (
      Math.abs(movementX) > Math.max(JUMP_MINIMUM, width * JUMP_FRACTION) ||
      Math.abs(movementY) > Math.max(JUMP_MINIMUM, height * JUMP_FRACTION)
    );
  }

  /** One jump is a stray and is ignored. Several together mean capture does not work here. */
  private jumped(nowMs: number): void {
    this.jumpTimes = this.jumpTimes.filter((time) => nowMs - time < JUMP_WINDOW_MS);
    this.jumpTimes.push(nowMs);
    if (this.modeChosen || this.jumpTimes.length < JUMPS_TO_GIVE_UP) return;
    this.mode = 'drag';
    this.jumpTimes = [];
    this.cursor = null;
    // Letting go on purpose is not losing the mouse, so do not report it as that.
    this.wasLocked = false;
    this.surface.releaseLock();
    this.onCaptureFailed?.();
  }

  private lockChanged(): void {
    const locked = this.surface.isLocked();
    if (this.wasLocked && !locked) this.lost();
    this.wasLocked = locked;
  }

  private lost(): void {
    this.clear();
    this.wasLocked = false;
    this.onLockLost?.();
  }
}

function codeOf(event: Event): string {
  return (event as KeyboardEvent).code ?? '';
}

/** The real window, document and canvas as a control surface. */
export function browserSurface(canvas: HTMLElement): ControlSurface {
  return {
    keys: window,
    pointer: document,
    lockEvents: document,
    requestLock() {
      // Browsers may refuse (no user gesture, or headless). Play continues without mouse look.
      try {
        const result = canvas.requestPointerLock() as Promise<void> | undefined;
        result?.catch(() => undefined);
      } catch {
        // Refused outright.
      }
    },
    releaseLock() {
      if (document.pointerLockElement !== null) document.exitPointerLock();
    },
    isLocked() {
      return document.pointerLockElement === canvas;
    },
    size() {
      return { width: window.innerWidth, height: window.innerHeight };
    },
  };
}
