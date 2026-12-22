import { button, progress, sends, type Screen } from './common';

export const smelterScreen: Screen = ({ state, content }) => {
  const { ore, running, progress: done } = state.smelter;
  const plates = state.trays.smelterTray.plate ?? 0;
  return (
    `<div class="row"><span class="grow">Ore in hopper</span><b data-testid="smelter-ore">${ore}</b></div>` +
    `<div class="row"><span class="grow">Plates in tray</span><b data-testid="smelter-plates">${plates}</b></div>` +
    `<div class="row"><span>Melt</span>${progress(running ? done / content.recipes.smeltSeconds : 0)}</div>` +
    `<div class="note">${running ? 'Smelting. One ore makes one plate.' : ore > 0 ? 'Ready.' : 'No ore. A mining unit empties its hopper into the intake.'}</div>` +
    `<div class="list">${button(running ? 'Running' : 'Start smelter', 'smelter-start', sends({ type: 'startSmelter' }), { disabled: running || ore <= 0 })}</div>`
  );
};
