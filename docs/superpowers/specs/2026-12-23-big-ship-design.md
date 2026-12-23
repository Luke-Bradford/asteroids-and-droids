# The big ship: look, scale and salvage (v0.6)

Status: look test built, waiting for the owner's approval before the game is rebuilt on it.

## Why

The v0.5 playtest found that the ship felt "like an old crypt". The first ten minutes were a
5 by 6 m dock and a 54 m crawlway, and the first large space was unlit and read as a void.
Inventory locked up, crafting had no purpose, bolts and welds were fiddly, and the walk
sounded silly. The aim is the scale, lighting and pace of large industrial platforms explored
one at a time, aboard one ship. Structure is borrowed from other games; look, names and
content are ours.

## Art direction (the owner's)

- A very advanced mining ship, about a hundred years untended.
- Working halls are filthy, crowded and round: vessels, ducts, cable, ore, dust.
- The crew's rooms are smooth, pale and futuristic, and have decayed quietly.
- Machines are futuristic too: magnetic ring drives, not gears and motors.
- No plain boxes. Every prop needs secondary detail and light on it.

## How it is made

- Blender 5.3 by script (`game/tools/blender/`), exported as pieces and placed by `game/halls/`.
- One shader, `kit/plate.gdshader`: paint, chips, worn edges, soot and ore dust by position.
- VoxelGI bounce light, box-projected reflection probes, volumetric fog, starlight as the key.
- Godot stays. Unreal is ruled out by the owner.
- Known limit: the light is baked when the hall loads (2 to 8 s measured). It must be saved
  to disk before release, once for each power state.

## What v0.6 changes for the player

1. **Opening.** You wake in a cradle on the mill hall balcony, looking over the whole hall in
   the dark. One cable, one switch, and the lights come up bank by bank down 96 m.
2. **Shape of an area.** Power from outside, a way in, a route down, a second power source,
   three locked things to repair, then a return to a door seen at the start. Each area gives
   one thing worth having: a droid, a part, a system. Crawlways last seconds, not minutes.
3. **Salvage.** No bolts or welds. Grab a whole item, carry it, throw it in the grinder, watch
   it go, and collect materials from the bins. Things too big to carry are cut apart anywhere
   you aim. Good items can be kept and fitted as they are.
4. **Storage.** What is on you is only what is in your hands or on your back tray, and it is
   visible there. Materials live in the ship's store, shared by every bench, with no limit that
   can stop you. Anything can be put down anywhere.
5. **Purpose.** Every broken thing shows what it needs and how many you have. Every item says
   what it is for. A bench lists what is wanted by things you have seen, first. Nothing needed
   to progress can be used up for good.
6. **Droid sight.** The heavy filter goes. Clear sight by default, with the scan as something
   you use in the dark.
7. **Droids.** New jointed bodies. Movement sound is motor load and joint servos with soft
   contact, not footsteps.
8. **Strangers.** One quiet presence to begin with: something else aboard repairs things while
   you are away, not always as you would. It never attacks and never hurries you.

## Kept

Power, fuel, cables, droids you can become, the bridge, voxel asteroids and sensors.

## Approaches considered

- Improve the old rooms in place: cheapest, but the geometry was the problem.
- Buy or download kits: none found that is realistic, free and allowed in a public repository.
- Generate models with AI services: useful later for one-off props; fused parts do not suit
  droids that move or things that come apart.
- **Model by script in Blender: chosen.** Ours to sell, repeatable, quick to change.
