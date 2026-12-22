import * as THREE from 'three';
import { ROOM_LABELS, TERMINAL_LABELS } from '../content/labels';
import {
  CONTAINER_IDS,
  DEPOSIT_IDS,
  DOOR_IDS,
  DROID_IDS,
  FEED_SLOT_COUNT,
  ITEM_KINDS,
  ROOM_IDS,
  TERMINAL_IDS,
  type CameraId,
  type ContainerId,
  type DepositId,
  type DoorId,
  type DroidId,
  type ItemKind,
  type RoomId,
  type TerminalId,
} from '../sim/ids';
import { cellKind, centre, forward, roomAt } from '../sim/nav';
import { terminalLive } from '../sim/power';
import type { Cell, Content, GameState, ItemCounts, Vec2 } from '../sim/types';
import { buildHull } from './hull';
import {
  box,
  CEILING_METRES,
  CELL_METRES,
  coupling,
  door,
  DOOR_HEIGHT,
  droid,
  EYE_METRES,
  item,
  locker,
  machineBay,
  Materials,
  pseudoRandom,
  rock,
  terminal,
  type CouplingPiece,
  type DoorPiece,
  type DroidPiece,
  type LockerPiece,
  type TerminalPiece,
} from './kit';
import type { Look } from './looks';

const C = CELL_METRES;
const SCREEN_PIXELS = { width: 330, height: 230 };
/** Rooms that get a ceiling lamp and an emergency strip. */
const LIT_ROOMS: readonly RoomId[] = ROOM_IDS.filter(
  (id) => !['corridor', 'gantry', 'asteroid', 'beyond'].includes(id),
);

interface ScreenFace {
  piece: TerminalPiece;
  context: CanvasRenderingContext2D;
  texture: THREE.CanvasTexture;
  /** What is drawn now, so it is only redrawn on change. */
  shown: string;
}

function fromIds<K extends string, V>(ids: readonly K[], make: (id: K) => V): Record<K, V> {
  return Object.fromEntries(ids.map((id) => [id, make(id)])) as Record<K, V>;
}

/** The 3D scene for one deck in one look. Reads game state; never changes it. */
export class World {
  readonly scene = new THREE.Scene();
  readonly materials: Materials;

  private readonly doors: Record<DoorId, DoorPiece>;
  private readonly droids: Record<DroidId, DroidPiece>;
  private readonly screens: Record<TerminalId, ScreenFace>;
  private readonly lockers: Record<ContainerId, LockerPiece>;
  private readonly coupling: CouplingPiece;
  private readonly deposits: Record<DepositId, { lump: THREE.Mesh; marker: THREE.Mesh }>;
  private readonly looseItems = new THREE.Group();
  private readonly feedMonitors: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>[] = [];
  private readonly ambient = new THREE.AmbientLight(0xffffff, 1);
  private readonly headlamp = new THREE.SpotLight(0xffffff, 0);
  private readonly roomLamps: THREE.Mesh[] = [];
  private last: GameState | null = null;

  constructor(
    private readonly content: Content,
    readonly look: Look,
  ) {
    this.materials = new Materials(look);
    const { palette } = look;
    this.scene.background = new THREE.Color(palette.background);
    this.scene.fog = new THREE.FogExp2(look.fog.colour, look.fog.density);
    this.scene.add(buildHull(content, this.materials));
    this.scene.add(this.looseItems);

    this.addLighting();
    this.addSpace();

    const deck = content.deck;
    this.doors = fromIds(DOOR_IDS, (id) => this.addDoor(id));
    this.screens = fromIds(TERMINAL_IDS, (id) => this.addTerminal(id));
    this.lockers = fromIds(CONTAINER_IDS, (id) => {
      const piece = locker(this.materials);
      this.mount(piece.group, deck.containers[id].cell, deck.containers[id].facing);
      return piece;
    });

    this.coupling = coupling(this.materials);
    this.mountOnWall(this.coupling.group, deck.fixtures.coupling);
    this.mountOnWall(machineBay(this.materials, 'intake'), deck.fixtures.smelterIntake);
    this.mountOnWall(machineBay(this.materials, 'tray'), deck.fixtures.smelterTray);
    this.mountOnWall(machineBay(this.materials, 'tray'), deck.fixtures.fabricatorTray);

    this.droids = fromIds(DROID_IDS, (id) => {
      const piece = droid(this.materials, deck.droidStarts[id].kind);
      this.scene.add(piece.group);
      return piece;
    });

    this.deposits = fromIds(DEPOSIT_IDS, (id) => this.addDeposit(id));
    this.addFeedWall();
    this.addCameras();
  }

