import { DROID_LABELS } from '../../content/labels';
import { DROID_IDS } from '../../sim/ids';
import { button, esc, sends, type Screen } from './common';

/** The tab every terminal has: move the player's mind into another droid. */
export const transferScreen: Screen = ({ state, terminal }) => {
  const live = state.breakers.network;
  const rows = DROID_IDS.map((id) => {
    const droid = state.droids[id];
    const inUse = id === state.activeDroid;
    const status = inUse ? 'In use' : droid.functional ? 'Standing by' : 'No response';
    return (
      `<div class="row"><span class="grow">${esc(DROID_LABELS[id])}</span>` +
      `<span class="dim">${status}</span>` +
      button('Transfer', `transfer-${id}`, sends({ type: 'transfer', terminal, to: id }), {
        disabled: inUse || !droid.functional || !live,
      }) +
      `</div>`
    );
  }).join('');
  return (
    `<div class="row"><span>Droid link</span>` +
    `<b class="${live ? 'ok' : 'warn'}" data-testid="transfer-status">` +
    `${live ? 'Network live' : 'Network offline'}</b></div>` +
    `<div class="note">${live ? 'Select a unit to occupy. This body stays where it stands.' : 'The camera and droid network circuit is off at the breaker panel.'}</div>` +
    `<div class="list">${rows}</div>`
  );
};
