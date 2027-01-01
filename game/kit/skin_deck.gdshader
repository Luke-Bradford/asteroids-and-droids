shader_type spatial;
// The engine takes a mirror away where little light falls, and in a dark hall that is everywhere: what is shut in here is said by AO and by dirt.
render_mode specular_occlusion_disabled;
// The deck of the mill hall: plate, 2.4 by 8 m, butted and welded, in a coat with sand in it. Nothing of it is on a page: what a place looks like goes by
// where in the hall it is. tools/deck_plan.py's two pictures say what happened to each hand's breadth in a hundred years; everything smaller is here.
#include "res://kit/air.gdshaderinc"
#include "res://kit/rubble.gdshaderinc"
#include "res://kit/run.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic; // the coat, tools/rubble.py: sand under paint
uniform sampler2D nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic; // chips, scratches, blotches, what has run down
uniform sampler2D worn : repeat_disable, filter_linear_mipmap_anisotropic;   // wheels, dirt packed at the foot of things, dust
uniform sampler2D strewn : repeat_disable, filter_linear_mipmap_anisotropic; // stone, oil and rubber, boots, burnt
uniform vec3 colour = vec3(0.07, 0.08, 0.07);
uniform vec3 under = vec3(0.13, 0.075, 0.052);       // the primer
uniform vec3 steel = vec3(0.262, 0.288, 0.318);
uniform vec3 line = vec3(0.40, 0.245, 0.035);
uniform float metres = 0.6;
uniform float rough = 0.7;
uniform float bump = 1.0;
uniform float let_in = 0.0;                          // a lid or a patch: it has no seams of its own, and a page that says where its edges are
uniform float sharp = 0.0;                           // tread plate: what stands up of it was pressed so, and is rubbed first
uniform float rail = 0.0;                            // of the sleds' run (tools/blender/track.py): 1 its steel, 2 what fills its slots. Else a deck, and cut away there
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
instance uniform float which = 0.0;
varying float part;
const vec2 HALL = vec2(40.96, 96.0);
const vec2 PLATE = vec2(2.4, 8.0);
const float FRAMES = 0.8;                            // under it, across the ship
const vec3 DUST = vec3(0.165, 0.150, 0.130);
varying vec3 pos;

// What scratched it when it was dragged, one to a cell of `size`, no two the same way: x how much of a dot is scratch, y the lip of paint torn up beside it.
vec2 scratched(vec2 p, float size, float px, float seed) {
	vec2 at = floor(p / size); float have = dice(at + seed); if (have > 0.62) return vec2(0.0);
	vec2 q = (fract(p / size) - 0.5) * size - (vec2(dice(at + seed + 3.0), dice(at + seed + 5.0)) - 0.5) * size * 0.4;
	float turn = 6.2832 * dice(at + seed + 7.0); float along = dot(q, vec2(cos(turn), sin(turn))); float long_ = size * (0.05 + 0.24 * have / 0.62 * dice(at + seed + 11.0));
	float across = abs(dot(q, vec2(-sin(turn), cos(turn))) + along * along * (dice(at + seed + 13.0) - 0.5) * 1.2 / size); float ends = clamp(1.0 - abs(along) / long_, 0.0, 1.0);
	float wide = (0.0006 + 0.0020 * dice(at + seed + 17.0)) * smoothstep(0.0, 0.35, ends) * step(0.22, dice(floor(vec2(along * 70.0, seed)) + at) + ends * 0.6);
	return vec2(smoothstep(wide + px * 0.6, wide - px * 0.5, across), smoothstep(wide * 2.6 + px, wide, across)) * step(0.0001, wide) * clamp(wide * 2.0 / max(px, 1e-5), 0.0, 1.0);
}

// And what dripped, one to a cell: how black it left the place, and whether it is still wet.
vec2 dripped(vec2 p, float size, float px, float seed, float often) {
	vec2 at = floor(p / size); if (dice(at + seed) > often) return vec2(0.0);
	float r = size * (0.035 + 0.12 * pow(dice(at + seed + 3.0), 4.0)); float d = length((fract(p / size) - 0.5) * size - (vec2(dice(at + seed + 5.0), dice(at + seed + 7.0)) - 0.5) * size * 0.55) + (cloud(p * 0.9 / r) - 0.5) * r * 1.1 + (cloud(p * 3.1 / r) - 0.5) * r * 0.45;
	float seen = clamp(r * 1.5 / max(px, 1e-5), 0.0, 1.0); return vec2(max(smoothstep(r + px * 0.7, r - px * 0.7, d), 0.22 * smoothstep(r * 1.9, r * 0.8, d)), smoothstep(r * 0.8 + px * 0.6, r * 0.8 - px * 0.6, d) * step(0.55, dice(at + seed + 9.0))) * seen;
}

