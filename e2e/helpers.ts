import { expect, type Page } from '@playwright/test';
import { CIRCUIT_IDS, type CircuitId } from '../src/sim/ids';
import type { Cell, Command, GameState } from '../src/sim/types';

/** Collects console errors and uncaught exceptions so a test can assert there were none. */
export function watchForProblems(page: Page): string[] {
  const problems: string[] = [];
  page.on('console', (message) => {
    if (message.type() === 'error') problems.push(message.text());
  });
  page.on('pageerror', (error) => problems.push(String(error)));
  return problems;
}

/** Open the game with no saved progress and wait for the first frames. */
export async function openFresh(page: Page): Promise<void> {
  await page.goto('/?debug=1');
  await page.evaluate(() => window.localStorage.clear());
  await page.reload();
  await waitUntilReady(page);
}

export async function waitUntilReady(page: Page): Promise<void> {
  await page.waitForFunction(() => window.__aadReady === true && window.__aad !== undefined);
}

/** Leave the system menu and start walking. */
export async function engage(page: Page): Promise<void> {
  await page.getByTestId('menu-resume').click();
  await expect.poll(() => page.evaluate(() => window.__aad?.mode())).toBe('walk');
}

export function state(page: Page): Promise<GameState> {
  return page.evaluate(() => {
    if (window.__aad === undefined) throw new Error('debug hook missing');
    return window.__aad.state();
  });
}

/** Send a command and fail the test if the rules refuse it. */
export async function command(page: Page, cmd: Command): Promise<void> {
  const result = await page.evaluate((c) => window.__aad?.dispatch(c), cmd);
  expect(result, `command ${cmd.type}`).toMatchObject({ ok: true });
}

/** Walk beside a cell and face it. */
export async function approach(page: Page, cell: Cell): Promise<void> {
  const arrived = await page.evaluate((c) => window.__aad?.approach(c), cell);
  expect(arrived, `approach ${cell.x},${cell.z}`).toBe(true);
}

/** At the breaker panel, switch on exactly these circuits (others off first, to free supply). */
export async function power(page: Page, panel: Cell, wanted: CircuitId[]): Promise<void> {
  await approach(page, panel);
  const { breakers } = await state(page);
  for (const id of CIRCUIT_IDS) {
    if (breakers[id] && !wanted.includes(id))
      await command(page, { type: 'toggleBreaker', circuit: id });
  }
  for (const id of CIRCUIT_IDS) {
    if (!breakers[id] && wanted.includes(id))
      await command(page, { type: 'toggleBreaker', circuit: id });
  }
}

/** Face a thing and press the interact key, as a player would. */
export async function use(page: Page, cell: Cell): Promise<void> {
  await approach(page, cell);
  // Let a frame pass so the prompt reflects the new position before the key lands.
  await page.waitForTimeout(80);
  await page.keyboard.press('KeyE');
}
