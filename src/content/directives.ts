import type { DirectiveId } from '../sim/ids';

export const DIRECTIVES: Record<DirectiveId, string> = {
  findBreakers: 'Emergency power only. Locate breaker room.',
  powerBridge: 'Route power to bridge console.',
  accessBridge: 'Access bridge console.',
  checkFeeds: 'Bring network online. Review camera feeds.',
  repairMiner: 'Mining unit down in launch bay. Fit power cell from stores.',
  transfer: 'Transfer to mining unit from any live terminal.',
  scan: 'Scan asteroid from bridge. Tag iron deposits.',
  mine: 'Cut tagged deposits. Deliver ore to smelter intake.',
  make: 'Smelt plate. Fabricate bulkhead servo.',
  fitServo: 'Fit servo to sealed bulkhead.',
  complete: 'Bulkhead open. End of slice. Deck is yours.',
};
