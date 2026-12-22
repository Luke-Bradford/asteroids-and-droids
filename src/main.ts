import { DEFAULT_LOOK, getLook, isLookId } from './render/looks';
import { LOOKTEST_SHOTS, runLookTest, type LookTestShot } from './render/looktest';

function isShot(value: string | null): value is LookTestShot {
  return value !== null && (LOOKTEST_SHOTS as readonly string[]).includes(value);
}

const root = document.getElementById('app');
if (root !== null) {
  const params = new URLSearchParams(window.location.search);
  const lookParam = params.get('look');
  const look = getLook(isLookId(lookParam) ? lookParam : DEFAULT_LOOK);
  const shotParam = params.get('shot');
  runLookTest(root, look, isShot(shotParam) ? shotParam : 'bay');
}
