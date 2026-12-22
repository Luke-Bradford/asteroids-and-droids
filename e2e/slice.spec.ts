import { expect, test } from '@playwright/test';
import { CONTENT } from '../src/content';
import { approach, engage, openFresh, state, waitUntilReady, watchForProblems } from './helpers';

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
