import * as THREE from 'three';
import type { DroidKind, ItemKind } from '../sim/ids';
import type { Look } from './looks';

export const CELL_METRES = 2;
export const CEILING_METRES = 3;
export const EYE_METRES = 1.5;

type Point = readonly [number, number, number];

/** Collects flat coloured quads into one mesh, so the whole hull is a single draw. */
export class QuadBatch {
  private readonly positions: number[] = [];
  private readonly colours: number[] = [];
  private readonly normals: number[] = [];
  private readonly indices: number[] = [];
  private readonly lines: number[] = [];
  private readonly scratch = new THREE.Color();

  /** Add a quad from four corners in loop order, facing along `normal`. */
  quad(a: Point, b: Point, c: Point, d: Point, normal: Point, colour: number): void {
    // Work out the winding from the wanted normal, so callers cannot get it backwards.
    const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]] as const;
    const ac = [c[0] - a[0], c[1] - a[1], c[2] - a[2]] as const;
    const cross = [
      ab[1] * ac[2] - ab[2] * ac[1],
      ab[2] * ac[0] - ab[0] * ac[2],
      ab[0] * ac[1] - ab[1] * ac[0],
    ] as const;
    const facing = cross[0] * normal[0] + cross[1] * normal[1] + cross[2] * normal[2];
    const corners = facing >= 0 ? [a, b, c, d] : [a, d, c, b];

    const base = this.positions.length / 3;
    this.scratch.setHex(colour);
    for (const p of corners) {
      this.positions.push(p[0], p[1], p[2]);
      this.normals.push(normal[0], normal[1], normal[2]);
      this.colours.push(this.scratch.r, this.scratch.g, this.scratch.b);
    }
    this.indices.push(base, base + 1, base + 2, base, base + 2, base + 3);
    for (let i = 0; i < 4; i++) {
      const p = corners[i] as Point;
      const q = corners[(i + 1) % 4] as Point;
      this.lines.push(p[0], p[1], p[2], q[0], q[1], q[2]);
    }
  }

  get isEmpty(): boolean {
    return this.indices.length === 0;
  }

  build(): THREE.BufferGeometry {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(this.positions, 3));
    geometry.setAttribute('normal', new THREE.Float32BufferAttribute(this.normals, 3));
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(this.colours, 3));
    geometry.setIndex(this.indices);
    return geometry;
  }

  buildEdges(): THREE.BufferGeometry {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(this.lines, 3));
    return geometry;
  }
}

/** The materials one look needs, made once and shared. */
export class Materials {
  /** Hull interior: vertex-coloured, lit by lamps in `flat` looks. */
  readonly surface: THREE.Material;
  /** Things under open sky. Carries its own light so space is never pitch black. */
  readonly outside: THREE.Material;
  readonly line: THREE.LineBasicMaterial;
  private readonly solids = new Map<number, THREE.Material>();
  private readonly glows = new Map<number, THREE.MeshBasicMaterial>();
  /** Every lit-by-ambient material, for dimming in looks that have no lamps. */
  private readonly dimmable: (THREE.MeshBasicMaterial | THREE.MeshLambertMaterial)[] = [];

  constructor(readonly look: Look) {
    // Push surfaces back a touch so outline edges drawn on top of them stay crisp.
    const offset = look.outlines
      ? { polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }
      : {};
    if (look.shading === 'flat') {
      this.surface = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
      this.outside = new THREE.MeshLambertMaterial({
        vertexColors: true,
        flatShading: true,
        emissive: 0x2a2a2a,
      });
    } else {
      const surface = new THREE.MeshBasicMaterial({ vertexColors: true, ...offset });
      this.surface = surface;
      this.dimmable.push(surface);
      this.outside = new THREE.MeshBasicMaterial({ vertexColors: true, ...offset });
    }
    this.line = new THREE.LineBasicMaterial({ color: look.palette.outline });
  }

