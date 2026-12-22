import {
  CAMERA_LABELS,
  CONTAINER_LABELS,
  DROID_LABELS,
  ITEM_LABELS,
  ORE_LABELS,
  ROOM_LABELS,
  ROOM_MAP_LABELS,
} from '../../content/labels';
import {
  CAMERA_IDS,
  CIRCUIT_IDS,
  CONTAINER_IDS,
  DEPOSIT_IDS,
  DOOR_IDS,
  DROID_IDS,
  FEED_SLOT_COUNT,
  ITEM_KINDS,
  ORE_KINDS,
  ROOM_IDS,
  SPECTRUM_LINES,
  type RoomId,
} from '../../sim/ids';
import { cellOf, roomAt } from '../../sim/nav';
import type { Content, GameState, ItemCounts } from '../../sim/types';
import { button, esc, sends, type Screen } from './common';

/** Rooms worth naming on the map. The rest are too small or not known to the ship. */
const MAPPED_ROOMS: readonly RoomId[] = ROOM_IDS.filter((id) => id !== 'beyond' && id !== 'gantry');

function listItems(counts: ItemCounts): string {
  const parts = ITEM_KINDS.filter((kind) => (counts[kind] ?? 0) > 0).map(
    (kind) => `${counts[kind]} ${ITEM_LABELS[kind]}`,
  );
  return parts.length > 0 ? parts.join(', ') : 'empty';
}

function deckSvg(state: GameState, content: Content): string {
  const { deck } = content;
  let cells = '';
  for (let z = 0; z < deck.height; z++) {
    for (let x = 0; x < deck.width; x++) {
      const kind = deck.cells[z]?.[x];
      if (kind !== 'floor' && kind !== 'outside') continue;
      cells += `<rect class="${kind}" x="${x}" y="${z}" width="1.02" height="1.02"/>`;
    }
  }
  const doors = DOOR_IDS.map((id) => {
    const { cell } = deck.doors[id];
    const open = state.doors[id] === 'open';
    return `<rect class="door ${open ? 'open' : 'shut'}" x="${cell.x + 0.1}" y="${cell.z + 0.1}" width="0.8" height="0.8"/>`;
  }).join('');
  const labels = MAPPED_ROOMS.map((id) => {
    const r = deck.rooms[id];
    const x = (r.x0 + r.x1 + 1) / 2;
    const y = (r.z0 + r.z1 + 1) / 2 + 0.05;
    return `<text x="${x}" y="${y}">${esc(ROOM_MAP_LABELS[id])}</text>`;
  }).join('');
  const droids = DROID_IDS.map((id) => {
    const droid = state.droids[id];
    const cls = !droid.functional ? 'dead' : id === state.activeDroid ? 'me' : 'idle';
    const name = DROID_LABELS[id].split(' ')[0] ?? '';
    return (
      `<circle class="droid ${cls}" cx="${droid.pos.x.toFixed(2)}" cy="${droid.pos.z.toFixed(2)}" r="0.42"/>` +
      `<text class="tag" x="${(droid.pos.x + 0.6).toFixed(2)}" y="${(droid.pos.z - 0.3).toFixed(2)}">${esc(name)}</text>`
    );
  }).join('');
  return (
    `<svg class="deck-map" data-testid="deck-map" viewBox="0 1 ${deck.width} ${deck.height - 1}" ` +
    `preserveAspectRatio="xMidYMid meet">${cells}${doors}${labels}${droids}</svg>`
  );
}

export const mapScreen: Screen = ({ state, content }) => {
  const circuits = CIRCUIT_IDS.map(
    (id) =>
      `<span class="chip${state.breakers[id] ? ' on' : ''}">${esc(content.circuits[id].label)}</span>`,
  ).join('');
  const where = DROID_IDS.map((id) => {
    const droid = state.droids[id];
    const room = roomAt(content, cellOf(droid.pos));
    const status = droid.functional ? '' : ' (no response)';
    return `${DROID_LABELS[id].split(' ')[0]}: ${room === null ? 'doorway' : ROOM_LABELS[room]}${status}`;
  }).join(' &middot; ');
  return (
    `${deckSvg(state, content)}` +
    `<div class="note">${where}. Doors: filled is shut.</div>` +
    `<div class="chips">${circuits}</div>`
  );
};

