class_name MillMap
extends RefCounted
## What stands where in the mill hall, what it draws, and what things are made of.
## Machines face +z before they are turned. A socket is [place on the machine, yaw it faces].

const PANEL_PORTS: Array = [[Vector3(0.26, 0.72, 0.24), 0.0], [Vector3(0.05, 0.72, 0.24), 0.0]]
const POST_PORTS: Array = [[Vector3(-0.045, 0.70, 0.134), 0.0], [Vector3(0.045, 0.60, 0.134), 0.0], [Vector3(-0.142, 0.62, 0.0), -90.0]]
const MAW_PORTS: Array = [[Vector3(2.94, 0.62, 2.94), 0.0], [Vector3(-2.94, 0.62, 2.94), 0.0]]

const MACHINES := {
	"cell": {"name": "Isotope cell", "piece": "Cell", "at": Vector3(-6.9, 8, 1.6), "yaw": 0.0, "gives": 2.0, "ports": [[Vector3(-0.08, 0.36, 0.43), 0.0]], "about": "Warm for a century and good for centuries more. 2 kW, never less, never more."},
	"balcony": {"name": "Balcony lights", "piece": "Panel", "at": Vector3(-11.7, 8, 0.66), "yaw": 0.0, "draws": 1.0, "ports": PANEL_PORTS, "about": "Lights the balcony and the stair."},
	"pilot": {"name": "Pilot", "piece": "Pilot", "at": Vector3(-5.0, 0, 17.5), "yaw": -90.0, "gives": 12.0, "ports": [[Vector3(0.86, 0.30, -0.41), 0.0], [Vector3(1.06, 0.30, -0.41), 0.0], [Vector3(1.26, 0.30, -0.41), 0.0]], "about": "Turns gas and a little air into power and water, with no flame. 12 kW from a full canister, 6 from what seeps up through a spent one."},
	"grinder": {"name": "Grinder", "piece": "Maw", "at": Vector3(-19.9, 0, 28.0), "yaw": 90.0, "draws": 6.0, "ports": MAW_PORTS, "about": "Rubbish on the plates slides in. The ship takes it apart and keeps the metal, copper, chips and resin."},
	"grinder2": {"name": "Far grinder", "piece": "Maw", "at": Vector3(-19.9, 0, 76.0), "yaw": 90.0, "draws": 6.0, "ports": MAW_PORTS, "about": "Another mouth of the same ship. It fills the same store."},
	"printer": {"name": "Printer", "piece": "Give", "at": Vector3(-19.9, 0, 36.0), "yaw": 90.0, "draws": 3.0, "ports": [[Vector3(1.64, 0.60, 2.158), 0.0], [Vector3(1.40, 0.60, 2.158), 0.0]], "about": "Ask here, and the ship makes it from what its stores hold."},
	"hall": {"name": "Hall lights", "piece": "Panel", "stand": true, "at": Vector3(-15.4, 0, 42.4), "yaw": 90.0, "draws": 4.0, "ports": PANEL_PORTS, "part": "PartFuse", "slot": Vector3(-0.17, 1.02, 0.235), "lamp": "SeatLamp", "about": "Twelve banks of lamps, all the way down the hall."},
	"coolant": {"name": "Cold windows", "piece": "ColdWall", "at": Vector3(6.95, 0, 25.2), "yaw": 180.0, "draws": 3.0, "ports": [[Vector3(-2.45, 0.78, 0.13), 0.0], [Vector3(-2.25, 0.78, 0.13), 0.0]], "part": "Grip", "slot": Vector3(-1.0, 0.95, 0.035), "about": "Shares cold between the two ends of the drum. What one gains, the other loses."},
	"drive": {"name": "Mill 1 drive", "piece": "Drive", "at": Vector3(3.2, 0, 37.55), "yaw": 0.0, "draws": 12.0, "ports": [[Vector3(0.835, 0.55, 0.12), 90.0], [Vector3(0.835, 0.55, -0.12), 90.0]], "part": "PartRelay", "slot": Vector3(0.41, 1.60, 0.42), "about": "Turns the ring that turns the mill."},
	"post1": {"name": "Bus post 1", "piece": "Post", "at": Vector3(-4.9, 0, 43.0), "yaw": -90.0, "ports": POST_PORTS, "about": "Joins cables. Live once a mill feeds the bus."},
	"post2": {"name": "Bus post 2", "piece": "Post", "at": Vector3(-11.6, 0, 66.0), "yaw": 90.0, "ports": POST_PORTS, "about": "Joins cables. Live once a mill feeds the bus."},
	"post3": {"name": "Bus post 3", "piece": "Post", "at": Vector3(-11.6, 0, 88.0), "yaw": 90.0, "ports": POST_PORTS, "about": "Joins cables. Live once a mill feeds the bus."},
	"hoist": {"name": "Hoist", "piece": "Panel", "stand": true, "at": Vector3(-7.85, 0, 48.4), "yaw": -90.0, "draws": 6.0, "ports": PANEL_PORTS, "about": "Winds in a chain that hangs from the rail over the aisle."},
	"blast": {"name": "Blast door", "piece": "Panel", "stand": true, "at": Vector3(-10.4, 0, 94.0), "yaw": 180.0, "draws": 8.0, "ports": PANEL_PORTS, "about": "Opens the works to the rest of the ship."},
	"port": {"name": "Port", "piece": "Panel", "stand": true, "at": Vector3(16.9, 0, 23.6), "yaw": -90.0, "draws": 5.0, "ports": PANEL_PORTS, "about": "Opens the hull on the rock side."},
	"post5": {"name": "Bus post 5", "piece": "Post", "at": Vector3(16.7, 0, 54.2), "yaw": -90.0, "ports": POST_PORTS, "about": "Joins cables. Live once a mill feeds the bus."},
	"lance": {"name": "Cutting lance", "piece": "Panel", "stand": true, "at": Vector3(16.9, 0, 50.5), "yaw": -90.0, "draws": 8.0, "ports": PANEL_PORTS, "about": "Reaches out to the rock the ship lies by, and cuts it."},
	"intake": {"name": "Intake", "piece": "Panel", "stand": true, "at": Vector3(16.9, 0, 52.2), "yaw": -90.0, "draws": 6.0, "ports": PANEL_PORTS, "about": "Pulls in what the lance cuts, keeps the ore and throws out the rest."},
	"sight": {"name": "Lance sight", "piece": "Sight", "at": Vector3(14.4, 0, 49.9), "yaw": -90.0, "ports": [], "about": "Look through the lance, and lay it on something else."},
	"post4": {"name": "Bus post 4", "piece": "Post", "at": Vector3(4.2, 0, 105.6), "yaw": -90.0, "ports": POST_PORTS, "about": "Joins cables. Live once a mill feeds the bus."},
	"commons": {"name": "Commons lights", "piece": "Panel", "stand": true, "at": Vector3(4.4, 0, 112.4), "yaw": 180.0, "draws": 5.0, "ports": PANEL_PORTS, "about": "Lights the crew's garden."},
	"bearings": {"name": "Wheel bearings", "piece": "Panel", "stand": true, "at": Vector3(8.2, 0, 112.4), "yaw": 180.0, "draws": 1.0, "ports": PANEL_PORTS, "about": "Floats the great wheels under the garden. It wants a feed that never stops."},
	"wheels": {"name": "Great switch", "piece": "GreatSwitch", "at": Vector3(4.4, -9, 134.2), "yaw": 0.0, "ports": [], "about": "Puts the three wheels on the bus. They take whatever nobody else wants, and give it back when it is asked for."},
	"post6": {"name": "Bus post 6", "piece": "Post", "at": Vector3(5.05, -9, 161.2), "yaw": -90.0, "ports": POST_PORTS, "about": "Joins cables. Live once the great switch is closed."},
	"chill": {"name": "Cold pumps", "piece": "ColdPump", "at": Vector3(-4.8, -9, 160), "yaw": 90.0, "draws": 3.0, "ports": [[Vector3(0.12, 0.62, 0.38), 0.0], [Vector3(-0.12, 0.62, 0.38), 0.0]], "about": "Send the cold round the hoops. It is made for nothing, on the side of the hull that never sees the sun."},
	"lead": {"name": "Fourth hoop", "piece": "HoopBurnt", "at": Vector3(0.2, -9, 180), "yaw": 0.0, "ports": [], "part": "PartLead", "slot": Vector3(2.667, 1.573, 0.27), "about": "One of eleven that hold the fire off everything."},
	"coldline": {"name": "Cold line", "piece": "ColdFeedCut", "at": Vector3(0.2, -9, 200), "yaw": 0.0, "ports": [], "part": "PartPipe", "slot": Vector3(-3.99, 1.62, -0.16), "about": "Takes the cold to the eighth hoop."},
	"tanks": {"name": "Fuel", "piece": "Tanks", "at": Vector3(5.2, -9, 216.4), "yaw": -90.0, "ports": [], "about": "What it burned."},
	"strike": {"name": "The watch's desk", "piece": "StrikeDesk", "at": Vector3(8.6, -9, 190), "yaw": -90.0, "ports": [], "about": "Gives the fire all the wheels have, at once."},
	"suns": {"name": "Sun cells", "piece": "Panel", "stand": true, "at": MillTurn.STILL + Vector3(-6.0, -122.0, -8.6), "yaw": 0.0, "ports": PANEL_PORTS, "about": "Lets through what the cells outside make, while the sun is square to them."},
	"winch": {"name": "Winch", "piece": "Panel", "stand": true, "at": MillTurn.STILL + Vector3(-2.2, -122.0, -8.6), "yaw": 0.0, "draws": MillPot.DRAWS, "ports": PANEL_PORTS, "about": "Winds the works' own hook, all the way up the shaft."},
	"heart": {"name": "Cold pot", "piece": "Panel", "stand": true, "at": Vector3(24.9, 0, 58.4), "yaw": -90.0, "draws": MillHeart.DRAWS, "ports": [], "about": "Melts steel whole, and casts it again."},
	"keep": {"name": "Small plant", "piece": "HomePlant", "at": MillTurn.HEAD + Vector3(0.0, -231.0, 6.85), "yaw": 180.0, "gives": 1.0, "ports": [[Vector3(-0.10, 0.60, 0.43), 0.0], [Vector3(0.10, 0.60, 0.43), 0.0]], "about": "Taken out of the works and let into the wall, for whoever was left. 1 kW, and never more."},
	"lamp": {"name": "The lamp", "piece": "HomeLamp", "at": MillTurn.HEAD + Vector3(5.35, -231.0, 0.0), "yaw": 0.0, "draws": 0.6, "ports": [[Vector3(-0.10, 0.26, 0.20), 0.0], [Vector3(0.10, 0.26, 0.20), 0.0]], "about": "Left on, and pointed out of the window."},
	"stall": {"name": "Droid's stall", "piece": "HomeStall", "at": MillTurn.HEAD + Vector3(-3.60, -231.0, 2.05), "yaw": -90.0, "draws": 1.0, "ports": [[Vector3(-0.44, 0.72, 0.24), 0.0], [Vector3(-0.65, 0.72, 0.24), 0.0]], "about": "Where the droid of the house is fed."},
	"dray": {"name": "Tender's plant", "piece": "PlantSeat", "at": Vector3(100, 138, 156.9), "yaw": 0.0, "ports": [], "about": "Lights the tender, and makes her floor pull."},
	"cradle": {"name": "Plant cradle", "piece": "PlantSeat", "at": Vector3(12.2, 0, 112.6), "yaw": -90.0, "ports": [[Vector3(0.945, 0.46, 0.02), 90.0], [Vector3(0.945, 0.46, -0.18), 90.0]], "about": "Where the tender's plant was stood to be serviced. Whatever it gives, it gives here."},
}
## The mouths. What they take goes into the hull and is seen again in the four slots beside the printer.
const BAYS: Array[String] = ["grinder", "grinder2"]
const GLASSES: Array[Vector3] = [Vector3(-2.86, 1.22, 1.62), Vector3(-2.14, 1.22, 1.62), Vector3(2.14, 1.22, 1.62), Vector3(2.86, 1.22, 1.62)]
## Where the printer holds what it makes.
const DISH := Vector3(0, 0.962, 1.50)
## The three leads between the drive and the ring: [place on the machine, yaw].
const PHASE_OUT: Array = [[Vector3(-0.45, 0.80, 0.394), 0.0], [Vector3(0.0, 0.80, 0.394), 0.0], [Vector3(0.45, 0.80, 0.394), 0.0]]
const RING_AT := Vector3(6.0, 1.02, 38.20)
const PHASE_IN: Array = [[Vector3(-0.42, 0.0, 0.04), 0.0], [Vector3(0.0, 0.0, 0.04), 0.0], [Vector3(0.42, 0.0, 0.04), 0.0]]
const PHASE_COLOURS: Array[Color] = [Color(0.25, 0.85, 1.0), Color(1.0, 0.62, 0.12), Color(0.95, 0.30, 0.75)]
## Where a canister lies in each of the pilot's mouths.
const MOUTHS: Array[Vector3] = [Vector3(0.36, 0.76, -0.62), Vector3(1.04, 0.76, -0.62)]
## Always on: there is no switch on them to throw.
const UNSWITCHED: Array[String] = ["suns", "winch"]
## Which of the things in play belong to the mill's own bus once it runs.
const BUS: Array[String] = ["drive", "post1", "post2", "post3", "post4", "post5", "wheels", "post6", "strike", "tanks", "heart"]
## And which of those only come to life with the great switch, or the fire itself.
const BELOW: Array[String] = ["post6", "strike", "tanks"]
const BUS_GIVES := 40.0
const CABLE := 15.0

