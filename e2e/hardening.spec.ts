import { expect, test } from '@playwright/test';
import { saveKey } from '../src/app/storage';
import { CONTENT } from '../src/content';
import { contentFingerprint } from '../src/sim/save';
import { approach, engage, openFresh, state, waitUntilReady, watchForProblems } from './helpers';

const deck = CONTENT.deck;
const SAVE_KEY = saveKey(contentFingerprint(CONTENT));

test('the terminal overlay follows the monitor when the window is resized', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await approach(page, deck.terminals.breakerPanel.cell);
  await page.keyboard.press('KeyE');
  const terminal = page.locator('[data-terminal="breakerPanel"]');
  await expect(terminal).toBeVisible();
  await page.waitForTimeout(600); // Let the view finish turning to the monitor.

  for (const size of [
    { width: 1280, height: 720 },
    { width: 900, height: 700 },
    { width: 1600, height: 600 },
  ]) {
    await page.setViewportSize(size);
    // Two frames: one to pick up the new size, one to place the overlay.
    await page.evaluate(
      () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))),
    );
    const box = await terminal.boundingBox();
    const want = await page.evaluate(() => {
      const rect = window.__aad?.screenRect();
      return rect ? { x: rect.x, y: rect.y, width: rect.width, height: rect.height } : null;
    });
    if (box === null || want === null) throw new Error('overlay or monitor rectangle missing');
    const label = `${size.width}x${size.height}`;
    expect(Math.abs(box.x - want.x), `${label} left`).toBeLessThanOrEqual(2);
    expect(Math.abs(box.y - want.y), `${label} top`).toBeLessThanOrEqual(2);
    expect(Math.abs(box.width - want.width), `${label} width`).toBeLessThanOrEqual(2);
    expect(Math.abs(box.height - want.height), `${label} height`).toBeLessThanOrEqual(2);
    expect(box.x, `${label} inside left`).toBeGreaterThanOrEqual(0);
    expect(box.y, `${label} inside top`).toBeGreaterThanOrEqual(0);
    expect(box.x + box.width, `${label} inside right`).toBeLessThanOrEqual(size.width);
    expect(box.y + box.height, `${label} inside bottom`).toBeLessThanOrEqual(size.height);
    // Every breaker still fits on the screen without scrolling.
    await expect(page.getByTestId('breaker-fabricator')).toBeInViewport({ ratio: 1 });
  }
  expect(problems).toEqual([]);
});

test('a corrupted save starts a fresh game', async ({ page }) => {
  const problems = watchForProblems(page);
  await page.goto('/?debug=1');
  await page.evaluate((key) => window.localStorage.setItem(key, '{not json'), SAVE_KEY);
  await page.reload();
  await waitUntilReady(page);
  await engage(page);
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.findBreakers);
  // The bad save is gone rather than left to fail again next time.
  expect(await page.evaluate((key) => window.localStorage.getItem(key), SAVE_KEY)).toBeNull();
  expect(problems).toEqual([]);
});

test('a save edited to cheat is refused and a fresh game starts', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await approach(page, deck.terminals.breakerPanel.cell);
  await page.waitForTimeout(2600);
  await page.evaluate((key) => {
    const raw = JSON.parse(window.localStorage.getItem(key) ?? '{}');
    for (const id of Object.keys(raw.breakers)) raw.breakers[id] = true;
    window.localStorage.setItem(key, JSON.stringify(raw));
  }, SAVE_KEY);
  await page.reload();
  await waitUntilReady(page);
  const loaded = await state(page);
  expect(Object.values(loaded.breakers).every((on) => !on)).toBe(true);
  expect(problems).toEqual([]);
});

test('the game says so when WebGL is unavailable', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(String(error)));
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null;
  });
  await page.goto('/');
  await expect(page.getByTestId('no-webgl')).toBeVisible();
  await expect(page.getByTestId('no-webgl')).toContainText('WebGL');
  expect(errors).toEqual([]);
});

test('play carries on, and says so, when the browser will not store a save', async ({ page }) => {
  const problems = watchForProblems(page);
  await page.addInitScript(() => {
    Storage.prototype.setItem = () => {
      throw new DOMException('blocked', 'QuotaExceededError');
    };
  });
  await page.goto('/?debug=1');
  await waitUntilReady(page);
  await expect(page.getByTestId('save-status')).toHaveText('Memory write unavailable');
  await engage(page);
  await approach(page, deck.terminals.breakerPanel.cell);
  await page.keyboard.press('KeyE');
  await page.getByTestId('breaker-doors').click();
  expect((await state(page)).breakers.doors).toBe(true);
  expect(problems).toEqual([]);
});

test('holding W walks forward through an open door and stops at the far wall', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  const start = (await state(page)).droids.maint1.pos;
  await page.keyboard.down('KeyW');
  await page.waitForTimeout(3500);
  await page.keyboard.up('KeyW');
  const end = (await state(page)).droids.maint1.pos;
  // The droid starts facing south, in line with the open bay door. The corridor's far
  // wall face is at z = 9, and the droid is 0.3 wide.
  expect(end.x).toBeCloseTo(start.x, 1);
  expect(end.z).toBeCloseTo(9 - 0.3, 1);
  // Letting go stops it.
  await page.waitForTimeout(300);
  expect((await state(page)).droids.maint1.pos).toEqual(end);
  expect(problems).toEqual([]);
});

