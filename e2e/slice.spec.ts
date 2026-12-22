import { expect, test } from '@playwright/test';
import { CONTENT } from '../src/content';
import {
  approach,
  command,
  engage,
  openFresh,
  power,
  state,
  use,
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

test('the whole slice can be played to the end in the browser', async ({ page }) => {
  test.setTimeout(180_000);
  const problems = watchForProblems(page);
  const panel = deck.terminals.breakerPanel.cell;
  const mode = () => page.evaluate(() => window.__aad?.mode());
  await openFresh(page);
  await engage(page);

  // Power. Open every door that needs the door circuit while it is on.
  await power(page, panel, ['doors']);
  for (const door of ['bridgeDoor', 'storesDoor', 'launchBayDoor', 'forgeDoor'] as const) {
    await use(page, deck.doors[door].cell);
    await expect.poll(async () => (await state(page)).doors[door]).toBe('open');
  }

  // Bridge: plug in, look at the launch bay, scan the rock and tag the iron.
  await power(page, panel, ['bridge', 'network']);
  await use(page, deck.terminals.bridgeConsole.cell);
  await expect(page.locator('[data-terminal="bridgeConsole"]')).toBeVisible();
  await page.getByTestId('tab-feeds').click();
  await page.getByTestId('feed-slot-0').selectOption('camLaunchBay');
  await page.getByTestId('tab-scan').click();
  await page.getByTestId('scan-run').click();
  for (const deposit of ['dep1', 'dep3', 'dep4']) await page.getByTestId(`tag-${deposit}`).click();
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.repairMiner);

  // Second droid: power cell from locker B into the fallen mining unit.
  await use(page, deck.containers.lockerB.cell);
  await use(page, deck.containers.lockerB.cell);
  await expect(page.getByTestId('carried')).toContainText('Holding: power cell');
  await use(page, deck.droidStarts.miner1.cell);
  expect((await state(page)).droids.miner1.functional).toBe(true);
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.transfer);

  // Transfer into it from the breaker panel, with the airlock powered.
  await power(page, panel, ['network', 'launchBay']);
  await page.keyboard.press('KeyE');
  await page.getByTestId('tab-transfer').click();
  await page.getByTestId('transfer-miner1').click();
  await expect.poll(mode).toBe('walk');
  await expect(page.getByTestId('droid-name')).toHaveText('K-1 MINING');
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.mine);

  // Mine: out through the airlock, hold the cutter on a tagged outcrop until the hopper is full.
  await use(page, deck.doors.airlock.cell);
  await approach(page, CONTENT.deposits.dep1.cell);
  await page.waitForTimeout(300);
  await page.screenshot({ path: 'test-results/outside-deposit.png' });
  await expect(page.getByTestId('prompt')).toHaveText('[hold E] Cut');
  await page.keyboard.down('KeyE');
  await expect(page.getByTestId('cut-progress')).toBeVisible();
  await expect
    .poll(async () => (await state(page)).droids.miner1.hopper.ironOre, { timeout: 15_000 })
    .toBe(3);
  await page.keyboard.up('KeyE');
  await expect(page.getByTestId('carried')).toHaveText('Hopper 3/3: 3 iron ore');
  // Look back at the ship from the rock.
  await page.evaluate((cell) => window.__aad?.approach(cell), deck.doors.airlock.cell);
  await page.evaluate((cell) => window.__aad?.walkTo(cell), { x: 26, z: 12 });
  await page.waitForTimeout(300);
  await page.screenshot({ path: 'test-results/outside-ship.png' });

  // Back inside: empty the hopper into the smelter.
  await use(page, deck.fixtures.smelterIntake);
  expect((await state(page)).smelter.ore).toBe(3);
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.make);

  // Make: back into the maintenance unit, smelt, carry three plates across, fabricate.
  await power(page, panel, ['network', 'smelter']);
  await page.keyboard.press('KeyE');
  await page.getByTestId('tab-transfer').click();
  await page.getByTestId('transfer-maint1').click();
  await expect(page.getByTestId('droid-name')).toHaveText('M-1 MAINTENANCE');
  await use(page, deck.terminals.smelterTerminal.cell);
  await page.getByTestId('smelter-start').click();
  await expect(page.getByTestId('smelter-plates')).toHaveText('3', { timeout: 20_000 });
  await page.keyboard.press('Escape');
  for (let plate = 1; plate <= 3; plate++) {
    await use(page, deck.fixtures.smelterTray);
    await expect(page.getByTestId('carried')).toContainText('Holding: iron plate');
    await use(page, deck.fixtures.fabricatorTray);
    expect((await state(page)).fabricator.plates).toBe(plate);
  }
  await power(page, panel, ['fabricator']);
  await use(page, deck.terminals.fabricatorTerminal.cell);
  await page.getByTestId('fabricator-start').click();
  await expect(page.getByTestId('fabricator-servos')).toHaveText('1', { timeout: 20_000 });
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.fitServo);

  // Door: carry the servo to the sealed bulkhead and fit it.
  await use(page, deck.fixtures.fabricatorTray);
  await expect(page.getByTestId('carried')).toContainText('Holding: bulkhead servo');
  await use(page, deck.fixtures.bulkheadMount);
  expect((await state(page)).doors.bulkhead).toBe('open');
  await expect(page.getByTestId('end-card')).toBeVisible();
  await expect(page.getByTestId('end-card')).toHaveText(CONTENT.directives.complete);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: 'test-results/bulkhead-open.png' });

  // The finished slice survives a reload, and play carries on.
  await page.reload();
  await waitUntilReady(page);
  expect((await state(page)).doors.bulkhead).toBe('open');
  await engage(page);
  await expect(page.getByTestId('directive')).toHaveText(CONTENT.directives.complete);
  expect(problems).toEqual([]);
});