## Nothing aboard takes these apart.
const WHOLE: Array[String] = ["Ticker", "Board", "SeedCase", "Sleeve", "Stone20", "Stone40", "Stone60", "Wheat", "Beans", "Greens"]

## name, kilograms, does it fit the back tray, what the grinder gets from it, what it is for
const ITEMS := {
	"JunkChair": ["Operator's seat", 9.0, false, {"metal": 1, "resin": 2}, "Scrap"],
	"JunkFan": ["Axial fan", 11.0, false, {"metal": 2, "copper": 1}, "Scrap"],
	"JunkMotor": ["Seized motor", 26.0, false, {"metal": 2, "copper": 2}, "Scrap"],
	"JunkPanel": ["Wall panel", 8.0, false, {"metal": 2}, "Scrap"],
	"JunkPipe": ["Pipe elbow", 12.0, false, {"metal": 2}, "Scrap"],
	"JunkBox": ["Instrument case", 8.0, false, {"chips": 2, "copper": 1}, "Scrap"],
	"JunkDrum": ["Resin drum", 24.0, false, {"metal": 1, "resin": 2}, "Scrap"],
	"JunkCoil": ["Copper winding", 16.0, false, {"copper": 3}, "Scrap"],
	"JunkRack": ["Control rack", 34.0, false, {"metal": 2, "chips": 3}, "Scrap"],
	"JunkCase": ["Supply case", 7.0, false, {"resin": 3}, "Scrap"],
	"JunkBeam": ["Walkway beam", 18.0, false, {"metal": 3}, "Scrap"],
	"JunkBoot": ["Left boot", 1.4, true, {"resin": 1}, "Somebody stepped out of it"],
	"JunkBootRight": ["Right boot", 1.4, true, {"resin": 1}, "Somebody took it off"],
	"Breather": ["Breathing set", 5.5, false, {"resin": 1, "metal": 1}, "An hour of air, once"],
	"SledLeft": ["Half a sled", 60.0, false, {"metal": 5}, "Heavy scrap"],
	"SledRight": ["Half a sled", 60.0, false, {"metal": 5}, "Heavy scrap"],
	"SledKeel": ["Sled keel", 48.0, false, {"metal": 4}, "Heavy scrap"],
	"SledCell": ["Cold tray", 40.0, false, {"metal": 4}, "Heavy scrap"],
	"Crate": ["Supply crate", 120.0, false, {"metal": 4}, "Shut"],
	"Bin": ["Offcut bin", 110.0, false, {"metal": 4}, "Shut"],
	"Lockers": ["Lockers", 130.0, false, {"metal": 5}, "Shut"],
	"Couch": ["Couch", 90.0, false, {"metal": 1, "resin": 4}, "Shut"],
	"Table": ["Table", 85.0, false, {"metal": 3}, "Shut"],
	"Bars": ["Bundle of bars", 211.0, false, {"metal": 12}, "What the ship was built to make"],
	"Flask": ["Cold flask", 14.0, false, {"metal": 2}, "Carries cold from the windows"],
	"Canister": ["Hydride canister", 12.0, false, {"metal": 3}, "Grey powder, soaked with gas. It is what the generator burns"],
	"CableCoil": ["Cable, 15 m", 5.0, true, {"copper": 2, "resin": 1}, "Joins one socket to another"],
	"Gyre": ["Flywheel", 22.0, false, {"metal": 2, "copper": 2}, "Carries power by hand. Fits any socket"],
	"PartFuse": ["Hall fuse", 1.0, true, {"copper": 1}, "For the hall lights"],
	"Lamp": ["Standing lamp", 4.0, true, {"metal": 1, "chips": 1}, "Burns for two days. Some things keep out of its light"],
	"Grip": ["Padded grip", 2.0, true, {"metal": 1}, "For a cold line"],
	"PartRelay": ["Phase relay", 1.5, true, {"chips": 1}, "For a mill drive"],
	"Husk": ["Dead climber", 21.0, false, {"metal": 2, "copper": 1, "chips": 2}, "Another make of droid, and whole. The ship could learn from it"],
	"OreIron": ["Iron ore", 19.0, false, {"metal": 4}, "What the ship was built to eat"],
	"OreCopper": ["Copper ore", 18.0, false, {"copper": 4}, "What the ship was built to eat"],
	"OreIce": ["Dirty ice", 9.0, false, {"resin": 1}, "Alcohol and ammonia are frozen in it. The pilot can live on those"],
	"Pallet": ["Pallet of bars", 420.0, false, {"metal": 24}, "Was on its way to somebody"],
	"Wheat": ["Handful of wheat", 0.3, false, {}, "Grown aboard"],
	"Beans": ["Bean plant", 0.4, false, {}, "Grown aboard"],
	"Greens": ["Head of greens", 0.4, false, {}, "Grown aboard"],
	"SeedCase": ["Case of seed", 14.0, false, {"metal": 1}, "Marked for whoever comes next"],
	"Board": ["Painted board", 5.0, false, {"metal": 1}, "Off a wall at Long Tom"],
	"Ticker": ["Ticker", 260.0, false, {"metal": 6}, "Warm for a century, and good for four more"],
	"Rubble": ["Rubble", 30.0, false, {"metal": 1}, "Welded itself to the ship's throat"],
	"PartLead": ["Braided lead", 7.0, true, {"copper": 3}, "Carries what a great magnet runs on"],
	"PartPipe": ["Cold pipe", 6.0, true, {"metal": 2}, "For a cold line with a length gone"],
	"PartDrill": ["Rock drill", 9.0, true, {"metal": 2, "copper": 1}, "Goes on a walker's arm. Bores where a cutter only chips"],
	"PartSounder": ["Rock sounder", 3.0, true, {"chips": 2, "copper": 1}, "Hears what is inside the rock"],
	"Foil": ["Sheet of foil", 3.4, false, {"metal": 1}, "Sends light on, or keeps it off"],
	"IceBlock": ["Block of clear ice", 198.0, false, {}, "Water, and nothing else at all"],
	"PartCoat": ["Bright coat", 1.6, true, {"resin": 2}, "Keeps in what little warmth a droid makes, where there is no sun"],
	"Sleeve": ["Hoop", 25.0, false, {"metal": 2}, "One of two. What goes in at this one comes out at the other"],
	"Stone20": ["Stone, 20 kg", 20.0, false, {}, "Cut to weigh that and nothing else"],
	"Stone40": ["Stone, 40 kg", 40.0, false, {}, "Cut to weigh that and nothing else"],
	"Stone60": ["Stone, 60 kg", 60.0, false, {}, "Cut to weigh that and nothing else"],
	"PartArm": ["Cutter arm", 6.0, true, {"metal": 1, "chips": 1}, "Yours, or as good as"],
	"Gloves": ["Pair of gloves", 0.6, false, {"resin": 1}, "Clipped together by the cuffs"],
	"Cup": ["Cup", 0.4, false, {"metal": 1}, "With a lid, for where nothing falls"],
	"Tally": ["Tally of days", 2.2, false, {"metal": 1}, "Scratched in fives. It stops part way through one"],
	"Cores": ["Rack of cores", 16.0, false, {"metal": 1, "copper": 1, "resin": 1}, "Rods of rock, each with a number in chalk"],
	# Its weight and what it is worth go by how much of it there is: see MillSteel.
	"Steel": ["Steel", 0.0, false, {}, "Holds something up, or could"],
}
## Too heavy to lift: these are dragged to a mouth, or cut open where they stand for what is inside. A list
## within the list is a choice, different from one to the next.
const INTO := {
	"Crate": [["JunkPanel", "JunkCase", "JunkFan", "JunkPipe"], ["JunkMotor", "JunkCase", "CableCoil", "JunkBox", "JunkCoil"]],
	"Bin": ["JunkPanel", "JunkPipe", ["JunkCoil", "JunkBeam"]],
	"Lockers": ["JunkPanel", ["JunkPanel", "JunkChair"], ["JunkBox", "JunkCase"]],
	"Couch": ["JunkChair", "JunkChair"],
	"Table": ["JunkPanel", "JunkPipe"],
}
const LIFTS := 70.0
## What each body can lift, and whether it can drag what it cannot.
const SHAPES := {"walker": {"name": "Walker", "lifts": LIFTS, "drags": true, "weighs": 140.0, "about": "Lifts, drags and braces. Keeps to the floor."}, "climber": {"name": "Climber", "lifts": 22.0, "drags": false, "weighs": 38.0, "about": "Goes up walls and along the undersides of things. Lifts little."}}
## What a droid can wear beside its own arms, and only so many at once. Each is a thing it could not do before.
const COAT := "PartCoat"
const WORN: Array[String] = ["PartDrill", "PartSounder", COAT]
const MATERIALS: Array[String] = ["metal", "copper", "chips", "resin"]
## What of all that lies about comes back as each, for whoever has not enough of it. It is said of nothing else, and of no one thing.
const COMES_OF := {"metal": "anything of steel", "copper": "windings and cable", "chips": "whatever had a board in it", "resin": "plastic, rubber and padding"}
## What the printer makes: cost, and seconds.
const RECIPES := {
	"PartFuse": [{"copper": 2, "resin": 1}, 5.0],
	"Grip": [{"metal": 2}, 5.0],
	"PartRelay": [{"chips": 2, "copper": 1}, 7.0],
	"CableCoil": [{"copper": 2, "resin": 2}, 6.0],
	"Lamp": [{"metal": 1, "chips": 1, "resin": 1}, 6.0],
	"PartArm": [{"metal": 2, "chips": 1}, 8.0],
	"Canister": [{"metal": 4}, 8.0],
	"Gyre": [{"metal": 3, "copper": 3, "chips": 1}, 12.0],
	"PartLead": [{"copper": 4, "resin": 1}, 9.0],
	"PartPipe": [{"metal": 3}, 7.0],
	"PartCoat": [{"resin": 4, "metal": 1}, 10.0],
	"PartDrill": [{"metal": 4, "copper": 2, "chips": 1}, 14.0],
	"PartSounder": [{"chips": 3, "copper": 2}, 10.0],
	"Foil": [{"metal": 1, "resin": 1}, 5.0],
}
## What it can only make once it has been fed one, whole; and what is remembered of that.
const LEARNS := {"PartDrill": "fed_drill", "PartSounder": "fed_sounder", "Foil": "fed_foil"}
## The flywheel somebody left down the hall, and how much is still in it. It stays out of the game
## until there is a piece called "Gyre" to show it with and a way to put it in a socket.
const GYRE_READY := true
const GYRE_AT := Vector3(-12.6, 0.4, 63.0)
const GYRE_LEFT := 0.35

