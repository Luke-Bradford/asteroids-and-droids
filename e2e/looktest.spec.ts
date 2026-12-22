import { expect, test } from '@playwright/test';
import { LOOK_IDS } from '../src/render/looks';
import { LOOKTEST_SHOTS } from '../src/render/looktest';

// Produces the screenshots the owner chooses the art direction from.
for (const look of LOOK_IDS) {
  for (const shot of LOOKTEST_SHOTS) {
    test(`look test: ${look}, ${shot}`, async ({ page }) => {
      const problems: string[] = [];
      page.on('console', (message) => {
        if (message.type() === 'error') problems.push(message.text());
      });
      page.on('pageerror', (error) => problems.push(String(error)));

      await page.goto(`/?scene=looktest&look=${look}&shot=${shot}`);
      await page.waitForFunction(() => window.__aadReady === true);
      await page.screenshot({ path: `docs/looktest/${look}-${shot}.png` });

      expect(problems).toEqual([]);
    });
  }
}
