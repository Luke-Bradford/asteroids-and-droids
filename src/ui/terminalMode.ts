import * as THREE from 'three';
import type { Game } from '../app/game';
import { REJECT_MESSAGES, TERMINAL_LABELS } from '../content/labels';
import type { TerminalId } from '../sim/ids';
import type { Command } from '../sim/types';
import { button, esc, sends, sets, type Screen } from './screens/common';
import { transferScreen } from './screens/transfer';

/** The tabs a terminal offers besides Transfer, and the screen behind each. */
export interface TerminalDef {
  /** `opens` is a command sent when the tab is chosen, for tabs where looking is an act. */
  tabs: readonly { id: string; label: string; screen: Screen; opens?: Command }[];
}

export type TerminalRegistry = Record<TerminalId, TerminalDef>;

const EASE_SECONDS = 0.4;
/** How much of the view's height and width the monitor may fill. */
const FILL_HEIGHT = 0.8;
const FILL_WIDTH = 0.9;
const TRANSFER_TAB = 'transfer';

/**
 * Being plugged into a terminal: the view turns to the monitor and the screen's interface
 * is laid exactly over it, so it reads as a screen in the ship rather than a menu.
 */
export class TerminalMode {
  private active: TerminalId | null = null;
  private readonly panel = document.createElement('div');
  private ui: Record<string, string> = {};
  private message = '';
  private shownHtml = '';
  private eased = 0;
  private readonly fromPosition = new THREE.Vector3();
  private readonly fromRotation = new THREE.Quaternion();
  private currentRect: DOMRect | null = null;

  constructor(
    private readonly game: Game,
    private readonly registry: TerminalRegistry,
  ) {
    this.panel.className = game.world.look.scanlines ? 'terminal scan' : 'terminal';
    this.panel.dataset.testid = 'terminal';
    game.overlay.append(this.panel);
    // Act on press, not release: the screen may be redrawn between the two.
    this.panel.addEventListener('pointerdown', (event) => this.pressed(event));
    this.panel.addEventListener('change', (event) => this.changed(event));
    // Moving into another droid takes the player away from this terminal.
    game.onStateChange((next, previous) => {
      if (this.active !== null && next.activeDroid !== previous.activeDroid) this.leave();
    });
  }

  /** Where the screen interface is on the page, or null when not plugged in. */
  get rect(): DOMRect | null {
    return this.currentRect;
  }

  get terminal(): TerminalId | null {
    return this.active;
  }

  enter(terminal: TerminalId): void {
    const used = this.game.dispatch({ type: 'useTerminal', terminal });
    if (!used.ok) {
      this.game.flash(REJECT_MESSAGES[used.reason]);
      return;
    }
    this.active = terminal;
    this.ui = { tab: this.registry[terminal].tabs[0]?.id ?? TRANSFER_TAB };
    this.message = '';
    this.shownHtml = '';
    this.eased = 0;
    this.fromPosition.copy(this.game.camera.position);
    this.fromRotation.copy(this.game.camera.quaternion);
    this.panel.dataset.terminal = terminal;
    this.game.setMode('terminal');
    this.game.controls.releaseLock();
  }

  leave(): void {
    if (this.active === null) return;
    this.active = null;
    this.currentRect = null;
    this.panel.classList.remove('on');
    delete this.panel.dataset.terminal;
    if (this.game.mode === 'terminal') {
      this.game.setMode('walk');
      this.game.controls.requestLock();
    }
  }

  /** Called every frame. Keeps the view on the monitor and the interface over it. */
  update(seconds: number): void {
    const terminal = this.active;
    if (terminal === null) return;
    const { camera, world } = this.game;
    const def = this.registry[terminal];
    const screen = world.screenMesh(terminal);
    screen.updateWorldMatrix(true, false);

    const subject = new THREE.Box3().setFromObject(screen);
    const centre = subject.getCenter(new THREE.Vector3());
    const size = subject.getSize(new THREE.Vector3());
    const outward = new THREE.Vector3(0, 0, 1).transformDirection(screen.matrixWorld);
    const wide = Math.hypot(size.x, size.z);
    const halfFov = THREE.MathUtils.degToRad(camera.fov / 2);
    const distance = Math.max(
      size.y / (2 * Math.tan(halfFov) * FILL_HEIGHT),
      wide / (2 * Math.tan(halfFov) * camera.aspect * FILL_WIDTH),
    );
    const toPosition = centre.clone().addScaledVector(outward, distance);
    const toRotation = new THREE.Quaternion().setFromRotationMatrix(
      new THREE.Matrix4().lookAt(toPosition, centre, new THREE.Vector3(0, 1, 0)),
    );

    this.eased = Math.min(1, this.eased + seconds / EASE_SECONDS);
    const k = this.eased * this.eased * (3 - 2 * this.eased);
    camera.position.lerpVectors(this.fromPosition, toPosition, k);
    camera.quaternion.slerpQuaternions(this.fromRotation, toRotation, k);
    camera.updateMatrixWorld();
    world.aimHeadlamp(camera);

    this.place(screen, camera);
    this.panel.style.opacity = String(Math.max(0, (k - 0.5) * 2));
    this.panel.classList.add('on');
    this.draw(terminal, def);
  }

