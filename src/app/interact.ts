import {
  CONTAINER_LABELS,
  DOOR_LABELS,
  DROID_LABELS,
  ITEM_LABELS,
  TERMINAL_LABELS,
} from '../content/labels';
import {
  CONTAINER_IDS,
  DEPOSIT_IDS,
  DOOR_IDS,
  DROID_IDS,
  ITEM_KINDS,
  TERMINAL_IDS,
  type ItemKind,
  type TerminalId,
} from '../sim/ids';
import { cellOf, centre, distance, forward } from '../sim/nav';
import { terminalLive } from '../sim/power';
import type { Command, Content, GameState, ItemCounts, Vec2 } from '../sim/types';

/** What pressing the interact key would do right now. */
export interface Interaction {
  /** Shown to the player. When there is nothing to do, it says why. */
  prompt: string;
  command?: Command;
  /** A terminal to plug into, instead of a command. */
  terminal?: TerminalId;
  /** The key must be held for a while rather than tapped. */
  hold?: boolean;
}

/** How far to the side of straight ahead something may be and still be "in front". */
const VIEW_HALF_ANGLE = Math.PI / 3;
/** Closer than this, direction does not matter: it is at the droid's feet. */
const UNDERFOOT = 0.35;
/** How much being off-centre counts against a candidate, in cells per radian. */
const ANGLE_WEIGHT = 0.6;

/** The yaw that looks from one point toward another. */
export function yawToward(from: Vec2, to: Vec2): number {
  return Math.atan2(-(to.x - from.x), -(to.z - from.z));
}

function firstHeld(counts: ItemCounts): ItemKind | null {
  return ITEM_KINDS.find((kind) => (counts[kind] ?? 0) > 0) ?? null;
}

const say = (prompt: string): Interaction => ({ prompt });
const act = (prompt: string, command: Command): Interaction => ({ prompt, command });

/**
 * Everything the active droid could interact with, each with where it is and what
 * interacting would mean. Things with nothing to offer return null.
 */