## Everything lying about when M-1 wakes: kind, place, yaw.
const BOOT := "JunkBoot"
const LYING: Array = [
	# Piled in the gap at the head of the stair.
	["JunkRack", Vector3(-14.2, 8.75, 5.3), 12.0], ["JunkPanel", Vector3(-13.6, 8.5, 4.6), 70.0], ["JunkBeam", Vector3(-13.9, 8.3, 4.2), 8.0], ["JunkChair", Vector3(-14.8, 8.6, 4.5), 150.0], ["JunkCase", Vector3(-13.3, 8.3, 5.1), 30.0],
	["Canister", Vector3(-16.6, 8.4, 2.4), 0.0], ["JunkBox", Vector3(-3.2, 8.3, 2.0), 20.0], ["JunkFan", Vector3(3.0, 8.5, 2.2), 40.0], ["CableCoil", Vector3(-10.3, 8.1, 1.7), 0.0],
	# The floor by the pilot and the grinder.
	["Canister", Vector3(-7.6, 0.4, 20.2), 0.0], ["CableCoil", Vector3(-7.4, 0.15, 15.6), 0.0], ["CableCoil", Vector3(-15.9, 0.15, 33.0), 40.0], ["CableCoil", Vector3(8.75, 1.10, 1.28), 15.0], ["JunkCoil", Vector3(-9.2, 0.4, 22.6), 60.0], ["JunkMotor", Vector3(-10.0, 0.4, 24.2), 25.0], ["JunkDrum", Vector3(-17.0, 0.6, 12.4), 0.0], ["JunkDrum", Vector3(-16.7, 0.6, 13.4), 40.0], ["Crate", Vector3(-12.6, 0.02, 21.4), 12.0],
	["JunkPipe", Vector3(-10.6, 0.4, 14.2), 100.0], ["JunkCase", Vector3(-8.8, 0.4, 12.6), 15.0], ["JunkBox", Vector3(-2.2, 0.4, 13.4), 200.0], ["JunkPanel", Vector3(1.2, 0.5, 15.4), 20.0], ["JunkFan", Vector3(6.2, 0.5, 13.8), 70.0], ["JunkChair", Vector3(9.4, 0.5, 17.2), 220.0],
	["JunkBeam", Vector3(-9.6, 0.3, 34.0), 80.0], ["JunkRack", Vector3(-13.6, 0.8, 38.4), 190.0], ["JunkCoil", Vector3(-12.4, 0.4, 45.0), 10.0], ["Canister", Vector3(-9.0, 0.4, 47.6), 0.0], ["CableCoil", Vector3(-3.6, 0.15, 41.4), 0.0], ["CableCoil", Vector3(2.4, 0.15, 42.0), 0.0],
	["JunkBox", Vector3(11.6, 0.4, 40.6), 130.0], ["JunkMotor", Vector3(12.4, 0.4, 38.2), 60.0], ["JunkPipe", Vector3(13.6, 0.4, 30.0), 10.0], ["JunkCase", Vector3(14.2, 0.4, 25.8), 50.0],
	["JunkFan", Vector3(-12.8, 0.5, 58.0), 20.0], ["JunkDrum", Vector3(-9.4, 0.6, 71.0), 0.0], ["CableCoil", Vector3(-10.4, 0.15, 85.6), 0.0], ["JunkRack", Vector3(9.6, 0.8, 91.0), 100.0], ["JunkCoil", Vector3(-4.0, 0.4, 90.4), 30.0], ["Canister", Vector3(8.0, 0.4, 88.6), 0.0],
	["Crate", Vector3(15.5, 0.02, 15), 8.0], ["Crate", Vector3(16.6, 0.02, 16.7), 80.0], ["Crate", Vector3(15.4, 1.02, 15.1), 20.0], ["Crate", Vector3(-16.5, 0.02, 49), 4.0], ["Crate", Vector3(-16.3, 0.02, 50.6), -8.0], ["Crate", Vector3(14.6, 0.02, 58), 30.0], ["Bin", Vector3(-16.8, 0.02, 45.2), 8.0], ["Lockers", Vector3(12.8, 8.02, 1.3), 0.0],
	["Couch", Vector3(-8.3, 0.02, 124), 0.0], ["Couch", Vector3(-8.3, 0.02, 142), 4.0], ["Couch", Vector3(6.6, 0.02, 126), 172.0], ["Couch", Vector3(6.4, 0.02, 144), 200.0], ["Couch", Vector3(-5.0, 0.02, 125.2), 176.0],
	["Table", Vector3(-6.8, 0.02, 124.4), 20.0], ["Table", Vector3(-6.9, 0.02, 142.2), 90.0], ["Table", Vector3(4.9, 0.02, 125.4), 0.0],
	# Out along the hull, where the crew left it.
	["PartSounder", Vector3(24.4, 0.5, 29.0), 40.0], ["JunkCase", Vector3(23.4, 0.4, 33.0), 10.0], ["Canister", Vector3(23.6, 0.6, 26.8), 0.0], ["CableCoil", Vector3(24.0, 0.4, 17.4), 0.0], ["JunkMotor", Vector3(24.8, 0.6, 50.8), 60.0], ["OreIron", Vector3(24.6, 0.4, 41.2), 30.0], ["OreCopper", Vector3(23.6, 0.4, 47.4), 110.0], ["OreIron", Vector3(25.0, 0.3, 45.6), 210.0],
	["CableCoil", Vector3(2.6, 0.15, 103.6), 0.0], ["JunkCase", Vector3(-3.8, 0.4, 101.0), 0.0],
	# Under the garden: what was stowed on the last of the wheels once nobody meant to turn it again.
	["Crate", Vector3(-2.65, -8.1, 148.9), 14.0], ["Crate", Vector3(0.35, -8.1, 148.7), 62.0], ["JunkMotor", Vector3(-0.7, -8.2, 150.95), 30.0], ["CableCoil", Vector3(6.0, -8.85, 135.4), 0.0], ["Canister", Vector3(-4.6, -8.6, 134.6), 0.0],
	# One left boot, a step before the plates of the first mouth, its toe towards it. On them the mouth would have it as soon as it woke.
	[BOOT, Vector3(-11.0, 0.03, 27.2), 90.0],
	# And what whoever sat in the cabin left there.
	["JunkBootRight", Vector3(16.3, 8.18, 37.2), 130.0], ["Breather", Vector3(16.9, 8.20, 39.5), 200.0],
]
## What stopped the works, laid out on a cloth on the crew's counter: kind, place on the counter, yaw on it.
const KEPT: Array = [["PartFuse", Vector3(-0.31, 0.965, 0.06), 4.0], ["PartRelay", Vector3(-0.07, 0.965, 0.07), -3.0], ["Grip", Vector3(0.26, 0.960, 0.02), 8.0]]
## Two sleds, warm since the power went: place, yaw, roll, and what they are in the way of. The first slid off the run. The second is
## still on it, at the door, and MillSleds says where.
const WRECKS := {
	"car1": {"at": Vector3(-1.2, 0.0, 25.0), "yaw": 24.0, "roll": 0.0, "blocks": "drive"},
	"car2": {"at": Vector3(0.0, 0.0, 93.88), "yaw": -90.0, "roll": 0.0, "blocks": "blast"},
}
## What is said when one is gone from where it was.
const CLEARED := {"car1": "Nothing is jammed under the mill now.", "car2": "The doors' track is clear."}
## Each sled's pieces: model, place, weight on the cutter in seconds.
const CAR: Array = [["SledLeft", Vector3.ZERO, 1.6], ["SledRight", Vector3.ZERO, 1.6], ["SledCell", Vector3(-0.60, 0, 0), 1.2], ["SledCell", Vector3(0.60, 0, 0), 1.2], ["SledKeel", Vector3.ZERO, 1.6]]
## Each lid clamps the cell under it: cut the lid and both are loose.
const CLAMPS := {0: 2, 1: 3}
## Where a flask stands to be filled, beside the cold windows, and where the last load lay on the sled at the door.
const FLASK_AT := Vector3(2.35, 0.0, 0.40)
const LOADED: Array[Vector3] = [Vector3(0.0, 0.440, 93.32), Vector3(0.0, 0.440, 94.44)]


