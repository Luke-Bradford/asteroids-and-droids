import { DROID_IDS, type DirectiveId } from './ids';
import type { GameState } from './types';

/** Iron ore the smelter must receive before a servo can be made. One ore makes one plate. */
export const IRON_NEEDED = 3;

/**
 * What the droid is currently trying to do.
 *
 * The player may skip steps: nothing forces them to use the bridge or scan the rock
 * before mining. So this works back from the goal first. Whatever has already been
 * achieved decides the directive, and the earlier, optional steps are only suggested
 * while they would still help.
 */
export function currentDirective(state: GameState): DirectiveId {
  const { progress } = state;

  // From the goal backward: each of these stands whatever came before.
  if (state.doors.bulkhead === 'open') return 'complete';
  if (progress.servoMade) return 'fitServo';
  if (progress.ironDelivered >= IRON_NEEDED) return 'make';

  // Getting a working mining droid.
  if (!progress.breakerUsed) return 'findBreakers';
  if (!state.droids.miner1.functional) {
    // The bridge is how the player learns the mining droid is down.
    if (!progress.bridgeAccessed) return state.breakers.bridge ? 'accessBridge' : 'powerBridge';
    return progress.launchCamViewed ? 'repairMiner' : 'checkFeeds';
  }
  if (!progress.transferred) return 'transfer';

  // The scan only helps before any iron has been cut. After that, just mine.
  const ironInHoppers = DROID_IDS.reduce((sum, id) => sum + state.droids[id].hopper.ironOre, 0);
  const startedMining = progress.ironDelivered > 0 || ironInHoppers > 0;
  if (!state.scan.done && !startedMining) return 'scan';
  return 'mine';
}