function candidates(state: GameState, content: Content): [Vec2, Interaction | null][] {
  const deck = content.deck;
  const me = state.droids[state.activeDroid];
  const can = content.droidKinds[me.kind];
  const hopperLoad = me.hopper.ironOre + me.hopper.slag;
  const noHands = say('No manipulators on this unit');
  const list: [Vec2, Interaction | null][] = [];

  for (const id of DOOR_IDS) {
    if (state.doors[id] === 'open') continue;
    const def = deck.doors[id];
    let offer: Interaction;
    if (def.power === 'servo') {
      offer =
        me.hand === 'servo'
          ? act('Fit servo to bulkhead', { type: 'fitServo' })
          : say('Sealed bulkhead. Servo missing');
    } else if (def.power !== 'none' && !state.breakers[def.power]) {
      offer = say(id === 'airlock' ? 'Airlock unpowered' : 'Door servo unpowered');
    } else {
      offer = act(`Open ${DOOR_LABELS[id].toLowerCase()}`, { type: 'openDoor', door: id });
    }
    list.push([centre(def.cell), offer]);
  }

  for (const id of TERMINAL_IDS) {
    const live = terminalLive(state, content, id);
    const label = TERMINAL_LABELS[id];
    list.push([
      centre(deck.terminals[id].cell),
      live ? { prompt: `Plug into ${label}`, terminal: id } : say(`${label}: no power`),
    ]);
  }

  for (const id of CONTAINER_IDS) {
    const label = CONTAINER_LABELS[id];
    let offer: Interaction;
    if (!can.hands) offer = noHands;
    else if (!state.seenContainers.includes(id)) {
      offer = act(`Open ${label.toLowerCase()}`, { type: 'openContainer', container: id });
    } else {
      const kind = firstHeld(state.containers[id]);
      if (kind === null) offer = say(`${label}: empty`);
      else if (me.hand !== null) offer = say('Hands full');
      else {
        offer = act(`Take ${ITEM_LABELS[kind]}`, {
          type: 'take',
          from: { container: id, item: kind },
        });
      }
    }
    list.push([centre(deck.containers[id].cell), offer]);
  }

  // The smelter's output tray.
  const smelted = firstHeld(state.trays.smelterTray);
  if (smelted !== null) {
    list.push([
      centre(deck.fixtures.smelterTray),
      !can.hands
        ? noHands
        : me.hand !== null
          ? say('Hands full')
          : act(`Take ${ITEM_LABELS[smelted]}`, { type: 'take', from: { tray: 'smelterTray' } }),
    ]);
  }

  // The fabricator's tray takes plates in and gives the servo out.
  const fabricated = firstHeld(state.trays.fabricatorTray);
  const needed = content.recipes.fabricatePlates;
  let fabricatorOffer: Interaction | null = null;
  if (me.hand === 'plate') {
    fabricatorOffer = act(`Load plate (${state.fabricator.plates}/${needed})`, {
      type: 'loadPlate',
    });
  } else if (fabricated !== null) {
    fabricatorOffer = !can.hands
      ? noHands
      : me.hand !== null
        ? say('Hands full')
        : act(`Take ${ITEM_LABELS[fabricated]}`, {
            type: 'take',
            from: { tray: 'fabricatorTray' },
          });
  } else if (!state.progress.servoMade) {
    fabricatorOffer = say(`Fabricator feed: ${state.fabricator.plates}/${needed} plates`);
  }
  list.push([centre(deck.fixtures.fabricatorTray), fabricatorOffer]);

  state.floorItems.forEach((loose, floorIndex) => {
    list.push([
      loose.pos,
      !can.hands
        ? noHands
        : me.hand !== null
          ? say('Hands full')
          : act(`Pick up ${ITEM_LABELS[loose.kind]}`, { type: 'take', from: { floorIndex } }),
    ]);
  });

  if (!state.couplingRepaired) {
    list.push([
      centre(deck.fixtures.coupling),
      me.hand === 'fuse'
        ? act('Fit fuse to coupling', { type: 'installFuse' })
        : say('Reactor coupling: fuse blown'),
    ]);
  }

  for (const id of DROID_IDS) {
    const other = state.droids[id];
    if (id === state.activeDroid || other.functional) continue;
    list.push([
      centre(cellOf(other.pos)),
      me.hand === 'powerCell'
        ? act(`Fit power cell to ${DROID_LABELS[id]}`, { type: 'repairDroid', droid: id })
        : say(`${DROID_LABELS[id]}: dead. Needs a power cell`),
    ]);
  }

  list.push([
    centre(deck.fixtures.smelterIntake),
    !can.cutter
      ? say('Smelter intake. Takes ore from a mining unit')
      : hopperLoad > 0
        ? act('Empty hopper into smelter', { type: 'dumpHopper' })
        : say('Smelter intake. Hopper empty'),
  ]);

  if (can.cutter) {
    for (const id of DEPOSIT_IDS) {
      let offer: Interaction;
      if (state.deposits[id] <= 0) offer = say('Worked out');
      else if (hopperLoad >= content.hopperCapacity) offer = say('Hopper full');
      else offer = { prompt: 'Cut', command: { type: 'cut', deposit: id }, hold: true };
      list.push([centre(content.deposits[id].cell), offer]);
    }
  }

  return list;
}

/**
 * What the interact key would do for the active droid looking along `yaw`: the nearest
 * thing in reach and in front. Null when there is nothing there.
 */
export function pickInteraction(
  state: GameState,
  content: Content,
  yaw: number,
): Interaction | null {
  const from = state.droids[state.activeDroid].pos;
  const ahead = forward(yaw);
  // Two contenders: the thing most squarely in front, and the nearest thing underfoot.
  let aimed: Interaction | null = null;
  let aimedScore = Infinity;
  let underfoot: Interaction | null = null;
  let underfootGap = Infinity;
  for (const [at, offer] of candidates(state, content)) {
    if (offer === null) continue;
    const gap = distance(from, at);
    if (gap > content.reach) continue;
    if (gap <= UNDERFOOT) {
      if (gap < underfootGap) {
        underfoot = offer;
        underfootGap = gap;
      }
      continue;
    }
    const cos = ((at.x - from.x) * ahead.x + (at.z - from.z) * ahead.z) / gap;
    const offCentre = Math.acos(Math.max(-1, Math.min(1, cos)));
    if (offCentre > VIEW_HALF_ANGLE) continue;
    const score = gap + offCentre * ANGLE_WEIGHT;
    if (score < aimedScore) {
      aimed = offer;
      aimedScore = score;
    }
  }
  // What the droid is looking at wins, so an item just put down cannot hide the locker
  // it was put down to use. But if the thing in front has nothing to offer, an item at
  // the droid's feet that can be picked up is the more useful answer.
  const canAct = (offer: Interaction | null): boolean =>
    offer !== null && (offer.command !== undefined || offer.terminal !== undefined);
  if (canAct(aimed)) return aimed;
  if (canAct(underfoot)) return underfoot;
  return aimed ?? underfoot;
}