  /** An opaque coloured material for props. */
  solid(colour: number): THREE.Material {
    let material = this.solids.get(colour);
    if (material === undefined) {
      if (this.look.shading === 'flat') {
        material = new THREE.MeshLambertMaterial({ color: colour, flatShading: true });
      } else {
        const basic = new THREE.MeshBasicMaterial({
          color: colour,
          polygonOffset: this.look.outlines,
          polygonOffsetFactor: 1,
          polygonOffsetUnits: 1,
        });
        this.dimmable.push(basic);
        material = basic;
      }
      this.solids.set(colour, material);
    }
    return material;
  }

  /** A material that shines by itself: lamps, screens, indicator lights. */
  glow(colour: number): THREE.MeshBasicMaterial {
    let material = this.glows.get(colour);
    if (material === undefined) {
      material = new THREE.MeshBasicMaterial({ color: colour });
      this.glows.set(colour, material);
    }
    return material;
  }

  /** In looks without lamps, darkness is done by dimming the colours themselves. */
  setBrightness(level: number): void {
    if (this.look.shading !== 'unlit') return;
    for (const material of this.dimmable) {
      // Solids keep their own hue; scale it. The vertex-coloured surface starts white.
      const base =
        (material.userData.baseColour as THREE.Color | undefined) ?? material.color.clone();
      material.userData.baseColour = base;
      material.color.copy(base).multiplyScalar(level);
    }
  }
}

/** A box with its base centred on the origin, optionally outlined. */
export function box(
  materials: Materials,
  size: readonly [number, number, number],
  colour: number | THREE.Material,
  at: readonly [number, number, number] = [0, 0, 0],
): THREE.Mesh {
  const geometry = new THREE.BoxGeometry(size[0], size[1], size[2]);
  const material = typeof colour === 'number' ? materials.solid(colour) : colour;
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.set(at[0], at[1] + size[1] / 2, at[2]);
  outline(materials, mesh);
  return mesh;
}

/** Add edge lines to a mesh in looks that draw outlines. */
export function outline(materials: Materials, mesh: THREE.Mesh): void {
  if (!materials.look.outlines) return;
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry, 20), materials.line);
  mesh.add(edges);
}

export interface TerminalPiece {
  group: THREE.Group;
  /** The flat screen. Its texture is drawn by the world. */
  screen: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>;
}

export const SCREEN_WIDTH = 0.66;
export const SCREEN_HEIGHT = 0.46;
export const SCREEN_CENTRE_Y = 1.42;

/**
 * A wall-mounted console. Like every wall-mounted piece it sits with its back on the
 * plane z = 0 and faces -z, so turning it by a `facing` angle points it into the room.
 */
export function terminal(materials: Materials, variant: 'console' | 'cabinet'): TerminalPiece {
  const { palette } = materials.look;
  const group = new THREE.Group();
  const wide = variant === 'cabinet';
  group.add(box(materials, [wide ? 1.3 : 0.95, 0.95, 0.42], palette.prop, [0, 0, -0.21]));
  group.add(box(materials, [wide ? 1.2 : 0.86, 0.72, 0.14], palette.propDark, [0, 1.06, -0.07]));
  group.add(box(materials, [wide ? 1.3 : 0.95, 0.06, 0.46], palette.accent, [0, 0.95, -0.23]));
  if (wide) {
    // Rows of breaker handles either side of the screen.
    for (const side of [-1, 1]) {
      for (let row = 0; row < 3; row++) {
        group.add(
          box(materials, [0.07, 0.12, 0.05], palette.accent, [
            side * 0.5,
            1.18 + row * 0.18,
            -0.16,
          ]),
        );
      }
    }
  }
  const screenMaterial = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const screen = new THREE.Mesh(
    new THREE.PlaneGeometry(SCREEN_WIDTH, SCREEN_HEIGHT),
    screenMaterial,
  );
  screen.position.set(0, SCREEN_CENTRE_Y, -0.145);
  screen.rotation.y = Math.PI; // Planes face +z; the room is toward -z.
  group.add(screen);
  return { group, screen };
}

export interface LockerPiece {
  group: THREE.Group;
  light: THREE.Mesh;
}

