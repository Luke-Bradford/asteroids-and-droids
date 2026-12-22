import type { DirectiveId } from './ids';
import type { GameState } from './types';

/** Iron ore the smelter must receive before a servo can be made. One ore makes one plate. */
export const IRON_NEEDED = 3;

/** What the droid is currently trying to do. The first unmet step wins. */
export function currentDirective(state: GameState): DirectiveId {
  const { progress } = state;
  const minerWorks = state.droids.miner1.functional;
  if (!progress.breakerUsed) return 'findBreakers';
  if (!progress.bridgeAccessed) return state.breakers.bridge ? 'accessBridge' : 'powerBridge';
  if (!minerWorks) return progress.launchCamViewed ? 'repairMiner' : 'checkFeeds';
  if (!progress.transferred) return 'transfer';
  if (!state.scan.done) return 'scan';
  if (!progress.servoMade) return progress.ironDelivered < IRON_NEEDED ? 'mine' : 'make';
  if (state.doors.bulkhead === 'closed') return 'fitServo';
  return 'complete';
}