export const storesScreen: Screen = ({ state, content }) => {
  const lockers = CONTAINER_IDS.map((id) => {
    const seen = state.seenContainers.includes(id);
    return (
      `<div class="row" data-testid="stores-${id}"><span class="grow">${esc(CONTAINER_LABELS[id])}</span>` +
      `<span class="${seen ? '' : 'dim'}">${seen ? esc(listItems(state.containers[id])) : 'Not surveyed'}</span></div>`
    );
  }).join('');
  const carried = DROID_IDS.map((id) => {
    const droid = state.droids[id];
    const hopper = ORE_KINDS.filter((kind) => droid.hopper[kind] > 0).map(
      (kind) => `${droid.hopper[kind]} ${ORE_LABELS[kind]}`,
    );
    const holding = droid.hand === null ? [] : [ITEM_LABELS[droid.hand]];
    const all = [...holding, ...hopper];
    return (
      `<div class="row"><span class="grow">${esc(DROID_LABELS[id])}</span>` +
      `<span>${all.length > 0 ? esc(all.join(', ')) : 'nothing'}</span></div>`
    );
  }).join('');
  const needed = content.recipes.fabricatePlates;
  return (
    `<div class="note">Stores</div>${lockers}` +
    `<div class="note">Forge</div>` +
    `<div class="row"><span class="grow">Smelter ore</span><span>${state.smelter.ore}</span></div>` +
    `<div class="row"><span class="grow">Smelter tray</span><span>${esc(listItems(state.trays.smelterTray))}</span></div>` +
    `<div class="row"><span class="grow">Fabricator feed</span><span>${state.fabricator.plates} / ${needed} plates</span></div>` +
    `<div class="row"><span class="grow">Fabricator tray</span><span>${esc(listItems(state.trays.fabricatorTray))}</span></div>` +
    `<div class="note">Carried</div>${carried}`
  );
};

export const feedsScreen: Screen = ({ state }) => {
  const live = state.breakers.network;
  let slots = '';
  for (let slot = 0; slot < FEED_SLOT_COUNT; slot++) {
    const chosen = state.feedSlots[slot] ?? null;
    const options = [
      `<option value=""${chosen === null ? ' selected' : ''}>Off</option>`,
      ...CAMERA_IDS.map(
        (id) =>
          `<option value="${id}"${chosen === id ? ' selected' : ''}>${esc(CAMERA_LABELS[id])}</option>`,
      ),
    ].join('');
    const change = esc(JSON.stringify({ type: 'setFeed', slot, camera: '$value' }));
    slots +=
      `<div class="feed"><canvas data-feed="${slot}" width="320" height="240"></canvas>` +
      `<select data-testid="feed-slot-${slot}" data-change="${change}">${options}</select></div>`;
  }
  return (
    `<div class="row"><span class="grow">Ship cameras and droid eyes</span>` +
    `<b class="${live ? 'ok' : 'warn'}" data-testid="feeds-status">` +
    `${live ? 'Network live' : 'No signal: network offline'}</b></div>` +
    `<div class="feeds">${slots}</div>`
  );
};

export const scanScreen: Screen = ({ state, content }) => {
  const head =
    `<div class="row"><span class="grow">Asteroid assay</span>` +
    `${button(state.scan.done ? 'Scan complete' : 'Run scan', 'scan-run', sends({ type: 'runScan' }), { disabled: state.scan.done })}</div>`;
  if (!state.scan.done) {
    return `${head}<div class="note">Sweeps the rock alongside for mineral outcrops. Results stay on file.</div>`;
  }
  const rows = DEPOSIT_IDS.map((id, index) => {
    const deposit = content.deposits[id];
    const tagged = state.scan.tagged.includes(id);
    const left = state.deposits[id];
    const lines = SPECTRUM_LINES.map((line) => {
      const percent = Math.round(deposit.spectrum[line] * 100);
      return `<span class="line"><em>${line}</em><i><u style="width:${percent}%"></u></i><b>${percent}</b></span>`;
    }).join('');
    return (
      `<div class="row deposit"><b>${index + 1}</b><span class="spectrum grow">${lines}</span>` +
      `<span class="dim">${left > 0 ? `${left} left` : 'spent'}</span>` +
      `${button(tagged ? 'Tagged' : 'Tag', `tag-${id}`, sends({ type: 'toggleTag', deposit: id }), { on: tagged })}</div>`
    );
  }).join('');
  return (
    `${head}` +
    `<div class="note" data-testid="scan-card">Fe line above 60%: iron-rich. Si line above 60%: silicate, no yield.</div>` +
    `<div class="list">${rows}</div>` +
    `<div class="note">Tagged outcrops show as markers to a mining unit.</div>`
  );
};
