import { CIRCUIT_IDS } from '../../sim/ids';
import { load, supply } from '../../sim/power';
import { blocks, esc, sends, type Screen } from './common';

export const breakerScreen: Screen = ({ state, content }) => {
  const available = supply(state, content);
  const drawn = load(state, content);
  const coupling = state.couplingRepaired
    ? 'Both reactor couplings live'
    : 'Running on one coupling. Second coupling: fuse blown';

  const rows = CIRCUIT_IDS.map((id) => {
    const on = state.breakers[id];
    const { cost, label } = content.circuits[id];
    return (
      `<button type="button" class="breaker${on ? ' on' : ''}" data-testid="breaker-${id}" ` +
      `${sends({ type: 'toggleBreaker', circuit: id })}>` +
      `<span class="switch">${on ? 'ON' : 'OFF'}</span>` +
      `<span class="grow">${esc(label)}</span>` +
      `<span>${cost}</span></button>`
    );
  }).join('');

  return (
    `<div class="row"><span>Supply</span>${blocks(drawn, available)}` +
    `<b data-testid="supply">${drawn} / ${available}</b></div>` +
    `<div class="note">${esc(coupling)}</div>` +
    `<div class="list">${rows}</div>`
  );
};
