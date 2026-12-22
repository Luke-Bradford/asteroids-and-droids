import type { DroidId } from '../sim/ids';
import { DROID_RADIUS, hasClearance } from '../sim/nav';
import type { Content, GameState, Vec2 } from '../sim/types';

/** Longest distance moved in one piece. Shorter than a cell, so nothing can be skipped over. */
const MAX_STEP = 0.2;

/** How far off a wall a stopped droid sits, so rounding never puts it inside. */
const SKIN = 1e-4;

type Axis = 'x' | 'z';

/** Move along one axis; when something is in the way, stop against it. */
function moveAxis(
  state: GameState,
  content: Content,
  droid: DroidId,
  pos: Vec2,
  axis: Axis,
  amount: number,
): Vec2 {
  if (amount === 0) return pos;
  const target = { ...pos, [axis]: pos[axis] + amount };
  if (hasClearance(state, content, droid, target)) return target;

  // Blocked. Find the cell boundary the leading edge would cross and stop just short.
  let stop: number;
  if (amount > 0) {
    const leading = pos[axis] + DROID_RADIUS;
    const boundary = Math.floor(leading + amount);
    if (boundary <= leading) return pos;
    stop = boundary - DROID_RADIUS - SKIN;
  } else {
    const trailing = pos[axis] - DROID_RADIUS;
    const boundary = Math.ceil(trailing + amount);
    if (boundary >= trailing) return pos;
    stop = boundary + DROID_RADIUS + SKIN;
  }
  const clamped = { ...pos, [axis]: stop };
  return hasClearance(state, content, droid, clamped) ? clamped : pos;
}

/**
 * Where a droid ends up when it tries to move by `delta` from `from`. Walls, closed doors
 * and cells the droid is not rated for stop it; it slides along them rather than sticking.
 * Long moves are taken in short pieces, so a single huge step cannot pass through a wall.
 */
export function resolveMove(
  state: GameState,
  content: Content,
  droid: DroidId,
  from: Vec2,
  delta: Vec2,
): Vec2 {
  const length = Math.hypot(delta.x, delta.z);
  if (!(length > 0)) return from;
  const pieces = Math.ceil(length / MAX_STEP);
  let pos = from;
  for (let i = 0; i < pieces; i++) {
    const before = pos;
    pos = moveAxis(state, content, droid, pos, 'x', delta.x / pieces);
    pos = moveAxis(state, content, droid, pos, 'z', delta.z / pieces);
    if (pos === before) break; // Stuck on both axes; further pieces cannot help.
  }
  return pos;
}

export { DROID_RADIUS };
