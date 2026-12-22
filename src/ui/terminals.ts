import { breakerScreen } from './screens/breaker';
import { feedsScreen, mapScreen, scanScreen, storesScreen } from './screens/bridge';
import type { Screen } from './screens/common';
import { fabricatorScreen } from './screens/fabricator';
import { logScreen } from './screens/log';
import { smelterScreen } from './screens/smelter';
import type { TerminalDef, TerminalRegistry } from './terminalMode';

const single = (label: string, screen: Screen): TerminalDef => ({
  tabs: [{ id: 'main', label, screen }],
});

/** Which screens each terminal in the ship shows. */
export function buildTerminalRegistry(): TerminalRegistry {
  return {
    breakerPanel: single('Breakers', breakerScreen),
    bridgeConsole: {
      tabs: [
        { id: 'map', label: 'Map', screen: mapScreen },
        { id: 'stores', label: 'Stores', screen: storesScreen },
        { id: 'feeds', label: 'Feeds', screen: feedsScreen, opens: { type: 'viewFeeds' } },
        { id: 'scan', label: 'Scan', screen: scanScreen },
      ],
    },
    smelterTerminal: single('Smelter', smelterScreen),
    fabricatorTerminal: single('Fabricator', fabricatorScreen),
    logDroidBay: single('Logs', logScreen),
    logStores: single('Logs', logScreen),
    logLaunchBay: single('Logs', logScreen),
  };
}