## H-4, and what came down on it: the old crane, its trolley beam, the pipe and the power lead it tore
## out on the way, and the hoist chain that never let go.
const H4_AT := Vector3(-11.4, 0, 54.0)
const H4_YAW := 0.0
## Where the hoist winds its chain in.
const WINCH := Vector3(-8.2, 13.3, 50.9)
const HUSK_AT := Vector3(-14.0, 0.2, 51.6)


static func wreck() -> Dictionary:
	var top := Vector3(-17.0, 7.1, 55.4); var foot := Vector3(-10.05, 0.32, 54.5)
	var on := func(x: float) -> Vector3: return top.lerp(foot, (x - top.x) / (foot.x - top.x))
	var tore: Vector3 = on.call(-15.7)
	var front := Vector3(-12.5, 2.45, 50.4); var back := Vector3(-11.0, 1.98, 57.6); var lies := front.lerp(back, 0.64); var prop := Vector3(-14.9, 0.03, 56.4); var stay := Vector3(-10.5, 0.03, 58.3); var drape := Vector3(-14.6, 5.0, 53.2); var over: Vector3 = on.call(-13.0) + Vector3(0, 0.34, 0)
	var parts := [MillSteel.between("girder", top, foot), MillSteel.between("beam", front, back), MillSteel.between("tube", prop, on.call(-14.9)), MillSteel.between("tube", stay, back - Vector3(0, 0.06, 0.2)),
		MillSteel.between("pipe", Vector3(-16.55, 6.75, 48.4), tore + Vector3(0.1, 0.1, -0.2), true), MillSteel.between("pipe", tore + Vector3(0.1, 0.1, 0.1), Vector3(-16.6, 6.7, 61.4), true), MillSteel.between("tube", Vector3(-16.6, 6.7, 48.7), Vector3(-16.95, 7.72, 48.7)), MillSteel.between("tube", Vector3(-16.6, 6.7, 61.1), Vector3(-16.95, 7.72, 61.1)),
		MillSteel.between("chain", front + Vector3(0, 0.1, 0.15), WINCH), MillSteel.between("lead", Vector3(-16.9, 7.7, 51.2), drape, true), MillSteel.between("lead", drape, over, true), MillSteel.between("lead", over, front.lerp(back, 0.42) + Vector3(0, 0.15, 0), true)]
	var joins := [[0, 1, lies], [0, 2, on.call(-14.9)], [1, 3, back], [0, 4, tore], [0, 5, tore], [4, 6, Vector3(-16.6, 6.7, 48.7)], [5, 7, Vector3(-16.6, 6.7, 61.1)], [1, 8, front], [9, 10, drape], [0, 10, over], [10, 11, over], [1, 11, front.lerp(back, 0.42)]]
	var pins: Array = MillSteel.weld(top, Vector3.UP) + MillSteel.weld(foot - Vector3(0, 0.3, 0), Vector3.UP) + MillSteel.weld(prop, Vector3.UP) + MillSteel.weld(stay, Vector3.UP) + MillSteel.weld(Vector3(-16.95, 7.72, 48.7), Vector3.UP) + MillSteel.weld(Vector3(-16.95, 7.72, 61.1), Vector3.UP)
	pins.append({"at": WINCH, "holds": 16000.0, "to": "winch"}); pins.append({"at": Vector3(-16.9, 7.7, 51.2), "holds": 900.0, "to": "hull"}); return MillSteel.whole(parts, joins, pins)