test('held keys are dropped when the system menu opens', async ({ page }) => {
  await openFresh(page);
  await engage(page);
  await page.keyboard.down('KeyW');
  await page.waitForTimeout(200);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('system-menu')).toBeVisible();
  const paused = (await state(page)).droids.maint1.pos;
  await page.waitForTimeout(400);
  expect((await state(page)).droids.maint1.pos).toEqual(paused);
  // Resuming with W still physically down must not lurch forward on its own.
  await page.getByTestId('menu-resume').click();
  await page.waitForTimeout(400);
  expect((await state(page)).droids.maint1.pos).toEqual(paused);
  await page.keyboard.up('KeyW');
});

test('the mouse turns the view once the pointer is captured', async ({ page }) => {
  await openFresh(page);
  await engage(page);
  const captured = await page.evaluate(() => document.pointerLockElement !== null);
  test.skip(
    !captured,
    'this browser did not grant pointer capture, so mouse look cannot be driven',
  );
  const before = (await state(page)).droids.maint1.facing;
  await page.mouse.move(640, 360);
  await page.mouse.move(840, 360, { steps: 10 });
  await page.waitForTimeout(200);
  const after = (await state(page)).droids.maint1.facing;
  expect(after).toBeLessThan(before); // Mouse right turns right.

  // Plugging into a terminal frees the mouse; unplugging must capture it again,
  // or the player is left walking with a dead mouse.
  await approach(page, deck.terminals.breakerPanel.cell);
  await page.keyboard.press('KeyE');
  await expect(page.locator('[data-terminal="breakerPanel"]')).toBeVisible();
  expect(await page.evaluate(() => document.pointerLockElement)).toBeNull();
  await page.keyboard.press('Escape');
  await expect.poll(() => page.evaluate(() => document.pointerLockElement !== null)).toBe(true);
});

test('Q puts down what the droid is holding, and it can be picked up again', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await page.evaluate(() => {
    const game = window.__aad;
    if (game === undefined) throw new Error('debug hook missing');
    // Give the droid a route into stores, then take the fuse the ordinary way.
    const panel = { x: 11, z: 3 };
    game.approach(panel);
    game.dispatch({ type: 'toggleBreaker', circuit: 'doors' });
  });
  await approach(page, deck.doors.storesDoor.cell);
  await page.keyboard.press('KeyE');
  await approach(page, deck.containers.lockerA.cell);
  await page.waitForTimeout(80);
  await page.keyboard.press('KeyE');
  await page.keyboard.press('KeyE');
  await expect(page.getByTestId('carried')).toContainText('Holding: coupling fuse');

  await page.keyboard.press('KeyQ');
  await expect(page.getByTestId('carried')).toBeHidden();
  expect((await state(page)).floorItems).toHaveLength(1);
  await page.keyboard.press('KeyQ');
  await expect(page.getByTestId('prompt')).toHaveText('Nothing held');

  // Look down at it and pick it back up.
  await page.waitForTimeout(1700);
  await expect(page.getByTestId('prompt')).toHaveText('[E] Pick up coupling fuse');
  await page.keyboard.press('KeyE');
  await expect(page.getByTestId('carried')).toContainText('Holding: coupling fuse');
  await page.screenshot({ path: 'test-results/stores-lockers.png' });

  // The reason to put something down: hands full at the other locker. Once the fuse is
  // on the floor there, the locker must be what E acts on, not the fuse underfoot.
  await approach(page, deck.containers.lockerB.cell);
  await page.waitForTimeout(80);
  await page.keyboard.press('KeyE'); // Opens the locker; that needs no free hand.
  await expect(page.getByTestId('prompt')).toHaveText('Hands full');
  await page.keyboard.press('KeyQ');
  await expect(page.getByTestId('prompt')).toHaveText('[E] Take power cell');
  await page.keyboard.press('KeyE');
  await expect(page.getByTestId('carried')).toContainText('Holding: power cell');
  expect(problems).toEqual([]);
});

test('with drag chosen in the menu, dragging looks around and arrow keys turn', async ({
  page,
}) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await expect(page.getByTestId('menu-look')).toHaveText('Mouse: captured');
  await page.getByTestId('menu-look').click();
  await expect(page.getByTestId('menu-look')).toHaveText('Mouse: hold and drag to look');
  await engage(page);
  expect(await page.evaluate(() => document.pointerLockElement)).toBeNull();

  const facing = async () => (await state(page)).droids.maint1.facing;
  const start = await facing();
  await page.mouse.move(500, 360);
  await page.mouse.move(700, 360, { steps: 5 });
  await page.waitForTimeout(100);
  expect(await facing()).toBe(start); // Moving without the button does nothing.
  await page.mouse.down();
  await page.mouse.move(900, 360, { steps: 5 });
  await page.mouse.up();
  await expect.poll(facing).toBeCloseTo(start - 200 * 0.004, 3);

  const dragged = await facing();
  await page.keyboard.down('ArrowLeft');
  await page.waitForTimeout(300);
  await page.keyboard.up('ArrowLeft');
  await expect.poll(facing).toBeGreaterThan(dragged + 0.2);
  expect(problems).toEqual([]);
});
