import type * as THREE from 'three';
import { CONTENT } from '../content';
import { createInitialState } from '../sim/state';
import type { GameState, Vec2 } from '../sim/types';
import type { Look } from './looks';
import { createCamera, createRenderer, fitToWindow } from './renderer';
import { World } from './world';

export const LOOKTEST_SHOTS = ['bay', 'corridor', 'lit', 'door'] as const;
export type LookTestShot = (typeof LOOKTEST_SHOTS)[number];

interface Shot {
  eye: Vec2;
  yaw: number;
  pitch: number;
  arrange(state: GameState): void;
}

/** Fixed views of the real deck, chosen to show a terminal, a door, a droid and depth. */
const SHOTS: Record<LookTestShot, Shot> = {
  // From the corridor, through the open bay door, at a droid with a log terminal beyond.
  bay: {
    eye: { x: 6.5, z: 8.35 },
    yaw: 0,
    pitch: -0.02,
    arrange(state) {
      state.droids.miner1.functional = true;
      state.droids.miner1.pos = { x: 6.1, z: 5.2 };
      state.droids.miner1.facing = Math.PI;
    },
  },
  // Down the length of the corridor on emergency power, doors either side.
  corridor: {
    eye: { x: 19.4, z: 8.5 },
    yaw: Math.PI / 2,
    pitch: -0.03,
    arrange(state) {
      state.droids.miner1.functional = true;
      state.droids.miner1.pos = { x: 13.5, z: 8.6 };
      state.droids.miner1.facing = -Math.PI / 2;
      state.droids.miner1.hand = 'powerCell';
    },
  },
  // The breaker room with deck lighting on: the same kit when it is not dark.
  lit: {
    eye: { x: 11.5, z: 6.6 },
    yaw: 0.25,
    pitch: -0.05,
    arrange(state) {
      state.breakers.lighting = true;
      state.breakers.doors = true;
    },
  },
  // From the corridor toward the bridge door: lintel sign, status light, door leaf.
  door: {
    eye: { x: 15.9, z: 8.8 },
    yaw: -0.3,
    pitch: 0.2,
    arrange(state) {
      state.breakers.doors = true;
    },
  },
};

/** Draw one still view of the deck in one look, for choosing the art direction. */
export function runLookTest(root: HTMLElement, look: Look, shotId: LookTestShot): void {
  const canvas = document.createElement('canvas');
  root.appendChild(canvas);
  const renderer = createRenderer(canvas, look);
  const camera: THREE.PerspectiveCamera = createCamera();
  const world = new World(CONTENT, look);
  const shot = SHOTS[shotId];

  const state = createInitialState(CONTENT);
  shot.arrange(state);
  world.sync(state);
  // The view is from the starting droid's eyes, so its own body is not drawn.
  world.hideDroid('maint1');
  world.setEye(camera, shot.eye, shot.yaw, shot.pitch);

  let frames = 0;
  const draw = (): void => {
    fitToWindow(renderer, camera);
    renderer.render(world.scene, camera);
    if (++frames === 3) window.__aadReady = true;
    requestAnimationFrame(draw);
  };
  draw();
}
