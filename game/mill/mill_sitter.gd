class_name MillSitter
extends RefCounted
## The droid at the last bed of the Parasol, as cold as the ward. It is woken as it woke people: the trunk first, a little at a time, and by
## somebody who stays. Too much, and the plate over it swells while what is under it cannot; limbs first, and they pull on a middle that will
## not give. Either way something cracks aloud and it has to settle. Nothing is lost for good. Rules only.

enum {CHEST, HEAD, ARMS, LEGS}
const PARTS := 4
## Kelvins: as it is found, where steel stops being brittle, and where each part of it is fit to move.
const FOUND := 90.0
const GIVES := 210.0
const FIT := 283.0
const LIMBS := 255.0
## Joules that warm each part by a degree, square metres of it that can be shone on, and watts each limb draws from the trunk for a degree.
const HOLDS: Array[float] = [14000.0, 3000.0, 4000.0, 6000.0]
const SKIN: Array[float] = [0.18, 0.05, 0.08, 0.14]
const DRAWS: Array[float] = [0.0, 3.0, 3.5, 4.0]
const TAKES := 0.7
## Watts to a square metre that brittle steel can stand, how far a limb may be ahead of the trunk, and seconds of either before it cracks.
const HARSH := 4000.0
const AHEAD := 14.0
const STANDS := 2.5
## Seconds to settle. All of this is hurried, as the ice aboard the Kettle is: eighteen hours would be nearer the truth.
const SETTLES := 40.0
const HASTE := 60.0
## Watts it loses for each degree over what is round it, under a blanket.
const LOSES := 0.35

var warm: Array[float] = [FOUND, FOUND, FOUND, FOUND]
var awake := false
## Seconds until it has settled, after a crack.
var sore := 0.0
var _strains := 0.0


func cracked() -> bool: return sore > 0.0
## How far on it is: nothing, a tick now and then, its head comes up, its hand opens, and awake.
func stirs() -> int: return 4 if awake else 3 if warm[ARMS] >= GIVES else 2 if warm[HEAD] >= GIVES else 1 if warm[CHEST] >= GIVES * 0.7 else 0


## So many watts to a square metre on each part of it. True when it has just cracked.
func step(light: Array[float], dt: float) -> bool:
	if awake: return false
	var time := dt * HASTE; var got: Array[float] = [0.0, 0.0, 0.0, 0.0]
	for k in PARTS: got[k] = (light[k] * SKIN[k] * TAKES if sore <= 0.0 else 0.0) - LOSES * (warm[k] - FOUND) * SKIN[k]
	for k in range(1, PARTS): var goes := DRAWS[k] * (warm[CHEST] - warm[k]); got[k] += goes; got[CHEST] -= goes
	for k in PARTS: warm[k] = maxf(FOUND, warm[k] + got[k] * time / HOLDS[k])
	if sore > 0.0: sore = maxf(0.0, sore - dt); return false
	var wrong := warm[CHEST] < GIVES and light[CHEST] > HARSH
	for k in range(1, PARTS): if warm[CHEST] < GIVES and warm[k] > warm[CHEST] + AHEAD: wrong = true
	_strains = _strains + dt if wrong else maxf(0.0, _strains - dt)
	if _strains > STANDS: _strains = 0.0; sore = SETTLES; return true
	awake = warm[CHEST] >= FIT and warm[HEAD] >= LIMBS and warm[ARMS] >= LIMBS and warm[LEGS] >= LIMBS
	return false


func save() -> Dictionary: return {"warm": warm.duplicate(), "awake": awake, "sore": sore}
static func sound(d: Variant) -> bool: return d is Dictionary and d.get("warm") is Array and d.warm.size() == PARTS and d.warm.all(func(k: Variant) -> bool: return MillSim._num(k) and k >= 0.0 and k < 1000.0) and d.get("awake") is bool and MillSim._num(d.get("sore")) and d.sore >= 0.0 and d.sore <= SETTLES
func restore(d: Dictionary) -> void: warm.assign(d.warm); awake = d.awake; sore = d.sore; _strains = 0.0
