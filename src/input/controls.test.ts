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
    size: () => ({ width: 1184, height: 705 }),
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
  for (let i = 0; i < 50; i++) surface.pointer.dispatchEvent(mouse(0, -100));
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

/** A mouse move in drag mode: where the cursor is, and whether the left button is down. */
function cursor(clientX: number, clientY: number, buttons: number): Event {
  return Object.assign(new Event('mousemove'), { clientX, clientY, buttons });
}

// Recorded from Chrome over Remote Desktop: the cursor moving right 10 px at a time.
// Once Chrome re-centres the hidden cursor, Remote Desktop puts it straight back, and
// every step reads as a jump from the middle of the window.
const REMOTE_DESKTOP_SWEEP = [
  10, 10, 10, 10, 20, 10, 10, 10, 0, 430, 0, 440, 0, 450, 0, 460, 0, 470, 0, 480, 0, 586, 0, 586,
];

test('a mouse that cannot be captured is noticed, does not spin the view, and switches to drag', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  let failures = 0;
  let lost = 0;
  controls.onCaptureFailed = () => failures++;
  controls.onLockLost = () => lost++;
  controls.requestLock();
  surface.lockEvents.dispatchEvent(new Event('pointerlockchange'));
  for (const dx of REMOTE_DESKTOP_SWEEP) surface.pointer.dispatchEvent(mouse(dx, 0));
  surface.lockEvents.dispatchEvent(new Event('pointerlockchange'));

  // Only the 90 px of true movement turned the view.
  expect(controls.yaw).toBeCloseTo(-90 * 0.0022, 6);
  expect(controls.lookMode).toBe('drag');
  expect(failures).toBe(1);
  expect(surface.locked).toBe(false);
  expect(lost).toBe(0); // The switch must not throw the player into the menu.
});

test('fast but real mouse movement stays captured', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  controls.requestLock();
  for (let i = 0; i < 40; i++) surface.pointer.dispatchEvent(mouse(160, 40));
  expect(controls.lookMode).toBe('captured');
  expect(controls.yaw).toBeCloseTo(-40 * 160 * 0.0022, 6);
});

test('a single stray jump is ignored without giving up on capture', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  controls.requestLock();
  surface.pointer.dispatchEvent(mouse(-576, 0));
  for (let i = 0; i < 10; i++) surface.pointer.dispatchEvent(mouse(10, 0));
  expect(controls.lookMode).toBe('captured');
  expect(controls.yaw).toBeCloseTo(-100 * 0.0022, 6);
});

test('choosing captured by hand is respected: it is not switched away again', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  controls.setLookMode('drag');
  controls.setLookMode('captured');
  controls.requestLock();
  for (const dx of REMOTE_DESKTOP_SWEEP) surface.pointer.dispatchEvent(mouse(dx, 0));
  expect(controls.lookMode).toBe('captured');
});

test('in drag mode the view turns only while the left button is held', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  controls.setLookMode('drag');
  controls.dragEnabled = true;
  controls.requestLock();
  expect(surface.locked).toBe(false);
  surface.pointer.dispatchEvent(cursor(100, 100, 0));
  surface.pointer.dispatchEvent(cursor(300, 100, 0));
  expect(controls.yaw).toBe(0);
  surface.pointer.dispatchEvent(cursor(400, 150, 1));
  const turned = controls.yaw;
  expect(turned).toBeLessThan(0); // Right turns right, as with a captured mouse.
  expect(controls.pitch).toBeLessThan(0);
  // Let go, bring the cursor back, and drag again: there is no edge to run out at.
  surface.pointer.dispatchEvent(cursor(100, 150, 0));
  expect(controls.yaw).toBe(turned);
  surface.pointer.dispatchEvent(cursor(200, 150, 1));
  expect(controls.yaw).toBeCloseTo(turned * 2, 6);
});

test('dragging does nothing when the player is not walking', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  controls.setLookMode('drag');
  surface.pointer.dispatchEvent(cursor(100, 100, 1));
  surface.pointer.dispatchEvent(cursor(500, 100, 1));
  expect(controls.yaw).toBe(0);
});

test('the arrow keys turn the view and do not walk', () => {
  const surface = fakeSurface();
  const controls = new Controls(surface);
  surface.keys.dispatchEvent(key('keydown', 'ArrowRight'));
  expect(controls.moveIntent()).toEqual({ x: 0, z: 0 });
  controls.turnWithKeys(0.5);
  expect(controls.yaw).toBeLessThan(0);
  surface.keys.dispatchEvent(key('keyup', 'ArrowRight'));
  const yaw = controls.yaw;
  controls.turnWithKeys(0.5);
  expect(controls.yaw).toBe(yaw);
  surface.keys.dispatchEvent(key('keydown', 'ArrowUp'));
  controls.turnWithKeys(100);
  expect(controls.pitch).toBeGreaterThan(1);
  expect(controls.pitch).toBeLessThan(Math.PI / 2);
});
