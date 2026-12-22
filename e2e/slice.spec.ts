import { expect, test } from '@playwright/test';
import { CONTENT } from '../src/content';
import {
  approach,
  command,
  engage,
  openFresh,
  state,
  waitUntilReady,
  watchForProblems,
} from './helpers';

const deck = CONTENT.deck;

test('boots to the system menu, walks to the breaker room, and keeps its place over a reload', async ({
  page,
}) => {
  const problems = watchForProblems(page);
  await openFresh(page);

  await expect(page.getByTestId('system-menu')).toBeVisible();
  await expect(page.getByTestId('menu-resume')).toHaveText('Engage');
  await expect(page.getByTestId('save-status')).toHaveText('Memory write: nominal');
  await engage(page);
  await expect(page.getByTestId('system-menu')).toBeHidden();
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.findBreakers);
  await expect(page.getByTestId('droid-name')).toHaveText('M-1 MAINTENANCE');

  await approach(page, deck.terminals.breakerPanel.cell);
  await expect(page.getByTestId('prompt')).toHaveText('[E] Plug into BREAKER PANEL');
  await page.screenshot({ path: 'test-results/walk-breaker-room.png' });

  // Position is written to the save within a couple of seconds of moving.
  const before = (await state(page)).droids.maint1.pos;
  await page.waitForTimeout(2600);
  await page.reload();
  await waitUntilReady(page);
  await expect(page.getByTestId('menu-resume')).toHaveText('Engage');
  expect((await state(page)).droids.maint1.pos).toEqual(before);

  await engage(page);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('system-menu')).toBeVisible();
  await expect(page.getByTestId('menu-resume')).toHaveText('Resume');

  expect(problems).toEqual([]);
});

test('wiping memory from the system menu starts the slice again', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await approach(page, deck.terminals.breakerPanel.cell);
  const moved = (await state(page)).droids.maint1.pos;

  await page.keyboard.press('Escape');
  await page.getByTestId('menu-wipe').click();
  await page.getByTestId('menu-wipe-confirm').click();
  const after = (await state(page)).droids.maint1.pos;
  expect(after).not.toEqual(moved);
  await expect(page.getByTestId('menu-resume')).toHaveText('Engage');

  expect(problems).toEqual([]);
});

test('the breaker panel works as a screen in the ship and reports no errors', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await approach(page, deck.terminals.breakerPanel.cell);
  await page.keyboard.press('KeyE');

  const terminal = page.locator('[data-terminal="breakerPanel"]');
  await expect(terminal).toBeVisible();
  await expect.poll(() => page.evaluate(() => window.__aad?.mode())).toBe('terminal');
  await expect(page.getByTestId('supply')).toHaveText('0 / 3');

  await page.getByTestId('breaker-doors').click();
  await page.getByTestId('breaker-bridge').click();
  expect((await state(page)).breakers).toMatchObject({ doors: true, bridge: true });
  await expect(page.getByTestId('supply')).toHaveText('3 / 3');

  await page.getByTestId('breaker-network').click();
  await expect(page.getByTestId('terminal-message')).toHaveText('Insufficient supply');
  expect((await state(page)).breakers.network).toBe(false);

  await page.screenshot({ path: 'test-results/terminal-breaker.png' });

  await page.keyboard.press('Escape');
  await expect(terminal).toBeHidden();
  await expect.poll(() => page.evaluate(() => window.__aad?.mode())).toBe('walk');
  expect(problems).toEqual([]);
});

test('a log terminal lists its logs and records one as read when opened', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await approach(page, deck.terminals.logDroidBay.cell);
  await page.keyboard.press('KeyE');
  await expect(page.locator('[data-terminal="logDroidBay"]')).toBeVisible();
  await page.getByTestId('log-log1').click();
  await expect(page.getByTestId('log-body')).toContainText('Okafor');
  expect((await state(page)).logsRead).toEqual(['log1']);
  await page.getByTestId('terminal-disconnect').click();
  await expect.poll(() => page.evaluate(() => window.__aad?.mode())).toBe('walk');
  expect(problems).toEqual([]);
});

test('the transfer tab reports the network offline until its breaker is on', async ({ page }) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);
  await approach(page, deck.terminals.breakerPanel.cell);
  await page.keyboard.press('KeyE');
  await page.getByTestId('tab-transfer').click();
  await expect(page.getByTestId('transfer-status')).toHaveText('Network offline');
  await page.getByTestId('tab-main').click();
  await page.getByTestId('breaker-network').click();
  await page.getByTestId('tab-transfer').click();
  await expect(page.getByTestId('transfer-status')).toHaveText('Network live');
  await expect(page.getByTestId('transfer-miner1')).toBeDisabled();
  expect(problems).toEqual([]);
});

