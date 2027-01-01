// A thing with a skin of its own, in three layers. A scan of what it is made of, laid on by the thing's own page, so that it is cut and
// turned as real plate is. What a hundred years did, from the page bake.py wrote (red: near a corner, green: shut in, blue: open to the
// room). And the light that comes off everything else in the room, which bake.py worked out by following it round.
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
#ifdef OUTSIDE
// Out where there is no air: the planet's face lights what the sun does not, and no dust has ever settled.
#include "res://kit/harrow_near.gdshaderinc"
#endif
#ifdef SHAFT
// Under the Parasol's shade, where the sun comes round.
#include "res://kit/shaft.gdshaderinc"
uniform float bleaches = 0.0;                // how far the sun can take its colour
#endif
#ifdef RING
// Out at the Gate's ring.
#include "res://kit/ring.gdshaderinc"
uniform float ends_at = -1.0e6;              // cloth that is wound up past here is not there, metres along the twelfth
#endif
#ifdef SEWN
// The boat's cloth passage, and the strips cut from the same cloth.
#include "res://kit/lantern.gdshaderinc"
varying vec2 sewn;                           // where on itself, metres: round the passage and along it, or across a strip and down it
varying vec3 stood;
const float LONG = 0.50;                     // a bay, between two hoops
uniform float blown = 1.0;                   // is there air in it: without, it hangs in between the hoops
#endif
#ifdef STRIPS
instance uniform vec2 swung = vec2(0.0);     // how far its hem has been pushed: along the way out, and across it
varying float bent;
const float HANGS = 2.36;
#endif
#ifdef HUNG
// What the Kettle is wrapped in: woven cloth that has hung in the sun for a hundred years.
varying vec3 on_her; varying vec3 turned;    // where on her, and which way it faces there: she does not turn, but whoever looks may be lying otherwise
varying vec3 sheet;                          // where on its own sheet, metres, for her page has it cut up; and 1 where that was laid flat, 0 where it is only gathered
varying float had;                           // how much sun it had in all that time, 1 square to it: tools/blender/kettle_out.py, weathered()
uniform float square = 0.0;                  // it is stitched down in squares of so many metres, on to the sheets under it; nought: not at all
uniform float square_from = 0.0;             // where along her the first seam lies
const vec3 SUNWARD = vec3(-0.225, 0.614, 0.757);
const vec4 RAILS = vec4(2.80, -13.905, -19.245, 0.018); // the two along her way: how high, the z of each, and how much of the sun each kept off, metres; from x 5.4 to 33.6
float dice3(vec3 c) { return fract(sin(dot(c, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float dice2(vec2 c) { return dice3(vec3(c, 1.7)); }
// How cloth lies that is stitched to what is under it. Which way it leans, along its sheet and across, at `q`; and in `told`: how far off a seam, how far off
// the seam that crosses there, how much of a seam that bit is, and how far off the tie at the nearest corner. `px`: how many metres a dot of the picture is there.
vec2 quilted(vec2 q, float lot, float px, out vec4 told) {
	q += vec2(0.0045 * sin(q.y * 2.3 + lot * 40.0) + 0.0020 * sin(q.y * 9.1 + lot * 90.0), 0.0045 * sin(q.x * 2.1 + lot * 70.0) + 0.0020 * sin(q.x * 8.3 + lot * 20.0)); // nobody sews a straight line
	vec2 c = floor(q / square + 0.5); vec2 d = q - c * square; vec2 cell = floor(q / square); vec2 f = q / square - cell; vec2 off = abs(d); vec2 to = vec2(d.x < 0.0 ? -1.0 : 1.0, d.y < 0.0 ? -1.0 : 1.0);
	float full = mix(0.30, 1.30, dice2(cell + lot * 50.0)); // no two of them as full
	// Every third seam is where two lengths of cloth meet, and goes through to what is under it; those between only hold the sheets together, and have let go in places.
	vec2 joint = step(vec2(0.5), 1.0 - mod(abs(c), 3.0)); vec2 bit = vec2(dice2(vec2(c.x, cell.y) + lot), dice2(vec2(cell.x, c.y) + lot + 0.5)); vec2 grade = mix(mix(vec2(0.06), vec2(0.62), bit * bit), mix(vec2(0.75), vec2(1.0), bit), joint);
	vec2 lean = 0.045 * full * vec2(cos(f.x * PI) * sin(f.y * PI), sin(f.x * PI) * cos(f.y * PI));
	// From far off a seam is only how the cloth rolls down into it, as wide as a dot or two of the picture or it would crawl.
	float lip = clamp(px * 1.3, 0.020, 0.090); vec2 fall = exp(-off / lip); lean += 0.250 * sqrt(0.020 / lip) * full * grade * to * fall * (1.0 - fall.yx) * smoothstep(0.12, 0.05, px);
	// And on a few of the ties something pulls: from those long straight folds fan out, as far as the next joint and past it.
	{ vec2 e = floor(q / square / 3.0 + 0.5); vec2 o = q - e * square * 3.0; float pull = dice2(e + lot * 17.0);
		if (pull > 0.55) { float far_ = length(o) + 1e-4; float way_ = atan(o.y, o.x); float n = 4.0 + floor(dice2(e.yx + lot) * 4.0); float at_ = way_ * n + pull * 50.0 + 1.2 * sin(way_ * 2.0 + pull * 23.0);
			float deep = smoothstep(-0.5, 1.0, sin(way_ + pull * 91.0)); // and not to every side alike
			lean += vec2(-o.y, o.x) / far_ * 0.020 * deep * cos(at_) * (n + 2.4 * cos(way_ * 2.0 + pull * 23.0)) / (far_ + 0.10) * exp(-far_ / (square * 1.4)) * smoothstep(0.0, 0.10, far_) * smoothstep(square * 1.5, square * 1.1, max(abs(o.x), abs(o.y))) * smoothstep(0.10, 0.04, px); } }
	float broad = smoothstep(0.060, 0.020, px);
	if (broad > 0.0) { // From those that go through, where it was drawn tight, longer folds go out into it, a hand's breadth or two apart; and each is straight.
		vec2 e = floor(q / square / 3.0 + 0.5); vec2 o = q - e * square * 3.0; vec2 t = q.yx; vec2 k = vec2(dice2(vec2(e.x, 5.0) + lot), dice2(vec2(e.y, 6.0) + lot)) * 50.0;
		vec2 turn = t * 38.0 + 2.1 * sin(t * 7.7 + k) + 1.6 * sin(t * 3.1 + k * 1.9); vec2 by = 38.0 + 16.2 * cos(t * 7.7 + k) + 5.0 * cos(t * 3.1 + k * 1.9);
		vec2 long_ = 0.13 + 0.09 * sin(t * 5.3 + k * 2.3); vec2 much = 0.0046 * smoothstep(-0.5, 0.9, sin(t * 2.3 + k * 1.3) + 0.6 * sin(t * 6.7 + k)) * exp(-abs(o) / long_) * smoothstep(vec2(0.0), vec2(0.03), abs(o)) * broad;
		vec2 along = -much * by * sin(turn); vec2 out_ = -much / long_ * sign(o) * cos(turn); lean += out_ + along.yx;
	}
	// Between one stitch and the next few it puckers, square to the seam, here and there along it.
	float near_ = smoothstep(0.016, 0.005, px);
	if (near_ > 0.0) {
		vec2 t = q.yx; vec2 k = vec2(dice2(vec2(c.x, 3.0) + lot), dice2(vec2(c.y, 8.0) + lot)) * 40.0;
		vec2 turn = t * 118.0 + 1.7 * sin(t * 29.0 + k) + 2.4 * sin(t * 11.3 + k * 1.7); vec2 by = 118.0 + 49.3 * cos(t * 29.0 + k) + 27.1 * cos(t * 11.3 + k * 1.7);
		vec2 long_ = 0.026 + 0.018 * sin(t * 17.0 + k * 2.1); vec2 much = 0.0010 * smoothstep(-0.9, 0.7, sin(t * 6.1 + k * 0.7) + 0.5 * sin(t * 14.3 + k)) * exp(-off / long_) * near_ * (0.35 + 0.65 * grade);
		vec2 along = -much * by * sin(turn); vec2 out_ = -much / long_ * to * cos(turn); lean += out_ + along.yx;
		// And where two seams cross it is tied through, and pulled: straight creases go out from there, on some of them far and on most hardly.
		float far_ = length(d); float pull = dice2(c + lot * 9.0); float reach = mix(0.030, 0.105, pull * pull); float way_ = atan(d.y, d.x); float n = 5.0 + floor(dice2(c.yx + lot) * 4.0);
		float bend_ = (cos(way_ * n + pull * 30.0 + 0.9 * sin(way_ * 2.0 + pull * 9.0)) * (n + 1.8 * cos(way_ * 2.0 + pull * 9.0))); vec2 round_ = vec2(-d.y, d.x) / (far_ + 1e-4);
		lean += round_ * 0.0017 * bend_ / (far_ + 0.012) * exp(-far_ / reach) * near_ * smoothstep(0.5, 0.3, max(off.x, off.y) / square);
	}
	told = vec4(min(off.x, off.y), max(off.x, off.y), off.x < off.y ? grade.x : grade.y, length(d));
	return lean;
}
#endif
#ifdef CAST
#include "res://kit/cast.gdshaderinc"
#endif
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic; // chips, scratches, blotches, what has run down
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
#ifdef FOLDS
uniform sampler2D folds : repeat_disable, filter_linear_mipmap_anisotropic; // which way cloth faces, thread by thread, in the thing's own axes
uniform bool moves = false;                  // or, of cloth that moves, from how it lies there: across the page, up it, and out of it
#endif
uniform sampler2D lamps : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform sampler2D stair : repeat_disable, filter_linear_mipmap, hint_default_black;
uniform bool by_air = false;                 // lit by the light in the air, not by a page: for places too big to have one
uniform vec3 colour = vec3(0.5);             // what it comes to on the whole, in linear light
uniform vec3 under = vec3(0.30, 0.29, 0.27); // what shows where the top coat has gone, and whether that is bare metal
uniform float under_metal = 1.0;
uniform float grain = 1.0;                   // how much of the scan's own light and dark is kept
uniform float across = 24.0;                 // how many metres the page is across
uniform float metres = 1.0;                  // how many the scan is
uniform float rough = 0.5;
uniform float metal = 0.0;
uniform float sheen = 0.5;                   // how much of a lamp the top coat throws back: less for paint that was matt from the tin
uniform float bump = 1.0;
uniform float leathery = 0.0;                // its scan has the grain of moulded plastic, which paint on steel has not: gone by the time one's nose is on it
uniform float wear = 0.0;                    // how far its corners have gone
uniform float chips = 0.0;                   // and how much of it has been knocked off elsewhere
uniform float dirt = 0.6;
uniform float walked = 0.0;                  // boots: what stands up of it is rubbed bright where people went
uniform vec2 lane = vec2(0.0, 100.0);        // and that is down the middle here, this far across the room and this far to either side
uniform vec4 footways[7]; uniform int footways_many = 0; // or along these, each from one place to another as the hall has them (x, z, x, z)
uniform float from_it = 0.0;                 // how far off it, in metres, the light in the air is asked: what hangs a hand from a window would else be told of the air outside
uniform float rime = 0.0;                    // how cold it is, 0 to 1: so far has ice grown out of the air, round the places where the cold comes out
uniform vec3 rime_from[5]; uniform float rime_reach = 0.4; // past two metres it is not frost but a crust
uniform float frost = 0.0;                   // hoar just laid down on bare metal, 0 to 1: at its edges first, then all over
#if defined(PLAN) || defined(FALLEN)
const vec3 DUST = vec3(0.196, 0.183, 0.158);  // skin, cloth and paint, a hundred years dry
#endif
#ifdef FALLEN
uniform float fallen = 0.8;                  // how much dust lies on what looks up of it
uniform float rubbed = 0.0; uniform float rubbed_at = 0.0; uniform float rubbed_wide = 0.6; // and where along x people leaned on it, which kept it bare
varying float looks_up;
varying vec3 lies_at;
#endif
#ifdef PLAN
// The weigh house's floors: what feet, loads and brooms did to each hand's breadth of them, tools/weigh_plan.py. Red: trodden; green: packed dirt; blue: scored.
uniform sampler2D plan : repeat_disable, filter_linear_mipmap_anisotropic;
uniform float laid = 0.0;                    // 1 for the deck itself, whose joints and screws are drawn by where they lie
varying vec3 lies_at;                        // where in the house
#endif
#ifdef STRIP
uniform float gone = 0.0;                    // taken apart: how much of it has gone. Whole parts loosen one after another, hot where they part
uniform float heat = 1.0;                    // and how hot: what is done in the reclaim's own light is 1
uniform vec2 layers = vec2(0.0);             // or from the top down, as the printer makes it from the bottom up: where it stands, and how high it is
#endif
instance uniform float which = 0.0;          // of several made alike, which one: no two were knocked in the same place
instance uniform float stopped = 0.0;        // one's own hands, a hand's breadth from the lens in full sun: how much less of it they give back
const float COPIES = 100.0;                  // from here on it is one of many loose things alike, see mill_item.gd: they were not used alike either
#ifdef SAT
varying float sat;                           // cloth that was sat on: how much, tools/blender/commons_deck.py
varying vec3 on_it; varying vec3 off_it;     // and where on it one is: cut up for its page, it is still one cloth
#endif
varying float astray;
varying vec3 nrm;
varying float part;
varying vec3 pos;
#if defined(RING) && defined(FOLDS)
varying vec3 on_it;                          // where on its own breadth of cloth, metres: x along the blind, z across it
#endif

vec2 shift(float k) { return fract(sin(vec2(k * 127.1 + 3.7, k * 311.7 + 9.2)) * 43758.5453); }

void vertex() {
#ifdef CURLS
	{ // Two metals, one on the other: warm, the one is longer than the other. How far round it comes by its end is in INSTANCE_CUSTOM.x.
		float turn = INSTANCE_CUSTOM.x; float s = max(VERTEX.z, 0.0); float round_ = turn / 0.86; float a = s * round_;
		if (s > 0.0 && abs(round_) > 0.001) { vec2 on_ = vec2((1.0 - cos(a)), sin(a)) / round_; vec2 n = vec2(cos(a), -sin(a)); float up = VERTEX.y; VERTEX.y = on_.x + n.x * up; VERTEX.z = on_.y + n.y * up; NORMAL = vec3(NORMAL.x, NORMAL.y * n.x + NORMAL.z * sin(a), NORMAL.z * cos(a) + NORMAL.y * n.y); }
	}
#endif
#ifdef SEWN
	sewn = vec2(UV.x, 1.0 - UV.y); stood = VERTEX;
#endif
#ifdef SOCK
	{ float t = clamp(sewn.y / LONG, 0.0, 1.0); float arch = 4.0 * t * (1.0 - t); vec3 off = normalize(vec3(0.0, NORMAL.yz) + vec3(0.0, 0.0001, 0.0)); VERTEX -= off * (1.0 - blown) * arch * (0.115 + 0.040 * sin(sewn.x * 3.1 + which) + 0.020 * sin(sewn.x * 9.7)); }
#endif
#ifdef STRIPS
	{ float t = clamp(sewn.y / HANGS, 0.0, 1.0); float f = pow(t, 1.6); VERTEX.x += swung.x * f; VERTEX.z += swung.y * t; VERTEX.y += (swung.x * swung.x + swung.y * swung.y) * 0.30 * t; bent = atan(swung.x * 1.6 * pow(t, 0.6) / HANGS); }
#endif
#ifdef HUNG
	on_her = VERTEX; turned = NORMAL; sheet = vec3(UV.x, 1.0 - UV.y, COLOR.r); had = COLOR.g;
#endif
#ifdef CAST
	mine = VERTEX;
#endif
	astray = (VERTEX.x - lane.x) / lane.y;
	nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	part = COLOR.b; pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
#if defined(PLAN) || defined(FALLEN)
	lies_at = VERTEX;
#endif
#ifdef SAT
	sat = 1.0 - COLOR.r; on_it = VERTEX; off_it = NORMAL;
#endif
#ifdef FALLEN
	looks_up = min(NORMAL.y, nrm.y); // turned over since, a thing has lost it
#endif
#if defined(RING) && defined(FOLDS)
	on_it = VERTEX;
#endif
}

#if defined(PLAN) || defined(STILL) || defined(FALLEN)
float tossed(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float grit(vec2 p) { vec2 c = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(tossed(c), tossed(c + vec2(1.0, 0.0)), f.x), mix(tossed(c + vec2(0.0, 1.0)), tossed(c + vec2(1.0, 1.0)), f.x), f.y); }
// Straight thin scratches, a hand long or less, most of them lying the way things were pushed: 0 to 1.
float drawn_over(vec2 p) {
	float sum = 0.0; float px = fwidth(p.x) + fwidth(p.y);
	for (int k = 0; k < 4; k++) {
		float turn = vec4(1.45, 1.75, 1.22, 0.35)[k]; vec2 q = mat2(vec2(cos(turn), -sin(turn)), vec2(sin(turn), cos(turn))) * p + float(k) * 7.3; vec2 size = vec2(0.24, 0.055);
		float row = floor(q.y / size.y); q.x += tossed(vec2(row, float(k))) * size.x; vec2 c = vec2(floor(q.x / size.x), row); vec2 in_ = q - c * size; float h = tossed(c + float(k) * 19.0); float h2 = tossed(c.yx + 5.0 + float(k) * 3.0);
		if (h > 0.55) continue;
		float long_ = mix(0.02, 0.11, h2 * h2); float along = abs(in_.x - 0.12) / long_; float across_ = abs(in_.y - 0.0275 - (h - 0.27) * 0.14 * (in_.x - 0.12)); float thin_ = mix(0.00025, 0.0007, h2);
		sum += smoothstep(thin_ + px * 0.7, thin_, across_) * min(1.0, thin_ * 2.0 / max(px, 0.00001)) * smoothstep(1.0, 0.5, along) * (0.35 + 0.65 * tossed(c + 41.0));
	}
	return min(sum, 1.0);
}
#endif

void fragment() {
#ifdef RING
	if (pos.x - ground.x < ends_at) discard;
#endif
#ifdef SEWN
	vec2 at = sewn + 3.0;                    // cut into pieces for its page, it is still one cloth
#elif defined(HUNG)
	vec2 at = sheet.xy;
#else
	vec2 at = UV2 * across;
#endif
#ifdef SAT
	{ vec3 to_ = abs(off_it); at = (to_.y > max(to_.x, to_.z) ? on_it.zx : to_.x > to_.z ? on_it.zy : on_it.xy) + 3.0; }
#endif
	vec2 dx = dFdx(at); vec2 dy = dFdy(at);
	vec2 own = shift(floor(part * 211.0) + 1.0 + which);
	float worn = wear; float knocks = chips; float dirty = dirt; float faded = 1.0;
	if (which >= COPIES) { vec3 lot = fract(which * vec3(0.6180340, 0.7548777, 0.5698403)); worn += step(0.001, wear) * mix(-0.10, 0.75, lot.x * lot.x); knocks += step(0.001, wear) * 0.26 * lot.x * lot.y; dirty *= mix(0.4, 2.6, lot.y * lot.y); faded = mix(0.60, 1.10, lot.z); }
#if defined(RING) && defined(FOLDS)
	vec2 soft_x = vec2(0.035, 0.0); vec2 soft_y = vec2(0.0, 0.035); // looked up as if from further off: a stain with a sharp edge is one that dried, and nothing here was ever wet
#else
	const vec2 soft_x = vec2(0.0); const vec2 soft_y = vec2(0.0);
#endif
	vec4 far = textureGrad(age, at * 0.13 + own, dx * 0.13 + soft_x, dy * 0.13 + soft_y);
	// A picture laid edge to edge shows where it repeats, so two copies lie at different shifts and a slow noise wanders between them.
#ifdef HUNG
	float nx = at.x * 0.71 + 1.3 * sin(at.y * 0.53); float ny = at.y * 0.83 + 1.7 * sin(at.x * 0.37); float n = part * 7.0 + 1.3 * sin(nx) + 1.3 * sin(ny); float f = fract(n); // slower yet
	// And wherever two lots of it meet the join is a hand wide: any narrower and it shows, any wider and two weaves lie smeared over each other.
	vec2 steep = 1.3 * vec2(0.71 * cos(nx) + 0.629 * cos(at.x * 0.37) * cos(ny), 0.689 * cos(at.y * 0.53) * cos(nx) + 0.83 * cos(ny)); float hand_wide = min(0.15, 0.05 * length(steep));
#else
	float n = far.b * 5.0 + part * 7.0; float f = fract(n);
#endif
	vec2 u = at / metres + own; vec2 ux = dx / metres; vec2 uy = dy / metres;
	vec2 one = u + shift(floor(n)); vec2 two = u + shift(floor(n) + 1.0); 
#ifdef HUNG
	float mixed = smoothstep(0.5 - hand_wide - 1e-4, 0.5 + hand_wide + 1e-4, f);
#else
	float mixed = smoothstep(0.35, 0.65, f);
#endif
#ifdef HUNG
	// Foil is crushed a hand's reach at a time, and no two handfuls lie alike: each has its own piece of the scan, turned its own way, and where they meet is one more crease.
	mat2 crushed_to = mat2(1.0);
	if (metal > 0.5) {
		vec2 v = at / 0.55 + own; vec2 c = floor(v); float best = 9.0; vec2 mine = c;
		for (int i = 0; i < 9; i++) { vec2 e = c + vec2(float(i % 3), float(i / 3)) - 1.0; vec2 to = v - e - 0.15 - 0.7 * vec2(dice2(e), dice2(e + 31.7)); float d = dot(to, to); if (d < best) { best = d; mine = e; } }
		float its_turn = TAU * dice2(mine + 5.1); crushed_to = mat2(vec2(cos(its_turn), sin(its_turn)), vec2(-sin(its_turn), cos(its_turn)));
		one = crushed_to * (at / metres) + vec2(dice2(mine + 3.3), dice2(mine + 8.8)); two = one; mixed = 0.0; ux = crushed_to * ux; uy = crushed_to * uy;
	}
#endif
	// Over most of it only one of the two is seen, and looking up the other would cost as much as all the rest.
	vec2 mostly = mixed < 0.5 ? one : two; vec3 scan = textureGrad(diff, mostly, ux, uy).rgb; vec3 a = textureGrad(arm, mostly, ux, uy).rgb; vec3 bend = textureGrad(nor, mostly, ux, uy).xyz;
	if (mixed > 0.0 && mixed < 1.0) {
		vec2 less = mixed < 0.5 ? two : one; float much = min(mixed, 1.0 - mixed);
		scan = mix(scan, textureGrad(diff, less, ux, uy).rgb, much); a = mix(a, textureGrad(arm, less, ux, uy).rgb, much); bend = mix(bend, textureGrad(nor, less, ux, uy).xyz, much);
	}
#ifdef HUNG
	if (metal > 0.5) { vec2 l = (bend.xy * 2.0 - 1.0) * vec2(1.0, -1.0) * crushed_to; bend.xy = l * vec2(0.5, -0.5) + 0.5; } // times the turn from the left is the turn back
#endif
	vec3 mean = textureLod(diff, vec2(0.5), 16.0).rgb; float even = textureLod(arm, vec2(0.5), 16.0).g;
	vec4 near = textureGrad(age, at * 0.83 + own.yx, dx * 0.83 + soft_x, dy * 0.83 + soft_y);
#ifdef HUNG
	far = vec4(0.10, 0.0, 0.38, 0.30); near = vec4(0.24, 0.0, 0.35, 0.30); // no clouds in it: it is of one cloth, and nothing out here ever ran down it or settled
#endif
#if defined(PLAN) || defined(STILL)
	far.a = mix(0.30, far.a, STILL); near.r = mix(0.24, near.r, STILL); near.b = mix(0.35, near.b, 0.4 + 0.6 * STILL); // a coat rolled on in one go and kept swept: no clouds in it
	float wide = textureLod(arm, mostly, max(5.0, 11.0 + 0.5 * log2(max(dot(ux, ux), dot(uy, uy))))).g;
	a.g = even + (wide - even) * STILL; // the scan is of a sheet that something crawled over: none of that is wanted, neither in its shine nor in how it stands
	scan = mix(mean, scan, 0.25); bend = mix(vec3(0.5, 0.5, 1.0), bend, 0.12); float hair = 0.0;
	{ // What is wanted: the skin of rolled paint, a millimetre or two from hill to hill, seen from near by
		float far_off = max(length(dx), length(dy)); float peel = smoothstep(0.0022, 0.0006, far_off);
		if (peel > 0.0) { vec2 q = at / 0.0026; float h = grit(q); bend.xy += vec2(grit(q + vec2(0.4, 0.0)) - h, grit(q + vec2(0.0, 0.4)) - h) * 0.22 * peel; }
	}
#ifdef PLAN
	hair = drawn_over(lies_at.xz);
	a.g += hair * 0.25;
#endif
#endif
	vec3 m = texture(marks, UV2).rgb;
	{ float nose = leathery * smoothstep(1.7, 0.45, length(VERTEX)); scan = mix(scan, mean, nose); a.g = mix(a.g, even, nose); bend = mix(bend, vec3(0.5, 0.5, 1.0), nose * 0.94); }
#ifdef FOLDS
	vec3 told = texture(folds, UV2).xyz * 2.0 - 1.0;
	vec3 way, aside, up;
	if (moves) {
		vec3 px = dFdx(VERTEX), py = dFdy(VERTEX);
		vec2 ux = dFdx(UV2), uy = dFdy(UV2);
		float turn = sign(ux.x * uy.y - uy.x * ux.y);
		aside = (px * uy.y - py * ux.y) * turn; up = (px * uy.x - py * ux.x) * turn;
		aside = normalize(aside - NORMAL * dot(NORMAL, aside) + vec3(1e-7));
		up = normalize(up - NORMAL * dot(NORMAL, up) - aside * dot(aside, up) + vec3(1e-7));
		way = normalize(mat3(INV_VIEW_MATRIX) * (aside * told.x + up * told.y + NORMAL * told.z));
	} else {
		way = normalize(MODEL_NORMAL_MATRIX * told);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(way, 0.0)).xyz);
#ifdef STRIPS
	way = vec3(cos(bent) * way.x - sin(bent) * way.y, sin(bent) * way.x + cos(bent) * way.y, way.z); NORMAL = normalize((VIEW_MATRIX * vec4(way, 0.0)).xyz);
#endif
#if defined(RING) || defined(SEWN)
	if (!FRONT_FACING) { way = -way; NORMAL = -NORMAL; }
#endif
	if (moves) { // and the weave runs as the page does
		TANGENT = normalize(aside - NORMAL * dot(NORMAL, aside));
		BINORMAL = normalize(up - NORMAL * dot(NORMAL, up));
	}
#else
	vec3 way = nrm;
#endif
#ifdef HUNG
	vec4 seam = vec4(9.0); float stitched = step(0.001, square) * step(0.5, sheet.z); float px_ = max(length(vec2(dx.x, dy.x)), length(vec2(dx.y, dy.y))) * 0.7; vec2 on_seams = at - vec2(square_from, dice3(vec3(floor(part * 211.0), 5.0, 2.0)) * 3.0 * square);
	{ // Its creases are seen by which way they lean: so it has to be told which way its sheet runs there.
		vec3 px = dFdx(VERTEX), py = dFdy(VERTEX); float hand = sign(dx.x * dy.y - dy.x * dx.y);
		vec3 ax = (px * dy.y - py * dx.y) * hand; vec3 ay = (px * dy.x - py * dx.x) * hand; TANGENT = normalize(ax - NORMAL * dot(NORMAL, ax) + vec3(1e-7)); BINORMAL = normalize(ay - NORMAL * dot(NORMAL, ay) + vec3(1e-7));
		if (stitched > 0.0) { vec2 lean = quilted(on_seams, part, px_, seam); NORMAL = normalize(NORMAL - TANGENT * lean.x + BINORMAL * lean.y); way = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); } }
#endif

#ifdef STRIP
	float hold_on = clamp(part * 0.55 + near.b * 0.45 + far.b * 0.40 - 0.15, 0.02, 1.0);
	float hot_line = 0.10; if (layers.y > 0.0) { hold_on = clamp(1.0 - ((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).y - layers.x) / layers.y, 0.001, 1.0); hot_line = 0.035; }
	if (hold_on < gone) discard;
	EMISSION = (vec3(1.0, 0.42, 0.12) * smoothstep(hot_line, 0.0, hold_on - gone) * step(0.001, gone) * 9.0 + vec3(0.25, 0.75, 1.0) * gone * 0.10) * heat;
#endif

	float light = dot(scan, vec3(0.33)) / max(dot(mean, vec3(0.33)), 0.001);
	vec3 col = colour * mix(vec3(1.0), scan / max(mean, vec3(0.004)), grain) * mix(0.94, 1.06, part) * faded;
	float r = clamp(rough * mix(1.0, a.g / max(even, 0.05), 0.8), 0.04, 1.0);
	float me = metal;
	float painted = 1.0 - metal;

#if defined(PLAN) || defined(STILL)
	col *= 1.0 + hair * 0.55; // a scratch is a little paler than what it is in
#endif
	// Hands, breath and wiping: seen in how it shines and hardly at all in its colour.
	r = clamp(r + (far.a - 0.25) * 0.22 + (near.b - 0.3) * 0.08, 0.05, 1.0);
	col *= mix(1.0, 0.90 + 0.16 * far.a, dirty);
	// Scratches, and the top coat gone at corners and wherever something hit it.
	float scratch = near.g * smoothstep(0.25, 0.6, far.b);
	r = mix(r, 0.35, scratch * 0.5 * painted); col *= 1.0 + scratch * 0.25 * painted;
	float corner = m.r * (1.0 - 0.75 * smoothstep(0.35, 0.9, m.g));
	float lost = smoothstep(0.42, 0.60, corner * worn * 1.25 + (near.r - 0.30) * 0.45 * worn + (far.a - 0.4) * 0.15);
	lost = max(lost * step(0.001, wear), step(0.001, knocks) * smoothstep(0.45, 0.62, near.r) * smoothstep(0.80 - knocks, 0.95 - knocks, far.a + (far.b - 0.35) * 0.3));
#ifdef SHAFT
	vec3 here = lies * (pos - ground); vec3 looks = lies * nrm; float sun = sunned(here, looks) * bleaches;
	{ float grey = dot(col, vec3(0.30, 0.55, 0.15)); col = mix(col, mix(vec3(grey), col, 0.35) * 1.28 + vec3(0.030, 0.029, 0.026), sun * (0.80 + 0.35 * (far.b - 0.4))); r = mix(r, 0.86, sun * 0.7); }
	float trail = off_way(here.xz);
	{ // Whatever went by left something: boots a grey lane, wheels two thin lines in it, the edge of a trolley its own along the wall, and hands a band.
		vec4 fine = textureGrad(age, at * 2.1 + own, dx * 2.1, dy * 2.1); float low = smoothstep(0.7, 0.95, looks.y) * smoothstep(0.08, 0.05, here.y); float up = (1.0 - smoothstep(0.1, 0.3, abs(looks.y))) * step(12.0, here.x);
		float boots = low * smoothstep(1.25, 0.30, trail + (far.b - 0.4) * 1.1) * clamp(0.25 + (near.b - 0.35) * 1.6 + (fine.b - 0.35) * 1.2, 0.0, 1.0); col *= 1.0 - 0.34 * boots; r = mix(r, r * 0.85, boots);
		float wheel = low * smoothstep(0.030, 0.008, abs(abs(trail + (far.a - 0.3) * 0.5) - 0.34)) * smoothstep(0.25, 0.55, near.b + (fine.b - 0.35) * 0.6); col *= 1.0 - 0.40 * wheel;
		float edge_ = up * smoothstep(0.050, 0.012, abs(here.y - 0.37 + (far.a - 0.3) * 0.08)) * smoothstep(0.30, 0.55, near.b + (fine.g - 0.1) * 0.5); col *= 1.0 - 0.45 * edge_;
		float hands = up * exp(-pow((here.y - 1.12) / 0.17, 2.0)) * smoothstep(0.30, 0.60, far.b * 0.5 + near.b * 0.6) * (1.0 - step(-0.1, in_of(here.xz, room))); col *= 1.0 - 0.20 * hands; r = mix(r, 0.34, hands * 0.6);
		col *= 1.0 - (0.35 * fine.g + 0.16 * (fine.b - 0.35)) * dirt; }
	float off_ = (trail + (far.b - 0.4) * 1.4 + (near.b - 0.35) * 0.5) / 0.95;
#else
	float off_ = astray;
	if (footways_many > 0) { float d = 1e3; for (int k = 0; k < footways_many; k++) { vec2 a = footways[k].xy; vec2 b = footways[k].zw - a; d = min(d, length(pos.xz - a - b * clamp(dot(pos.xz - a, b) / dot(b, b), 0.0, 1.0))); } off_ = d / 0.62; }
#endif
	// Boots take the paint off whatever stands proud.
	float went = walked * (0.20 + 0.80 * smoothstep(1.35, 0.35, abs(off_) + (far.a - 0.3) * 0.7)) * smoothstep(0.15, 0.7, m.b);
	float trod = went * smoothstep(1.02, 1.35, light + (far.b - 0.35) * 0.35 + (near.r - 0.25) * 0.3 + (went - 0.7) * 0.3);
	lost = max(lost, trod * 0.75); r = mix(r, r * 0.72, went); col *= mix(1.0, 1.18, went);
	if (footways_many > 0) { float aside = smoothstep(0.7, 2.4, off_ + (far.b - 0.4) * 1.8) * step(0.9, abs(nrm.y)); col = mix(col, vec3(0.128, 0.117, 0.100), aside * (0.18 + 0.55 * near.b)); r = mix(r, 0.88, aside * 0.7); col *= 1.0 + 0.30 * (1.0 - smoothstep(0.35, 1.25, off_ + (far.b - 0.4) * 0.9)) * smoothstep(0.2, 0.5, near.b + 0.2); }
#ifdef PLAN
	float seam_ = 0.0; vec4 trod_ = texture(plan, vec2((lies_at.x + 7.0) / 14.0, (lies_at.z + (lies_at.y > 3.0 ? 14.0 : 8.0)) / 22.0)); vec4 fine_ = textureGrad(age, at * 2.1 + own, dx * 2.1, dy * 2.1);
	float thin = smoothstep(0.10, 0.60, trod_.r + (far.b - 0.35) * 0.08);
	float fine_px = max(fwidth(lies_at.x), fwidth(lies_at.z)); vec2 lie_ = lies_at.xz; // scoured in lines, the way things were pushed
	float lines_ = mix(0.5, grit(vec2(lie_.x + lie_.y * 0.22 + (near.b - 0.35) * 0.008, lie_.y - lie_.x * 0.22) * vec2(150.0, 3.1)) * 0.42 + grit(vec2(lie_.x + lie_.y * 0.34 + (near.b - 0.35) * 0.012, lie_.y - lie_.x * 0.34 + 3.1) * vec2(63.0, 1.9)) * 0.28 + fine_.b * 0.22 + tossed(floor(vec2(lie_.x * 420.0 + lie_.y * 92.0, lie_.y * 5.0 - lie_.x))) * 0.10, smoothstep(0.018, 0.004, fine_px));
	float bare_ = smoothstep(0.50, 1.34, trod_.r * 0.92 + (lines_ - 0.5) * 0.60 + (near.b - 0.35) * 0.10 + (fine_.b - 0.35) * 0.12 + (fine_.g - 0.1) * 0.25 + (light - 1.0) * 0.45 + (m.r - 0.2) * 0.25);
	float score = smoothstep(0.22, 0.60, trod_.b * (0.55 + near.b + 0.5 * fine_.b));
	bare_ *= smoothstep(0.12, 0.60, trod_.r); lost = max(lost * 0.35, max(bare_ * 0.80, score * 0.38)); col *= mix(1.0, 0.45, thin * laid); r = mix(r, max(r, 0.60), thin); // what soles left in the paint is dark
#endif
#ifdef RING
	const float BARE = 0.62; // the sun is so hard here that anything smoother is a lamp
#else
#ifdef PLAN
	const float BARE = 0.50; // scoured by grit, which is not polished
#else
	const float BARE = 0.42;
#endif
#endif
	col = mix(col, under * mix(0.85, 1.1, near.b), lost); r = mix(r, BARE, lost); me = mix(me, under_metal, lost);
	// Dirt lies where nobody could get at it, and dust on whatever looks up.
	float shut = smoothstep(0.16, 0.92, m.g + (far.a - 0.3) * 0.35 + (near.b - 0.35) * 0.15) * dirty;
#ifdef PLAN
	shut *= smoothstep(0.10, 0.45, m.g); // the broom had what lay in the open
#endif
	col = mix(col, col * vec3(0.34, 0.29, 0.24) + vec3(0.004, 0.003, 0.002), shut * 0.85); r = mix(r, 0.92, shut * 0.8); me *= 1.0 - shut * 0.7;
	float ledge = smoothstep(0.75, 0.97, way.y) * dirty * (1.0 - walked) * clamp(0.25 + far.b * 0.7 + m.g * 0.4 - m.r * 0.3, 0.0, 1.0);
#if defined(OUTSIDE) || defined(SEWN)
	ledge = 0.0;
#endif
#ifdef PLAN
	{ // Somebody swept here. What is left is where the broom did not go: black along the foot of things, and a film of grey where nobody went.
		float pack = smoothstep(0.26, 0.74, trod_.g + ((near.b - 0.35) * 0.20 + (fine_.b - 0.35) * 0.12) * smoothstep(0.02, 0.22, trod_.g) + m.g * 0.12); ledge = 0.13 * dirty * smoothstep(0.75, 0.97, way.y) * (1.0 - smoothstep(0.04, 0.35, trod_.r)) * (1.0 - pack) * mix(0.85, 1.15, fine_.a);
		col = mix(col, vec3(0.019, 0.0165, 0.0135) * mix(0.7, 1.5, fine_.a), pack * 0.85); r = mix(r, 0.92, pack); me *= 1.0 - pack; 
		// Plates of two metres by one, every other row half a plate along; the dark in their joints, and sunk screws along their long sides, a few of them gone.
		float px_ = max(fwidth(lies_at.x), fwidth(lies_at.z)); float row_ = floor(lies_at.z + 8.0); vec2 in_ = vec2(mod(lies_at.x + 7.0 + mod(row_, 2.0), 2.0), fract(lies_at.z + 8.0)); float up_ = smoothstep(0.8, 0.95, nrm.y) * laid;
		vec2 side_ = min(in_, vec2(2.0, 1.0) - in_); float pressed = 0.0018 + 0.0070 * smoothstep(0.15, 0.7, trod_.r) * smoothstep(0.15, 0.55, near.b + fine_.b * 0.4); // where boots went they pressed dirt into them
		float gap_ = (1.0 - smoothstep(pressed, pressed * 1.6 + 0.0004 + px_, min(side_.x, side_.y))) * min(1.0, (pressed * 2.0 + 0.0064) / max(px_, 0.0001)); col = mix(col, vec3(0.008, 0.007, 0.006), gap_ * up_ * 0.92); r = mix(r, 0.95, gap_ * up_);
		// One edge of each plate stands a hair proud and is rubbed bright; the dust sinks into the gap.
		float near_ = min(in_.x, in_.y); float lip_ = smoothstep(pressed, pressed + 0.0015 + px_ * 0.5, near_) * (1.0 - smoothstep(pressed + 0.0045, pressed + 0.0075 + px_, near_)) * min(1.0, 0.0065 / max(px_, 0.0001)) * up_;
		col = mix(col, under * 0.9, lip_ * (0.25 + 0.55 * trod_.r) * smoothstep(0.15, 0.45, near.b + 0.3 * trod_.r)); seam_ = gap_ * up_;
		float nth_ = clamp(round((in_.x - 0.055) / 0.315), 0.0, 6.0); float off_it = length(vec2(in_.x - 0.055 - nth_ * 0.315, side_.y - 0.050)); float there_ = min(1.0, 0.02 / max(px_, 0.0001)) * up_; float gone_ = step(0.90, tossed(vec2(nth_ + 7.0 * floor((lies_at.x + 7.0 + mod(row_, 2.0)) * 0.5), row_ * 2.0 + step(0.5, in_.y))));
		float cup_ = (1.0 - smoothstep(0.0125, 0.0135 + px_, off_it)) * there_; float top_ = (1.0 - smoothstep(0.0085, 0.0092 + px_, off_it)) * (1.0 - gone_) * smoothstep(0.0026, 0.0034 + px_, off_it) * there_;
		col = mix(col, vec3(0.010, 0.009, 0.008), cup_ * 0.9); col = mix(col, vec3(0.115, 0.112, 0.104) * mix(0.8, 1.2, near.b), top_); r = mix(mix(r, 0.9, cup_), 0.45, top_); me = mix(me * (1.0 - cup_), 0.6, top_);
		}
#endif
#if defined(SHAFT) || defined(RING)
	ledge = 0.0;
#endif
#ifdef SAT
	ledge *= 0.12; // cloth has it in the weave, and does not go grey with it
#endif
	col = mix(col, vec3(0.23, 0.21, 0.185), ledge * 0.55); r = mix(r, 0.95, ledge * 0.8); me *= 1.0 - ledge * 0.7;

	// What was swept off the lane lies along the walls and round the foot of everything that stands on the floor.
	float foot = step(0.0001, walked) * clamp(smoothstep(0.10, 0.65, m.g + (far.a - 0.3) * 0.3) + smoothstep(0.55, 0.15, m.b) * 0.4, 0.0, 1.0);
#if defined(SHAFT) || defined(RING)
	foot *= 0.35;
#endif
	col = mix(col, vec3(0.020, 0.018, 0.015), foot * 0.62); r = mix(r, 0.93, foot * 0.8);

#ifdef HUNG
	{ // The side of her the sun has been on is yellow, most where it lies square to it; and it is full of holes there no wider than a pea, each with a pale lip.
		// What stood before it kept it pale: a tank, a frame, and what lies on it or close by; and along her way the rails, each by a line a finger or two wide.
		float sun = smoothstep(0.02, 0.92, had) * (1.0 - 0.75 * smoothstep(0.30, 0.75, m.g));
		if (on_her.x > 5.4 && on_her.x < 33.6) for (int k = 0; k < 2; k++) {
			vec2 to_ = vec2(RAILS.x, RAILS[k + 1]) - on_her.yz; vec2 its = normalize(SUNWARD.yz + vec2(0.17, 0.0)); float before = dot(to_, its); // (the sun of all that time stood a hand higher than today's)
			if (before > 0.0 && before < 2.0) sun *= 1.0 - 0.70 * smoothstep(RAILS.w + 0.012 * before + px_, RAILS.w * 0.4, abs(to_.x * its.y - to_.y * its.x)); }
		sun *= 1.0 - metal; // (what shines lay under it, and had none)
		col *= mix(vec3(1.07, 1.07, 1.06), vec3(1.08, 0.915, 0.660), sun); r = mix(r, 0.70, sun * 0.4);
		if (stitched > 0.0) {
			// Each length was cut from somewhere else on the bolt. Along the seams, where it is folded in and the thread is, it went brown first.
			col *= mix(0.94, 1.05, dice2(floor(on_seams / square / 3.0) + part * 31.0));
			float w = max(0.012, px_ * 0.8); float brown = (0.62 * exp(-pow(seam.x / w, 2.0)) * min(1.0, 0.016 / w) + 0.30 * exp(-seam.x / 0.045)) * seam.z + 0.22 * exp(-pow(seam.w / 0.030, 2.0));
			brown *= mix(1.0, 0.35, smoothstep(0.006, 0.022, px_)); // a stain that thin is not seen from across the hold; which way the cloth goes there is
			col = mix(col, col * mix(vec3(0.62, 0.60, 0.57), vec3(0.56, 0.44, 0.30), sun), min(brown, 0.9));
			// The fold itself, a row of stitches to either side of it, and a button at each corner with the thread through it.
			float fine_ = smoothstep(0.0045, 0.0015, px_); float soft = max(px_, 0.0004); float run = abs(on_seams.x - floor(on_seams.x / square + 0.5) * square) < abs(on_seams.y - floor(on_seams.y / square + 0.5) * square) ? on_seams.y : on_seams.x;
			col *= 1.0 - 0.62 * min(1.0, 0.4 + seam.z) * smoothstep(0.0011 + soft, 0.0004, seam.x) * min(1.0, 0.0022 / soft);
			float thread = smoothstep(0.0009 + soft, 0.0005, abs(seam.x - 0.0058)) * smoothstep(0.24, 0.34, abs(fract(run / 0.0092) - 0.5) + 0.12) * fine_ * step(0.0, dice2(vec2(floor(run / 0.13), seam.z)) - 0.06);
			col = mix(col, col * 0.42, smoothstep(0.0022 + soft, 0.0010, abs(seam.x - 0.0058)) * fine_ * 0.5); col = mix(col, vec3(0.105, 0.091, 0.066), thread * 0.75);
			float knob = smoothstep(0.0115 + soft, 0.0105, seam.w) * min(1.0, 0.0115 / soft); col = mix(col, vec3(0.075, 0.068, 0.054), knob * 0.9); col *= 1.0 - 0.55 * smoothstep(0.0016 + soft, 0.0006, abs(seam.w - 0.0122)) * fine_ - 0.6 * smoothstep(0.0024 + soft, 0.0014, seam.w) * fine_; r = mix(r, 0.45, knob);
		}
		vec3 q = on_her / 0.26; vec3 c = floor(q); float swarm = dice3(floor(on_her / 1.9)); px_ = length(fwidth(on_her)) * 0.6;
		if (dice3(c + 3.1) < mix(0.05, 0.42, sun) * mix(0.3, 1.4, swarm)) {
			float w = mix(0.0015, 0.0085, pow(dice3(c + 1.3), 3.0)); vec3 spot = (c + 0.2 + 0.6 * vec3(dice3(c + 4.4), dice3(c + 7.7), dice3(c + 9.2))) * 0.26; vec3 off3 = on_her - spot; vec3 up3 = normalize(turned); off3 -= up3 * dot(off3, up3); // it goes through the cloth, wherever in its cell that is
			float d = length(off3); float s_ = max(px_, 0.0006); col *= 1.0 + 0.35 * smoothstep(w * 2.4 + s_, w * 1.3, d) * min(1.0, w * 2.0 / s_); col = mix(col, vec3(0.006), (1.0 - smoothstep(w - s_, w + s_, d)) * min(1.0, w * w / (s_ * s_))); }
	}
#endif

	// Ice, grown out of the air. A crust stands up off what it grows on. Frost is no thicker than breath on a window: one sees the paint through its
	// edge, and past its edge it is wet, and the wet runs down.
	if (rime > 0.0) {
		vec4 crumb = texture(age, at * 2.6 + own); vec4 lump = texture(age, at * 0.55 + own.yx);
		float reach = max(rime_reach * rime, 0.01); float crust = step(2.0, rime_reach); float off = 1e3; float drip = 1e3;
		for (int k = 0; k < 5; k++) { vec3 d = pos - rime_from[k]; off = min(off, length(d)); d.y *= d.y < 0.0 ? 0.42 : 1.15; drip = min(drip, length(d)); }
		float ragged = (far.b - 0.35) * 0.7 + (near.b - 0.35) * 0.55 + (crumb.b - 0.4) * 0.22;
		float thick = 1.0 - off / reach + ragged * mix(0.8 * smoothstep(0.15, 0.75, off / reach), 0.3, crust);
		float ice = mix(smoothstep(0.0, 0.62, thick) * (0.72 + 0.28 * smoothstep(0.25, 0.6, crumb.a + near.b * 0.4)), smoothstep(0.02, 0.20, thick), crust);
		float wet = smoothstep(-0.30, -0.05, 1.0 - drip / (reach * 1.5) + ragged * 0.6) * (1.0 - smoothstep(0.25, 0.75, ice)) * (1.0 - crust);
		col *= 1.0 - 0.38 * wet * painted; r = mix(r, 0.10, wet * 0.85);
		float deep = crust * smoothstep(0.05, 0.45, thick);
		col = mix(col, mix(vec3(0.60, 0.66, 0.71), vec3(0.80, 0.85, 0.89), deep) * (0.84 + 0.26 * crumb.b), ice * mix(0.88, 1.0, deep)); r = mix(r, 0.55 + crumb.a * 0.25, ice); me *= 1.0 - ice;
		float stands = mix(crumb.b * 0.35, lump.b * 0.55 + crumb.b * 0.35, crust);
		bend = mix(bend, normalize(vec3(dFdx(stands), dFdy(stands), 0.0) * 8.0 * smoothstep(8.0, 1.5, -VERTEX.z) + vec3(0.0, 0.0, 1.0)) * 0.5 + 0.5, ice * mix(0.45, 0.75, crust));
	}

	if (frost > 0.0) {
		float ice = smoothstep(1.12 - frost * 0.72, 1.50 - frost * 0.72, near.b * 0.55 + far.b * 0.35 + m.r * 0.25 + far.a * 0.15);
		col = mix(col, vec3(0.42, 0.49, 0.54), ice * 0.8); r = mix(r, 0.55 + near.b * 0.3, ice); me *= 1.0 - ice;
	}

#if defined(RING) && defined(FOLDS)
	{ // The face of it looks straight at the sun, which shows no hollow: what one sees is what a hundred years left. It was sewn of cloth a metre and a
	  // half wide, no two lengths of it alike; the tapes went brown first; it is dirty where it was bent round the roller, along its hems, and in every crease.
		vec3 lean = textureLod(folds, UV2, max(3.0, textureQueryLod(folds, UV2).x)).xyz * 2.0 - 1.0; vec2 q = on_it.xz + vec2(0.75, 0.0); vec2 cell = floor(q / 1.5); float lot = which * 1.37;
		col *= mix(0.80, 1.12, dice(cell + lot)) * mix(0.86, 1.08, dice(vec2(lot, 4.0))); col = mix(col, col * vec3(1.05, 0.93, 0.74), clamp(0.25 + 0.25 * (far.b - 0.35) + 0.6 * dice(cell.yx + lot + 7.0), 0.0, 1.0));
		vec2 off_tape = abs(mod(on_it.xz + vec2(0.0, 0.75), 1.5) - 0.75); float px_ = max(length(vec2(dFdx(on_it.x), dFdy(on_it.x))), length(vec2(dFdx(on_it.z), dFdy(on_it.z)))) * 0.7;
		vec2 tape = 1.0 - smoothstep(vec2(0.036 - px_), vec2(0.036 + px_), off_tape); float on_tape = max(tape.x, tape.y) * clamp(0.036 / max(px_, 0.036), 0.0, 1.0); col = mix(col, col * vec3(0.66, 0.55, 0.40), on_tape * (0.75 + 0.5 * (near.b - 0.35)));
		vec2 by = 1.0 - smoothstep(vec2(0.034), vec2(0.075 + px_), off_tape); col *= 1.0 - 0.22 * max(by.x, by.y) * (1.0 - on_tape) * smoothstep(0.2, 0.6, near.b + far.b * 0.4);
		float turn_ = (on_it.x + 2.75 + 0.18 * (far.a - 0.3) + 0.10 * sin(on_it.z * 0.9 + lot)) / 0.98; float bent_ = abs(fract(turn_ + 0.5) - 0.5) * 0.98; col *= 1.0 - (0.20 * exp(-pow(bent_ / 0.045, 2.0)) + 0.13 * exp(-pow(bent_ / 0.22, 2.0))) * (0.55 + 0.6 * near.b);
		float hem_ = smoothstep(0.75, 0.0, 4.43 - abs(on_it.z) + (far.b - 0.35) * 0.2); col = mix(col, col * vec3(0.55, 0.50, 0.43), hem_ * 0.75); float hands = smoothstep(1.7, 0.4, on_it.z + 4.43) * smoothstep(0.10, 0.90, near.b); col *= 1.0 - 0.20 * hands;
		float crease = smoothstep(0.03, 0.55, length(lean.xz)); col *= 1.0 - 0.34 * crease;
		// Each tape is held by two rows of thread. And what came through it left a hole with a burnt lip, seldom wider than a finger.
		vec2 row_ = abs(off_tape - 0.027); vec2 run = on_it.zx; float fine_ = clamp(0.004 / max(px_, 0.004), 0.0, 1.0); vec2 thread = (1.0 - smoothstep(vec2(0.003), vec2(0.007 + px_), row_)) * step(vec2(0.35), fract(run / 0.024)); col *= 1.0 - 0.45 * fine_ * max(thread.x, thread.y);
		for (int k = 0; k < 2; k++) {
			vec2 h = on_it.xz / (k == 0 ? 0.47 : 0.21) + lot * 3.1; vec2 c = floor(h); float swarm = mix(dice(floor(c / 5.0) + lot), dice(floor(c / 5.0 + 0.5) + lot + 3.0), 0.5); if (dice(c + float(k) * 5.0) < mix(0.99, 0.30, smoothstep(0.30, 0.80, swarm))) continue; float much = dice(c + 2.2); float w = mix(0.003, 0.014, much * much) * (k == 0 ? 1.0 : 0.5); float d = length(h - c - 0.25 - 0.5 * vec2(dice(c + 1.7), dice(c + 9.1))) * (k == 0 ? 0.47 : 0.21); float soft = max(px_, 0.0008);
			col *= 1.0 - 0.45 * exp(-pow(d / (w * 2.6 + soft), 2.0)) * min(1.0, w * 2.6 / soft); col = mix(col, vec3(0.004), (1.0 - smoothstep(w - soft, w + soft, d)) * min(1.0, w * w / (soft * soft)));
		} r = mix(r, 0.85, max(crease, hem_) * 0.7); }
	// The back of a blind is metal laid on the cloth, thin enough for some sun to come through it, and grit has made holes in it.
	if (!FRONT_FACING) { col = vec3(0.30, 0.295, 0.28) * mix(0.75, 1.05, near.b); r = 0.42 + far.a * 0.2; me = 0.65; EMISSION = vec3(1.0, 0.86, 0.62) * (0.006 + 1.2 * pinholes(at)) * lets_by; }
#endif
#ifdef SEWN
	{ // Proofed cloth. Where it was folded its proofing has cracked pale, and there it lets more light by; where it is double, less.
		float px = max(length(vec2(dFdx(sewn.x), dFdy(sewn.x))), length(vec2(dFdx(sewn.y), dFdy(sewn.y)))); float fine_ = 1.0 - smoothstep(0.0025, 0.007, px); float double_ = 0.0; float crack = 0.0; float thread = 0.0; float other = 0.0;
#ifdef SOCK
		float lot = mod(which, 10.0); float s = sewn.y; float u = sewn.x;
		float hem = max(smoothstep(0.074, 0.070, s), smoothstep(LONG - 0.074, LONG - 0.070, s)); float k = abs(mod(u - 0.62, 1.55) - 0.775); float tape = smoothstep(0.031, 0.029, k); double_ = max(hem, tape);
		float rows = max(smoothstep(0.0016, 0.0008, abs(abs(min(s, LONG - s) - 0.062) - 0.004)) * step(0.30, fract(u / 0.0085)), smoothstep(0.0016, 0.0008, abs(k - 0.023)) * step(0.30, fract(s / 0.0085))); thread = rows * fine_ * 0.7;
		vec2 its = fract(sin(floor(which * 0.1) * vec2(12.99, 78.23) + 0.7) * 4375.5); float j = s - LONG * 0.5 + (its.x - 0.5) * 0.10 + (near.b - 0.35) * 0.007 + (far.b - 0.35) * 0.030; float ragged = smoothstep(0.05, 0.75, near.a + far.b * 0.6 - 0.25);
		crack = (exp(-pow(j / 0.0060, 2.0)) + 0.55 * exp(-pow((abs(j) - 0.034) / 0.0035, 2.0))) * ragged * mix(0.45, 0.8, fine_) * mix(0.12, 1.0, smoothstep(0.25, 0.75, its.y)); // no two bays were folded alike
		if (lot > 2.5) { // one bay was sewn anew with what there was: a blanket's cloth, and long stitches over its edge by hand
			float e = min(min(stood.y - 0.62, 1.78 - stood.y), min(s, LONG - s) - 0.07) + (near.b - 0.35) * 0.010; other = step(0.9, abs(stood.z)) * smoothstep(-0.001, 0.001, e);
			float along = min(stood.y - 0.62, 1.78 - stood.y) < min(s, LONG - s) - 0.07 ? s : stood.y; float n_ = floor(along / 0.026); float lean_ = (fract(sin(n_ * 91.7) * 4375.3) - 0.5) * 0.4;
			thread = max(thread, step(0.9, abs(stood.z)) * smoothstep(0.0032, 0.0022, abs(fract(along / 0.026 + lean_ * e * 30.0) - 0.5) * 0.026) * step(-0.016, e) * step(e, 0.018) * mix(0.35, 1.0, fine_));
			double_ = max(double_, other); crack *= 1.0 - other; }
#else
		float hem = smoothstep(HANGS - 0.072, HANGS - 0.069, sewn.y); double_ = max(hem, smoothstep(0.116, 0.134, abs(sewn.x)) * smoothstep(0.30, 0.05, length(swung))); // and where the next one hangs behind it
		thread = smoothstep(0.0016, 0.0008, abs(sewn.y - HANGS + 0.062)) * step(0.30, fract(sewn.x / 0.0085)) * fine_ * 0.7;
		if (0.200 - abs(sewn.x) < (near.b - 0.32) * 0.016 + (fract(sin(floor(sewn.y / 0.0022) * 12.9) * 4375.5) - 0.6) * 0.005) discard; // cut with whatever cut, and not hemmed
		crack = exp(-pow((mod(sewn.y + which * 0.071, 0.295) - 0.1475 + (far.b - 0.35) * 0.03) / 0.0060, 2.0)) * smoothstep(0.05, 0.75, near.a + far.b * 0.6 - 0.25) * 0.8;
#endif
		float crease = smoothstep(0.10, 0.50, abs(near.b - 0.36) * 1.6);
		col *= mix(1.0, 0.80, crease * 0.6) * mix(0.90, 1.08, far.b); col = mix(col, col * vec3(0.74, 0.70, 0.62), double_ * (1.0 - other) * 0.8); col = mix(col, vec3(0.070, 0.082, 0.098) * mix(vec3(1.0), scan / max(mean, vec3(0.004)), 0.8), other);
		col = mix(col, vec3(0.34, 0.32, 0.275), clamp(crack, 0.0, 1.0) * 0.72); col = mix(col, vec3(0.40, 0.375, 0.31), thread); r = 0.92;
		vec3 off_ = FRONT_FACING ? way : -way; float lets = mix(0.74, 1.0, smoothstep(0.10, 0.85, far.b * 0.75 + near.b * 0.35)) * mix(1.0, 0.42, double_) * (1.0 + 0.9 * crack) * (1.0 - 0.4 * thread) * mix(1.0, 0.75, m.g);
		// The passage's lamps are on the inner side of it: its own back here, and of a strip the side towards the boat.
#ifdef SOCK
		float on = lantern(pos, off_); EMISSION = FRONT_FACING ? TEA * TEA * on * lets * LETS : TEA * col * on * 0.9;
#else
		float to_boat = way.x; float on = lantern(pos, vec3(-abs(way.x), way.yz * sign(-way.x))); EMISSION = to_boat < 0.0 ? TEA * TEA * on * lets * LETS : TEA * col * on * 0.9;
#endif
	}
#endif
#ifdef CAST
	{ vec3 here = carried > 0.0 ? mine + SEAT : pos - HALL; vec4 fine = textureGrad(age, at * 2.3 + own, dx * 2.3, dy * 2.3);
		float iron = settled(here, nrm); if (told) { iron = texture(bloom, UV2).r; iron *= iron * 1.5; }
		iron *= caught * (0.90 + 0.18 * far.b + 0.10 * (near.b - 0.35)) * (1.0 - 0.8 * shut * step(0.75, iron));
		// It goes on brown, as thin metal does, then dull grey; where it lay thickest it has begun to come away in leaves, and the paint is there under it.
		float thin = smoothstep(0.02, 0.26, iron); float more = smoothstep(0.18, 0.50, iron); float thick = smoothstep(0.46, 0.92, iron); float bare_ = lost * (1.0 - 0.7 * more);
		vec3 was = col; float grain_ = mix(0.86, 1.14, light * 0.5);
		col = mix(col, col * vec3(0.80, 0.71, 0.57), thin * 0.80); col = mix(col, vec3(0.070, 0.057, 0.045) * grain_, more * 0.86 * (1.0 - bare_)); col = mix(col, vec3(0.094, 0.091, 0.086) * grain_ * mix(0.75, 1.2, near.b), thick * 0.88 * (1.0 - bare_));
		r = mix(r, 0.50 + 0.16 * near.b, more * (1.0 - bare_)); me = mix(me, 0.30, more * (1.0 - bare_)); me = mix(me, 0.60, thick * (1.0 - bare_));
		float edge = near.b * 0.55 + far.b * 0.60 + near.r * 0.10 + (iron - 0.8) * 0.25; float off_leaf = smoothstep(0.655, 0.672, edge) * thick * (1.0 - floored) * (1.0 - 0.6 * smoothstep(9.6, 10.6, here.y)); float curl_ = smoothstep(0.615, 0.655, edge) * thick * (1.0 - off_leaf) * (1.0 - floored);
		col = mix(col, was * 0.62, off_leaf * 0.85); r = mix(r, 0.60, off_leaf); me *= 1.0 - off_leaf; col *= 1.0 + 0.55 * curl_;
		if (taped > 0.0) {
			// The tape went on by hand at a slant. Where it lies double it is higher and paler; the varnish drew into the step, and over a pot it cooks from amber to black.
			float round_ = atan(mine.z, mine.x); float k_ = floor((mine.y - LOWEST) / TURN_ - round_ / TAU + 0.5); float up_ = mine.y - LOWEST - (k_ + round_ / TAU) * TURN_;
			float lay_ = (round_ * 1.03 + up_ * 0.42 + k_ * 0.0137) / 0.034; float f_ = fract(lay_); float px_ = length(fwidth(mine)) / 0.034; float keep = smoothstep(0.55, 0.18, px_);
			float one_ = fract(sin(floor(lay_) * 12.9898 + k_ * 4.1) * 43758.5453); float all_ = fract(sin(k_ * 78.233) * 43758.5453);
			col *= mix(1.0, (0.80 + 0.40 * one_) * mix(0.42, 1.0, smoothstep(0.0, 0.16, f_)) * mix(1.0, 1.18, smoothstep(0.62, 0.95, f_)), keep); col *= 0.72 + 0.56 * all_;
			NORMAL = normalize(NORMAL + (VIEW_MATRIX * MODEL_MATRIX * vec4(-sin(round_), 0.0, cos(round_), 0.0)).xyz * (smoothstep(0.80, 0.97, f_) - 0.10) * 0.55 * keep);
			// Dark where it is hottest, and where the varnish ran and stood along the under side of the turn.
			float cooked = smoothstep(-0.20, 0.50, mine.y + (far.b - 0.42) * 0.9 + (all_ - 0.5) * 0.36); col = mix(col, vec3(0.026, 0.021, 0.018) * mix(0.7, 1.5, fine.b), cooked * 0.90); r = mix(r, 0.34 + 0.40 * near.b, 0.6);
			float ran_ = smoothstep(0.004, -0.030, up_) * smoothstep(0.30, 0.60, near.b); col *= mix(1.0, 0.45, ran_); r = mix(r, 0.22, ran_ * 0.7);
		}
		if (leaved > 0.0) {
			// Sheets a third of a millimetre thick would only shimmer: they are told by the packs they were stacked in, and by where one stands proud.
			float round_ = atan(mine.z, mine.x); float mid_ = (floor(round_ / 0.7853982) + 0.5) * 0.7853982; float on_ = length(mine.xz) * sin(round_ - mid_); float px_ = length(fwidth(mine));
			float f_ = fract(on_ / 0.0085); float one_ = fract(sin(floor(on_ / 0.0085) * 91.17 + mid_ * 3.0) * 43758.5453); float keep = smoothstep(0.0075, 0.0028, px_);
			col *= mix(1.0, mix(0.35, 1.0, smoothstep(0.0, 0.22, f_) * smoothstep(1.0, 0.85, f_)) * (0.72 + 0.56 * one_), keep); r = mix(r, r * (0.8 + 0.4 * one_), keep);
			col = mix(col, vec3(0.085, 0.052, 0.034) * mix(0.6, 1.4, fine.b), smoothstep(0.38, 0.62, near.b + (one_ - 0.5) * 0.22) * 0.55); // where air got in between them
		}
		if (seared > 0.0 && carried > 0.0) {
			// The pot's own: black at the lip and for a hand below, and brown down its sides.
			float soot_ = smoothstep(-0.10, 1.02, mine.y) + (near.b - 0.42) * 0.55 + (far.b - 0.42) * 0.60; float burn_ = smoothstep(0.70, 1.05, soot_) * seared;
			col *= mix(vec3(1.0), vec3(0.66, 0.56, 0.47), smoothstep(0.25, 0.85, soot_) * seared); col = mix(col, vec3(0.036, 0.032, 0.029) * mix(0.6, 1.5, fine.b), burn_ * 0.80); r = mix(r, 0.84, burn_ * 0.8); me *= 1.0 - burn_ * 0.9;
		}
		else if (seared > 0.0) {
			// What boiled off the melt and settled on whatever stood round it, and has gone brown in the air since: thin a long way off, a dark dry crust close by. No smoke: nothing burnt there.
			float far_ = distance(here, vec3(2.35, 1.72, 0.0)); float soot_ = smoothstep(4.4, 0.8, far_) + (near.b - 0.42) * 0.75 + (far.b - 0.42) * 0.65; float burn_ = smoothstep(0.72, 1.12, soot_) * seared;
			col *= mix(vec3(1.0), vec3(0.58, 0.45, 0.33), smoothstep(0.12, 0.80, soot_) * seared); col = mix(col, vec3(0.034, 0.029, 0.025) * mix(0.6, 1.5, fine.b), burn_ * 0.86); r = mix(r, 0.86, burn_); me *= 1.0 - burn_;
		}
		if (drawn > 0.0) {
			// Each pull left a ring round it, no two as wide; and where it was cut off, it has rusted since.
			float bar_ = floor(here.z * 4.0) * 7.0 + floor(here.y * 4.9) * 3.0 + step(0.0, here.x + 9.9); float lay_ = here.x * mix(0.52, 1.08, fract(bar_ * 0.618)) + fract(bar_ * 0.7549) * 3.0; float ring_ = texture(age, vec2(lay_, fract(bar_ * 0.5698))).b * 0.65 + texture(age, vec2(lay_ * 2.7, 0.71)).b * 0.35; float end_ = smoothstep(0.80, 0.95, abs(nrm.x));
			col *= mix(1.0, mix(0.70, 1.32, smoothstep(0.20, 0.60, ring_)), drawn * (1.0 - end_)); r = mix(r, mix(0.66, 0.42, ring_), drawn * (1.0 - end_)); col = mix(col, vec3(0.110, 0.072, 0.048) * mix(0.45, 1.4, near.b), end_ * 0.6 * drawn);
		}
		if (floored > 0.0) {
			vec3 went_ = texture(plan, (here.xz + vec2(14.0, 11.0)) / vec2(33.6, 22.0)).rgb; float flat_ = smoothstep(0.55, 0.9, nrm.y) * floored;
			// That scan is less than half a metre across, and one is a man's height above it: a few looks at it, turned and of other sizes, leave no spot to be counted.
			vec2 a1_ = mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * here.xz * 1.13 + 0.17; vec2 a2_ = mat2(vec2(0.31, 0.95), vec2(-0.95, 0.31)) * here.xz * 0.71 + 0.53;
			vec4 f1_ = textureGrad(age, a1_, dFdx(a1_), dFdy(a1_)); vec4 f2_ = textureGrad(age, a2_, dFdx(a2_), dFdy(a2_)); fine.b = clamp((min(fine.b, 0.55) * 0.34 + f1_.b * 0.36 + f2_.b * 0.36 - 0.40) * 1.45 + 0.40, 0.0, 1.0);
			// It is scraped the way the hall runs: whatever crossed it was pulled.
			vec2 pull_ = here.zx * vec2(0.41, 0.23); vec4 pull = textureGrad(age, pull_, dFdx(pull_), dFdy(pull_)); pull_ = (here.xz + vec2(0.3 * here.z, 0.0)) * vec2(0.29, 0.37) + 0.6; pull.a = mix(pull.a, textureGrad(age, pull_, dFdx(pull_), dFdy(pull_)).a, 0.10 + 0.6 * far.b); pull.a = mix(pull.a, near.b * 0.9 + 0.1, 0.22); vec2 cut_ = here.xz * 0.47 + 0.31; vec4 cut = textureGrad(age, cut_, dFdx(cut_), dFdy(cut_));
			float ragged_ = (pull.a - 0.42) * 0.70 + (near.b - 0.35) * 0.25 + (fine.b - 0.35) * 0.50;
			float steel_ = smoothstep(0.34, 0.80, went_.r + ragged_) * flat_; float dull = smoothstep(0.02, 0.40, went_.r) * flat_;
			col *= mix(1.0, (0.60 + 0.92 * pull.a) * mix(0.70, 1.28, fine.b), flat_ * 0.85); col = mix(col, col * 1.35 + vec3(0.012), dull * 0.6); r = mix(r, r * (0.70 + 0.35 * fine.b), dull);
			col = mix(col, vec3(0.146, 0.148, 0.144) * mix(0.65, 1.2, pull.a), steel_ * 0.85); r = mix(r, 0.34 + 0.20 * fine.b, steel_); me = mix(me, 0.75, steel_);
			float score_ = clamp(cut.g * 0.7 + smoothstep(0.35, 0.8, cut.r) * 0.10 + fine.g * 0.35 * dull, 0.0, 1.0) * flat_ * (0.55 + 0.45 * dull) * (1.0 - steel_ * 0.5); col = mix(col, vec3(0.168, 0.170, 0.166), score_ * 0.85); r = mix(r, 0.36, score_ * 0.7); me = mix(me, 0.6, score_ * 0.7);
			float black_ = smoothstep(0.16, 0.42, went_.b + ragged_ * 0.6 * step(0.03, went_.b)) * flat_; col *= 1.0 - 0.72 * black_; col += vec3(0.055, 0.052, 0.048) * smoothstep(0.62, 0.85, went_.b) * flat_; r = mix(r, 0.80, black_);
			float dust_ = smoothstep(0.14, 0.80, went_.g + (near.b - 0.35) * 0.18 + (fine.b - 0.40) * 0.34) * flat_ * (1.0 - steel_); col = mix(col, vec3(0.088, 0.090, 0.086) * mix(0.58, 1.34, fine.b), dust_ * 0.78); r = mix(r, 0.96, dust_); me *= 1.0 - dust_ * 0.9;
		}
		if (raked > 0.0) {
			float px_ = max(length(dFdx(here.xz)), length(dFdy(here.xz))); float keep = smoothstep(0.030, 0.008, px_); vec3 went_ = texture(plan, (here.xz + vec2(14.0, 11.0)) / vec2(33.6, 22.0)).rgb;
			float still = smoothstep(0.42, 0.16, went_.r) * smoothstep(0.24, 0.62, far.b + (near.b - 0.35) * 0.9); float h = furrow(here.xz, near.b - 0.35); const float STEP_ = 0.006;
			vec2 lean = vec2(furrow(here.xz + vec2(STEP_, 0.0), near.b - 0.35) - h, furrow(here.xz + vec2(0.0, STEP_), near.b - 0.35) - h) * 0.34 * still * keep;
			NORMAL = normalize(NORMAL - (VIEW_MATRIX * vec4(lean.x, 0.0, lean.y, 0.0)).xyz); col *= mix(1.0, 0.86 + 0.20 * h, still * keep); col *= mix(0.64, 1.34, fine.b) * mix(1.0, 0.72, smoothstep(0.35, 0.75, near.b)); r = 0.97; me = 0.0;
			float by_ = smoothstep(2.4, 0.0, max(abs(here.x - 2.35), abs(here.z)) - 2.92) + (near.b - 0.42) * 0.9 + (far.b - 0.42) * 0.6; col = mix(col, vec3(0.030, 0.027, 0.024) * mix(0.6, 1.7, fine.b), smoothstep(0.35, 1.0, by_) * 0.82);
		} }
#endif
#ifdef SAT
	{ // Its nap is gone there: thinner, darker, a little greasy, and at the rim of it the colour it was.
		float gone_ = smoothstep(0.18, 0.95, sat + (near.b - 0.35) * 0.30 + (far.b - 0.35) * 0.25); col = mix(col, col * vec3(0.96, 0.90, 0.82), gone_ * 0.75); r = mix(r, 0.60, gone_); bend = mix(bend, vec3(0.5, 0.5, 1.0), gone_ * 0.55); }
#endif
	float shines = sheen;
#if defined(PLAN) || defined(FALLEN)
	{ // Dust, over everything else, for it came last. It fell, so it lies on what looks up, and it throws no lamp back.
#ifdef PLAN
		float lies_on = trod_.a * smoothstep(0.80, 0.97, nrm.y) * (1.0 - 0.72 * seam_);
#else
		float lies_on = fallen * smoothstep(0.50, 0.92, looks_up) * (1.0 - 0.85 * smoothstep(0.15, 0.6, m.r));
		float rubbed_ = rubbed * exp(-pow((lies_at.x - rubbed_at) / rubbed_wide, 2.0)); lies_on *= 1.0 - rubbed_; float bared = rubbed_ * smoothstep(0.18, 0.80, near.b * 0.7 + m.r * 0.6 + rubbed_ * 0.25); col = mix(col * mix(1.0, 0.7, rubbed_), under, bared * 0.85); r = mix(r, 0.42, rubbed_ * 0.6); me = mix(me, 0.6, bared);
#endif
		float seen_ = max(length(dx), length(dy)); float clumps = mix(0.5, grit(at / 0.0055) * 0.6 + grit(at / 0.021) * 0.4, smoothstep(0.020, 0.003, seen_));
		lies_on = clamp(lies_on * (0.90 + 0.55 * (near.b - 0.35)) + (clumps - 0.5) * 0.80 * lies_on * (1.0 - lies_on) * 2.0, 0.0, 1.0);
		col = mix(col, DUST * mix(0.72, 1.24, clumps), lies_on * 0.90); r = mix(r, 0.97, smoothstep(0.0, 0.45, lies_on)); me *= 1.0 - smoothstep(0.0, 0.5, lies_on); shines = mix(sheen, 0.12, smoothstep(0.0, 0.5, lies_on)); }
#endif
	ALBEDO = col * (1.0 - stopped); ROUGHNESS = max(r, stopped * 0.62); METALLIC = me; SPECULAR = shines * (1.0 - stopped);
	NORMAL_MAP = bend; NORMAL_MAP_DEPTH = bump * (1.0 - ledge * 0.6);
	// What reaches a corner off the walls is in the baked light already. The engine darkens that a second time by AO, which is here for what
	// shines, so it is given back.
	float open = max(mix(0.35, 1.0, m.b) * mix(1.0, 0.45, m.g), 0.05);
	AO = a.r * open; AO_LIGHT_AFFECT = 0.25;
#ifdef OUTSIDE
	IRRADIANCE = vec4((fill * pow(clamp(dot(way, normalize(fill_from)) * 0.5 + 0.5, 0.0, 1.0), 1.5) + around) * mix(1.0, open, 0.5) / open, 1.0);
#ifdef HUNG
	if (metal > 0.5) { // What shines shows the planet, where it leans that way, and black sky where it does not.
		vec3 bent = normalize(TANGENT * (bend.x * 2.0 - 1.0) + BINORMAL * (bend.y * 2.0 - 1.0) + NORMAL * max(bend.z * 2.0 - 1.0, 0.1)); vec3 sees = normalize((INV_VIEW_MATRIX * vec4(reflect(-VIEW, bent), 0.0)).xyz);
		RADIANCE = vec4(fill * 1.3 * smoothstep(0.10, 0.60, dot(sees, normalize(fill_from))) + around, 1.0); }
#endif
#elif defined(RING)
	// What is thrown on it is also what it shows, where it is metal or is seen from the side; and what is black by its paint is seen as well as that lets one.
	vec3 falls = thrown(pos - ground, way) * mix(1.0, open, 0.6) / open; float black = smoothstep(0.022, 0.006, max(max(col.r, col.g), col.b)); RADIANCE = vec4(falls * mix(0.35, 1.0, max(me, black)), 1.0);
#ifdef FOLDS
	falls *= 1.5; vec3 near_by = vec3(0.0);
#else
	vec3 near_by = on_coil(pos - ground, way) * mix(1.0, open, 0.6) / open; RADIANCE.rgb += near_by * mix(0.35, 1.0, me);
#endif
	IRRADIANCE = vec4(falls * mix(1.0, 9.0, black) + near_by * mix(1.0, 4.0, black), 1.0);
#elif defined(SHAFT)
	IRRADIANCE = vec4(thrown(here, lies * way) * mix(1.0, open, 0.6) / open, 1.0);
	if ((rough < 0.25 || (metal > 0.9 && rough < 0.45)) && r < 0.55) { vec3 shown = met(here, reflect(-normalize(lies * (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz), normalize(lies * way)), r * r * (1.0 + metal) + 0.02, mix(14.0, 5.0, metal)); RADIANCE = vec4(mix(shown, thrown(here, lies * way), 0.45 * metal), 1.0); } // glass, and what is as smooth
#else
	if (by_air) { vec4 off = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz + way * from_it, way); IRRADIANCE = vec4(off.rgb * mix(1.0, open, 0.5) / open, off.a); }
	else IRRADIANCE = vec4((texture(lamps, UV2).rgb * lamps_on + texture(stair, UV2).rgb * stair_on) / open, 1.0);
#endif
}