export function locker(materials: Materials): LockerPiece {
  const { palette } = materials.look;
  const group = new THREE.Group();
  group.add(box(materials, [0.95, 1.95, 0.4], palette.prop, [0, 0, -0.2]));
  group.add(box(materials, [0.8, 1.7, 0.04], palette.propDark, [0, 0.12, -0.42]));
  group.add(box(materials, [0.06, 0.3, 0.06], palette.accent, [0.3, 0.9, -0.46]));
  const light = box(
    materials,
    [0.1, 0.1, 0.03],
    materials.glow(palette.accent),
    [-0.3, 1.6, -0.45],
  );
  group.add(light);
  return { group, light };
}

export interface CouplingPiece {
  group: THREE.Group;
  fuse: THREE.Object3D;
  light: THREE.Mesh;
}

export function coupling(materials: Materials): CouplingPiece {
  const { palette } = materials.look;
  const group = new THREE.Group();
  group.add(box(materials, [1.1, 1.5, 0.3], palette.prop, [0, 0.4, -0.15]));
  group.add(box(materials, [0.3, 0.5, 0.1], palette.propDark, [0, 1.0, -0.32]));
  const fuse = item(materials, 'fuse');
  fuse.position.set(0, 1.25, -0.36);
  group.add(fuse);
  const light = box(
    materials,
    [0.12, 0.12, 0.04],
    materials.glow(palette.emergency),
    [0, 1.65, -0.31],
  );
  group.add(light);
  return { group, fuse, light };
}

/** A machine section: a bulky cabinet with a shelf or a hopper on the front. */
export function machineBay(materials: Materials, kind: 'intake' | 'tray'): THREE.Group {
  const { palette } = materials.look;
  const group = new THREE.Group();
  group.add(box(materials, [1.7, 2.3, 0.5], palette.prop, [0, 0, -0.25]));
  if (kind === 'intake') {
    group.add(box(materials, [1.1, 0.5, 0.5], palette.propDark, [0, 0.55, -0.7]));
    group.add(box(materials, [1.2, 0.08, 0.6], palette.accent, [0, 1.05, -0.7]));
  } else {
    group.add(box(materials, [1.2, 0.08, 0.5], palette.propDark, [0, 0.85, -0.72]));
    group.add(box(materials, [1.2, 0.6, 0.06], palette.propDark, [0, 0.95, -0.5]));
  }
  return group;
}

export interface DoorPiece {
  group: THREE.Group;
  leaf: THREE.Object3D;
  light: THREE.Mesh;
}

export const DOOR_HEIGHT = 2.4;

/** A doorway across the x axis: posts at the sides, a lintel, and a leaf that lifts. */
export function door(materials: Materials, heavy: boolean): DoorPiece {
  const { palette } = materials.look;
  const group = new THREE.Group();
  const half = CELL_METRES / 2;
  for (const side of [-1, 1]) {
    group.add(
      box(materials, [0.22, DOOR_HEIGHT, 0.5], palette.doorFrame, [side * (half - 0.11), 0, 0]),
    );
  }
  group.add(
    box(materials, [CELL_METRES, CEILING_METRES - DOOR_HEIGHT, 0.5], palette.doorFrame, [
      0,
      DOOR_HEIGHT,
      0,
    ]),
  );
  const leaf = new THREE.Group();
  leaf.add(box(materials, [CELL_METRES - 0.44, DOOR_HEIGHT, heavy ? 0.36 : 0.14], palette.door));
  if (heavy) {
    // Hazard bands and an empty servo mount mark the sealed bulkhead.
    for (const y of [0.5, 1.7]) {
      leaf.add(box(materials, [CELL_METRES - 0.44, 0.18, 0.4], palette.accent, [0, y, 0]));
    }
    leaf.add(box(materials, [0.34, 0.34, 0.46], palette.propDark, [0, 1.05, 0]));
  } else {
    leaf.add(box(materials, [0.08, DOOR_HEIGHT, 0.17], palette.propDark));
  }
  group.add(leaf);
  const light = new THREE.Mesh(
    new THREE.BoxGeometry(0.5, 0.1, 0.56),
    new THREE.MeshBasicMaterial({ color: palette.emergency }),
  );
  light.position.set(0, DOOR_HEIGHT + 0.2, 0);
  group.add(light);
  return { group, leaf, light };
}

export interface DroidPiece {
  group: THREE.Group;
  /** Everything that tips over when the droid is down. */
  body: THREE.Group;
  eye: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  /** Shown in the hand. */
  carry: THREE.Group;
}

