import * as THREE from 'three';
import type { Game } from '../app/game';
import { CAMERA_LABELS } from '../content/labels';
import { FEED_SLOT_COUNT, type CameraId } from '../sim/ids';
import { cellOf, roomAt } from '../sim/nav';
import type { GameState } from '../sim/types';

export const FEED_WIDTH = 320;
export const FEED_HEIGHT = 240;
/** How often each feed is redrawn. Low on purpose: it is cheap and it looks like CCTV. */
export const FEED_FPS = 8;
export const MAX_FEEDS = FEED_SLOT_COUNT;

function toSrgbByte(linear: number): number {
  const clamped = Number.isFinite(linear) ? Math.max(0, Math.min(1, linear)) : 0;
  const srgb = clamped <= 0.0031308 ? clamped * 12.92 : 1.055 * Math.pow(clamped, 1 / 2.4) - 0.055;
  return Math.round(srgb * 255);
}

/**
 * Render targets hold linear light; a 2D canvas wants sRGB. Feeds are kept as 16-bit
 * half floats, because 8 bits of linear light band badly in a dark ship. This table
 * turns every possible half-float value straight into an sRGB byte.
 */
const HALF_TO_SRGB = Uint8ClampedArray.from({ length: 65536 }, (_, half) =>
  toSrgbByte(THREE.DataUtils.fromHalfFloat(half)),
);
/** The same for plain 8-bit targets, used where half floats cannot be drawn to. */
const BYTE_TO_SRGB = Uint8ClampedArray.from({ length: 256 }, (_, value) => toSrgbByte(value / 255));

/**
 * The bridge's camera feeds. Each live feed is a second drawing of the ship from another
 * viewpoint, shown on a wall monitor and, when the feeds screen is open, on the console.
 * At most one feed is redrawn per frame, and none when nobody is on the bridge to see.
 */
export class FeedWall {
  private readonly targets: THREE.WebGLRenderTarget[] = [];
  private readonly view = new THREE.PerspectiveCamera(78, FEED_WIDTH / FEED_HEIGHT, 0.05, 400);
  private readonly lastDrawnMs: number[] = [];
  private readonly drawTimes: number[] = [];
  private readonly halfFloat: boolean;
  private readonly pixels: Uint16Array | Uint8Array;
  private readonly toSrgb: Uint8ClampedArray;
  private readonly image = new ImageData(FEED_WIDTH, FEED_HEIGHT);
  private readonly noSignal: THREE.CanvasTexture;
  private nextSlot = 0;

  constructor(private readonly game: Game) {
    this.halfFloat = game.renderer.extensions.has('EXT_color_buffer_float');
    const length = FEED_WIDTH * FEED_HEIGHT * 4;
    this.pixels = this.halfFloat ? new Uint16Array(length) : new Uint8Array(length);
    this.toSrgb = this.halfFloat ? HALF_TO_SRGB : BYTE_TO_SRGB;
    for (let slot = 0; slot < MAX_FEEDS; slot++) {
      const target = new THREE.WebGLRenderTarget(FEED_WIDTH, FEED_HEIGHT, {
        type: this.halfFloat ? THREE.HalfFloatType : THREE.UnsignedByteType,
      });
      target.texture.magFilter = THREE.NearestFilter;
      this.targets.push(target);
      this.lastDrawnMs.push(0);
    }
    const canvas = document.createElement('canvas');
    canvas.width = FEED_WIDTH;
    canvas.height = FEED_HEIGHT;
    this.paintNoSignal(canvas, 'NO SIGNAL');
    this.noSignal = new THREE.CanvasTexture(canvas);
    this.noSignal.colorSpace = THREE.SRGBColorSpace;
    this.view.rotation.order = 'YXZ';
  }

  /** Feeds redrawn in the last second, across all slots. */
  get rendersLastSecond(): number {
    return this.drawTimes.length;
  }

