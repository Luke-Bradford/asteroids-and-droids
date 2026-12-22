import { expect, test } from 'vitest';
import { Controls, type ControlSurface } from './controls';

/** Stand-ins for the window and canvas: plain event targets the test can fire events on. */
function fakeSurface(): ControlSurface & { locked: boolean } {
  return {
    keys: new EventTarget(),
    pointer: new EventTarget(),
    lockEvents: new EventTarget(),
    locked: false,
    requestLock() {
      this.locked = true;
    },
    releaseLock() {
      this.locked = false;
    },
    isLocked() {
      return this.locked;
    },
  };
}

function key(type: 'keydown' | 'keyup', code: string, repeat = false): Event {
  return Object.assign(new Event(type), { code, repeat });
}

function mouse(movementX: number, movementY: number): Event {
  return Object.assign(new Event('mousemove'), { movementX, movementY });
}

test('holding W gives a forward intent', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.keys.dispatchEvent(key('keydown', 'KeyW'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 1 });
});

test('opposite keys cancel, and diagonals are not faster', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.keys.dispatchEvent(key('keydown', 'KeyW'));
  surface.keys.dispatchEvent(key('keydown', 'KeyS'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
  surface.keys.dispatchEvent(key('keyup', 'KeyS'));
  surface.keys.dispatchEvent(key('keydown', 'KeyD'));
  const diagonal = controls.moveIntent();
  expect(Math.hypot(diagonal.x, diagonal.z)).toBeCloseTo(1, 6);
  expect(diagonal.x).toBeGreaterThan(0);
});

test('releasing a key stops the intent', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.keys.dispatchEvent(key('keydown', 'KeyA'));
  surface.keys.dispatchEvent(key('keyup', 'KeyA'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
});

test('clear zeroes the intent while W is still held', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.keys.dispatchEvent(key('keydown', 'KeyW'));
  controls.clear();
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
  expect(controls.interactHeld).toBe(false);
});

test('a window blur zeroes the intent and reports the lock lost', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  let lost = 0;
  controls.onLockLost = () => lost++;
  surface.keys.dispatchEvent(key('keydown', 'KeyW'));
  surface.keys.dispatchEvent(new Event('blur'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
  expect(lost).toBe(1);
});

test('losing pointer lock zeroes the intent and reports it', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  let lost = 0;
  controls.onLockLost = () => lost++;
  surface.locked = true;
  surface.lockEvents.dispatchEvent(new Event('pointerlockchange'));
  expect(lost).toBe(0);
  surface.keys.dispatchEvent(key('keydown', 'KeyW'));
  surface.locked = false;
  surface.lockEvents.dispatchEvent(new Event('pointerlockchange'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
  expect(lost).toBe(1);
});

test('E fires interact once per press, not on key repeat', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  let presses = 0;
  controls.onInteract = () => presses++;
  surface.keys.dispatchEvent(key('keydown', 'KeyE'));
  surface.keys.dispatchEvent(key('keydown', 'KeyE', true));
  surface.keys.dispatchEvent(key('keydown', 'KeyE', true));
  expect(presses).toBe(1);
  expect(controls.interactHeld).toBe(true);
  surface.keys.dispatchEvent(key('keyup', 'KeyE'));
  expect(controls.interactHeld).toBe(false);
});

test('Escape is reported', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  let escapes = 0;
  controls.onEscape = () => escapes++;
  surface.keys.dispatchEvent(key('keydown', 'Escape'));
  expect(escapes).toBe(1);
});

test('the mouse turns the view only while the pointer is locked', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.pointer.dispatchEvent(mouse(100, 0));
  expect(controls.yaw).toBe(0);
  surface.locked = true;
  surface.pointer.dispatchEvent(mouse(100, 50));
  expect(controls.yaw).toBeLessThan(0); // Mouse right turns right: yaw decreases.
  expect(controls.pitch).toBeLessThan(0); // Mouse down looks down.
});

test('looking up and down is limited short of straight up or down', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.locked = true;
  surface.pointer.dispatchEvent(mouse(0, -100000));
  expect(controls.pitch).toBeLessThan(Math.PI / 2);
  expect(controls.pitch).toBeGreaterThan(1);
});

test('nothing is reported after dispose', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  controls.dispose();
  surface.keys.dispatchEvent(key('keydown', 'KeyW'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
});

test('Q asks to drop what is held, once per press', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  let drops = 0;
  controls.onDrop = () => drops++;
  surface.keys.dispatchEvent(key('keydown', 'KeyQ'));
  surface.keys.dispatchEvent(key('keydown', 'KeyQ', true));
  expect(drops).toBe(1);
});
