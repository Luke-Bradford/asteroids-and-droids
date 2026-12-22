# Slice 1 First Playable Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A browser game in which the player, as a droid, restores power on one deck of a dead mining ship, takes the bridge, repairs a second droid, mines an asteroid, makes a part and opens a sealed bulkhead.

**Architecture:** Game rules are a pure TypeScript module (`src/sim`) that turns a state and a command into a new state. Content (`src/content`) is typed data. Three.js rendering, input, and terminal screens read state and dispatch commands; they never change state. A debug hook lets browser tests drive the same commands a player would.

**Tech Stack:** TypeScript, Three.js, Vite, Vitest, ESLint, Prettier, Playwright, npm.

**Spec:** `docs/superpowers/specs/2026-12-22-slice-1-first-playable-design.md`

## Global Constraints

- Nothing drains, counts down or expires. No reachable state may make the slice unfinishable.
- `src/sim` and `src/content` import nothing from `three`, `src/render`, `src/ui`, `src/input` or `src/app`, and use no browser globals.
- Render, input and UI change state only through `applyCommand` and `advance`.
- Identifiers are defined once in `src/sim/ids.ts` and imported everywhere. No string literals for ids outside that file and content data.
- Client only. No network calls at runtime. A saved game is the only untrusted input and is validated on load.
- Desktop Chrome or Edge, keyboard and mouse.
- Workflow is prototype mode: commit to `main`, push after each task, no pull requests. Before each commit run `npm run check`.
- Verify library behaviour against the installed version's types or by running it, not from memory.
- Installed Node is 22.11.0. The newest Vite, Vitest and ESLint need 22.12 or later, so versions are pinned to the newest that run here: `three@0.188.0`, `@types/three@0.188.0`, `vite@^6.4.6`, `vitest@^3.2.7`, `typescript@^6.0.3`, `eslint@^9.39.5`, `@eslint/js@^9.39.5`, `typescript-eslint@^8.77.0`, `prettier@^3.10.3`, `@playwright/test@^1.66.1`.
- Spec numbers: supply 3 units, 5 after the coupling fuse. Circuit costs: lighting 1, doors 1, network 1, bridge 2, launchBay 2, smelter 2, fabricator 2. Hopper holds 3. Five deposits: three iron, two silicate. Smelter: one ore to one plate. Fabricator: three plates to one servo. At most four feeds live.

## Review Focus

Conditions the spec implies but does not state, most likely first. Each has a test in the task named.

1. **Tab hidden, then shown** (a frame of many seconds): the droid must not pass through a wall. Task 6, `resolveMove` sub-step test.
2. **Interact pressed repeatedly or twice in one frame**: fitting the fuse, repairing the droid, or fitting the servo twice must not consume a second item or corrupt state. Task 3 and Task 4, `alreadyDone` tests.
3. **Window loses focus or pointer lock while keys are held**: the droid must stop, and the system menu must appear. Task 7, `Controls.clear` test.
4. **Browser storage unavailable or full**: play continues without saving and the system menu says so. Task 5, `safeStorage` test.
5. **Window resized while at a terminal**: the screen overlay stays on the monitor. Task 11, browser test.

---

## File Structure

```
index.html
package.json  tsconfig.json  vite.config.ts  eslint.config.js
.prettierrc.json  .prettierignore  .gitignore  .gitattributes  playwright.config.ts
src/
  main.ts                      entry: WebGL check, read URL options, start Game or look-test scene
  sim/
    ids.ts                     every id list and its union type
    types.ts                   Cell, Vec2, GameState, Command, Result, RejectReason, Content
    state.ts                   createInitialState
    power.ts                   supply, load, isPowered
    nav.ts                     walkable, findPath, cellOf, within reach
    step.ts                    applyCommand, advance
    rules/world.ts             move, toggleBreaker, openDoor, useTerminal, readLog
    rules/items.ts             openContainer, take, drop, installFuse, repairDroid, transfer, setFeed
    rules/mining.ts            runScan, toggleTag, cut, dumpHopper, startSmelter, loadPlate, startFabricator, fitServo
    objectives.ts              currentDirective
    save.ts                    serialize, parseSave
    testkit.ts                 Runner, solve, CHECKPOINTS (test support only)
  content/
    index.ts                   exports CONTENT: Content
    deck.ts  circuits.ts  droidKinds.ts  deposits.ts  recipes.ts  logs.ts  directives.ts
  input/
    collision.ts               resolveMove (pure)
    controls.ts                keyboard, mouse look, pointer lock
  render/
    looks.ts                   three Look presets
    kit.ts                     meshes for kit pieces and props
    world.ts                   scene from content; sync to state
    feeds.ts                   feed wall render targets
    looktest.ts                corridor-and-terminal scene for the look test
  ui/
    hud.ts                     droid heads-up display and system menu
    terminalMode.ts            view turn, cursor, overlay placement
    screens/breaker.ts  bridge.ts  smelter.ts  fabricator.ts  log.ts  transfer.ts
    ui.css
  app/
    game.ts                    main loop, wiring
    interact.ts                pickInteraction (pure)
    storage.ts                 safeStorage, autosave
    debug.ts                   window.__aad hook
e2e/
  looktest.spec.ts  slice.spec.ts
docs/looktest/                 committed look-test screenshots
```

Tests sit beside the file they test as `*.test.ts`.

---

### Task 1: Project, ids and content

**Files:**
- Create: all root config files, `index.html`, `src/main.ts` (placeholder that mounts an empty canvas), `src/sim/ids.ts`, `src/sim/types.ts`, `src/sim/nav.ts`, everything under `src/content/`
- Test: `src/content/content.test.ts`

**Interfaces:**
- Produces, in `src/sim/ids.ts`, each as a `const` array with a derived union type (`ROOM_IDS`/`RoomId` and so on):
  - `ROOM_IDS`: `droidBay corridor breakerRoom stores bridge launchBay forge gantry asteroid beyond`
  - `DOOR_IDS`: `droidBayDoor breakerDoor storesDoor bridgeDoor launchBayDoor forgeDoor airlock bulkhead`
  - `CIRCUIT_IDS`: `lighting doors network bridge launchBay smelter fabricator`
  - `DROID_IDS`: `maint1 miner1`; `DROID_KINDS`: `maintenance mining`
  - `ITEM_KINDS`: `fuse powerCell plate servo`; `ORE_KINDS`: `ironOre slag`
  - `TERMINAL_IDS`: `breakerPanel bridgeConsole smelterTerminal fabricatorTerminal logDroidBay logStores logLaunchBay`
  - `CAMERA_IDS`: `camCorridor camStores camLaunchBay camForge camBridge camDroidMaint1 camDroidMiner1`
  - `DEPOSIT_IDS`: `dep1 dep2 dep3 dep4 dep5`; `CONTAINER_IDS`: `lockerA lockerB`; `LOG_IDS`: `log1 log2 log3 log4`
  - `TRAY_IDS`: `smelterTray fabricatorTray`
  - `DIRECTIVE_IDS`: `findBreakers powerBridge accessBridge checkFeeds repairMiner transfer scan mine make fitServo complete`
