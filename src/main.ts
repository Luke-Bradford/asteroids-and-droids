import { installDebugHook } from './app/debug';
import { Game } from './app/game';
import { browserStorage, safeStorage, saveKey } from './app/storage';
import { CONTENT } from './content';
import { FeedWall } from './render/feeds';
import { contentFingerprint } from './sim/save';
import { DEFAULT_LOOK, getLook, isLookId } from './render/looks';
import { LOOKTEST_SHOTS, runLookTest, type LookTestShot } from './render/looktest';
import { webglAvailable } from './render/renderer';
import { TerminalMode } from './ui/terminalMode';
import { buildTerminalRegistry } from './ui/terminals';
import './ui/ui.css';

function isShot(value: string | null): value is LookTestShot {
  return value !== null && (LOOKTEST_SHOTS as readonly string[]).includes(value);
}

/** Without WebGL there is nothing to draw with. Say so plainly instead of failing. */
function showNoWebgl(root: HTMLElement): void {
  const notice = document.createElement('div');
  notice.className = 'no-webgl';
  notice.dataset.testid = 'no-webgl';
  notice.textContent =
    'This game needs WebGL, which this browser is not providing. ' +
    'Try a current Chrome or Edge, and check that hardware acceleration is switched on.';
  root.append(notice);
}

function boot(root: HTMLElement): void {
  if (!webglAvailable()) {
    showNoWebgl(root);
    return;
  }
  const params = new URLSearchParams(window.location.search);
  const lookParam = params.get('look');
  const look = getLook(isLookId(lookParam) ? lookParam : DEFAULT_LOOK);

  if (params.get('scene') === 'looktest') {
    const shot = params.get('shot');
    runLookTest(root, look, isShot(shot) ? shot : 'bay');
    return;
  }

  const game = new Game(root, {
    look,
    content: CONTENT,
    store: safeStorage(browserStorage(), saveKey(contentFingerprint(CONTENT))),
  });
  const terminals = new TerminalMode(game, buildTerminalRegistry());
  game.enterTerminal = (terminal) => terminals.enter(terminal);
  game.leaveTerminal = () => terminals.leave();
  game.onFrame((seconds) => terminals.update(seconds));
  const feeds = new FeedWall(game);
  game.onFrame((_seconds, nowMs) => feeds.update(nowMs));

  if (import.meta.env.DEV || params.get('debug') === '1') {
    installDebugHook(game, () => terminals.rect);
  }
  game.start();
}

const root = document.getElementById('app');
if (root !== null) boot(root);