test('the bridge console shows the map, stores, live feeds and the asteroid scan', async ({
  page,
}) => {
  const problems = watchForProblems(page);
  await openFresh(page);
  await engage(page);

  // Power the doors and the bridge, open the bridge, plug in.
  await approach(page, deck.terminals.breakerPanel.cell);
  await command(page, { type: 'toggleBreaker', circuit: 'doors' });
  await command(page, { type: 'toggleBreaker', circuit: 'bridge' });
  await approach(page, deck.doors.bridgeDoor.cell);
  await command(page, { type: 'openDoor', door: 'bridgeDoor' });
  await approach(page, deck.terminals.bridgeConsole.cell);
  await page.keyboard.press('KeyE');
  await expect(page.locator('[data-terminal="bridgeConsole"]')).toBeVisible();
  expect((await state(page)).progress.bridgeAccessed).toBe(true);

  await expect(page.getByTestId('deck-map')).toBeVisible();
  await page.getByTestId('tab-stores').click();
  await expect(page.getByTestId('stores-lockerA')).toHaveText(/Not surveyed/i);

  // Without the network there is no picture.
  await page.getByTestId('tab-feeds').click();
  await expect(page.getByTestId('feeds-status')).toHaveText('No signal: network offline');
  await page.getByTestId('feed-slot-0').selectOption('camLaunchBay');
  await expect(page.getByTestId('terminal-message')).toHaveText('Network offline');
  await page.keyboard.press('Escape');

  // Swap door power for the network; the open door stays open.
  await approach(page, deck.terminals.breakerPanel.cell);
  await command(page, { type: 'toggleBreaker', circuit: 'doors' });
  await command(page, { type: 'toggleBreaker', circuit: 'network' });
  await approach(page, deck.terminals.bridgeConsole.cell);
  await page.keyboard.press('KeyE');
  await page.getByTestId('tab-feeds').click();
  await expect(page.getByTestId('feeds-status')).toHaveText('Network live');
  await page.getByTestId('feed-slot-0').selectOption('camLaunchBay');
  expect((await state(page)).progress.launchCamViewed).toBe(true);
  await page.getByTestId('feed-slot-1').selectOption('camDroidMaint1');
  await page.getByTestId('feed-slot-2').selectOption('camCorridor');
  await page.getByTestId('feed-slot-3').selectOption('camBridge');

  // A live feed is a picture, not a flat fill.
  await expect
    .poll(
      () =>
        page.evaluate(() => {
          const canvas = document.querySelector<HTMLCanvasElement>('canvas[data-feed="0"]');
          const pixels = canvas?.getContext('2d')?.getImageData(0, 0, canvas.width, canvas.height);
          if (pixels === undefined) return 0;
          const seen = new Set<number>();
          for (let i = 0; i < pixels.data.length; i += 4 * 97) {
            seen.add(
              (pixels.data[i] ?? 0) * 65536 +
                (pixels.data[i + 1] ?? 0) * 256 +
                (pixels.data[i + 2] ?? 0),
            );
          }
          return seen.size;
        }),
      { timeout: 8000 },
    )
    .toBeGreaterThan(8);
  await page.waitForTimeout(800);
  await page.screenshot({ path: 'test-results/bridge-feeds.png' });

  await page.getByTestId('tab-scan').click();
  await page.getByTestId('scan-run').click();
  await expect(page.locator('[data-testid^="tag-dep"]')).toHaveCount(5);
  await page.getByTestId('tag-dep1').click();
  expect((await state(page)).scan).toEqual({ done: true, tagged: ['dep1'] });
  await page.screenshot({ path: 'test-results/bridge-scan.png' });

  await page.getByTestId('tab-map').click();
  await page.screenshot({ path: 'test-results/bridge-map.png' });
  await page.keyboard.press('Escape');
  // Walk back from the console and look at the wall of monitors in the room itself.
  await page.evaluate((cell) => window.__aad?.walkTo(cell), {
    x: deck.terminals.bridgeConsole.cell.x,
    z: deck.terminals.bridgeConsole.cell.z + 3,
  });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: 'test-results/bridge-wall.png' });
  expect(problems).toEqual([]);
});
