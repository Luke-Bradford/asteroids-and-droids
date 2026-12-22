import { LOG_IDS } from '../../sim/ids';
import { button, esc, sends, sets, type Screen } from './common';

export const logScreen: Screen = ({ state, content, terminal, ui }) => {
  const mine = LOG_IDS.filter((id) => content.logs[id].terminal === terminal);
  const open = mine.find((id) => id === ui.log);
  if (open !== undefined) {
    const log = content.logs[open];
    const paragraphs = log.body
      .split('\n\n')
      .map((text) => `<p>${esc(text)}</p>`)
      .join('');
    return (
      `<div class="row"><b class="grow">${esc(log.title)}</b>` +
      `${button('Back', 'log-back', sets('log', ''))}</div>` +
      `<div class="prose" data-testid="log-body">${paragraphs}</div>`
    );
  }
  const rows = mine
    .map((id) => {
      const read = state.logsRead.includes(id);
      return (
        `<button type="button" class="breaker" data-testid="log-${id}" ` +
        `${sets('log', id)} ${sends({ type: 'readLog', log: id })}>` +
        `<span class="switch">${read ? 'READ' : 'NEW'}</span>` +
        `<span class="grow">${esc(content.logs[id].title)}</span></button>`
      );
    })
    .join('');
  return `<div class="note">Crew entries held on this terminal</div><div class="list">${rows}</div>`;
};
