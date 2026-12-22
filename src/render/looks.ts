export const LOOK_IDS = ['amber', 'blueprint', 'grit'] as const;
export type LookId = (typeof LOOK_IDS)[number];

export interface Palette {
  background: number;
  floor: number;
  floorAlt: number;
  wall: number;
  wallTrim: number;
  ceiling: number;
  door: number;
  doorFrame: number;
  prop: number;
  propDark: number;
  accent: number;
  emergency: number;
  lamp: number;
  rock: number;
  rockDark: number;
  ore: number;
  gantry: number;
  hullOuter: number;
  droid: number;
  droidAccent: number;
  outline: number;
  ok: number;
}

export interface Look {
  id: LookId;
  label: string;
  /** Screen pixels per rendered pixel. Higher is chunkier. */
  pixelScale: number;
  /** `flat`: faceted surfaces lit by lamps. `unlit`: flat colour, no lamps. */
  shading: 'flat' | 'unlit';
  /** Draw the edges of every surface as lines. */
  outlines: boolean;
  palette: Palette;
  fog: { colour: number; density: number };
  /** General light level with deck lighting off and on. */
  ambient: { dark: number; lit: number };
  /** How terminal screens are drawn. */
  screen: { text: string; dim: string; background: string; warn: string; ok: string };
  scanlines: boolean;
}

const LOOKS: Record<LookId, Look> = {
  // Dark industrial hull, amber instruments, heavy darkness. Chunky pixels.
  amber: {
    id: 'amber',
    label: 'Amber',
    pixelScale: 3,
    shading: 'flat',
    outlines: false,
    palette: {
      background: 0x050404,
      floor: 0x2b2620,
      floorAlt: 0x231f1a,
      wall: 0x453d33,
      wallTrim: 0x2c2620,
      ceiling: 0x1a1714,
      door: 0x5a4c36,
      doorFrame: 0x6b5636,
      prop: 0x574d40,
      propDark: 0x1c1916,
      accent: 0xffb347,
      emergency: 0xff3b1f,
      lamp: 0xffd9a0,
      rock: 0x6a5f55,
      rockDark: 0x2c2723,
      ore: 0x9a8872,
      gantry: 0x55524c,
      hullOuter: 0x39352f,
      droid: 0x7d7264,
      droidAccent: 0xffb347,
      outline: 0x000000,
      ok: 0x8dff6a,
    },
    fog: { colour: 0x050404, density: 0.05 },
    ambient: { dark: 0.5, lit: 3.4 },
    screen: {
      text: '#ffb347',
      dim: '#8a5f26',
      background: '#140b02',
      warn: '#ff5a3c',
      ok: '#b6ff7a',
    },
    scanlines: true,
  },
  // Clean technical drawing: flat colour, every edge inked in light blue. Full resolution.
  blueprint: {
    id: 'blueprint',
    label: 'Blueprint',
    pixelScale: 1,
    shading: 'unlit',
    outlines: true,
    palette: {
      background: 0x08121d,
      floor: 0x14263a,
      floorAlt: 0x112133,
      wall: 0x1b3350,
      wallTrim: 0x15283e,
      ceiling: 0x0e1c2b,
      door: 0x2a4d70,
      doorFrame: 0x3b6a92,
      prop: 0x244566,
      propDark: 0x0b1724,
      accent: 0x6fe3ff,
      emergency: 0xff6b5a,
      lamp: 0xd8f4ff,
      rock: 0x2c4058,
      rockDark: 0x152230,
      ore: 0x40607f,
      gantry: 0x2c4c6a,
      hullOuter: 0x14263a,
      droid: 0x3f729c,
      droidAccent: 0x6fe3ff,
      outline: 0x86d6ff,
      ok: 0x7dffb0,
    },
    fog: { colour: 0x08121d, density: 0.018 },
    ambient: { dark: 0.5, lit: 1 },
    screen: {
      text: '#a8f0ff',
      dim: '#3f7f99',
      background: '#061019',
      warn: '#ff8272',
      ok: '#8dffc0',
    },
    scanlines: false,
  },
  // Worn green-grey plating with rust, green phosphor screens. Chunkiest pixels.
  grit: {
    id: 'grit',
    label: 'Grit',
    pixelScale: 4,
    shading: 'flat',
    outlines: false,
    palette: {
      background: 0x060806,
      floor: 0x30362d,
      floorAlt: 0x282d26,
      wall: 0x4b5546,
      wallTrim: 0x6a4028,
      ceiling: 0x1c211b,
      door: 0x5f5a40,
      doorFrame: 0x7a5230,
      prop: 0x515a4b,
      propDark: 0x161a15,
      accent: 0x7dff8a,
      emergency: 0xff4a2a,
      lamp: 0xe8ffd8,
      rock: 0x5a5c53,
      rockDark: 0x23251f,
      ore: 0x7f7a62,
      gantry: 0x4a5147,
      hullOuter: 0x333a30,
      droid: 0x6c7565,
      droidAccent: 0xd9a441,
      outline: 0x000000,
      ok: 0x7dff8a,
    },
    fog: { colour: 0x060806, density: 0.038 },
    ambient: { dark: 0.6, lit: 3.6 },
    screen: {
      text: '#7dff8a',
      dim: '#3a7a42',
      background: '#041006',
      warn: '#ff6a4a',
      ok: '#c8ffb0',
    },
    scanlines: true,
  },
};

export const DEFAULT_LOOK: LookId = 'amber';

export function getLook(id: LookId): Look {
  return LOOKS[id];
}

export function isLookId(value: string | null): value is LookId {
  return value !== null && (LOOK_IDS as readonly string[]).includes(value);
}