## Whether there is anything to say of a thing when it is first picked up: of scrap there is not.
static func tells(kind: String) -> bool: return ITEMS[kind][4] not in ["Scrap", "Heavy scrap", "Shut"]


## Doors nobody is going to open, and other things there is no use for but to have them in hand, and what there is to say for it: the middle of each, how far it reaches, and the words.
const SHUT: Array = [
	[Vector3(-9.0, 9.1, 0.8), Vector3(0.8, 1.3, 0.8), "Shut from the crew's side. The way round is down the hall."],
	[Vector3(9.0, 9.1, 0.8), Vector3(0.8, 1.3, 0.8), "Stuck fast. The frame has moved."],
	[Vector3(-1.02, 1.1, 0.5), Vector3(0.7, 1.3, 0.6), "Bolted on the far side. The pipes behind it have no room for anyone now."],
	[Vector3(-19.3, 1.1, 44.0), Vector3(1.3, 1.3, 0.9), "Locked. It opens from the other side."],
	[Vector3(19.3, 1.1, 68.0), Vector3(1.3, 1.3, 0.9), "Locked. It opens from the other side."],
	[Vector3(-19.3, 9.1, 60.0), Vector3(1.3, 1.3, 0.9), "Locked. It opens from the other side."],
	# What the crew left along the wall of their hall, alcove by alcove, as tools/blender/quarters.py has it.
	[Vector3(13.4, 1.3, 110.5), Vector3(0.9, 1.2, 2.1), "Taken off and left. Whoever these belonged to went somewhere warm."],
	[Vector3(13.4, 1.8, 119.2), Vector3(0.9, 0.6, 0.85), "Seed, in paper. Every packet has a year on it, and the last of them are all in one hand."],
	[Vector3(13.4, 1.8, 127.0), Vector3(0.9, 0.6, 0.6), "There is a gap on the shelf beside it, one book wide. Somebody did as they were told."],
	[Vector3(13.4, 1.8, 124.9), Vector3(0.9, 0.6, 1.5), "The pages have grown together. Nothing here opens any more."],
	[Vector3(13.4, 1.7, 130.5), Vector3(0.9, 0.5, 2.1), "Every cup hangs over its own number."],
	[Vector3(13.4, 1.8, 136.9), Vector3(0.9, 0.6, 0.7), "Emptied, and then wiped clean."],
	[Vector3(13.4, 1.8, 139.1), Vector3(0.9, 0.7, 0.75), "A hatch lid, a cable tray and four winding wires. It is nearly in tune.", "note"],
	[Vector3(13.4, 1.8, 140.9), Vector3(0.9, 0.6, 1.0), "T. made a move and left word of it. Nobody has answered."],
	[Vector3(13.4, 1.4, 145.5), Vector3(0.9, 1.1, 2.1), "Locked. What is in there is nobody's business but theirs."],
	[Vector3(13.4, 1.8, 150.5), Vector3(0.9, 0.6, 2.1), "A place for everybody's blanket. One of them was not wanted."],
	[Vector3(13.4, 1.8, 155.4), Vector3(0.9, 0.6, 2.1), "Each tool is drawn round, so that one that is gone can be seen to be."],
	[Vector3(0.24, 0.05, 156.95), Vector3(0.28, 0.2, 0.28), "Water, to the brim, and clean. Nobody poured that a hundred years ago.", "drip"],
]