  /** Bring the scene up to date with the game. Cheap to call every frame. */
  sync(state: GameState): void {
    if (state === this.last) return;
    const previous = this.last;
    this.last = state;
    const { palette } = this.look;
    const deck = this.content.deck;

    const lit = state.breakers.lighting;
    this.ambient.intensity = lit ? this.look.ambient.lit : this.look.ambient.dark;
    this.materials.setBrightness(lit ? this.look.ambient.lit : this.look.ambient.dark);
    for (const lamp of this.roomLamps) lamp.visible = lit;
    // Lit rooms are clearer: thin the murk when the lamps are on.
    (this.scene.fog as THREE.FogExp2).density = this.look.fog.density * (lit ? 0.4 : 1);
    this.headlamp.intensity = lit ? 0 : 55;

    for (const id of DOOR_IDS) {
      const piece = this.doors[id];
      const open = state.doors[id] === 'open';
      piece.leaf.visible = !open;
      const power = deck.doors[id].power;
      const ready = power === 'none' || (power !== 'servo' && state.breakers[power]);
      const colour = open ? palette.ok : ready ? palette.accent : palette.emergency;
      (piece.light.material as THREE.MeshBasicMaterial).color.setHex(colour);
    }

    for (const id of DROID_IDS) {
      const droidState = state.droids[id];
      const piece = this.droids[id];
      piece.group.position.set(droidState.pos.x * C, 0, droidState.pos.z * C);
      piece.group.rotation.y = droidState.facing;
      // A dead droid lies where it fell, eye dark.
      piece.body.rotation.z = droidState.functional ? 0 : 1.35;
      piece.body.position.set(
        droidState.functional ? 0 : -0.5,
        droidState.functional ? 0 : 0.45,
        0,
      );
      piece.eye.material.color.setHex(droidState.functional ? palette.accent : 0x000000);
      if (previous?.droids[id].hand !== droidState.hand) {
        piece.carry.clear();
        if (droidState.hand !== null) piece.carry.add(item(this.materials, droidState.hand));
      }
    }

    for (const id of TERMINAL_IDS) {
      this.drawIdleScreen(id, terminalLive(state, this.content, id));
    }

    for (const id of CONTAINER_IDS) {
      const holdsSomething = ITEM_KINDS.some((kind) => (state.containers[id][kind] ?? 0) > 0);
      this.lockers[id].light.visible = holdsSomething;
    }

    this.coupling.fuse.visible = state.couplingRepaired;
    this.coupling.light.material = this.materials.glow(
      state.couplingRepaired ? palette.ok : palette.emergency,
    );

    const showTags = this.content.droidKinds[state.droids[state.activeDroid].kind].cutter;
    for (const id of DEPOSIT_IDS) {
      const { lump, marker } = this.deposits[id];
      const left = state.deposits[id] / this.content.deposits[id].units;
      lump.scale.setScalar(0.45 + 0.55 * left);
      marker.visible = showTags && state.scan.tagged.includes(id) && state.deposits[id] > 0;
    }

    if (
      previous === null ||
      previous.floorItems !== state.floorItems ||
      previous.trays !== state.trays ||
      previous.fabricator.plates !== state.fabricator.plates
    ) {
      this.rebuildLooseItems(state);
    }
  }

  /** Hide one droid's body, for views from that droid's own eyes. */
  hideDroid(hidden: DroidId | null): void {
    for (const id of DROID_IDS) this.droids[id].group.visible = id !== hidden;
  }

