import { CONTROLS_HELP } from '../content/labels';
import type { LookMode } from '../input/controls';
import type { Look } from '../render/looks';

/** What the heads-up display shows this frame. */
export interface HudView {
  directive: string;
  droidName: string;
  /** What the droid is holding or hauling. Empty when nothing. */
  carried: string;
  /** The line under the reticle. Null when there is nothing in front. */
  prompt: string | null;
  /** Whether the prompt is something the interact key will do. */
  actionable: boolean;
  /** 0..1 while a cut is under way, otherwise null. */
  cutProgress: number | null;
}

export interface MenuView {
  /** False on first boot, when there is nothing to resume yet. */
  started: boolean;
  droidName: string;
  canSave: boolean;
}

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className: string,
  testId?: string,
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  node.className = className;
  if (testId !== undefined) node.dataset.testid = testId;
  return node;
}

function button(label: string, testId: string, onClick: () => void): HTMLButtonElement {
  const node = el('button', '', testId);
  node.type = 'button';
  node.textContent = label;
  node.addEventListener('click', onClick);
  return node;
}

/**
 * The droid's own display, drawn over the 3D view: directive, prompt, what it carries,
 * and its system menu. It shows what it is told and reports button presses; it holds no
 * game state.
 */
export class Hud {
  readonly element = el('div', 'hud');
  onResume: (() => void) | null = null;
  onWipe: (() => void) | null = null;
  onToggleLook: (() => void) | null = null;

  private readonly directive = el('div', '', 'directive');
  private readonly droidName = el('div', '', 'droid-name');
  private readonly carried = el('div', 'hud-corner hud-carried', 'carried');
  private readonly prompt = el('div', 'hud-prompt', 'prompt');
  private readonly cut = el('div', 'hud-cut', 'cut-progress');
  private readonly cutFill = el('div', 'hud-cut-fill');
  private readonly endCard = el('div', 'hud-end', 'end-card');
  private readonly menu = el('div', 'menu', 'system-menu');
  private readonly menuTitle = el('div', 'menu-title');
  private readonly resume = button('', 'menu-resume', () => this.onResume?.());
  private readonly look = button('', 'menu-look', () => this.onToggleLook?.());
  private readonly controlsList = el('div', 'menu-controls');
  private readonly wipe = button('Wipe memory and reboot', 'menu-wipe', () => this.askWipe());
  private readonly wipeConfirm = button(
    'Confirm wipe. Everything is lost',
    'menu-wipe-confirm',
    () => this.onWipe?.(),
  );
  private readonly wipeCancel = button('Cancel', 'menu-wipe-cancel', () => this.askWipe(false));
  private readonly saveStatus = el('div', 'menu-status', 'save-status');
  private flashUntil = 0;
  private flashText = '';
  private endTimer: number | undefined;

  constructor(look: Look) {
    const scan = el('div', look.scanlines ? 'hud-scan' : 'hud-scan off');
    const directiveBox = el('div', 'hud-corner hud-directive');
    const directiveTag = el('div', 'hud-tag');
    directiveTag.textContent = 'Directive';
    directiveBox.append(directiveTag, this.directive);
    const droidBox = el('div', 'hud-corner hud-droid');
    const droidTag = el('div', 'hud-tag');
    droidTag.textContent = 'Unit';
    droidBox.append(droidTag, this.droidName);
    this.cut.append(this.cutFill);

    const panel = el('div', 'menu-panel');
    const sub = el('div', 'menu-sub');
    sub.textContent = 'System';
    for (const [keys, what] of CONTROLS_HELP) {
      const keyCell = el('b', '');
      keyCell.textContent = keys;
      const whatCell = el('span', '');
      whatCell.textContent = what;
      this.controlsList.append(keyCell, whatCell);
    }
    this.wipe.classList.add('danger');
    this.wipeConfirm.classList.add('danger');
    panel.append(
      this.menuTitle,
      sub,
      this.resume,
      this.look,
      this.controlsList,
      this.wipe,
      this.wipeConfirm,
      this.wipeCancel,
      this.saveStatus,
    );
    this.menu.append(panel);

    this.element.append(
      el('div', 'hud-vignette'),
      scan,
      directiveBox,
      droidBox,
      el('div', 'hud-reticle'),
      this.prompt,
      this.cut,
      this.carried,
      this.endCard,
      this.menu,
    );
    this.askWipe(false);
  }

  update(view: HudView, nowMs: number): void {
    setText(this.directive, view.directive);
    setText(this.droidName, view.droidName);
    setText(this.carried, view.carried);

    const flashing = nowMs < this.flashUntil;
    setText(this.prompt, flashing ? this.flashText : (view.prompt ?? ''));
    this.prompt.classList.toggle('warn', flashing);
    this.prompt.classList.toggle('idle', !flashing && !view.actionable);

    this.cut.classList.toggle('on', view.cutProgress !== null);
    if (view.cutProgress !== null) {
      this.cutFill.style.width = `${Math.round(view.cutProgress * 100)}%`;
    }
  }

  /** Briefly replace the prompt with a message, such as why an action was refused. */
  flash(message: string, nowMs: number, forMs = 1600): void {
    this.flashText = message;
    this.flashUntil = nowMs + forMs;
  }

  /** Hide the walking display while the player is at a terminal. */
  setWalkingDisplay(visible: boolean): void {
    this.element.classList.toggle('hidden', !visible);
  }

  /** Show which way of looking around is in use on the menu's toggle. */
  setLookMode(mode: LookMode): void {
    setText(this.look, mode === 'drag' ? 'Mouse: hold and drag to look' : 'Mouse: captured');
  }

  showMenu(view: MenuView): void {
    setText(this.menuTitle, view.droidName);
    setText(this.resume, view.started ? 'Resume' : 'Engage');
    setText(this.saveStatus, view.canSave ? 'Memory write: nominal' : 'Memory write unavailable');
    this.saveStatus.classList.toggle('warn', !view.canSave);
    this.askWipe(false);
    this.menu.classList.add('on');
  }

  hideMenu(): void {
    this.menu.classList.remove('on');
  }

  showEndCard(text: string, forMs: number): void {
    setText(this.endCard, text);
    this.endCard.classList.add('on');
    window.clearTimeout(this.endTimer);
    this.endTimer = window.setTimeout(() => this.endCard.classList.remove('on'), forMs);
  }

  private askWipe(asking = true): void {
    this.wipe.style.display = asking ? 'none' : '';
    this.wipeConfirm.style.display = asking ? '' : 'none';
    this.wipeCancel.style.display = asking ? '' : 'none';
  }
}

/** Give an element the look's screen colours, for everything drawn inside it. */
export function applyScreenColours(element: HTMLElement, look: Look): void {
  const style = element.style;
  style.setProperty('--text', look.screen.text);
  style.setProperty('--dim', look.screen.dim);
  style.setProperty('--bg', look.screen.background);
  style.setProperty('--warn', look.screen.warn);
  style.setProperty('--ok', look.screen.ok);
}

function setText(node: HTMLElement, text: string): void {
  if (node.textContent !== text) node.textContent = text;
}
