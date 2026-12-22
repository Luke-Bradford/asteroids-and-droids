import type { TerminalId } from '../../sim/ids';
import type { Command, Content, GameState } from '../../sim/types';

/** What a screen is given to draw from. */
export interface ScreenContext {
  state: GameState;
  content: Content;
  terminal: TerminalId;
  /** Which tab is open, which log is open, and similar. Lives only while plugged in. */
  ui: Readonly<Record<string, string>>;
}

/** A screen is drawn as HTML text. It is redrawn only when that text changes. */
export type Screen = (context: ScreenContext) => string;

const ESCAPES: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

/** Make text safe to place inside HTML or an attribute. */
export function esc(text: string | number): string {
  return String(text).replace(/[&<>"']/g, (ch) => ESCAPES[ch] ?? ch);
}

/** Attribute that makes an element send a command when pressed. */
export function sends(command: Command): string {
  return `data-cmd="${esc(JSON.stringify(command))}"`;
}

/** Attribute that makes an element change a view setting when pressed. */
export function sets(key: string, value: string): string {
  return `data-set="${esc(`${key}=${value}`)}"`;
}

/** A bar of `filled` out of `total` blocks. */
export function blocks(filled: number, total: number): string {
  const on = Math.max(0, Math.min(total, Math.round(filled)));
  return `<span class="blocks">${'<i class="on"></i>'.repeat(on)}${'<i></i>'.repeat(total - on)}</span>`;
}

/** A progress bar from 0 to 1. */
export function progress(fraction: number): string {
  const percent = Math.round(Math.max(0, Math.min(1, fraction)) * 100);
  return `<span class="progress"><i style="width:${percent}%"></i></span><b>${percent}%</b>`;
}

export function button(
  label: string,
  testId: string,
  attributes: string,
  options: { disabled?: boolean; on?: boolean } = {},
): string {
  const disabled = options.disabled === true ? ' disabled' : '';
  const cls = options.on === true ? ' class="on"' : '';
  return `<button type="button" data-testid="${esc(testId)}" ${attributes}${cls}${disabled}>${esc(label)}</button>`;
}