## What a thing says to whoever tries it at `p`, and how it sounds if not like a knock on a plate: [words, sound], or nothing.
static func shut(p: Vector3) -> Array:
	for d: Array in SHUT: var off := (p - (d[0] as Vector3)).abs(); if off.x < d[1].x and off.y < d[1].y and off.z < d[1].z: return [d[2], d[3] if d.size() > 3 else ""]
	return []


## Lengths lying about that nobody has a use for yet: shape, metres, place, yaw.
const LENGTHS: Array = [["beam", 2.6, Vector3(-14.8, 0.2, 60.6), 20.0], ["tube", 3.2, Vector3(-13.6, 0.1, 47.0), -35.0], ["beam", 1.8, Vector3(-8.6, 0.2, 59.4), 70.0], ["tube", 2.2, Vector3(-15.6, 0.1, 57.6), 80.0], ["beam", 3.6, Vector3(-0.9, -7.55, 149.5), 35.0]]


## Sockets that still have the cap that was made for them, hanging from its chain: which machine, and which of its ports.
const CAPPED: Array = [["hall", 1], ["lance", 1], ["post1", 2], ["post4", 2]]
## Who built each machine, on a plate riveted to it, and what is struck and read on the older ones: the plate (drawn in tools/blender/mills.py and boards.py), the machine, where on it, and how far the face it is on lies back.
const PLATES := [["MakerPilot", "pilot", Vector3(0.22, 1.60, -0.446), 0.0], ["MakerGive", "printer", Vector3(-1.52, 1.93, 2.023), 0.0], ["MakerDrive", "drive", Vector3(0.41, 1.165, 0.363), 0.0],
	["MakerCold", "coolant", Vector3(1.0, 0.6802, 0.0151), -4.9], ["MakerMaw", "grinder", Vector3(-2.94, 3.812, 2.4001), -3.8], ["MakerMaw", "grinder2", Vector3(-2.94, 3.812, 2.4001), -3.8],
	["PalmMaw", "grinder", Vector3(2.94, 0.98, 2.905), 0.0], ["PalmMaw", "grinder2", Vector3(2.94, 0.98, 2.905), 0.0], ["PalmGive", "printer", Vector3(1.52, 1.00, 2.125), 0.0],
	["SignMetal", "printer", Vector3(-2.86, 0.80, 1.965), 0.0], ["SignCopper", "printer", Vector3(-2.14, 0.80, 1.965), 0.0], ["SignChips", "printer", Vector3(2.14, 0.80, 1.965), 0.0], ["SignResin", "printer", Vector3(2.86, 0.80, 1.965), 0.0]]


static func basis_of(id: String) -> Basis: return Basis(Vector3.UP, deg_to_rad(MACHINES[id].yaw))
static func place(id: String, local: Vector3) -> Vector3: return MACHINES[id].at + basis_of(id) * local


## Where a plug sits in a socket: its place, with -z going in. Ports are "power", "out" or "ring".
static func port(id: String, n: int) -> Transform3D:
	var list: Array; var at: Vector3; var turn := Basis.IDENTITY
	match id:
		"ring": list = PHASE_IN; at = RING_AT
		"phases": list = PHASE_OUT; at = MACHINES.drive.at; turn = basis_of("drive")
		_: list = MACHINES[id].ports; at = MACHINES[id].at; turn = basis_of(id)
	var b := turn * Basis(Vector3.UP, deg_to_rad(list[n][1])); return Transform3D(b, at + turn * (list[n][0] as Vector3))


## How many sockets it has. What is looked at need not be a machine of the hall at all: the loader has none.
static func ports(id: String) -> int: return 3 if id in ["ring", "phases"] else (MACHINES[id].ports as Array).size() if MACHINES.has(id) else 0