  screenMesh(terminalId: TerminalId): THREE.Mesh {
    return this.screens[terminalId].piece.screen;
  }

  /** One of the four wall monitors on the bridge. Its picture is set by the feed wall. */
  feedMonitor(slot: number): THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial> {
    const monitor = this.feedMonitors[slot];
    if (monitor === undefined) throw new Error(`no feed monitor ${slot}`);
    return monitor;
  }

  /** Where a ship camera or a droid's eye is, and which way it looks. */
  feedCameraPose(
    camera: CameraId,
    state: GameState,
  ): { position: THREE.Vector3; yaw: number; pitch: number } {
    const def = this.content.deck.cameras[camera];
    if ('droid' in def) {
      const droidState = state.droids[def.droid];
      // A fallen droid's eye is near the floor, looking along it.
      const height = droidState.functional ? EYE_METRES : 0.5;
      return {
        position: new THREE.Vector3(droidState.pos.x * C, height, droidState.pos.z * C),
        yaw: droidState.facing,
        pitch: 0,
      };
    }
    const mid = centre(def.cell);
    return {
      position: new THREE.Vector3(mid.x * C, CEILING_METRES - 0.35, mid.z * C),
      yaw: def.facing,
      pitch: -0.42,
    };
  }

  /** Put a camera at a droid's eye. Yaw 0 looks north (-z); positive yaw turns left. */
  setEye(camera: THREE.PerspectiveCamera, pos: Vec2, yaw: number, pitch: number): void {
    camera.position.set(pos.x * C, EYE_METRES, pos.z * C);
    camera.rotation.order = 'YXZ';
    camera.rotation.set(pitch, yaw, 0);
    this.aimHeadlamp(camera);
  }

  /** Point the headlamp wherever a camera is looking. */
  aimHeadlamp(camera: THREE.PerspectiveCamera): void {
    const ahead = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    this.headlamp.position.copy(camera.position);
    this.headlamp.target.position.copy(camera.position).addScaledVector(ahead, 6);
  }

  // --- building the scene -------------------------------------------------

  /** Place a wall-mounted piece on the face of a wall cell, turned to face the room. */
  private mount(piece: THREE.Object3D, wallCell: Cell, facing: number): void {
    const mid = centre(wallCell);
    const out = forward(facing);
    piece.position.set((mid.x + out.x * 0.5) * C, 0, (mid.z + out.z * 0.5) * C);
    piece.rotation.y = facing;
    this.scene.add(piece);
  }

  /** As `mount`, working out which way the room is from the cells around the wall. */
  private mountOnWall(piece: THREE.Object3D, wallCell: Cell): void {
    this.mount(piece, wallCell, this.facingOffWall(wallCell));
  }

  private facingOffWall(wallCell: Cell): number {
    const candidates: [number, number, number][] = [
      [0, -1, 0],
      [0, 1, Math.PI],
      [-1, 0, Math.PI / 2],
      [1, 0, -Math.PI / 2],
    ];
    for (const [dx, dz, facing] of candidates) {
      if (cellKind(this.content, { x: wallCell.x + dx, z: wallCell.z + dz }) === 'floor') {
        return facing;
      }
    }
    return 0;
  }

  private addDoor(id: DoorId): DoorPiece {
    const { cell } = this.content.deck.doors[id];
    const piece = door(this.materials, id === 'bulkhead');
    const mid = centre(cell);
    piece.group.position.set(mid.x * C, 0, mid.z * C);
    // The kit door spans x. Turn it when the way through runs east-west.
    const northOpen = cellKind(this.content, { x: cell.x, z: cell.z - 1 }) !== 'wall';
    const southOpen = cellKind(this.content, { x: cell.x, z: cell.z + 1 }) !== 'wall';
    const alongZ = northOpen && southOpen;
    if (!alongZ) piece.group.rotation.y = Math.PI / 2;
    // A sign on each face, naming what lies through the door from that side. The kit
    // door's +z face looks south, or east once turned.
    const plus = alongZ ? { x: cell.x, z: cell.z + 1 } : { x: cell.x + 1, z: cell.z };
    const minus = alongZ ? { x: cell.x, z: cell.z - 1 } : { x: cell.x - 1, z: cell.z };
    piece.group.add(this.doorSign(this.signText(minus), 1), this.doorSign(this.signText(plus), -1));
    this.scene.add(piece.group);
    return piece;
  }