  /** Put the interface over the monitor: the box around its four corners on the page. */
  private place(screen: THREE.Mesh, camera: THREE.PerspectiveCamera): void {
    const geometry = screen.geometry as THREE.PlaneGeometry;
    const halfWidth = geometry.parameters.width / 2;
    const halfHeight = geometry.parameters.height / 2;
    let left = Infinity;
    let top = Infinity;
    let right = -Infinity;
    let bottom = -Infinity;
    for (const [sx, sy] of [
      [-1, -1],
      [1, -1],
      [1, 1],
      [-1, 1],
    ] as const) {
      const corner = new THREE.Vector3(sx * halfWidth, sy * halfHeight, 0)
        .applyMatrix4(screen.matrixWorld)
        .project(camera);
      const x = ((corner.x + 1) / 2) * window.innerWidth;
      const y = ((1 - corner.y) / 2) * window.innerHeight;
      left = Math.min(left, x);
      right = Math.max(right, x);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y);
    }
    // Grow by a couple of rendered pixels so the chunky 3D screen never peeks out.
    const bleed = this.game.world.look.pixelScale + 1;
    left = Math.floor(left - bleed);
    top = Math.floor(top - bleed);
    right = Math.ceil(right + bleed);
    bottom = Math.ceil(bottom + bleed);
    this.currentRect = new DOMRect(left, top, right - left, bottom - top);
    const style = this.panel.style;
    style.left = `${left}px`;
    style.top = `${top}px`;
    style.width = `${right - left}px`;
    style.height = `${bottom - top}px`;
    // Text scales with the monitor, so the layout holds at any window size.
    style.fontSize = `${Math.max(8, (bottom - top) / 25)}px`;
  }

  private draw(terminal: TerminalId, def: TerminalDef): void {
    const tab = this.ui.tab ?? '';
    const context = {
      state: this.game.state,
      content: this.game.content,
      terminal,
      ui: this.ui,
    };
    const open = def.tabs.find((candidate) => candidate.id === tab);
    const body = open !== undefined ? open.screen(context) : transferScreen(context);
    const allTabs: TerminalDef['tabs'] = [
      ...def.tabs,
      { id: TRANSFER_TAB, label: 'Transfer', screen: transferScreen },
    ];
    const tabs = allTabs
      .map((t) => {
        const attributes = `${sets('tab', t.id)}${t.opens ? ` ${sends(t.opens)}` : ''}`;
        return button(t.label, `tab-${t.id}`, attributes, { on: t.id === tab });
      })
      .join('');
    const html =
      `<div class="term-head"><span class="term-title">${esc(TERMINAL_LABELS[terminal])}</span>` +
      `${button('Disconnect', 'terminal-disconnect', 'data-act="disconnect"')}</div>` +
      `<div class="term-tabs">${tabs}</div>` +
      `<div class="term-body">${body}</div>` +
      `<div class="term-foot" data-testid="terminal-message">${esc(this.message)}</div>`;
    // Safe to set as HTML: every piece is either fixed text from this game's own screens,
    // an id from a fixed list, a number, or text passed through esc(). Saved games cannot
    // put free text here; they are validated down to known ids and numbers on load.
    if (html !== this.shownHtml) {
      this.shownHtml = html;
      this.panel.innerHTML = html;
    }
  }

  private send(command: Command): void {
    const result = this.game.dispatch(command);
    this.message = result.ok ? '' : REJECT_MESSAGES[result.reason];
  }

  private pressed(event: Event): void {
    const target = (event.target as Element | null)?.closest<HTMLElement>(
      '[data-cmd], [data-set], [data-act]',
    );
    if (target === null || target === undefined || this.active === null) return;
    if (target instanceof HTMLButtonElement && target.disabled) return;
    const { cmd, set, act } = target.dataset;
    if (set !== undefined) {
      const split = set.indexOf('=');
      this.ui = { ...this.ui, [set.slice(0, split)]: set.slice(split + 1) };
      this.message = '';
    }
    // The command text was written by this game's own screens a moment ago.
    if (cmd !== undefined) this.send(JSON.parse(cmd) as Command);
    if (act === 'disconnect') this.leave();
  }

  /** Drop-down lists send their command with the chosen value filled in. */
  private changed(event: Event): void {
    const target = event.target;
    if (!(target instanceof HTMLSelectElement) || this.active === null) return;
    const template = target.dataset.change;
    if (template === undefined) return;
    const command = JSON.parse(template) as Record<string, unknown>;
    for (const [key, value] of Object.entries(command)) {
      if (value === '$value') command[key] = target.value === '' ? null : target.value;
    }
    this.send(command as unknown as Command);
  }
}
