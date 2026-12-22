import { installDebugHook } from './app/debug';
import { Game } from './app/game';
import { browserStorage, safeStorage } from './app/storage';
import { CONTENT } from './content';
import { FeedWall } from './render/feeds';
import { DEFAULT_LOOK, getLook, isLookId } from './render/looks';
import { LOOKTEST_SHOTS, runLookTest, type LookTestShot } from './render/looktest';
import { TerminalMode } from './ui/terminalMode';
import { buildTerminalRegistry } from './ui/terminals';
import './ui/ui.css';

function isShot(value: string | null): value is LookTestShot {
  return value !== null && (LOOKTEST_SHOTS as readonly string[]).includes(value);
}

function boot(root: HTMLElement): void {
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
    store: safeStorage(browserStorage()),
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