  private signText(cell: Cell): string {
    const room = roomAt(this.content, cell);
    if (room === null) return '';
    return room === 'beyond' ? 'SEALED' : ROOM_LABELS[room].toUpperCase();
  }

  /** A lettered plate on a door lintel. `side` is +1 for the +z face, -1 for the other. */
  private doorSign(text: string, side: 1 | -1): THREE.Mesh {
    const canvas = document.createElement('canvas');
    canvas.width = 256;
    canvas.height = 40;
    const context = canvas.getContext('2d');
    if (context !== null) {
      const { screen } = this.look;
      context.fillStyle = screen.background;
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.fillStyle = screen.text;
      context.font = 'bold 28px monospace';
      context.textAlign = 'center';
      context.textBaseline = 'middle';
      context.fillText(text, canvas.width / 2, canvas.height / 2 + 2);
    }
    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;
    const sign = new THREE.Mesh(
      new THREE.PlaneGeometry(1.28, 0.2),
      new THREE.MeshBasicMaterial({ map: texture }),
    );
    // Hung at the mouth of the doorway, flush with the wall of the room it faces, so it
    // can be read from along that room rather than only from square in front.
    sign.position.set(0, DOOR_HEIGHT + 0.42, side * (C / 2 + 0.01));
    if (side === -1) sign.rotation.y = Math.PI;
    return sign;
  }

  private addTerminal(id: TerminalId): ScreenFace {
    const def = this.content.deck.terminals[id];
    const piece = terminal(this.materials, id === 'breakerPanel' ? 'cabinet' : 'console');
    this.mount(piece.group, def.cell, def.facing);
    const canvas = document.createElement('canvas');
    canvas.width = SCREEN_PIXELS.width;
    canvas.height = SCREEN_PIXELS.height;
    const context = canvas.getContext('2d');
    if (context === null) throw new Error('2D canvas is not available');
    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.magFilter = THREE.NearestFilter;
    piece.screen.material.map = texture;
    return { piece, context, texture, shown: '' };
  }

  private drawIdleScreen(id: TerminalId, live: boolean): void {
    const face = this.screens[id];
    const key = live ? 'live' : 'dead';
    if (face.shown === key) return;
    face.shown = key;
    const { context } = face;
    const { width, height } = SCREEN_PIXELS;
    const { screen } = this.look;
    context.fillStyle = live ? screen.background : '#020202';
    context.fillRect(0, 0, width, height);
    if (live) {
      // A solid header bar, so a live screen reads as lit from across a room.
      context.fillStyle = screen.text;
      context.fillRect(0, 0, width, 58);
      context.fillStyle = screen.background;
      context.font = 'bold 28px monospace';
      context.fillText(TERMINAL_LABELS[id], 16, 40);
      context.fillStyle = screen.text;
      context.font = 'bold 22px monospace';
      context.fillText('> READY', 16, 100);
      context.fillRect(16, 122, 14, 24);
      context.fillStyle = screen.dim;
      context.fillRect(16, 170, width - 32, 4);
      context.fillRect(16, 190, width - 120, 4);
      if (this.look.scanlines) {
        context.fillStyle = 'rgba(0, 0, 0, 0.28)';
        for (let y = 0; y < height; y += 4) context.fillRect(0, y, width, 2);
      }
    }
    face.texture.needsUpdate = true;
  }

