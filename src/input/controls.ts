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
}

const MOUSE_SENSITIVITY = 0.0022;
const PITCH_LIMIT = 1.45;

const MOVE_KEYS: Record<string, Vec2> = {
  KeyW: { x: 0, z: 1 },
  KeyS: { x: 0, z: -1 },
  KeyA: { x: -1, z: 0 },
  KeyD: { x: 1, z: 0 },
  ArrowUp: { x: 0, z: 1 },
  ArrowDown: { x: 0, z: -1 },
  ArrowLeft: { x: -1, z: 0 },
  ArrowRight: { x: 1, z: 0 },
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

  private readonly held = new Set<string>();
  private wasLocked = false;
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

  requestLock(): void {
    this.surface.requestLock();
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

  private mouseMove(event: Event): void {
    if (!this.surface.isLocked()) return;
    const { movementX = 0, movementY = 0 } = event as MouseEvent;
    this.yaw -= movementX * MOUSE_SENSITIVITY;
    this.pitch -= movementY * MOUSE_SENSITIVITY;
    this.pitch = Math.max(-PITCH_LIMIT, Math.min(PITCH_LIMIT, this.pitch));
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
  };
}
