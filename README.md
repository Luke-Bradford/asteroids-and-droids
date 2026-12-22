# Asteroids and Droids

A first-person game played through the eyes of a droid on a dead mining ship. You wake on
emergency power, bring the deck back to life, repair a second droid, mine the asteroid
alongside, and make the part that opens a sealed bulkhead.

This is a prototype: one deck, about 20 to 30 minutes, built to find out whether the idea
is fun. Nothing in it is on a clock, and it is built and tested so that you cannot get
stuck: no door closes behind you and nothing you need can be used up.

## Play it

You need [Node.js](https://nodejs.org) 22 or later.

```
npm install
npm run dev
```

Then open <http://localhost:5173> in a current Chrome or Edge.

## Controls

| Key        | Does                                   |
| ---------- | -------------------------------------- |
| W A S D    | Move                                   |
| Mouse      | Look                                   |
| Arrow keys | Look                                   |
| E          | Use, take, fit. Hold to cut rock       |
| Q          | Put down what you are holding          |
| Esc        | System menu, or unplug from a terminal |

Click **Engage** to start. The line at the top left is the droid's current directive, and
it is the only guidance: there are no tutorial pop-ups. Terminals are screens in the ship;
plug into one with E and use it with the mouse.

Over Remote Desktop, and in some virtual machines, a browser cannot capture the mouse
properly. The game notices and switches to drag: hold the left button and drag to look.
The system menu has a toggle for this. Playing on the machine in front of you is better.

Your progress is saved in the browser as you go. To start again, open the system menu
with Esc and choose **Wipe memory and reboot**.

## Three looks

The game can be drawn three ways. Amber is the default. Add `?look=blueprint` or
`?look=grit` to the address to try the others. Stills of all three are in
[docs/looktest](docs/looktest).

## How it is built

- `src/sim` holds every rule of the game as plain TypeScript with no graphics: a state,
  a command, and a new state. It is tested on its own, including a solver that proves
  the slice can be finished from every checkpoint under every combination of breakers.
- `src/content` is the deck, the circuits, the recipes and the text, as data.
- `src/render`, `src/input`, `src/ui` and `src/app` draw the ship with Three.js, read
  the keyboard and mouse, and show the terminals. They read state and send commands;
  they never change state themselves.

The design and the build plan are in [docs/superpowers](docs/superpowers).

## Checks

```
npm run check      # typecheck, lint, format check, rule tests
npm run e2e        # browser tests, including a full playthrough
npm run build      # production build into dist/
```

The first `npm run e2e` needs the test browser: `npx playwright install chromium`.

## Performance

Measured with `node scripts/measure-fps.mjs` on a development desktop with a dedicated
graphics card, at 1920 by 1080 in the default look, with all four camera feeds live:
60 frames per second walking on the bridge and 60 on the console's feeds screen. That is
the display's refresh rate, so the real ceiling is higher than this shows. It has not been
measured on integrated graphics.

## Known limits

- Keyboard and mouse on a desktop browser only.
- No sound.
- Library versions are held one major release back from the newest (Vite 6, Vitest 3,
  ESLint 9, TypeScript 6) so the project runs on Node 22.11. `npm audit` reports two
  advisories inside Vitest 3, which is a test tool and is not part of the game.
