import * as THREE from 'three';
import { cellKind, roomAt } from '../sim/nav';
import type { Cell, CellKind, Content } from '../sim/types';
import { CEILING_METRES, CELL_METRES, type Materials, pseudoRandom, QuadBatch } from './kit';

const C = CELL_METRES;
const H = CEILING_METRES;
/** The outer shell stands taller and deeper than the deck inside it. */
const SHELL_TOP = H + 1.2;
const SHELL_BOTTOM = -1.2;
/** Height of the darker band along the foot of interior walls. */
const TRIM = 0.8;

type Point = readonly [number, number, number];

const SIDES = [
  { dx: 0, dz: -1 },
  { dx: 0, dz: 1 },
  { dx: -1, dz: 0 },
  { dx: 1, dz: 0 },
] as const;
type Side = (typeof SIDES)[number];

function isOpen(kind: CellKind): boolean {
  return kind === 'floor' || kind === 'outside';
}

/** The two ground corners of a cell's edge on one side. */
function edgeOf(cell: Cell, side: Side): [readonly [number, number], readonly [number, number]] {
  const x0 = cell.x * C;
  const x1 = (cell.x + 1) * C;
  const z0 = cell.z * C;
  const z1 = (cell.z + 1) * C;
  if (side.dz === -1)
    return [
      [x0, z0],
      [x1, z0],
    ];
  if (side.dz === 1)
    return [
      [x0, z1],
      [x1, z1],
    ];
  if (side.dx === -1)
    return [
      [x0, z0],
      [x0, z1],
    ];
  return [
    [x1, z0],
    [x1, z1],
  ];
}

/** A vertical strip of wall along one edge of a cell. */
function band(
  batch: QuadBatch,
  cell: Cell,
  side: Side,
  y0: number,
  y1: number,
  normal: Point,
  colour: number,
): void {
  const [p, q] = edgeOf(cell, side);
  batch.quad(
    [p[0], y0, p[1]],
    [q[0], y0, q[1]],
    [q[0], y1, q[1]],
    [p[0], y1, p[1]],
    normal,
    colour,
  );
}

/** A horizontal square covering a cell at a given height. */
function slab(batch: QuadBatch, cell: Cell, y: number, up: boolean, colour: number): void {
  const x0 = cell.x * C;
  const x1 = (cell.x + 1) * C;
  const z0 = cell.z * C;
  const z1 = (cell.z + 1) * C;
  batch.quad([x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], [0, up ? 1 : -1, 0], colour);
}

function mix(a: number, b: number, t: number): number {
  return new THREE.Color(a).lerp(new THREE.Color(b), t).getHex();
}

/**
 * The fixed shape of the deck: floors, walls, ceilings, the outer shell seen from the
 * asteroid, and the ground outside. Built once from the deck map as two meshes.
 */
export function buildHull(content: Content, materials: Materials): THREE.Group {
  const { palette } = materials.look;
  const inside = new QuadBatch();
  const outside = new QuadBatch();
  const { width, height } = content.deck;

  for (let z = 0; z < height; z++) {
    for (let x = 0; x < width; x++) {
      const cell = { x, z };
      const kind = cellKind(content, cell);

      if (kind === 'floor') {
        slab(inside, cell, 0, true, (x + z) % 2 === 0 ? palette.floor : palette.floorAlt);
        slab(inside, cell, H, false, palette.ceiling);
      }

      if (kind === 'outside') {
        const onGantry = roomAt(content, cell) === 'gantry';
        const colour = onGantry
          ? palette.gantry
          : mix(palette.rock, palette.rockDark, pseudoRandom(x * 13.7 + z * 5.3) * 0.6);
        slab(outside, cell, 0, true, colour);
      }

      if (kind === 'wall' || kind === 'floor') {
        slab(outside, cell, SHELL_TOP, true, palette.hullOuter);
        slab(outside, cell, SHELL_BOTTOM, false, palette.hullOuter);
      }

      for (const side of SIDES) {
        const neighbour = cellKind(content, { x: x + side.dx, z: z + side.dz });
        const inward: Point = [-side.dx, 0, -side.dz];
        const outward: Point = [side.dx, 0, side.dz];

        if (kind === 'floor' && !isOpen(neighbour)) {
          band(inside, cell, side, 0, TRIM, inward, palette.wallTrim);
          band(inside, cell, side, TRIM, H, inward, palette.wall);
        }
        // Where the hull meets space, give it an outer face.
        if (kind === 'wall' && (neighbour === 'void' || neighbour === 'outside')) {
          band(outside, cell, side, SHELL_BOTTOM, SHELL_TOP, outward, palette.hullOuter);
        }
        // A doorway in the hull: shell above and below the opening.
        if (kind === 'floor' && neighbour === 'outside') {
          band(outside, cell, side, H, SHELL_TOP, outward, palette.hullOuter);
          band(outside, cell, side, SHELL_BOTTOM, 0, outward, palette.hullOuter);
        }
      }
    }
  }

  const group = new THREE.Group();
  const batches: [QuadBatch, THREE.Material][] = [
    [inside, materials.surface],
    [outside, materials.outside],
  ];
  for (const [batch, material] of batches) {
    if (batch.isEmpty) continue;
    group.add(new THREE.Mesh(batch.build(), material));
    if (materials.look.outlines) {
      group.add(new THREE.LineSegments(batch.buildEdges(), materials.line));
    }
  }
  return group;
}
