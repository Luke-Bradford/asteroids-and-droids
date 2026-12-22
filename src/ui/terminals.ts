import { breakerScreen } from './screens/breaker';
import type { Screen } from './screens/common';
import { fabricatorScreen } from './screens/fabricator';
import { logScreen } from './screens/log';
import { smelterScreen } from './screens/smelter';
import type { TerminalDef, TerminalRegistry } from './terminalMode';

const single = (label: string, screen: Screen): TerminalDef => ({
  tabs: [{ id: 'main', label, screen }],
});

const bridgePlaceholder: Screen = () => `<div class="note">Bridge systems starting.</div>`;

/** Which screens each terminal in the ship shows. */
export function buildTerminalRegistry(): TerminalRegistry {
  return {
    breakerPanel: single('Breakers', breakerScreen),
    bridgeConsole: single('Bridge', bridgePlaceholder),
    smelterTerminal: single('Smelter', smelterScreen),
    fabricatorTerminal: single('Fabricator', fabricatorScreen),
    logDroidBay: single('Logs', logScreen),
    logStores: single('Logs', logScreen),
    logLaunchBay: single('Logs', logScreen),
  };
}
