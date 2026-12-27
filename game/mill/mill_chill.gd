class_name MillChill
extends RefCounted
## How warm a droid is. In air, or in the light of a near sun, it keeps itself so and none of this matters. Far out in the dark it gives off
## more than it makes, unless it wears a coat that shines. Rules only: what is seen of it is the game's business.

## As it should be, where joints begin to drag, and where they stop.
const FULL := 290.0
const STIFF := 262.0
const SEIZES := 226.0
## Joules to warm all of one by a degree, what one makes by being awake, and its skin in square metres: all of it, and as seen from one side.
const HOLDS := 75.0 * 700.0
const MAKES := 200.0
const SKIN := 2.0
const SIDE := 0.6
## How well bare plates give heat off and take it up, and how well foil does.
const BARE := 0.9
const FOIL := 0.1
const GLOWS := 5.67e-8
## Nearer to a hot thing than this one is not.
const NEAREST := 0.6
## In air it is as good as new in so many seconds. How slow one is at the last, beside one's own pace.
const MENDS := 40.0
const SLOWEST := 0.35

var warm := FULL


## Watts to the good, or the bad: with all round it so warm, and each hot thing [how far off, watts it gives off every way].
static func gains(warm_: float, round_: float, hot: Array, coat: bool) -> float:
	var skin := FOIL if coat else BARE; var got := MAKES + skin * GLOWS * SKIN * (pow(round_, 4.0) - pow(warm_, 4.0))
	for h: Array in hot: got += skin * SIDE / (4.0 * PI * pow(maxf(h[0], NEAREST), 2.0)) * float(h[1])
	return got


## So long out in the dark. It never gets hotter than it should be, for what is over it sheds.
func out(dt: float, round_: float, hot: Array, coat: bool) -> void:
	var left := dt
	while left > 0.0: var some := minf(left, 20.0); left -= some; warm = clampf(warm + gains(warm, round_, hot, coat) * some / HOLDS, minf(round_, FULL), FULL)
## So long where there is air, or sun.
func in_air(dt: float) -> void: warm = minf(FULL, warm + (FULL - SEIZES) * dt / MENDS)


## 0 as it should be, 1 when it stops.
func cold() -> float: return clampf(inverse_lerp(FULL, SEIZES, warm), 0.0, 1.0)
func seized() -> bool: return warm <= SEIZES
## How fast one goes, beside how one should.
func pace() -> float: return lerpf(1.0, SLOWEST, clampf(inverse_lerp(STIFF, SEIZES, warm), 0.0, 1.0))
