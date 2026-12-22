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