export function droid(materials: Materials, kind: DroidKind): DroidPiece {
  const { palette } = materials.look;
  const group = new THREE.Group();
  const body = new THREE.Group();
  group.add(body);
  const mining = kind === 'mining';
  // Tracked base, torso, head. The front is -z.
  body.add(box(materials, [mining ? 0.9 : 0.7, 0.3, 0.8], palette.propDark));
  body.add(box(materials, [mining ? 0.8 : 0.6, 0.75, 0.55], palette.droid, [0, 0.3, 0]));
  body.add(box(materials, [0.42, 0.34, 0.4], palette.droid, [0, 1.12, -0.04]));
  body.add(box(materials, [mining ? 0.84 : 0.64, 0.08, 0.58], palette.droidAccent, [0, 0.98, 0]));
  const eye = new THREE.Mesh(
    new THREE.BoxGeometry(0.26, 0.1, 0.04),
    new THREE.MeshBasicMaterial({ color: palette.accent }),
  );
  eye.position.set(0, 1.3, -0.25);
  body.add(eye);
  if (mining) {
    // Hopper on the back and a cutting arm out front.
    body.add(box(materials, [0.7, 0.55, 0.4], palette.propDark, [0, 0.55, 0.42]));
    body.add(box(materials, [0.12, 0.12, 0.7], palette.droidAccent, [0.36, 0.7, -0.5]));
    body.add(box(materials, [0.18, 0.18, 0.14], palette.accent, [0.36, 0.67, -0.9]));
  } else {
    for (const side of [-1, 1]) {
      body.add(box(materials, [0.1, 0.1, 0.5], palette.propDark, [side * 0.38, 0.72, -0.3]));
    }
  }
  const carry = new THREE.Group();
  carry.position.set(0, 0.74, -0.62);
  body.add(carry);
  return { group, body, eye, carry };
}

export function item(materials: Materials, kind: ItemKind): THREE.Group {
  const { palette } = materials.look;
  const group = new THREE.Group();
  switch (kind) {
    case 'fuse':
      group.add(box(materials, [0.12, 0.3, 0.12], palette.accent));
      group.add(box(materials, [0.16, 0.05, 0.16], palette.propDark, [0, 0.3, 0]));
      group.add(box(materials, [0.16, 0.05, 0.16], palette.propDark, [0, -0.05, 0]));
      break;
    case 'powerCell':
      group.add(box(materials, [0.26, 0.34, 0.2], palette.propDark));
      group.add(box(materials, [0.28, 0.08, 0.22], materials.glow(palette.ok), [0, 0.13, 0]));
      break;
    case 'plate':
      group.add(box(materials, [0.5, 0.06, 0.36], palette.ore));
      break;
    case 'servo':
      group.add(box(materials, [0.3, 0.3, 0.3], palette.doorFrame));
      group.add(box(materials, [0.12, 0.12, 0.46], palette.accent, [0, 0.09, 0]));
      break;
  }
  return group;
}

/** A lump of rock. The same shape whatever it holds: only a scan tells them apart. */
export function rock(
  materials: Materials,
  radius: number,
  colour: number,
  seed: number,
): THREE.Mesh {
  const geometry = new THREE.IcosahedronGeometry(radius, 0);
  // Knock the corners about so no two lumps match.
  const position = geometry.getAttribute('position');
  for (let i = 0; i < position.count; i++) {
    const wobble = 0.8 + 0.4 * pseudoRandom(seed + i * 7.31);
    position.setXYZ(
      i,
      position.getX(i) * wobble,
      position.getY(i) * wobble,
      position.getZ(i) * wobble,
    );
  }
  geometry.computeVertexNormals();
  const material =
    materials.look.shading === 'flat'
      ? new THREE.MeshLambertMaterial({ color: colour, flatShading: true, emissive: 0x1c1c1c })
      : new THREE.MeshBasicMaterial({ color: colour });
  const mesh = new THREE.Mesh(geometry, material);
  outline(materials, mesh);
  return mesh;
}

/** A repeatable number in 0..1 from a seed. Keeps the scenery the same on every run. */
export function pseudoRandom(seed: number): number {
  const s = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
}