  update(nowMs: number): void {
    const { state, content, world } = this.game;
    const live = state.breakers.bridge && state.breakers.network;
    const here = roomAt(content, cellOf(state.droids[state.activeDroid].pos)) === 'bridge';

    for (let slot = 0; slot < MAX_FEEDS; slot++) {
      const showing = live && state.feedSlots[slot] !== null && state.feedSlots[slot] !== undefined;
      const map = showing ? (this.targets[slot] as THREE.WebGLRenderTarget).texture : this.noSignal;
      const material = world.feedMonitor(slot).material;
      if (material.map !== map) {
        material.map = map;
        material.needsUpdate = true;
      }
      if (!showing) this.paintPanelNoSignal(slot, live ? 'NO FEED SELECTED' : 'NO SIGNAL');
    }

    while (this.drawTimes.length > 0 && nowMs - (this.drawTimes[0] ?? 0) > 1000) {
      this.drawTimes.shift();
    }
    if (!live || !here) return;

    // One feed per frame at most, taking turns.
    for (let i = 0; i < MAX_FEEDS; i++) {
      const slot = (this.nextSlot + i) % MAX_FEEDS;
      const camera = state.feedSlots[slot];
      if (camera === null || camera === undefined) continue;
      if (nowMs - (this.lastDrawnMs[slot] ?? 0) < 1000 / FEED_FPS) continue;
      this.draw(slot, camera, state);
      this.lastDrawnMs[slot] = nowMs;
      this.drawTimes.push(nowMs);
      this.nextSlot = (slot + 1) % MAX_FEEDS;
      break;
    }
  }

  private draw(slot: number, camera: CameraId, state: GameState): void {
    const { world, renderer, content } = this.game;
    const pose = world.feedCameraPose(camera, state);
    this.view.position.copy(pose.position);
    this.view.rotation.set(pose.pitch, pose.yaw, 0);
    // A droid's own camera does not see the droid it is mounted on.
    const def = content.deck.cameras[camera];
    world.hideDroid('droid' in def ? def.droid : null);
    const target = this.targets[slot] as THREE.WebGLRenderTarget;
    renderer.setRenderTarget(target);
    renderer.render(world.scene, this.view);
    renderer.setRenderTarget(null);

    const panelCanvas = this.panelCanvas(slot);
    if (panelCanvas === null) return;
    // Copy the picture onto the console screen. Rows come back bottom-up, in linear light.
    renderer.readRenderTargetPixels(target, 0, 0, FEED_WIDTH, FEED_HEIGHT, this.pixels);
    const out = this.image.data;
    for (let y = 0; y < FEED_HEIGHT; y++) {
      const from = (FEED_HEIGHT - 1 - y) * FEED_WIDTH * 4;
      const to = y * FEED_WIDTH * 4;
      for (let x = 0; x < FEED_WIDTH * 4; x += 4) {
        out[to + x] = this.toSrgb[this.pixels[from + x] ?? 0] ?? 0;
        out[to + x + 1] = this.toSrgb[this.pixels[from + x + 1] ?? 0] ?? 0;
        out[to + x + 2] = this.toSrgb[this.pixels[from + x + 2] ?? 0] ?? 0;
        out[to + x + 3] = 255;
      }
    }
    const context = panelCanvas.getContext('2d');
    if (context === null) return;
    context.putImageData(this.image, 0, 0);
    this.stamp(context, CAMERA_LABELS[camera]);
    panelCanvas.dataset.shown = 'live';
  }

  /** The canvas for a slot on the console's feeds screen, when that screen is open. */
  private panelCanvas(slot: number): HTMLCanvasElement | null {
    return this.game.overlay.querySelector<HTMLCanvasElement>(`canvas[data-feed="${slot}"]`);
  }

  private paintPanelNoSignal(slot: number, text: string): void {
    const canvas = this.panelCanvas(slot);
    if (canvas === null || canvas.dataset.shown === text) return;
    this.paintNoSignal(canvas, text);
    canvas.dataset.shown = text;
  }

  private paintNoSignal(canvas: HTMLCanvasElement, text: string): void {
    const context = canvas.getContext('2d');
    if (context === null) return;
    const { screen } = this.game.world.look;
    context.fillStyle = '#050505';
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = screen.dim;
    context.font = 'bold 22px monospace';
    context.textAlign = 'center';
    context.fillText(text, canvas.width / 2, canvas.height / 2 + 8);
    context.textAlign = 'start';
  }

  private stamp(context: CanvasRenderingContext2D, label: string): void {
    const { screen } = this.game.world.look;
    context.fillStyle = 'rgba(0, 0, 0, 0.55)';
    context.fillRect(0, FEED_HEIGHT - 24, FEED_WIDTH, 24);
    context.fillStyle = screen.text;
    context.font = 'bold 15px monospace';
    context.fillText(label, 8, FEED_HEIGHT - 7);
    context.fillStyle = screen.warn;
    context.fillRect(FEED_WIDTH - 18, FEED_HEIGHT - 17, 9, 9);
  }
}
