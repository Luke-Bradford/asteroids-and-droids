import { blocks, button, progress, sends, type Screen } from './common';

export const fabricatorScreen: Screen = ({ state, content }) => {
  const { plates, running, progress: done } = state.fabricator;
  const needed = content.recipes.fabricatePlates;
  const servos = state.trays.fabricatorTray.servo ?? 0;
  const note = running
    ? 'Fabricating bulkhead servo.'
    : servos > 0
      ? 'Servo ready in the tray.'
      : plates >= needed
        ? 'Ready.'
        : 'Load plates into the feed tray by hand.';
  return (
    `<div class="row"><span>Pattern</span><b class="grow">Bulkhead servo</b></div>` +
    `<div class="row"><span>Plates loaded</span>${blocks(plates, needed)}` +
    `<b data-testid="fabricator-plates">${plates} / ${needed}</b></div>` +
    `<div class="row"><span>Build</span>${progress(running ? done / content.recipes.fabricateSeconds : 0)}</div>` +
    `<div class="row"><span class="grow">Servos in tray</span><b data-testid="fabricator-servos">${servos}</b></div>` +
    `<div class="note">${note}</div>` +
    `<div class="list">${button(running ? 'Running' : 'Start fabricator', 'fabricator-start', sends({ type: 'startFabricator' }), { disabled: running || plates < needed })}</div>`
  );
};