void vertex() { part = COLOR.b; pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

// Blotches with no shape of their own: age.png's have, and over a whole deck they are scales. About 0.26, as its are.
float blot(vec2 p, float often, float px) {
	return clamp(0.27 + ((cloud(p * often) - 0.5) * 0.62 + (cloud(p.yx * often * 2.7 + 7.0) - 0.5) * 0.42) * clamp(1.3 - px * often * 1.6, 0.0, 1.0), 0.0, 1.0);
}

// The same drawn out along the ship: `often` to a metre across it and along it, and gone where a dot of the screen, `dot_` metres either way, takes in more than one.
float drawn(vec2 p, vec2 often, vec2 dot_) { vec2 k = clamp(1.5 - dot_ * often * 1.9, 0.0, 1.0); return k.x * k.y > 0.0 ? (cloud(p * often) - 0.5) * k.x * k.y : 0.0; }

// A weld `d` metres to one side and `s` along: x its lean across, y how much of a dot is weld, z how much of one is the scorched and dirty strip beside it.
vec3 weld(float d, float s, float px, float seed) {
	d += (cloud(vec2(s * 9.0, seed)) - 0.5) * 0.004;
	float rod = 0.36 + 0.10 * dice(vec2(seed, 4.0)); float k = floor(s / rod); float t = (s / rod - k) * rod; // one rod's length, and where it was struck again
	float stop = smoothstep(0.016, 0.0, t); float w = 0.0062 * (1.0 + 0.45 * stop - 0.35 * smoothstep(0.02, 0.0, rod - t)) * (0.85 + 0.3 * dice(vec2(k, seed)));
	float in_ = clamp(1.0 - abs(d) / w, 0.0, 1.0); float seen = clamp(w * 1.6 / max(px, 1e-5), 0.0, 1.0);
	float scale = sin((s + d * d * 60.0) * 1500.0) * smoothstep(0.0022, 0.0007, px);
	float slope = -d / w * 0.55 * step(abs(d), w) * seen + scale * 0.16 * step(0.05, in_);
	return vec3(slope, smoothstep(w + px * 0.7, w - px * 0.5, abs(d)) * seen, exp(-pow((d - 0.008) / 0.024, 2.0)) * clamp(0.040 / max(px, 0.040), 0.0, 1.0));
}

void fragment() {
	// What stands up off the deck has sides, and seen from above a side is a line: it is folded out flat, or all on it is drawn out into stripes.
	vec3 faces = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); bool steep = faces.y < 0.6;
	vec2 p = pos.xz; if (steep) p -= faces.xz / max(length(faces.xz), 1e-3) * pos.y; vec2 dx = dFdx(p); vec2 dy = dFdy(p); float px = max(length(dx), length(dy)); vec2 dot_ = abs(dx) + abs(dy);
	vec4 run = on_run(p); float gone = abs(run.x); bool in_run = run.y > 0.0 && run.y < RUN_LENGTH;
	if (rail < 0.5 && in_run && gone > RUN_SLOT.x && gone < RUN_HEAD.y - 0.0005 && pos.y < 0.03) discard;
	vec2 on = vec2(p.x / HALL.x + 0.5, p.y / HALL.y);
	vec4 far = textureGrad(age, p * 0.13 + 0.31, dx * 0.13, dy * 0.13);
	vec4 near = textureGrad(age, p * 0.71 + 0.07, dx * 0.71, dy * 0.71);
	vec4 fine = textureGrad(age, p * 2.7 + 0.17, dx * 2.7, dy * 2.7);
	vec4 peck = textureGrad(age, p * 7.3 + 0.6, dx * 7.3, dy * 7.3); vec4 wide = textureGrad(age, p * 0.031 + 0.77, dx * 0.031, dy * 0.031);
	far.b = blot(p, 0.75, px); near.b = blot(p + 3.1, 3.6, px); fine.b = blot(p + 9.7, 14.0, px); wide.b = blot(p, 0.17, px); far.a = blot(p + 21.0, 0.9, px) + 0.07; near.a = blot(p + 33.0, 4.3, px) + 0.07; fine.a = blot(p + 47.0, 17.0, px) + 0.07;
	vec2 bent = vec2(p.x + 0.05 * sin(p.y * 0.7) + 0.02 * sin(p.y * 1.9 + p.x), p.y);
	bool between = in_run && gone < RUN_HEAD.y + 0.002; // everything there went along the run, and not down the hall
	if (between) { bent = run.xy + vec2(0.012 * sin(run.y * 1.3), 0.0); mat2 to = mat2(vec2(run.w, run.z), vec2(-run.z, run.w)); dot_ = abs(to * dx) + abs(to * dy); }
	float long_ = blot(vec2(bent.x * 9.0, bent.y * 0.9), 1.0, px * 6.0); // drawn out the way everything went
	// The two pictures are two centimetres to a dot: a hand's breadth of doubt, so that no edge of theirs is one.
	vec2 stray = (vec2(near.b, near.a) - 0.35) * 0.0022 + (vec2(fine.b, fine.a) - 0.35) * 0.0006;
	vec3 w = texture(worn, on + stray * vec2(1.0, 0.43)).rgb; vec4 t = texture(strewn, on + stray * vec2(1.0, 0.43));
	float wheels = w.r; float boots = t.b;

	// Which plate, and how far from its seams.
	float strake = floor(p.x / PLATE.x + 0.5); float side = p.x - strake * PLATE.x; float d_long = PLATE.x * 0.5 - abs(side);
	float butt = (p.y + mod(strake * 3.0, 10.0) * FRAMES + 0.31) / PLATE.y; float row = floor(butt); float d_butt = (0.5 - abs(fract(butt) - 0.5)) * PLATE.y;
	vec2 id = vec2(strake, row); float lot = dice(id + 3.3); vec3 m = vec3(0.0, 0.0, 1.0);
	if (let_in > 0.5) { d_long = 1.0; d_butt = 1.0; lot = fract(part * 5.3 + which * 0.377); m = texture(marks, UV2).rgb; }

	// Pulled in between the frames it is welded to, a hair, by the welding.
	vec2 cell = vec2(p.x / (PLATE.x / 3.0) + 0.5, p.y / FRAMES); vec2 way = fract(cell); float deep = 0.0085 * (0.35 + 1.1 * dice(floor(cell) + 9.0));
	vec2 lean_ = vec2(-0.45, -1.0) * deep * sin(way * TAU) * sin(way.yx * PI);
	float proud = pow(abs(cos(way.y * PI)), 6.0); // over the frame
	if (let_in > 0.5) { lean_ = vec2(0.0); proud = smoothstep(0.3, 0.7, m.r); }

	vec2 u = p / metres; vec3 sand = textureGrad(arm, u, dx / metres, dy / metres).rgb; vec2 sand_lean = lean(textureGrad(nor, u, dx / metres, dy / metres).xyz);
	float tone = textureGrad(diff, u, dx / metres, dy / metres).r / 0.30;

	vec3 col = colour * mix(1.0, tone, 1.8) * mix(0.86, 1.12, lot) * mix(0.96, 1.04, far.b) * mix(0.97, 1.03, near.a);
	col = mix(col, colour * vec3(0.92, 1.06, 0.98) * 1.18, step(0.95, lot) * 0.45); // done again later, and not with the same tin
	// Wet boots and brooms leave it along the joints, at the foot of things and beside the lanes; the middle of a plate is one colour.
	float held = clamp(exp(-min(d_long, d_butt) / 0.10) * clamp(2.6 * (near.b - 0.17) + 1.2 * (fine.b - 0.27), 0.0, 0.9) + 1.4 * w.g + 0.5 * smoothstep(0.03, 0.25, wheels) + 0.35 * boots, 0.10, 1.0);
	float grime = clamp(0.55 * (near.b - 0.20) + 0.70 * (far.a - 0.20) + 0.60 * (fine.b - 0.30) + 0.5 * (wide.b - 0.25), 0.0, 1.0); col = mix(col, col * vec3(0.44, 0.41, 0.37), clamp(grime * 1.3 + 0.12, 0.0, 1.0) * held);
	col = mix(col, col * 1.55 + vec3(0.010), smoothstep(0.42, 0.70, peck.b * 0.7 + sand.b * 0.5) * (0.30 + 0.5 * t.b)); // the sand's own tops, rubbed pale
	// Grit trodden into the paint, and its small chips: there is always some of it as small as the eye still tells apart, however far off it is.
	float eye = clamp(log2(sqrt(length(dx) * length(dy)) * 2600.0), 0.0, 6.0); float oct = floor(eye); float s0 = 6.4 * exp2(-oct); float s1 = s0 * 0.5;
	float grit = mix(textureGrad(arm, p * s0 + oct * 0.37, dx * s0, dy * s0).b, textureGrad(arm, p * s1 + oct * 0.37 + 0.37, dx * s1, dy * s1).b, fract(eye)) - 0.256;
	if (sharp < 0.5) { col *= clamp(1.0 + grit * 0.34, 0.75, 1.4); }
	col *= 1.0 + 0.30 * smoothstep(0.12, 0.45, near.g + fine.g * 0.5) * smoothstep(0.25, 0.5, far.b); // scuffs
	float r = rough * mix(0.88, 1.10, near.b) * mix(0.90, 1.12, peck.a); float me = 0.0; float relief = 1.0; float open = sand.r; r -= 0.22 * clamp(grit, -0.2, 0.5); // its grains glint, they are no other colour

	// The line down the hall: rolled on over the sand, two lengths to a bay.
	float gloss = 0.46; float pool = 0.0; float yellow = 0.0;
	for (int k = 0; k < 2; k++) {
		float off = abs(p.x - (k == 0 ? -7.6 : 11.4) + (fine.b - 0.35) * 0.006) - 0.10; float z = abs(fract(p.y / 4.0 + 0.004) - 0.5) * 4.0 - 1.775;
		yellow = max(yellow, smoothstep(px * 0.6 + 0.002, -px * 0.6 - 0.002, max(off, z)));
	}
	// Walked thin, ground off the tops of the sand, gone altogether where wheels go over it; and what is left has greyed.
	float kept = 1.22 - 0.80 * smoothstep(0.26, 0.60, near.b * 0.55 + far.b * 0.50) - 0.55 * smoothstep(0.12, 0.60, wheels) - 0.30 * boots - 0.45 * (sand.b - 0.35) - 0.35 * smoothstep(0.30, 0.55, fine.b);
	yellow *= smoothstep(0.10, 0.75, kept);
	col = mix(col, line * vec3(0.74, 0.76, 1.05) * mix(0.62, 1.02, near.a) * mix(0.88, 1.06, tone - 0.5), yellow * 0.90);

	// Worn by wheels. Where few of them went the coat is only thin and dull; nearer the middle steel shows through it in specks and scratches, more and
	// more of them, and in the middle there is no coat. The primer is what is seen round a speck, and nowhere else. Specks too small to see are a shade.
	float unseen = smoothstep(0.004, 0.022, dot_.x);
	// What drew them bounced: a third of them break off, some for a hand's breadth and some for a metre, and go on.
	float hops = smoothstep(0.54, 0.60, cloud(vec2(bent.x * 26.0, 5.0 + floor(bent.y * 0.21)))) * smoothstep(0.44, 0.50, cloud(vec2(bent.x * 26.0 + 9.0, bent.y * 1.6)) + 0.35 * (cloud(vec2(bent.x * 61.0, bent.y * 5.3)) - 0.5)); hops *= clamp(1.5 - dot_.x * 40.0, 0.0, 1.0);
	float goes = 1.0 - 0.9 * hops;
	float grain = clamp(0.5 + 2.2 * (0.36 * goes * drawn(bent, vec2(47.0, 2.1), dot_) + 0.26 * goes * drawn(bent + 3.0, vec2(128.0, 6.7), dot_) + 0.22 * drawn(p, vec2(41.0), dot_) + 0.16 * (sand.b - 0.35)), 0.0, 1.0);
	float cover = clamp(smoothstep(0.12, 0.88, wheels) * (1.0 + 0.10 * proud) + (0.34 * (near.a - 0.34) + 0.22 * (long_ - 0.27)) * smoothstep(0.05, 0.35, wheels) * smoothstep(1.0, 0.6, wheels) + 0.55 * (cloud(vec2(p.x * 11.0, p.y * 6.0)) - 0.5) * smoothstep(0.10, 0.35, wheels) * smoothstep(0.85, 0.5, wheels), 0.0, 1.0);
	cover = max(cover, 0.07 * smoothstep(0.35, 0.9, boots) * smoothstep(0.25, 0.55, near.b + 0.3 * proud)); // and by boots, a little, over the frames
	cover = max(cover, sharp * smoothstep(0.35, 0.9, sand.b) * smoothstep(0.02, 0.4, wheels + boots * 0.6 + 0.12));
	float bright = mix(smoothstep(grain - 0.06, grain + 0.06, cover * 1.12 - 0.06), cover, unseen);
	float ring = clamp(mix(smoothstep(grain - 0.06, grain + 0.06, (cover + 0.06) * 1.12 - 0.06), cover, unseen) - bright, 0.0, 1.0) * smoothstep(0.03, 0.15, cover);
	// Down between the grains, and in the dish of a plate between two frames, no wheel ever reached the paint: it is there yet, in crumbs and in islands.
	float isle = cloud(p * vec2(9.0, 5.5) + 4.0) * 0.55 + mix(cloud(p * 23.0), 0.5, smoothstep(0.006, 0.020, px)) * 0.30 + 0.25 * cloud(p * 1.4 + 2.0) - 0.10 * proud - 0.24 * smoothstep(0.55, 1.0, wheels);
	float hollow = max(0.85 * smoothstep(0.36, 0.20, sand.b) * smoothstep(0.40, 0.56, isle), smoothstep(0.585 - px, 0.675 + px, isle + 0.10 * (0.35 - sand.b))) * step(sharp, 0.5);
	bright *= 1.0 - 0.92 * hollow * clamp(1.4 - px * 30.0, 0.0, 1.0) - 0.10 * smoothstep(0.02, 0.09, px);
	col *= 1.0 - 0.22 * smoothstep(0.0, 0.5, cover); // thin
	// And where something was dropped: down to the steel at one blow, as big as a thumb.
	float knock = 0.7 * smoothstep(0.60, 0.66, near.r) * smoothstep(0.74, 0.84, far.a + 0.30 * boots + 0.5 * wheels);
	knock = max(knock, smoothstep(0.58, 0.68, fine.r) * smoothstep(0.54, 0.68, near.a * 0.6 + far.b * 0.5 + 0.30 * boots) * smoothstep(0.10, 0.45, wheels + boots * 0.6 + 0.7 * exp(-min(d_long, d_butt) / 0.07) + t.r));
	float bared = max(ring, knock); float struck = knock * smoothstep(0.38, 0.55, fine.b + 0.3 * peck.b) * (1.0 - bright); bright = max(bright, struck);
	vec2 cuts = scratched(p, 1.3, px, 3.0) + scratched(p * mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)), 0.62, px, 21.0) * step(0.45, far.b + 0.25 * boots + 0.2) ; cuts = min(cuts, vec2(1.0)) * (1.0 - bright);
	bared = max(bared, cuts.y * 0.6); bright = max(bright, cuts.x * 0.9);

	// The seams. Ground flush where wheels cross them, left as they were laid where none do.
	float flush = smoothstep(0.10, 0.45, wheels); float s_long = sign(side) * d_long; float s_butt = (fract(butt) - 0.5 > 0.0 ? 1.0 : -1.0) * d_butt;
	vec3 a = weld(d_long, p.y, px, floor(p.x / PLATE.x) + 11.0); vec3 b = weld(d_butt, p.x, px, floor(butt - 0.5) + strake * 7.0 + 2.0);
	float bead = max(a.y, b.y); float beside = max(a.z, b.z);
	lean_ += vec2(a.x * sign(side) * -1.0, 0.0) * (1.0 - flush) + vec2(0.0, b.x * (fract(butt) > 0.5 ? -1.0 : 1.0)) * (1.0 - flush);
	relief *= 1.0 - bead;
	bared = max(bared, beside * smoothstep(0.62, 0.80, near.b + near.r * 0.5 + 0.25 * flush)); // paint never held long beside a weld

	col = mix(col, under * mix(0.7, 1.25, near.b) * mix(0.9, 1.1, fine.a), bared); r = mix(r, 0.72, bared); relief *= 1.0 - 0.65 * bared;
	// Steel, rolled over by a thousand small stones all going one way: long scratches, bright where the wheels went most.
	float hair = goes * drawn(bent, vec2(88.0, 1.3), dot_); float thread = goes * drawn(bent + 5.0, vec2(233.0, 3.7), dot_);
	float band = (1.0 - 0.7 * hops) * drawn(bent + 2.0, vec2(21.0, 0.45), dot_) + drawn(bent + 8.0, vec2(7.0, 0.21), dot_);
	float rolled = smoothstep(0.45, 0.95, wheels); vec3 plain = steel * vec3(1.08, 1.07, 1.05) * (mix(0.72, 0.92, rolled) + 0.13 * band + 0.62 * hair + 0.55 * thread);
	float cut = max(textureGrad(age, p.yx * vec2(0.23, 1.9) + 0.2, dx.yx * vec2(0.23, 1.9), dy.yx * vec2(0.23, 1.9)).g, textureGrad(age, p.yx * vec2(0.9, 2.3) + 0.6, dx.yx * vec2(0.9, 2.3), dy.yx * vec2(0.9, 2.3)).g * 0.8); plain *= 1.0 - 0.16 * smoothstep(0.10, 0.45, cut); // and what was dragged
	plain *= 1.0 - 0.45 * struck; col = mix(col, plain, bright); r = mix(r, clamp(0.25 - 0.06 * rolled - 0.04 * band - 0.18 * hair + 0.10 * (near.b - 0.27) + 0.35 * struck, 0.13, 0.7), bright); me = mix(me, 0.90 - 0.5 * struck, bright); relief *= 1.0 - 0.97 * bright;
	lean_ += bright * vec2(hair * 0.050 + thread * 0.030, (cloud(vec2(p.x * 2.6, p.y * 9.0)) - 0.5) * 0.030);
	col = mix(col, col * vec3(0.30, 0.27, 0.24), beside * (1.0 - bead * 0.5) * clamp(0.25 + 2.2 * (near.b - 0.14) + 1.2 * (fine.b - 0.27), 0.30, 1.0) * (0.60 + 0.40 * smoothstep(0.2, 0.55, near.b)) * (1.0 - 0.6 * flush)); // and dirt lies along them
	vec2 foot = (vec2(d_long, d_butt) - 0.0078) / max(0.0045, px * 0.7); col *= 1.0 - 0.62 * max(exp(-foot.x * foot.x), exp(-foot.y * foot.y)) * clamp(0.0085 / max(px, 0.0085), 0.0, 1.0); // the line along its foot, that no broom gets into
	float crown = bead * (1.0 - flush); col = mix(col, colour * mix(0.80, 1.15, near.b), crown * 0.75); col = mix(col, steel * 0.55, crown * smoothstep(0.05, 0.35, wheels + boots * 0.4) * 0.6 * smoothstep(0.3, 0.6, fine.b)); // it stands up, and is rubbed

	// Boots: no dust, the sand's own tops rubbed, and a grey shine over all of it.
	float trod = boots * (0.6 + 0.8 * (near.b - 0.2)); r = mix(r, r * 0.80, clamp(trod, 0.0, 1.0)); col *= 1.0 - 0.18 * clamp(trod, 0.0, 1.0) * (1.0 - bright);
	// Rubber: a grey smear to either side of where the wheels go.
	float smear = smoothstep(0.02, 0.20, w.r) * (1.0 - bright) * (0.35 + 0.65 * smoothstep(0.25, 0.55, long_ * 0.7 + near.b * 0.4)); col = mix(col, vec3(0.026, 0.025, 0.023), smear * 0.40);
	float black = bright * smoothstep(0.30, 0.62, long_ * 0.6 + far.b * 0.30 + 0.5 * (band + hair) + 0.10) * mix(0.55, 0.15, rolled); col = mix(col, vec3(0.024, 0.024, 0.024), black); me *= 1.0 - 0.8 * black; r += 0.12 * black; // and trodden into the lanes themselves
	// Drips, off whatever went by with a seal gone.
	vec2 drip = max(dripped(p, 0.55, px, 31.0, 0.22 * smoothstep(0.55, 0.78, cloud(p * 0.55))), dripped(p + 7.0, 0.19, px, 47.0, 0.60 * smoothstep(0.58, 0.76, cloud(p * 0.7 + 20.0)))) * (1.0 - 0.6 * smoothstep(0.2, 0.6, wheels));
	col *= mix(vec3(1.0), vec3(0.24, 0.22, 0.20), drip.x); r = mix(r, mix(0.5, 0.12, drip.y), drip.x); me *= 1.0 - 0.8 * drip.x; relief *= 1.0 - 0.7 * drip.y;
	// Oil. The picture says how far off its edge a place is, thirty centimetres to either side: outside, what soaked away from it; inside, a level black mirror,
	// drawn up a hair where it ends.
	float off_edge = (t.g - 0.5) * 0.6 + ((cloud(p * 5.0) - 0.5) * 0.050 + (cloud(p * 17.0) - 0.5) * 0.010 + 0.30 * (0.35 + 0.65 * cloud(p * 7.0 + 3.0)) * exp(-pow((min(d_long, d_butt) - 0.012) / (0.008 + 0.016 * cloud(p * 11.0)), 2.0)) * smoothstep(0.12, 0.34, t.g) * step(let_in, 0.5)) * smoothstep(0.05, 0.3, t.g); // and it runs along a seam
	if (t.g > 0.03) {
		float soaked = smoothstep(-0.24, -0.01, off_edge + 0.16 * (near.b - 0.27)); soaked *= soaked * 0.75; col *= mix(vec3(1.0), vec3(0.34, 0.33, 0.32), soaked); r = mix(r, 0.42, soaked * 0.7); me *= 1.0 - 0.5 * soaked;
		float wet = smoothstep(-0.0012 - px * 0.6, 0.0012 + px * 0.6, off_edge); const vec2 DOT = 1.0 / vec2(2048.0, 4096.0);
		vec2 in_way = vec2(texture(strewn, on + vec2(DOT.x * 1.5, 0.0)).g - texture(strewn, on - vec2(DOT.x * 1.5, 0.0)).g, texture(strewn, on + vec2(0.0, DOT.y * 1.5)).g - texture(strewn, on - vec2(0.0, DOT.y * 1.5)).g); in_way /= max(length(in_way), 1e-3);
		float rim = exp(-max(off_edge, 0.0) / 0.007) * clamp(0.010 / max(px, 0.010), 0.0, 1.0);
		// Thin along its edge, where the deck is seen brown through it; and dust has come down on it, in rafts that drift together.
		float deep = smoothstep(-0.01, 0.075, off_edge + 0.02 * (near.b - 0.27)); float raft = smoothstep(0.52, 0.74, cloud(p * 1.7 + 9.0) + 0.30 * (near.b - 0.27)) * deep;
		vec3 oil = mix(col * vec3(0.62, 0.52, 0.40), vec3(0.0075, 0.0066, 0.0058), deep); oil += DUST * raft * (0.02 + 0.05 * smoothstep(0.20, 0.75, near.b * 0.7 + fine.b * 0.3));
		// A hundred years in the open: it has dried to a brown skin from its edge inward, and dust has stuck in that while it was soft. Only where it is deepest
		// is it still wet.
		float dried = 1.0 - smoothstep(0.020, 0.150, off_edge + 0.09 * (cloud(p * 2.6 + 4.0) - 0.5) + 0.02 * (near.b - 0.27)); oil = mix(oil, vec3(0.0135, 0.0108, 0.0085) + DUST * (0.010 + 0.045 * smoothstep(0.25, 0.60, near.b * 0.4 + fine.b * 0.6)), dried * 0.9);
		col = mix(col, oil, wet); r = mix(r, mix(0.06 + 0.09 * raft, 0.42 + 0.20 * fine.b, dried), wet); me *= 1.0 - wet; relief *= 1.0 - wet; bared *= 1.0 - wet; lean_ = mix(lean_, -in_way * 0.20 * rim, wet); gloss = mix(gloss, 1.0 - 0.75 * dried, wet); open = mix(open, 1.0, wet); pool = wet;
	}
	// Burnt: straw, then blue, then black scale where the flame stood.
	float hot = t.a + (fine.b - 0.35) * 0.18 * step(0.01, t.a); vec3 fired = mix(vec3(0.074, 0.052, 0.034), vec3(0.030, 0.034, 0.042), smoothstep(0.30, 0.55, hot)); fired = mix(fired, vec3(0.012, 0.011, 0.011), smoothstep(0.60, 0.85, hot));
	float took = smoothstep(0.20, 0.42, hot); col = mix(col, fired * mix(0.7, 1.3, fine.a), took); r = mix(r, 0.66, took); me = mix(me, 0.25, took); relief *= 1.0 - 0.4 * took;

	// Dust, where nobody has been for years: in the hollows between the grains first.
	float film = (1.0 - pool) * w.b * clamp(0.30 + 0.16 * (far.b - 0.26) + 0.14 * (near.b - 0.26) + 0.2 * beside, 0.0, 1.0) * (1.0 - 0.45 * sand.b); film *= 1.0 - 0.85 * smoothstep(0.1, 0.5, wheels + boots);
	col = mix(col, DUST, film * 0.34); r = mix(r, 0.95, film); me *= 1.0 - film; relief *= 1.0 - 0.45 * film;
	// Black, packed along the foot of everything by a hundred years of brooms and water.
	w.g *= 1.0 - pool; w.g = max(w.g, let_in * smoothstep(0.25, 0.9, m.g) * 0.8);
	float pack = smoothstep(0.24, 0.70, w.g - sharp * (sand.b - 0.35) * 0.5 + (near.b - 0.35) * 0.45 + (fine.b - 0.35) * 0.25); col = mix(col, vec3(0.021, 0.018, 0.0145) * mix(0.7, 1.6, fine.a), pack * 0.88); r = mix(r, 0.90, pack); me *= 1.0 - pack; relief *= 1.0 - 0.4 * pack; open *= 1.0 - 0.35 * pack;

	lean_ += sand_lean * relief * bump;
	// Stone: where little of it lies only the tallest of the picture shows, whole, each on the bare deck.
	if (t.r > 0.02) {
		Stone s = rubble(p, dx, dy, smoothstep(0.55, 0.95, t.r) * smoothstep(0.35, 0.65, cloud(p * 1.9)));
		float want = 1.02 - t.r - (near.b - 0.35) * 0.30 * step(t.r, 0.95); float lies = max(smoothstep(want - 0.03, want + 0.05, s.high), smoothstep(0.93, 0.99, t.r));
		float round_ = smoothstep(want - 0.30, want, s.high) * (1.0 - lies); // its shade, and the flour it shed
		col = mix(col, vec3(0.085, 0.076, 0.066), smoothstep(0.30, 0.9, t.r) * 0.75); col *= 1.0 - 0.35 * round_; r = mix(r, 0.95, smoothstep(0.3, 0.9, t.r)); me *= 1.0 - smoothstep(0.3, 0.8, t.r);
		col = mix(col, s.col * mix(1.0, 0.72, smoothstep(0.45, 0.95, t.r)), lies); r = mix(r, s.rough, lies); me *= 1.0 - lies; open = mix(open, s.open, lies); lean_ = mix(lean_, s.lean, lies);
	}
	if (in_run && rail < 0.5) {
		// Beside the slot the plate was burnt through and never painted again: bitten along its edge, here a finger wide and there not at all.
		float bite = (0.004 + 0.034 * pow(cloud(vec2(run.y * 3.1, run.x * 2.0)), 2.0) + 0.012 * cloud(vec2(run.y * 23.0, 3.0))) * step(0.0, RUN_SLOT.x + 0.1 - gone);
		// It thins out into the paint in specks, and has no edge of its own.
		float in_ = (RUN_SLOT.x - gone) / bite; float edge = smoothstep(1.5, 0.35, in_ + 1.5 * (cloud(p * 130.0) - 0.5) + 0.9 * (cloud(vec2(run.y * 17.0, run.x * 60.0)) - 0.5)) * step(gone, RUN_SLOT.x + 0.001);
		// And outside, beside the stitches: rust that crept, and black where water stood.
		float outer = smoothstep(0.050, 0.0, gone - RUN_HEAD.y) * step(RUN_HEAD.y - 0.001, gone) * smoothstep(0.42, 0.72, cloud(vec2(run.y * 2.3, run.x * 9.0)) + 0.25 * cloud(p * 31.0));
		vec3 raw = mix(vec3(0.060, 0.036, 0.022), steel * 0.75, smoothstep(0.45, 0.65, cloud(vec2(run.y * 1.7, 8.0)) + 0.3 * (fine.b - 0.27)) * step(gone, RUN_SLOT.x + 0.01));
		col = mix(col, raw * mix(0.7, 1.2, near.b * 2.0), max(edge * 0.85, outer * 0.75)); r = mix(r, 0.55, max(edge, outer)); me = mix(me, 0.4, edge); relief *= 1.0;
	}
	if (rail < 0.5) { float under_ = smoothstep(-0.016, -0.034, pos.y); col = mix(col, vec3(0.030, 0.026, 0.021) * mix(0.6, 1.4, cloud(p * 60.0)), under_); r = mix(r, 0.9, under_); me *= 1.0 - under_; } // down a drain it is all silt
	if (rail > 0.5) {
		vec3 face = faces; float flat_ = smoothstep(0.75, 0.97, face.y); float deep = clamp(-pos.y / 0.044, 0.0, 1.0);
		vec3 rust = mix(vec3(0.050, 0.030, 0.019), vec3(0.095, 0.052, 0.028), cloud(vec2(run.y * 21.0, pos.y * 60.0 + run.x * 40.0))) * mix(0.55, 1.15, near.b * 2.0);
		col = rust; r = 0.80; me = 0.1; lean_ = sand_lean * 0.6; open = mix(1.0, 0.42, deep);
		if (rail < 1.5 && gone > RUN_HEAD.x - 0.001 && pos.y > -0.003) {
			// A shoe is forty millimetres broad and rides where it likes. What it goes over every day is bright; the rest of the head is brown and grey.
			float mid = gone - 0.600 + (cloud(vec2(run.y * 0.7, sign(run.x) * 5.0)) - 0.5) * 0.010; float ragged = (cloud(vec2(run.y * 16.0, run.x * 300.0)) - 0.5) * 0.006;
			float shone = smoothstep(0.0268, 0.0222, abs(mid) + ragged) * mix(0.82, 1.0, smoothstep(0.25, 0.55, cloud(vec2(run.y * 0.45, sign(run.x) * 3.0 + 1.0))));
			shone *= 1.0 - 0.85 * smoothstep(0.76, 0.84, cloud(vec2(run.y * 7.0, run.x * 45.0))) - 0.10 * m.g; shone = clamp(shone, 0.0, 1.0);
			float long_hair = drawn(bent, vec2(420.0, 2.1), dot_) + 0.8 * drawn(bent + 4.0, vec2(160.0, 0.6), dot_); float tarnish = cloud(vec2(run.y * 1.1, run.x * 30.0));
			vec3 plain_ = vec3(0.60, 0.63, 0.66) * (0.98 + 0.70 * long_hair - 0.32 * smoothstep(0.009, 0.024, abs(mid + 0.004))) * mix(vec3(0.80, 0.77, 0.73), vec3(1.0), smoothstep(0.22, 0.45, tarnish));
			vec3 dull = mix(rust * 1.3, vec3(0.16, 0.15, 0.14), 0.5);
			col = mix(dull, plain_, shone); r = mix(0.60, clamp(0.25 + 0.14 * (0.5 - tarnish) - 0.22 * long_hair, 0.14, 0.5), shone); me = mix(0.45, 0.88, shone); lean_ = vec2(run.w, -run.z) * sign(run.x) * (gone - 0.600) * -4.5; // and rounded a little by them open = 1.0; gloss = 0.5;
		} else if (rail < 1.5) {
			float lip = smoothstep(-0.004, -0.0005, pos.y) * step(gone, RUN_SLOT.x + 0.004) * smoothstep(0.35, 0.6, cloud(vec2(run.y * 5.0, 2.0))); col = mix(col, steel * 0.9, lip); me = mix(me, 0.8, lip); r = mix(r, 0.4, lip);
			col *= mix(1.0, 0.55, m.g);
		} else {
			// What a hundred years left: grey flour and rust and filings, oil in it here and there, coarse grit on the top, and steel where it was scraped.
			float oily = smoothstep(0.50, 0.66, cloud(vec2(run.y * 1.3, run.x * 4.0 + 6.0)) + 0.12 * (near.b - 0.27)); float coarse = smoothstep(0.56, 0.70, cloud(p * 130.0) * 0.7 + cloud(p * 47.0) * 0.3) * smoothstep(0.40, 0.62, cloud(vec2(run.y * 2.7, run.x * 9.0))) * clamp(0.0035 / max(px, 0.0035), 0.0, 1.0);
			vec3 dirt = mix(vec3(0.074, 0.064, 0.053), vec3(0.052, 0.036, 0.024), smoothstep(0.35, 0.7, cloud(vec2(run.y * 4.0, run.x * 20.0)))) * mix(0.70, 1.25, cloud(p * 70.0)) * mix(0.45, 1.25, cloud(vec2(run.y * 1.9, 4.0 + run.x * 3.0)));
			col = mix(dirt, vec3(0.012, 0.010, 0.009), oily * 0.85); col = mix(col, vec3(0.13, 0.12, 0.105), coarse * (1.0 - 0.7 * oily)); r = mix(0.95, 0.30, oily); me = 0.0; lean_ = sand_lean * 1.2 * (1.0 - 0.6 * oily);
			open *= mix(1.0, 0.7, exp(-min(gone - RUN_SLOT.x, RUN_HEAD.x - gone) / 0.004));
		}
		col *= mix(1.0, 0.62, deep);
	}
	vec3 up = normalize(vec3(-lean_.x, 1.0, -lean_.y)); if (let_in > 0.5 || steep) up = normalize(faces + vec3(-lean_.x, 0.0, -lean_.y));
	// What leans more than one way within a dot of the screen shines as something rougher would, and does not glitter as one walks.
	vec3 bends = fwidth(up); r = sqrt(r * r + min(dot(bends, bends) * 0.5, 0.20));
	ALBEDO = col; ROUGHNESS = clamp(r, 0.05, 1.0); METALLIC = me; SPECULAR = gloss;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	AO = open * (1.0 - 0.35 * w.g); AO_LIGHT_AFFECT = 0.25;
	vec4 off = air_at(pos, vec3(0.0, 1.0, 0.0)); IRRADIANCE = vec4(off.rgb * mix(1.0, open, 0.4) * (1.0 - 0.30 * w.g), off.a);
}