- Produces, in `src/sim/types.ts`:
  - `Cell {x: number; z: number}` (integers), `Vec2 {x: number; z: number}` (cell units; a cell's centre is `x + 0.5, z + 0.5`)
  - `CellKind = 'wall' | 'floor' | 'outside' | 'void'`
  - `DoorPower = 'none' | 'doors' | 'launchBay' | 'servo'`
  - `Capabilities {hands: boolean; outside: boolean; cutter: boolean}`
  - `Content` with: `deck {width; height; cells: CellKind[][]; rooms: Record<RoomId, {x0; z0; x1; z1}>; doors: Record<DoorId, {cell: Cell; power: DoorPower; initial: 'open' | 'closed'}>; terminals: Record<TerminalId, {cell: Cell; facing: number; circuit: CircuitId | null}>; containers: Record<ContainerId, {cell: Cell; holds: Partial<Record<ItemKind, number>>}>; cameras: Record<CameraId, {cell: Cell; facing: number} | {droid: DroidId}>; fixtures: {coupling: Cell; smelterIntake: Cell; smelterTray: Cell; fabricatorTray: Cell; bulkheadMount: Cell; feedWall: Cell}; droidStarts: Record<DroidId, {cell: Cell; facing: number; kind: DroidKind; functional: boolean}>}`, `circuits: Record<CircuitId, {cost: number; label: string}>`, `supply: {emergency: number; repaired: number}`, `droidKinds: Record<DroidKind, Capabilities>`, `deposits: Record<DepositId, {cell: Cell; yields: OreKind; units: number; spectrum: {Fe: number; Si: number; Mg: number; Ni: number}}>`, `recipes: {smeltSeconds: number; fabricatePlates: number; fabricateSeconds: number}`, `hopperCapacity: number`, `reach: number`, `logs: Record<LogId, {terminal: TerminalId; title: string; body: string}>`, `directives: Record<DirectiveId, string>`
- Produces, in `src/sim/nav.ts`: `cellOf(pos: Vec2): Cell`, `centre(cell: Cell): Vec2`, `cellKind(content: Content, cell: Cell): CellKind`, `roomAt(content: Content, cell: Cell): RoomId | null`
- Produces, in `src/content/index.ts`: `CONTENT: Content`
- Produces npm scripts: `dev`, `build`, `typecheck`, `lint`, `format`, `format:check`, `test`, `e2e`, `check` (typecheck, lint, format:check, test in that order)

**Content values the spec pins:**
- `supply {emergency: 3, repaired: 5}`; circuit costs as in Global Constraints; `hopperCapacity 3`; `recipes {smeltSeconds: 3, fabricatePlates: 3, fabricateSeconds: 5}`; `reach 1.6`
- `droidKinds`: maintenance `{hands: true, outside: false, cutter: false}`; mining `{hands: false, outside: true, cutter: true}`
- Doors: `droidBayDoor` and `breakerDoor` are `power 'none', initial 'open'`. `storesDoor bridgeDoor launchBayDoor forgeDoor` are `'doors', 'closed'`. `airlock` is `'launchBay', 'closed'`. `bulkhead` is `'servo', 'closed'`.
- Terminals: `breakerPanel` and the three log terminals have `circuit: null` (always live). `bridgeConsole` uses `bridge`, `smelterTerminal` uses `smelter`, `fabricatorTerminal` uses `fabricator`.
- Containers: `lockerA` holds one `fuse`; `lockerB` holds one `powerCell`. Both in `stores`.
- `droidStarts`: `maint1` in `droidBay`, maintenance, functional. `miner1` in `launchBay`, mining, not functional.
- Deposits: `dep1 dep3 dep4` yield `ironOre`, 3 units, `Fe` 0.6 or more and `Si` 0.2 or less. `dep2 dep5` yield `slag`, 3 units, `Si` 0.6 or more and `Fe` 0.2 or less. All on `asteroid` cells.
- Logs: `log1` on `logDroidBay`, `log2` and `log3` on `logStores`, `log4` on `logLaunchBay`. `log2` mentions a blown coupling fuse and spares in the lockers. None states a cause of death.
- Directive copy:
  - `findBreakers`: "Emergency power only. Locate breaker room."
  - `powerBridge`: "Route power to bridge console."
  - `accessBridge`: "Access bridge console."
  - `checkFeeds`: "Bring network online. Review camera feeds."
  - `repairMiner`: "Mining unit down in launch bay. Fit power cell from stores."
  - `transfer`: "Transfer to mining unit from any live terminal."
  - `scan`: "Scan asteroid from bridge. Tag iron deposits."
  - `mine`: "Cut tagged deposits. Deliver ore to smelter intake."
  - `make`: "Smelt plate. Fabricate bulkhead servo."
  - `fitServo`: "Fit servo to sealed bulkhead."
  - `complete`: "Bulkhead open. End of slice. Deck is yours."

**Deck layout:** the implementer draws it, as an ASCII map in `deck.ts` (`#` wall, `.` floor, `~` outside, space void, `D` door cell) parsed into `cells`. Roughly 24 by 18 cells. `corridor` is a spine with the other rooms off it; `gantry` joins `airlock` to `asteroid`; `beyond` is two or three floor cells behind `bulkhead`.

- [ ] **Step 1: Scaffold.** Create the config files and scripts. `tsconfig.json` uses `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`. `eslint.config.js` applies `typescript-eslint` strict rules and, for `src/sim/**` and `src/content/**`, `no-restricted-imports` (patterns `three`, `**/render/**`, `**/ui/**`, `**/input/**`, `**/app/**`) and `no-restricted-globals` (`window`, `document`, `localStorage`, `navigator`). `.gitattributes` is `* text=auto eol=lf`. `.gitignore` covers `node_modules`, `dist`, `test-results`, `playwright-report`.
- [ ] **Step 2: Install.** `npm install` the pinned versions, then `npx playwright install chromium`. Expected: no engine warnings.
- [ ] **Step 3: Write `ids.ts`, `types.ts`, `nav.ts`.**
- [ ] **Step 4: Write the failing content tests** in `src/content/content.test.ts`:
  - `circuit costs match the spec`: lighting 1, doors 1, network 1, bridge 2, launchBay 2, smelter 2, fabricator 2; supply 3 and 5.
  - `every placed thing stands on or beside a walkable cell`: each terminal, container, fixture and deposit has a `floor` or `outside` cell within `reach` of its cell centre.
  - `every door cell is a door`: each door's cell parses from `D`, and has walkable cells on two opposite sides.
  - `every room rectangle contains at least one walkable cell`, and each droid start is inside its stated room.
  - `deposits`: exactly three yield `ironOre` and two yield `slag`; spectra meet the thresholds above; all are in `asteroid`.
  - `lockers hold one fuse and one power cell`.
  - `every directive and log has non-empty copy`.
- [ ] **Step 5: Run.** `npm test`. Expected: FAIL, `CONTENT` not defined.
- [ ] **Step 6: Write the content files.**
- [ ] **Step 7: Run.** `npm run check`. Expected: PASS.
- [ ] **Step 8: Commit and push.** `git add -A && git commit -m "Add project scaffold, typed ids and deck content" && git push`

---

### Task 2: Rules core — state, power, doors, movement

**Files:**
- Create: `src/sim/state.ts`, `src/sim/power.ts`, `src/sim/step.ts`, `src/sim/rules/world.ts`; extend `src/sim/types.ts`, `src/sim/nav.ts`
- Test: `src/sim/power.test.ts`, `src/sim/world.test.ts`

**Interfaces:**
- Consumes: Task 1 ids, `Content`, `CONTENT`, `cellOf`, `centre`, `cellKind`.
- Produces, in `types.ts`:
  - `DroidState {kind: DroidKind; pos: Vec2; facing: number; functional: boolean; hand: ItemKind | null; hopper: Record<OreKind, number>}`
  - `GameState {version: 1; activeDroid: DroidId; droids: Record<DroidId, DroidState>; couplingRepaired: boolean; breakers: Record<CircuitId, boolean>; doors: Record<DoorId, 'open' | 'closed'>; containers: Record<ContainerId, Partial<Record<ItemKind, number>>>; seenContainers: ContainerId[]; floorItems: {kind: ItemKind; pos: Vec2}[]; trays: Record<TrayId, Partial<Record<ItemKind, number>>>; feedSlots: (CameraId | null)[]; scan: {done: boolean; tagged: DepositId[]}; deposits: Record<DepositId, number>; smelter: {ore: number; running: boolean; progress: number}; fabricator: {plates: number; running: boolean; progress: number}; logsRead: LogId[]; progress: {breakerUsed: boolean; bridgeAccessed: boolean; launchCamViewed: boolean; transferred: boolean; ironDelivered: number; servoMade: boolean}}`
  - `Command` union, all acting for the active droid: `move {pos: Vec2; facing: number}`, `toggleBreaker {circuit}`, `openDoor {door}`, `useTerminal {terminal}`, `readLog {log}`, `openContainer {container}`, `take {from: {container: ContainerId; item: ItemKind} | {tray: TrayId} | {floorIndex: number}}`, `drop`, `installFuse`, `repairDroid {droid}`, `transfer {terminal; to: DroidId}`, `setFeed {slot: number; camera: CameraId | null}`, `runScan`, `toggleTag {deposit}`, `cut {deposit}`, `dumpHopper`, `startSmelter`, `loadPlate`, `startFabricator`, `fitServo`. Each has a `type` field equal to its name.
  - `RejectReason = 'outOfReach' | 'noPower' | 'insufficientSupply' | 'blocked' | 'notOutsideRated' | 'noHands' | 'noCutter' | 'handFull' | 'handEmpty' | 'wrongItem' | 'notFunctional' | 'networkOffline' | 'hopperFull' | 'hopperEmpty' | 'depleted' | 'nothingToDo' | 'alreadyDone' | 'invalid'`
  - `Result = {ok: true; state: GameState} | {ok: false; reason: RejectReason}`
- Produces: `createInitialState(content: Content): GameState`; `supply(state, content): number`; `load(state, content): number`; `terminalLive(state, content, terminal: TerminalId): boolean`; `applyCommand(state: GameState, command: Command, content: Content): Result` (never mutates its input); `advance(state: GameState, seconds: number, content: Content): GameState`
- Produces, in `nav.ts`: `walkable(state, content, droid: DroidId, cell: Cell): boolean` (wall and void never; a door cell only when open; `outside` only for a kind with `outside`); `findPath(state, content, droid: DroidId, to: Cell): Cell[] | null` (four-way breadth-first); `inReach(state, content, droid: DroidId, cell: Cell): boolean`

**Rules this task pins:**
- All breakers start off. `toggleBreaker` requires reach of `breakerPanel`; turning on is rejected with `insufficientSupply` when `load + cost > supply`; turning off always succeeds. Sets `progress.breakerUsed`.
- `openDoor` requires reach of the door cell and the door's power source: `none` always, `doors` and `launchBay` need that breaker on (else `noPower`), `servo` is always rejected with `noPower` here. An open door never closes; `openDoor` on an open door is `alreadyDone`.
- `move` is rejected with `blocked` or `notOutsideRated` when the target cell is not walkable for the active droid; otherwise sets `pos` and `facing`.
- `useTerminal` requires reach and `terminalLive`; on `bridgeConsole` it sets `progress.bridgeAccessed`. `readLog` requires reach of the log's terminal and appends to `logsRead` once.
- Any command type this task does not handle returns `{ok: false, reason: 'invalid'}` until a later task adds it.

- [ ] **Step 1: Write the failing tests.**
  - `power.test.ts`: `starts with supply 3 and load 0`; `doors plus bridge fills the budget, a third circuit is refused` (expect `insufficientSupply`, state unchanged); `a breaker can always be turned off`; `supply is 5 once couplingRepaired is true`; `breaker panel and log terminals are live with every breaker off; bridge console is live only with bridge on`.
  - `world.test.ts`: `a path exists from maint1's start to the breaker panel with every breaker off`; `no path to the bridge console until bridgeDoor is opened`; `openDoor on a doors-powered door is noPower with the doors breaker off and succeeds with it on`; `an opened door stays open and walkable after the doors breaker is turned off`; `move into a wall is blocked`; `maint1 moving onto an outside cell is notOutsideRated`; `toggleBreaker out of reach is outOfReach`; `applyCommand does not mutate the state it is given` (deep-freeze the input); `readLog twice records the log once`.
- [ ] **Step 2: Run.** `npm test`. Expected: FAIL, functions not defined.
- [ ] **Step 3: Implement** `state.ts`, `power.ts`, the additions to `nav.ts`, `rules/world.ts`, and `step.ts` as a dispatcher on `command.type`. `advance` returns the state unchanged for now.
- [ ] **Step 4: Run.** `npm run check`. Expected: PASS.
- [ ] **Step 5: Commit and push.** `git commit -am "Add rules core: power budget, doors, movement"` (after `git add -A`), then `git push`.

---

### Task 3: Rules — items, repair, droid transfer, feeds

**Files:**
- Create: `src/sim/rules/items.ts`; modify `src/sim/step.ts`
- Test: `src/sim/items.test.ts`

**Interfaces:**
- Consumes: Task 2 `applyCommand`, `inReach`, `terminalLive`, `GameState`.
- Produces: handling for `openContainer`, `take`, `drop`, `installFuse`, `repairDroid`, `transfer`, `setFeed`.

**Rules this task pins:**
- `openContainer` requires reach; adds to `seenContainers` once.
- `take` requires `hands` (else `noHands`), an empty hand (else `handFull`), reach of the source, and the item present (else `nothingToDo`). `drop` puts the held item in `floorItems` at the droid's position; `handEmpty` otherwise.
- `installFuse` requires reach of `fixtures.coupling` and a `fuse` in hand (`wrongItem` for another item, `handEmpty` for none). Sets `couplingRepaired`, empties the hand. When already repaired: `alreadyDone`, hand untouched.
- `repairDroid` requires reach of the target droid's cell and a `powerCell` in hand. Sets `functional`, empties the hand. When already functional: `alreadyDone`, hand untouched.
- `transfer` requires reach of the terminal, `terminalLive`, the `network` breaker on (else `networkOffline`), and a functional target (else `notFunctional`). Sets `activeDroid` and `progress.transferred`. Transfer to the active droid is `alreadyDone`.
- `setFeed` requires reach of `bridgeConsole`, it live, and `network` on. Slot must be 0 to 3 (else `invalid`). Setting any slot to `camLaunchBay` sets `progress.launchCamViewed`.
- A non-functional droid is never the active droid and blocks no cell.

- [ ] **Step 1: Write the failing tests** in `items.test.ts`. Use a local helper that applies a list of commands and fails on the first rejection.
  - `maintenance droid takes the fuse from lockerA and fits it; supply becomes 5`
  - `fitting the fuse twice is alreadyDone and does not consume a second item` (spawn a second fuse on the floor, pick it up, try again; hand still holds `fuse`)
  - `repairing miner1 with the power cell makes it functional; repeating is alreadyDone and keeps the item`
  - `installFuse holding a power cell is wrongItem`
  - `take with a full hand is handFull`; `drop then take from the floor returns the item`
  - `mining droid cannot take: noHands` (make `miner1` functional and active by building the state directly)
  - `transfer needs network: networkOffline with it off, succeeds from breakerPanel with it on, and the old body keeps its position`
  - `transfer to a broken droid is notFunctional`
  - `setFeed needs bridge and network; setting camLaunchBay marks launchCamViewed; slot 4 is invalid`
- [ ] **Step 2: Run.** `npm test`. Expected: FAIL with `invalid` rejections.
- [ ] **Step 3: Implement** `rules/items.ts` and register it in `step.ts`.
- [ ] **Step 4: Run.** `npm run check`. Expected: PASS.
- [ ] **Step 5: Commit and push.** Message: `Add rules for items, repair, droid transfer and feeds`.

---

### Task 4: Rules — scan, mining, making, bulkhead, directives, and the no-dead-end proof

**Files:**
- Create: `src/sim/rules/mining.ts`, `src/sim/objectives.ts`, `src/sim/testkit.ts`; modify `src/sim/step.ts`
- Test: `src/sim/mining.test.ts`, `src/sim/objectives.test.ts`, `src/sim/slice.test.ts`

**Interfaces:**
- Consumes: Tasks 2 and 3.
- Produces: handling for `runScan`, `toggleTag`, `cut`, `dumpHopper`, `startSmelter`, `loadPlate`, `startFabricator`, `fitServo`; a working `advance`; `currentDirective(state: GameState): DirectiveId`.
- Produces, in `testkit.ts`:
  - `CHECKPOINTS = ['wake', 'power', 'bridge', 'secondDroid', 'mine', 'make', 'door'] as const`
  - `solve(state: GameState, content: Content, options?: {stopAt?: DirectiveId; maxCommands?: number; fitFuse?: boolean}): {state: GameState; commands: number}`. With `fitFuse` (default false) it first fetches and fits the coupling fuse as soon as `storesDoor` can be opened. It reads `currentDirective`, issues only `Command`s for the active droid, walks with `findPath` one cell per `move`, sets breakers as needed (turning others off to make room), calls `advance` to let machines run, and throws if any command it expected to succeed is rejected or `maxCommands` (default 5000) is exceeded.
  - `checkpointState(content: Content, checkpoint: (typeof CHECKPOINTS)[number]): GameState`, built by `solve` with `stopAt` set to the directive that follows that step (`wake` is the initial state; `door` is `complete`).

**Rules this task pins:**
- `runScan` and `toggleTag` require reach of `bridgeConsole` and it live. `toggleTag` before a scan is `nothingToDo`.
- `cut` requires `cutter` (else `noCutter`), reach of the deposit, units remaining (else `depleted`), and hopper space (else `hopperFull`). Moves one unit of the deposit's `yields` into the hopper. Tagging is not required.
- `dumpHopper` requires reach of `fixtures.smelterIntake` and a non-empty hopper (else `hopperEmpty`). Iron goes to `smelter.ore` and adds to `progress.ironDelivered`; slag is discarded. Needs no power.
- `startSmelter` requires reach of `smelterTerminal`, it live, and `smelter.ore > 0` (else `nothingToDo`). `advance` moves one ore to one `plate` in `smelterTray` every `smeltSeconds` while the `smelter` breaker is on; it pauses, keeping progress, while off; it stops when ore runs out.
- `loadPlate` requires reach of `fixtures.fabricatorTray` and a `plate` in hand. Increments `fabricator.plates`. Needs no power.
- `startFabricator` requires reach of `fabricatorTerminal`, it live, and `fabricator.plates >= fabricatePlates`. After `fabricateSeconds` powered, consumes the plates, puts one `servo` in `fabricatorTray`, sets `progress.servoMade`.
- `fitServo` requires reach of `fixtures.bulkheadMount` and a `servo` in hand. Opens `bulkhead`, empties the hand. When already open: `alreadyDone`, hand untouched.
- `currentDirective`, first match wins: `findBreakers` if `!progress.breakerUsed`; `powerBridge` if `!breakers.bridge && !progress.bridgeAccessed`; `accessBridge` if `!progress.bridgeAccessed`; `checkFeeds` if `!progress.launchCamViewed && !miner1.functional`; `repairMiner` if `!miner1.functional`; `transfer` if `!progress.transferred`; `scan` if `!scan.done`; `mine` if `progress.ironDelivered < 3 && !progress.servoMade`; `make` if `!progress.servoMade`; `fitServo` if `bulkhead` is closed; otherwise `complete`.

- [ ] **Step 1: Write the failing tests.**
  - `mining.test.ts`: `cut on an iron deposit fills the hopper to 3 then is hopperFull`; `cut on a silicate deposit yields slag`; `a deposit is depleted after 3 cuts`; `maintenance droid cannot cut: noCutter`; `dumping 2 iron and 1 slag gives smelter.ore 2 and ironDelivered 2`; `smelter makes one plate per 3 powered seconds and none while its breaker is off, resuming where it paused`; `fabricator needs 3 plates and 5 powered seconds`; `fitServo opens the bulkhead; repeating is alreadyDone and keeps a second servo in hand`; `toggleTag before runScan is nothingToDo`.
  - `objectives.test.ts`: one test per directive, each building the smallest state that should produce it, plus `the directive for a fresh state is findBreakers`.
  - `slice.test.ts`:
    - `the slice can be finished from a fresh start using only commands`: `solve(createInitialState(CONTENT), CONTENT)` ends with `currentDirective` equal to `complete` and `doors.bulkhead` equal to `open`.
    - `the slice can be finished with supply left at 3`: the same run ends with `couplingRepaired` false.
    - `the slice can be finished with the fuse fitted`: `solve` with `fitFuse: true` ends `complete` with `couplingRepaired` true.
    - `the breaker panel is reachable by every functional droid at every checkpoint`.
    - `from every checkpoint, under every breaker combination the supply allows, the slice can still be finished`: for each checkpoint and each subset of `CIRCUIT_IDS` with total cost within supply, set the breakers directly on a copy of the state, then `solve`.
    - `awkward states can still be finished`: `miner1` active on the asteroid with a hopper of 3 slag and `launchBay` and `network` off; `maint1` holding a plate with `miner1` active and `network` off; all three iron deposits partly cut and one plate on the floor of `corridor`.
- [ ] **Step 2: Run.** `npm test`. Expected: FAIL.
- [ ] **Step 3: Implement** `rules/mining.ts`, `advance` in `step.ts`, `objectives.ts`, then `testkit.ts`.
- [ ] **Step 4: Run.** `npm run check`. Expected: PASS. If an awkward-state test fails, the fault is in the rules, not the test: fix the rule so the state is finishable.
- [ ] **Step 5: Commit and push.** Message: `Add mining, making and directive rules with no-dead-end tests`.

---

### Task 5: Saving

**Files:**
- Create: `src/sim/save.ts`, `src/app/storage.ts`
- Test: `src/sim/save.test.ts`, `src/app/storage.test.ts`

**Interfaces:**
- Consumes: `GameState`, `Content`, `checkpointState`, `CHECKPOINTS`, `supply`, `load`.
- Produces: `serialize(state: GameState): string`; `parseSave(text: string, content: Content): GameState | null`
- Produces, in `storage.ts`: `SAVE_KEY = 'aad.save.v1'`; `interface SaveStore {load(): string | null; save(text: string): boolean; clear(): void; readonly available: boolean}`; `safeStorage(storage: Storage | undefined): SaveStore` (every method catches; `save` returns false on failure; `available` is false when a probe write fails)

**Rules this task pins:** `parseSave` returns null unless: the text is JSON; `version` is 1; every record has exactly the keys of its id list; every id-valued field is a known id; every number is finite and non-negative; hopper totals are within `hopperCapacity`; `feedSlots` has length 4; `activeDroid` is functional; each droid stands on a cell walkable for it; and `load <= supply`.

- [ ] **Step 1: Write the failing tests.**
  - `save.test.ts`: `a save round-trips at each of the seven checkpoints` (deep equality); and one test each returning null for: `not JSON`, `truncated JSON`, `version 2`, `an unknown circuit key`, `a missing droid`, `a hopper of 4`, `NaN position`, `a droid inside a wall`, `maint1 on an outside cell`, `breakers on beyond supply`, `activeDroid not functional`.
  - `storage.test.ts`: `a store whose setItem throws reports available false, save returns false, load returns null, and nothing throws`; `an undefined storage behaves the same`; `a working store round-trips under SAVE_KEY`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** both files. The validator is hand-written from the id lists; no schema library.
- [ ] **Step 4: Run.** `npm run check`. Expected: PASS.
- [ ] **Step 5: Commit and push.** Message: `Add save format with validation and safe storage`.

---

### Task 6: Rendering foundation and the look test

**Files:**
- Create: `src/render/looks.ts`, `src/render/kit.ts`, `src/render/world.ts`, `src/render/looktest.ts`, `src/input/collision.ts`, `e2e/looktest.spec.ts`, `playwright.config.ts`; modify `src/main.ts`
- Test: `src/input/collision.test.ts`, `e2e/looktest.spec.ts`

**Interfaces:**
- Consumes: `Content`, `GameState`, `walkable`.
- Produces:
  - `LOOK_IDS = ['amber', 'blueprint', 'grit'] as const`; `Look {id; pixelScale: number; palette: {...}; shading: 'flat' | 'unlit'; outlines: boolean; fog: {colour: number; density: number}; screenTint: string; scanlines: boolean}`; `getLook(id: LookId): Look`; `DEFAULT_LOOK: LookId`
  - `CELL_METRES = 2`, `CEILING_METRES = 3`, `EYE_METRES = 1.5` in `kit.ts`; `buildPiece(kind: PieceKind, look: Look): THREE.Object3D`
  - `class World {constructor(content: Content, look: Look); readonly scene: THREE.Scene; sync(state: GameState): void; screenMesh(terminal: TerminalId): THREE.Mesh; setEye(camera: THREE.PerspectiveCamera, pos: Vec2, yaw: number, pitch: number): void}`
  - `createRenderer(canvas: HTMLCanvasElement, look: Look): THREE.WebGLRenderer` (internal resolution is the window size divided by `pixelScale`, scaled up with nearest-neighbour)
  - `DROID_RADIUS = 0.3`; `resolveMove(state: GameState, content: Content, droid: DroidId, from: Vec2, delta: Vec2): Vec2` (pure; splits `delta` into sub-steps no longer than 0.2 cells; slides along walls)
  - URL options read in `main.ts`: `?look=<LookId>`, `?scene=looktest`, `?debug=1`

**The three looks** (provisional direction from the spec, three distinct takes):
- `amber`: flat-shaded, `pixelScale` 3, near-black hull with amber and red emergency accents, heavy fog, amber monitor text with scanlines.
- `blueprint`: unlit flat colour with dark edge outlines, `pixelScale` 1, cool blue-grey palette, light fog, cyan monitor text, no scanlines.
- `grit`: flat-shaded, `pixelScale` 4, desaturated green-grey with rust, medium fog, green monitor text with scanlines.

- [ ] **Step 1: Write the failing collision tests** in `collision.test.ts`: `moving along open floor arrives exactly`; `moving into a wall stops DROID_RADIUS short of it`; `moving diagonally into a wall slides along it`; `a single 50-cell move toward a wall does not pass through it` (Review Focus 1); `a closed door blocks and the same door open does not`; `maint1 is stopped at the edge of outside cells; miner1 is not`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `collision.ts`. Run `npm test`. Expected: PASS.
- [ ] **Step 4: Implement** `looks.ts`, `kit.ts` (pieces from Three.js primitives: floor, ceiling, wall, door frame and leaf, terminal with a screen quad, locker, breaker cabinet, droid body, smelter, fabricator, coupling, gantry deck, rock, deposit, feed monitor), `world.ts`, and `looktest.ts` (a six-cell corridor with one terminal, one door and one droid body, camera at eye height looking down it).
- [ ] **Step 5: Write `e2e/looktest.spec.ts`.** For each `LookId`: open `/?scene=looktest&look=<id>` at 1280 by 720, wait for `window.__aadReady === true`, fail on any console error or page error, save `docs/looktest/<id>.png`. `playwright.config.ts` starts `npm run dev` as its web server and uses Chromium with `--use-angle=swiftshader`.
- [ ] **Step 6: Run.** `npm run e2e -- looktest`. Expected: three PNG files, no errors.
- [ ] **Step 7: Look at the three screenshots yourself.** Each must show a readable corridor, the terminal's screen, and a clearly different mood from the others. Fix and re-run until they do.
- [ ] **Step 8: Run** `npm run check`. Expected: PASS.
- [ ] **Step 9: Commit and push.** Message: `Add renderer, kit, three looks and look-test screenshots`.
- [ ] **Step 10: Show the owner the three screenshots and recommend one.** Carry on with `DEFAULT_LOOK` set to the recommendation; do not wait for an answer.

---

### Task 7: Playable loop — walking, interacting, heads-up display, saving

**Files:**
- Create: `src/input/controls.ts`, `src/app/interact.ts`, `src/app/game.ts`, `src/app/debug.ts`, `src/ui/hud.ts`, `src/ui/ui.css`; modify `src/main.ts`, `index.html`
- Test: `src/app/interact.test.ts`, `src/input/controls.test.ts`

**Interfaces:**
- Consumes: everything from Tasks 1 to 6.
- Produces:
  - `class Controls {constructor(target: HTMLElement); yaw: number; pitch: number; moveIntent(): Vec2; onInteract: (() => void) | null; onLockLost: (() => void) | null; requestLock(): void; clear(): void; dispose(): void}`. Keys: W A S D move, mouse looks, E interacts, Escape opens the system menu. `clear` zeroes held keys; it is called on window `blur`, on pointer-lock loss, and on every mode change.
  - `Interaction {prompt: string; command?: Command; terminal?: TerminalId}`; `pickInteraction(state: GameState, content: Content, yaw: number): Interaction | null` (pure). It considers only things within `reach` and within 60 degrees of the facing direction, nearest first. It returns a terminal for terminals, otherwise the one command that makes sense: `openDoor` for a closed door, `openContainer` then `take` for a locker, `take` for a tray or floor item, `installFuse`, `repairDroid`, `dumpHopper`, `loadPlate`, `fitServo`, `cut`. When the action would be rejected it still returns a prompt that says why, with no command (for example "Door servo unpowered").
  - `WALK_SPEED = 2.2` cells per second; `MAX_FRAME_SECONDS = 0.1`
  - `class Game {constructor(root: HTMLElement, options: {look: Look; store: SaveStore; content: Content}); readonly state: GameState; dispatch(command: Command): Result; mode: 'walk' | 'terminal' | 'menu'; enterTerminal(terminal: TerminalId): void; leaveTerminal(): void; reset(): void}`
  - `window.__aad` when `?debug=1` or in dev: `{state(): GameState; dispatch(command): Result; walkTo(cell: Cell): boolean; mode(): string; screenRect(): DOMRect | null}`; `window.__aadReady: boolean`
  - HUD elements with `data-testid`: `directive`, `prompt`, `carried`, `droid-name`, `system-menu`, `save-status`

**Behaviour this task pins:**
- Each frame: clamp elapsed time to `MAX_FRAME_SECONDS`; in `walk` mode turn `moveIntent` and `yaw` into a `resolveMove` and dispatch `move`; call `advance` with the clamped time; `world.sync`; render; update the HUD.
- The HUD shows the directive from `currentDirective`, the interaction prompt, the carried item or hopper contents, and which droid the player is in. Tagged deposits show as markers when the active droid has a cutter.
- With the `lighting` breaker off, the scene is lit only by the active droid's headlamp and dim red emergency strips; with it on, room lights come up.
- Autosave: after every accepted command other than `move`, and at most every 2 seconds for position. Load on start through `parseSave`; an invalid save is cleared and a fresh game starts.
- System menu (Escape, or pointer lock lost): styled as the droid's own system screen. Items: Resume, Controls, Wipe memory and reboot (calls `reset`, with a confirm step). Shows "Memory write unavailable" when `store.available` is false.

- [ ] **Step 1: Write the failing tests.**
  - `interact.test.ts`: `facing a closed powered door offers openDoor`; `facing an unpowered closed door gives a prompt and no command`; `facing the breaker panel returns its terminal`; `a locker is opened first, then offers take`; `holding the fuse at the coupling offers installFuse`; `something behind the droid is not offered`; `the nearest of two candidates wins`; `the mining droid at a locker gets a prompt and no command`.
  - `controls.test.ts` (Vitest with the `jsdom` environment for this file only; add `jsdom` as a dev dependency): `holding W gives a forward intent`; `clear zeroes the intent while W is still held`; `a window blur event zeroes the intent and calls onLockLost` (Review Focus 3).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `interact.ts` and `controls.ts`. Run `npm test`. Expected: PASS.
- [ ] **Step 4: Implement** `game.ts`, `hud.ts`, `ui.css`, `debug.ts`, and wire `main.ts`. Terminals do nothing yet beyond `useTerminal`.
- [ ] **Step 5: Verify in a browser.** `npm run dev`, open `/?debug=1`. Walk from the droid bay to the breaker room, confirm walls and closed doors stop the droid, the directive reads "Emergency power only. Locate breaker room.", Escape shows the system menu, reload restores position. Take a screenshot and look at it.
- [ ] **Step 6: Run** `npm run check`. Expected: PASS.
- [ ] **Step 7: Commit and push.** Message: `Add playable loop: walking, interaction, heads-up display, autosave`.

---

### Task 8: Terminals — breaker panel, logs, smelter, fabricator, transfer

**Files:**
- Create: `src/ui/terminalMode.ts`, `src/ui/screens/breaker.ts`, `log.ts`, `smelter.ts`, `fabricator.ts`, `transfer.ts`; modify `src/app/game.ts`, `src/ui/ui.css`
- Test: `e2e/slice.spec.ts` (first part)

**Interfaces:**
- Consumes: `Game`, `World.screenMesh`, `terminalLive`.
- Produces:
  - `Screen = (root: HTMLElement, state: GameState, content: Content, dispatch: (command: Command) => Result) => void`. A screen redraws fully whenever called; it holds no state of its own beyond what it reads from the DOM it built.
  - `class TerminalMode {constructor(game: Game, world: World, camera: THREE.PerspectiveCamera, overlay: HTMLElement); enter(terminal: TerminalId): void; leave(): void; update(): void; readonly rect: DOMRect | null}`. `enter` eases the camera over 0.4 seconds to a pose 0.9 metres in front of the screen mesh, releases pointer lock, and shows the overlay. `update` runs every frame: it projects the screen mesh's four corners and sets the overlay's left, top, width and height to their bounding box, so the overlay tracks the monitor through resizes. `leave` (Escape or the screen's Disconnect button) restores the walking view.
  - Every terminal overlay has `data-testid="terminal"` and `data-terminal="<TerminalId>"`. Every screen has a Disconnect button, and a Transfer tab (`transfer.ts`) listing droids with their state; the tab reports "Network offline" when the `network` breaker is off.
- Breaker screen: supply and load as a bar, one switch per circuit with its cost (`data-testid="breaker-<CircuitId>"`), and the rejection shown in place ("Insufficient supply") when a switch is refused.
- Log screens: list the terminal's logs; opening one dispatches `readLog`.
- Smelter screen: ore waiting, plates in tray, progress, Start. Fabricator screen: plates loaded of 3, progress, Start, servo ready.
- A terminal that is not live shows a dead screen in the world and the prompt "No power"; it cannot be entered.

- [ ] **Step 1: Write the failing browser test** in `e2e/slice.spec.ts`, `breaker panel works and reports no errors`: open `/?debug=1`, clear storage, wait for ready; `__aad.walkTo` the breaker panel; press E; expect `[data-terminal="breakerPanel"]` visible; click `breaker-doors`, `breaker-bridge`; expect `__aad.state().breakers.bridge` true; click `breaker-network`; expect the text "Insufficient supply" and `breakers.network` false; press Escape; expect the overlay hidden and `__aad.mode()` to be `walk`. Fail on any console error or page error.
- [ ] **Step 2: Run.** `npm run e2e -- slice`. Expected: FAIL, no terminal overlay.
- [ ] **Step 3: Implement** `terminalMode.ts` and the five screens; wire `enterTerminal` and `leaveTerminal`.
- [ ] **Step 4: Run.** `npm run e2e -- slice`. Expected: PASS.
- [ ] **Step 5: Verify in a browser.** Screenshot the breaker panel in terminal mode and look at it: the overlay must sit on the monitor and read as a screen in the ship.
- [ ] **Step 6: Run** `npm run check`. Expected: PASS.
- [ ] **Step 7: Commit and push.** Message: `Add terminal mode with breaker, log, machine and transfer screens`.

---

### Task 9: Bridge console and the feed wall

**Files:**
- Create: `src/ui/screens/bridge.ts`, `src/render/feeds.ts`; modify `src/app/game.ts`, `src/render/world.ts`
- Test: `e2e/slice.spec.ts` (second part)

**Interfaces:**
- Consumes: `TerminalMode`, `World`, `setFeed`, `runScan`, `toggleTag`.
- Produces:
  - `FEED_WIDTH = 320`, `FEED_HEIGHT = 240`, `FEED_FPS = 8`, `MAX_FEEDS = 4`
  - `class FeedWall {constructor(renderer: THREE.WebGLRenderer, world: World, content: Content); update(state: GameState, nowMs: number, visible: boolean): void; readonly rendersLastSecond: number}`. Four monitor meshes at `fixtures.feedWall`, each textured from its own render target. `update` renders at most one feed per frame, each feed at most `FEED_FPS` times a second, and nothing when `visible` is false, the slot is empty, or `bridge` or `network` is off (those show "NO SIGNAL"). `visible` is true when the active droid is in `bridge`.
  - `World.feedCameraPose(camera: CameraId, state: GameState): {position: THREE.Vector3; yaw: number}`. Fixed cameras sit high in a room corner; droid cameras sit at that droid's eye. The broken `miner1` is visible slumped in `camLaunchBay`'s view.
- Bridge screen tabs (`data-testid="tab-<name>"`): `map`, `stores`, `feeds`, `scan`, plus Transfer and Disconnect.
  - `map`: top-down drawing of the deck from `content.deck`: rooms, doors coloured by open or closed, a dot per droid, and a list of circuits with on or off.
  - `stores`: contents of containers in `seenContainers`, both trays, and the smelter and fabricator counts. Unseen containers show as "Not surveyed".
  - `feeds`: four slot selectors (`data-testid="feed-slot-<n>"`) listing every `CameraId`; choosing one dispatches `setFeed`. While this tab is open the terminal camera pose pulls back to frame the feed wall above the console.
  - `scan`: a Scan button; after `runScan`, a diagram of the asteroid with the five deposits, each showing four spectrum bars and a Tag toggle (`data-testid="tag-<DepositId>"`), and the reference card: "Fe line above 60%: iron-rich. Si line above 60%: silicate, no yield."

- [ ] **Step 1: Write the failing browser test**, `bridge console shows map, feeds and scan`: using the debug hook, dispatch the commands that power doors and bridge, open `bridgeDoor`, walk to `bridgeConsole`; press E; expect `[data-terminal="bridgeConsole"]`; click `tab-feeds`, expect "NO SIGNAL" state reported for slot 0 until `network` is on (turn `doors` off and `network` on by dispatch from the breaker panel, return); choose `camLaunchBay` in `feed-slot-0`; expect `__aad.state().progress.launchCamViewed` true; click `tab-scan`, click Scan, expect five `tag-` toggles; click `tag-dep1`; expect `scan.tagged` to contain `dep1`. No console errors.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `feeds.ts`, `World.feedCameraPose`, and `bridge.ts`.
- [ ] **Step 4: Run.** `npm run e2e -- slice`. Expected: PASS.
- [ ] **Step 5: Verify in a browser.** Screenshot the bridge with four feeds live, and the scan tab. Look at both: the launch bay feed must show the fallen droid recognisably.
- [ ] **Step 6: Run** `npm run check`. Expected: PASS.
- [ ] **Step 7: Commit and push.** Message: `Add bridge console screens and live feed wall`.

---

### Task 10: Outside, mining, and the ending

**Files:**
- Modify: `src/render/kit.ts`, `src/render/world.ts`, `src/app/game.ts`, `src/ui/hud.ts`
- Test: `e2e/slice.spec.ts` (third part)

**Interfaces:**
- Consumes: `cut`, `dumpHopper`, `fitServo`, `pickInteraction`, `World.sync`.
- Produces: `CUT_SECONDS = 1.5` in `game.ts`; `data-testid="cut-progress"` and `data-testid="end-card"` in the HUD.

**Behaviour this task pins:**
- `outside` cells render with no walls or ceiling: gantry decking, rock underfoot on `asteroid`, a star field, the ship's hull behind. Deposits are visible lumps; tagged ones carry a marker visible to the mining droid.
- Cutting: while the mining droid faces a deposit in reach and E is held, a progress ring fills over `CUT_SECONDS`, then `cut` is dispatched and the ring restarts. Releasing E cancels with no penalty.
- `World.sync` shows: door leaves open or closed; the fuse fitted at the coupling; `miner1` slumped when not functional and upright when functional; the inactive droid's body where it was left; items on the floor and in trays; deposits shrinking as units are cut; the bulkhead open onto `beyond`, which is unlit.
- When `currentDirective` first becomes `complete`, an end card fades in over the HUD for 6 seconds with the `complete` directive text, then fades out. Play continues.

- [ ] **Step 1: Write the failing browser test**, `the whole slice can be played to the end in the browser`: open `/?debug=1` with cleared storage; drive the slice to completion through `__aad.dispatch` and `__aad.walkTo`, following the same order as `solve`, waiting real time for the smelter and fabricator; expect `end-card` visible and `__aad.state().doors.bulkhead` to be `open`; reload; expect `doors.bulkhead` still `open`. No console errors.
- [ ] **Step 2: Run.** Expected: FAIL at the end card.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** `npm run e2e -- slice`. Expected: PASS.
- [ ] **Step 5: Verify in a browser.** Screenshot the view from the gantry and the open bulkhead. Look at both.
- [ ] **Step 6: Run** `npm run check`. Expected: PASS.
- [ ] **Step 7: Commit and push.** Message: `Add exterior, mining interaction, world state visuals and ending`.

---

### Task 11: Hardening, playthrough and handover

**Files:**
- Create: `README.md`; modify `e2e/slice.spec.ts`, `src/main.ts`, and whatever the playthrough shows needs fixing

**Interfaces:**
- Consumes: the finished game.
- Produces: `README.md` with what the game is, how to start it (`npm install`, `npm run dev`, the address), the controls, and how to run checks.

- [ ] **Step 1: Write the failing browser tests.**
  - `the terminal overlay follows the monitor when the window is resized` (Review Focus 5): enter `breakerPanel`; for viewport sizes 1280 by 720, 900 by 700 and 1600 by 600, after two animation frames the overlay's bounding box is within 2 pixels of `__aad.screenRect()` on every side and lies inside the viewport.
  - `a corrupted save starts a fresh game`: set `localStorage['aad.save.v1']` to `"{not json"`, load, expect the `findBreakers` directive text and no console errors.
  - `the game says so when WebGL is unavailable`: add an init script that makes `HTMLCanvasElement.prototype.getContext` return null, load the page, and expect `data-testid="no-webgl"` with a plain message and no uncaught error.
- [ ] **Step 2: Run, implement what fails, run again.** Expected: PASS.
- [ ] **Step 3: Play the slice by hand in a browser from a cleared save,** using the keyboard and mouse only, no debug hook. Note every point where the next step was unclear, a prompt was missing, or something looked wrong. Fix each. Repeat until one clean run.
- [ ] **Step 4: Measure.** With four feeds live on the bridge, record frames per second over 10 seconds (read from `requestAnimationFrame` timing through the debug hook). Record the figure in the README under "Performance", with the machine it was measured on described only as "development desktop".
- [ ] **Step 5: Run** `npm run check && npm run e2e && npm run build`. Expected: all PASS, build succeeds.
- [ ] **Step 6: Write `README.md`.**
- [ ] **Step 7: Commit and push.** Message: `Harden edge cases, add README and playthrough fixes`.
- [ ] **Step 8: Hand over.** Start `npm run dev`, give the owner the local address and the controls, and tell them what was verified and what was not.