  private addDeposit(id: DepositId): { lump: THREE.Mesh; marker: THREE.Mesh } {
    const { palette } = this.look;
    const mid = centre(this.content.deposits[id].cell);
    const seed = mid.x * 3.1 + mid.z * 7.7;
    const lump = rock(this.materials, 0.7, palette.ore, seed);
    lump.position.set(mid.x * C, 0.4, mid.z * C);
    this.scene.add(lump);
    const marker = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.16),
      new THREE.MeshBasicMaterial({ color: palette.accent, fog: false }),
    );
    marker.position.set(mid.x * C, 1.7, mid.z * C);
    marker.visible = false;
    this.scene.add(marker);
    return { lump, marker };
  }

  /** Four monitors in a block on the bridge wall, above the console. */
  private addFeedWall(): void {
    const { palette } = this.look;
    const wall = new THREE.Group();
    for (let slot = 0; slot < FEED_SLOT_COUNT; slot++) {
      const x = slot % 2 === 0 ? 0.34 : -0.34;
      const y = slot < 2 ? 2.66 : 2.14;
      wall.add(box(this.materials, [0.66, 0.5, 0.08], palette.propDark, [x, y - 0.25, -0.04]));
      const monitor = new THREE.Mesh(
        new THREE.PlaneGeometry(0.6, 0.45),
        new THREE.MeshBasicMaterial({ color: 0xffffff }),
      );
      monitor.position.set(x, y, -0.085);
      monitor.rotation.y = Math.PI;
      wall.add(monitor);
      this.feedMonitors.push(monitor);
    }
    this.mountOnWall(wall, this.content.deck.fixtures.feedWall);
  }

  /** A small housing with a red light wherever a ship camera watches a room. */
  private addCameras(): void {
    const { palette } = this.look;
    for (const def of Object.values(this.content.deck.cameras)) {
      if ('droid' in def) continue;
      const mid = centre(def.cell);
      const housing = new THREE.Group();
      housing.add(box(this.materials, [0.2, 0.16, 0.3], palette.propDark, [0, -0.08, 0]));
      housing.add(
        box(
          this.materials,
          [0.05, 0.05, 0.03],
          this.materials.glow(palette.emergency),
          [0.06, -0.02, -0.16],
        ),
      );
      // Just above and behind where the feed looks from, so it never sees its own housing.
      housing.position.set(mid.x * C, CEILING_METRES - 0.1, mid.z * C);
      housing.rotation.y = def.facing;
      housing.translateZ(0.25);
      this.scene.add(housing);
    }
  }

  private addLighting(): void {
    const { palette } = this.look;
    const lit = this.look.shading === 'flat';
    this.scene.add(this.ambient);
    if (lit) {
      this.headlamp.angle = 0.62;
      this.headlamp.penumbra = 0.6;
      this.headlamp.distance = 22;
      this.headlamp.decay = 1.4;
      this.headlamp.color.setHex(palette.lamp);
      this.scene.add(this.headlamp, this.headlamp.target);
    }

    const rooms = this.content.deck.rooms;
    const spots: Vec2[] = LIT_ROOMS.map((id) => ({
      x: (rooms[id].x0 + rooms[id].x1 + 1) / 2,
      z: (rooms[id].z0 + rooms[id].z1 + 1) / 2,
    }));
    const corridor = rooms.corridor;
    for (let x = corridor.x0 + 1; x <= corridor.x1; x += 4) {
      spots.push({ x: x + 0.5, z: corridor.z0 + 0.5 });
    }

    for (const spot of spots) {
      // The emergency strip: always on.
      const strip = new THREE.Mesh(
        new THREE.BoxGeometry(0.9, 0.06, 0.16),
        this.materials.glow(palette.emergency),
      );
      strip.position.set(spot.x * C + 0.8, CEILING_METRES - 0.04, spot.z * C);
      this.scene.add(strip);
      if (lit) {
        const glow = new THREE.PointLight(palette.emergency, 5, 9, 1.6);
        glow.position.set(spot.x * C + 0.8, CEILING_METRES - 0.4, spot.z * C);
        this.scene.add(glow);
      }
      // The main lamp: only with the lighting circuit on.
      const lamp = new THREE.Mesh(
        new THREE.BoxGeometry(1.2, 0.05, 0.5),
        this.materials.glow(palette.lamp),
      );
      lamp.position.set(spot.x * C - 0.5, CEILING_METRES - 0.03, spot.z * C);
      lamp.visible = false;
      this.scene.add(lamp);
      this.roomLamps.push(lamp);
    }
  }

  /** Stars, the bulk of the asteroid under the walkable rock, and the gantry rails. */
  private addSpace(): void {
    const { palette } = this.look;
    const rooms = this.content.deck.rooms;

    const starPositions: number[] = [];
    for (let i = 0; i < 700; i++) {
      const u = pseudoRandom(i * 1.7) * 2 - 1;
      const angle = pseudoRandom(i * 3.3 + 9) * Math.PI * 2;
      const ring = Math.sqrt(1 - u * u);
      starPositions.push(ring * Math.cos(angle) * 160, u * 160, ring * Math.sin(angle) * 160);
    }
    const starGeometry = new THREE.BufferGeometry();
    starGeometry.setAttribute('position', new THREE.Float32BufferAttribute(starPositions, 3));
    const stars = new THREE.Points(
      starGeometry,
      new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, fog: false }),
    );
    const asteroid = rooms.asteroid;
    const middle = {
      x: ((asteroid.x0 + asteroid.x1 + 1) / 2) * C,
      z: ((asteroid.z0 + asteroid.z1 + 1) / 2) * C,
    };
    stars.position.set(middle.x, 0, middle.z);
    this.scene.add(stars);

    const mass = rock(this.materials, 8.5, palette.rockDark, 42);
    mass.scale.set(1.05, 0.9, 1.3);
    mass.position.set(middle.x + 1, -8.6, middle.z);
    this.scene.add(mass);

    const gantry = rooms.gantry;
    const length = (gantry.x1 - gantry.x0 + 1) * C;
    for (const side of [0, 1]) {
      const rail = box(this.materials, [length, 0.08, 0.08], palette.accent, [
        (gantry.x0 * C + (gantry.x1 + 1) * C) / 2,
        1.0,
        (gantry.z0 + side) * C,
      ]);
      this.scene.add(rail);
      for (let post = 0; post <= 2; post++) {
        this.scene.add(
          box(this.materials, [0.08, 1.0, 0.08], palette.gantry, [
            gantry.x0 * C + (post * length) / 2,
            0,
            (gantry.z0 + side) * C,
          ]),
        );
      }
    }
  }

  /** Items lying on the floor, on machine trays, and plates loaded in the fabricator. */
  private rebuildLooseItems(state: GameState): void {
    this.looseItems.clear();
    for (const loose of state.floorItems) {
      const mesh = item(this.materials, loose.kind);
      mesh.position.set(loose.pos.x * C, 0.02, loose.pos.z * C);
      this.looseItems.add(mesh);
    }
    const fixtures = this.content.deck.fixtures;
    this.stack(state.trays.smelterTray, fixtures.smelterTray, 0);
    this.stack(state.trays.fabricatorTray, fixtures.fabricatorTray, 0.3);
    this.stack({ plate: state.fabricator.plates }, fixtures.fabricatorTray, -0.3);
  }

  /** Pile items on the shelf of a tray bay, offset sideways along the shelf. */
  private stack(counts: ItemCounts, wallCell: Cell, sideways: number): void {
    const facing = this.facingOffWall(wallCell);
    const mid = centre(wallCell);
    const out = forward(facing);
    // The shelf sticks out 0.72 m from the wall face at 0.93 m up.
    const reach = 0.5 + 0.72 / C;
    const along = { x: -out.z, z: out.x };
    let height = 0.93;
    for (const kind of ITEM_KINDS as readonly ItemKind[]) {
      for (let i = 0; i < (counts[kind] ?? 0); i++) {
        const mesh = item(this.materials, kind);
        mesh.position.set(
          (mid.x + out.x * reach) * C + along.x * sideways,
          height,
          (mid.z + out.z * reach) * C + along.z * sideways,
        );
        mesh.rotation.y = facing;
        this.looseItems.add(mesh);
        height += kind === 'plate' ? 0.08 : 0.34;
      }
    }
  }
}
