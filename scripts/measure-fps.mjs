// Measures frames per second on the bridge with all four camera feeds live.
// Needs the dev server running (npm run dev). Run with: node scripts/measure-fps.mjs
import { chromium } from '@playwright/test';

const URL = 'http://localhost:5173/?debug=1';
const SECONDS = 10;

const browser = await chromium.launch({
  // Ask for the real graphics card; the test suite uses software drawing instead.
  args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(URL);
await page.evaluate(() => window.localStorage.clear());
await page.reload();
await page.waitForFunction(() => window.__aadReady === true && window.__aad !== undefined);
await page.getByTestId('menu-resume').click();

const drawnBy = await page.evaluate(() => {
  const gl = document.createElement('canvas').getContext('webgl2');
  const info = gl?.getExtension('WEBGL_debug_renderer_info');
  return gl && info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : 'unknown';
});

// Get onto the bridge with the console and network powered: the default feeds come up.
await page.evaluate(() => {
  const game = window.__aad;
  const send = (command) => {
    const result = game.dispatch(command);
    if (!result.ok) throw new Error(`${command.type}: ${result.reason}`);
  };
  game.approach({ x: 11, z: 3 });
  send({ type: 'toggleBreaker', circuit: 'doors' });
  game.approach({ x: 16, z: 7 });
  send({ type: 'openDoor', door: 'bridgeDoor' });
  game.approach({ x: 11, z: 3 });
  send({ type: 'toggleBreaker', circuit: 'doors' });
  send({ type: 'toggleBreaker', circuit: 'bridge' });
  send({ type: 'toggleBreaker', circuit: 'network' });
  game.approach({ x: 16, z: 1 });
  game.walkTo({ x: 16, z: 4 });
});
await page.waitForTimeout(1500);

const measure = async () => {
  const before = await page.evaluate(() => window.__aad.frames());
  await page.waitForTimeout(SECONDS * 1000);
  const after = await page.evaluate(() => window.__aad.frames());
  return (after - before) / SECONDS;
};

const walking = await measure();
await page.keyboard.press('KeyE');
await page.evaluate(() => window.__aad.approach({ x: 16, z: 1 }));
await page.keyboard.press('KeyE');
await page.getByTestId('tab-feeds').click();
await page.waitForTimeout(1500);
const atConsole = await measure();

const live = await page.evaluate(() => window.__aad.state().feedSlots.filter(Boolean).length);
console.log(
  JSON.stringify({ drawnBy, liveFeeds: live, walkingFps: walking, feedsScreenFps: atConsole }),
);
await browser.close();
