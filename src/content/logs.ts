import type { LogId, TerminalId } from '../sim/ids';

// Tone only. These must not commit to any cause of death.
export const LOGS: Record<LogId, { terminal: TerminalId; title: string; body: string }> = {
  log1: {
    terminal: 'logDroidBay',
    title: 'Maintenance roster, deck C',
    body: [
      'Unit M-1 racked for the long shift. Unit K-1 out on the gantry until further notice.',
      'Whoever keeps leaving the bay door on manual: it is a door, not a suggestion.',
      'Next roster due in six days. — Okafor',
    ].join('\n\n'),
  },
  log2: {
    terminal: 'logStores',
    title: 'Stores note: coupling fuse',
    body: [
      'Second reactor coupling blew its fuse again. We are running the deck off one coupling,',
      'which is why you cannot have the smelter, the bay and the lights at the same time.',
      'Spare fuse is in locker A. Spare power cell in locker B. Fit the fuse at the coupling',
      'in the breaker room, east wall. I keep meaning to. — Ines',
    ].join(' '),
  },
  log3: {
    terminal: 'logStores',
    title: 'Stores note: doors',
    body: [
      'Reminder for the new hands. The door servos only need power to move.',
      'Open what you need, then give the power back. Nobody has to live in the dark',
      'just so a door can stay open. — Ines',
    ].join(' '),
  },
  log4: {
    terminal: 'logLaunchBay',
    title: 'Launch bay, shift handover',
    body: [
      'K-1 came back in with a dead cell and went down by the east wall. Left it where it fell.',
      'Assay has five outcrops marked on the rock. Three are worth cutting. Check the lines',
      'before you waste a hopper on silicate.',
      'Bay is quiet. Everyone else went up to the bridge an hour ago and nobody has come back down.',
    ].join('\n\n'),
  },
};
