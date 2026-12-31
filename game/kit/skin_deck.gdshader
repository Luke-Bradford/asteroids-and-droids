shader_type spatial;
// The deck of the mill hall: plate, 2.4 by 8 m, butted and welded, in a coat with sand in it. Nothing of it is on a page: what a place looks like goes by
// where in the hall it is. tools/deck_plan.py's two pictures say what happened to each hand's breadth in a hundred years; everything smaller is here.
#include "res://kit/air.gdshaderinc"
#include "res://kit/rubble.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic; // the coat, tools/rubble.py: sand under paint
uniform sampler2D nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic; // chips, scratches, blotches, what has run down
uniform sampler2D worn : repeat_disable, filter_linear_mipmap_anisotropic;   // wheels, dirt packed at the foot of things, dust
uniform sampler2D strewn : repeat_disable, filter_linear_mipmap_anisotropic; // stone, oil and rubber, boots, burnt
uniform vec3 colour = vec3(0.07, 0.08, 0.07);
uniform vec3 under = vec3(0.13, 0.075, 0.052);       // the primer
uniform vec3 steel = vec3(0.150, 0.154, 0.158);
uniform vec3 line = vec3(0.40, 0.245, 0.035);
uniform float metres = 0.6;
uniform float rough = 0.7;
uniform float bump = 1.0;
uniform float let_in = 0.0;                          // a lid or a patch: it has no seams of its own, and a page that says where its edges are
uniform float sharp = 0.0;                           // tread plate: what stands up of it was pressed so, and is rubbed first
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
instance uniform float which = 0.0;
varying float part;
const vec2 HALL = vec2(40.96, 96.0);
const vec2 PLATE = vec2(2.4, 8.0);
const float FRAMES = 0.8;                            // under it, across the ship
const vec3 DUST = vec3(0.165, 0.150, 0.130);
varying vec3 pos;

void vertex() { part = COLOR.b; pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

// Blotches with no shape of their own: age.png's have, and over a whole deck they are scales. About 0.26, as its are.
float blot(vec2 p, float often, float px) {
	return clamp(0.27 + ((cloud(p * often) - 0.5) * 0.62 + (cloud(p.yx * often * 2.7 + 7.0) - 0.5) * 0.42) * clamp(1.3 - px * often * 1.6, 0.0, 1.0), 0.0, 1.0);
}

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
	vec2 p = pos.xz; vec2 dx = dFdx(p); vec2 dy = dFdy(p); float px = max(length(dx), length(dy));
	vec2 on = vec2(p.x / HALL.x + 0.5, p.y / HALL.y);
	vec4 far = textureGrad(age, p * 0.13 + 0.31, dx * 0.13, dy * 0.13);
	vec4 near = textureGrad(age, p * 0.71 + 0.07, dx * 0.71, dy * 0.71);
	vec4 fine = textureGrad(age, p * 2.7 + 0.17, dx * 2.7, dy * 2.7);
	vec4 peck = textureGrad(age, p * 7.3 + 0.6, dx * 7.3, dy * 7.3); vec4 wide = textureGrad(age, p * 0.031 + 0.77, dx * 0.031, dy * 0.031);
	far.b = blot(p, 0.75, px); near.b = blot(p + 3.1, 3.6, px); fine.b = blot(p + 9.7, 14.0, px); wide.b = blot(p, 0.17, px); far.a = blot(p + 21.0, 0.9, px) + 0.07; near.a = blot(p + 33.0, 4.3, px) + 0.07; fine.a = blot(p + 47.0, 17.0, px) + 0.07;
	const vec2 DRAWN = vec2(3.1, 0.31); const vec2 AGAIN = vec2(7.9, 0.63); vec2 bent = vec2(p.x + 0.05 * sin(p.y * 0.7) + 0.02 * sin(p.y * 1.9 + p.x), p.y);
	vec4 long_ = mix(textureGrad(age, bent * DRAWN, dx * DRAWN, dy * DRAWN), textureGrad(age, bent * AGAIN + 0.4, dx * AGAIN, dy * AGAIN), 0.45); // drawn out the way everything went
	long_.b = blot(vec2(bent.x * 9.0, bent.y * 0.9), 1.0, px * 6.0); long_.a = 0.07 + 0.5 * blot(vec2(bent.x * 23.0, bent.y * 0.7) + 5.0, 1.0, px * 14.0) + 0.5 * blot(vec2(bent.x * 71.0, bent.y * 1.6), 1.0, px * 40.0);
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
	float yellow = 0.0;
	for (int k = 0; k < 2; k++) {
		float off = abs(p.x - (k == 0 ? -7.6 : 11.4) + (fine.b - 0.35) * 0.006) - 0.10; float z = abs(fract(p.y / 4.0 + 0.004) - 0.5) * 4.0 - 1.775;
		yellow = max(yellow, smoothstep(px * 0.6 + 0.002, -px * 0.6 - 0.002, max(off, z)));
	}
	yellow *= clamp(1.15 - 0.55 * smoothstep(0.30, 0.62, near.b * 0.6 + far.b * 0.5) - 0.35 * sand.b * boots, 0.0, 1.0);
	col = mix(col, line * mix(0.8, 1.05, near.a) * mix(0.9, 1.08, tone - 0.5), yellow * 0.92);

	// Down to the primer, and through it. What stands up goes first: grains of the sand, the lines over the frames.
	float ragged = (long_.b - 0.35) * 1.05 + (near.b - 0.35) * 0.40 + (fine.b - 0.35) * 0.42 + (peck.b - 0.35) * 0.22 + (far.b - 0.35) * 0.30;
	float use = wheels * 1.22 + boots * 0.40 + proud * 0.16 * smoothstep(0.02, 0.35, wheels + boots);
	float gone = use + ragged * (0.35 + 0.40 * smoothstep(0.03, 0.3, use) - 0.45 * smoothstep(0.55, 0.95, use)) + (sand.b - 0.5) * mix(0.32, 0.95, sharp) * smoothstep(0.05, 0.3, use + sharp * 0.2);
	float knock = smoothstep(0.50, 0.66, near.r) * smoothstep(0.60, 0.72, far.a + 0.35 * boots + 0.6 * wheels + (far.b - 0.35) * 0.3); // and where something was dropped
	knock = max(knock, smoothstep(0.52, 0.66, fine.r) * smoothstep(0.42, 0.60, near.a * 0.6 + far.b * 0.5 + 0.35 * boots) * smoothstep(0.10, 0.45, wheels + boots * 0.7 + 0.8 * exp(-min(d_long, d_butt) / 0.07) + t.r));
	float bared = max(smoothstep(0.40, 0.50, gone), knock); float sheer = smoothstep(0.20, 0.36, blot(p + 60.0, 1.7, px)); // here the paint wore through all at once, there the primer still holds
	float bright = max(smoothstep(mix(0.52, 0.39, sheer), mix(0.78, 0.56, sheer), gone), knock * smoothstep(0.55, 0.8, fine.b + 0.2));

	// The seams. Ground flush where wheels cross them, left as they were laid where none do.
	float flush = smoothstep(0.10, 0.45, wheels); float s_long = sign(side) * d_long; float s_butt = (fract(butt) - 0.5 > 0.0 ? 1.0 : -1.0) * d_butt;
	vec3 a = weld(d_long, p.y, px, floor(p.x / PLATE.x) + 11.0); vec3 b = weld(d_butt, p.x, px, floor(butt - 0.5) + strake * 7.0 + 2.0);
	float bead = max(a.y, b.y); float beside = max(a.z, b.z);
	lean_ += vec2(a.x * sign(side) * -1.0, 0.0) * (1.0 - flush) + vec2(0.0, b.x * (fract(butt) > 0.5 ? -1.0 : 1.0)) * (1.0 - flush);
	relief *= 1.0 - bead;
	bared = max(bared, beside * smoothstep(0.62, 0.80, near.b + near.r * 0.5 + 0.25 * flush)); // paint never held long beside a weld

	col = mix(col, under * mix(0.7, 1.25, near.b) * mix(0.9, 1.1, fine.a), bared); r = mix(r, 0.72, bared); relief *= 1.0 - 0.65 * bared;
	float edge = bared * (1.0 - bright) * smoothstep(0.35, 0.60, fine.b * 0.6 + near.a * 0.6); col = mix(col, vec3(0.105, 0.046, 0.022), edge * 0.45); // rust, at the edge of what is bare
	// Steel, dull: rolled over by a thousand small stones, all of them going one way.
	float run = textureGrad(age, p * vec2(5.3, 0.31) + 0.4, dx * vec2(5.3, 0.31), dy * vec2(5.3, 0.31)).g;
	float rolled = smoothstep(0.45, 0.90, wheels); bright *= mix(1.0, mix(0.70, 0.97, rolled), smoothstep(0.26, 0.56, fine.b * 0.6 + near.a * 0.5)); vec3 plain = steel * mix(0.62, 1.0, rolled) * mix(0.84, 1.08, clamp(long_.a * 0.7 + near.a * 0.5, 0.0, 1.0)) * (1.0 + 0.45 * run);
	float cut = max(textureGrad(age, p.yx * vec2(0.23, 1.9) + 0.2, dx.yx * vec2(0.23, 1.9), dy.yx * vec2(0.23, 1.9)).g, textureGrad(age, p.yx * vec2(0.9, 2.3) + 0.6, dx.yx * vec2(0.9, 2.3), dy.yx * vec2(0.9, 2.3)).g * 0.8); plain *= 1.0 - 0.16 * smoothstep(0.10, 0.45, cut); // and what was dragged
	col = mix(col, plain, bright); r = mix(r, clamp(0.50 - 0.18 * rolled + (near.b - 0.35) * 0.16 + (long_.a - 0.3) * 0.22 + 0.12 * run, 0.22, 0.85), bright); me = mix(me, 0.92, bright); relief *= 1.0 - 0.96 * bright;
	col = mix(col, col * vec3(0.30, 0.27, 0.24), beside * (1.0 - bead * 0.5) * clamp(0.25 + 2.2 * (near.b - 0.14) + 1.2 * (fine.b - 0.27), 0.30, 1.0) * (0.60 + 0.40 * smoothstep(0.2, 0.55, near.b)) * (1.0 - 0.6 * flush)); // and dirt lies along them
	vec2 foot = (vec2(d_long, d_butt) - 0.0078) / max(0.0045, px * 0.7); col *= 1.0 - 0.62 * max(exp(-foot.x * foot.x), exp(-foot.y * foot.y)) * clamp(0.0085 / max(px, 0.0085), 0.0, 1.0); // the line along its foot, that no broom gets into
	float crown = bead * (1.0 - flush); col = mix(col, colour * mix(0.80, 1.15, near.b), crown * 0.75); col = mix(col, steel * 0.55, crown * smoothstep(0.05, 0.35, wheels + boots * 0.4) * 0.6 * smoothstep(0.3, 0.6, fine.b)); // it stands up, and is rubbed

	// Boots: no dust, the sand's own tops rubbed, and a grey shine over all of it.
	float trod = boots * (0.6 + 0.8 * (near.b - 0.2)); r = mix(r, r * 0.80, clamp(trod, 0.0, 1.0)); col *= 1.0 - 0.18 * clamp(trod, 0.0, 1.0) * (1.0 - bright);
	// Rubber: a grey smear to either side of where the wheels go.
	float smear = smoothstep(0.02, 0.20, w.r) * (1.0 - bright) * (0.35 + 0.65 * smoothstep(0.25, 0.55, long_.b * 0.7 + near.b * 0.4)); col = mix(col, vec3(0.026, 0.025, 0.023), smear * 0.40);
	col = mix(col, vec3(0.030, 0.028, 0.026), bright * smoothstep(0.40, 0.70, long_.b * 0.8 + far.b * 0.45) * mix(0.55, 0.12, rolled)); // and trodden into the lanes themselves
	// Oil.
	float wet = smoothstep(0.30, 0.38, t.g + (near.b - 0.27) * 0.25 + (fine.b - 0.27) * 0.06) + 0.35 * t.g * (1.0 - smoothstep(0.30, 0.38, t.g)); col = mix(col, vec3(0.012, 0.010, 0.008), wet * 0.80); r = mix(r, mix(0.42, 0.07, smoothstep(0.30, 0.55, t.g)), clamp(wet, 0.0, 1.0) * 0.95); me *= 1.0 - wet * 0.8; relief *= 1.0 - 0.94 * wet;
	// Burnt: straw, then blue, then black scale where the flame stood.
	float hot = t.a + (fine.b - 0.35) * 0.18 * step(0.01, t.a); vec3 fired = mix(vec3(0.074, 0.052, 0.034), vec3(0.030, 0.034, 0.042), smoothstep(0.30, 0.55, hot)); fired = mix(fired, vec3(0.012, 0.011, 0.011), smoothstep(0.60, 0.85, hot));
	float took = smoothstep(0.20, 0.42, hot); col = mix(col, fired * mix(0.7, 1.3, fine.a), took); r = mix(r, 0.66, took); me = mix(me, 0.25, took); relief *= 1.0 - 0.4 * took;

	// Dust, where nobody has been for years: in the hollows between the grains first.
	float film = w.b * clamp(0.30 + 0.16 * (far.b - 0.26) + 0.14 * (near.b - 0.26) + 0.2 * beside, 0.0, 1.0) * (1.0 - 0.45 * sand.b); film *= 1.0 - 0.85 * smoothstep(0.1, 0.5, wheels + boots);
	col = mix(col, DUST, film * 0.34); r = mix(r, 0.95, film); me *= 1.0 - film; relief *= 1.0 - 0.45 * film;
	// Black, packed along the foot of everything by a hundred years of brooms and water.
	w.g = max(w.g, let_in * smoothstep(0.25, 0.9, m.g) * 0.8);
	float pack = smoothstep(0.24, 0.70, w.g - sharp * (sand.b - 0.35) * 0.5 + (near.b - 0.35) * 0.45 + (fine.b - 0.35) * 0.25); col = mix(col, vec3(0.021, 0.018, 0.0145) * mix(0.7, 1.6, fine.a), pack * 0.88); r = mix(r, 0.90, pack); me *= 1.0 - pack; relief *= 1.0 - 0.4 * pack; open *= 1.0 - 0.35 * pack;

	lean_ += sand_lean * relief * bump;
	// Stone: where little of it lies only the tallest of the picture shows, whole, each on the bare deck.
	if (t.r > 0.02) {
		Stone s = rubble(p, dx, dy, smoothstep(0.55, 0.95, t.r) * smoothstep(0.35, 0.65, cloud(p * 1.9)));
		float want = 1.02 - t.r - (near.b - 0.35) * 0.30 * step(t.r, 0.95); float lies = max(smoothstep(want - 0.03, want + 0.05, s.high), smoothstep(0.93, 0.99, t.r));
		float round_ = smoothstep(want - 0.30, want, s.high) * (1.0 - lies); // its shade, and the flour it shed
		col = mix(col, vec3(0.085, 0.076, 0.066), smoothstep(0.30, 0.9, t.r) * 0.75); col *= 1.0 - 0.35 * round_; r = mix(r, 0.95, smoothstep(0.3, 0.9, t.r)); me *= 1.0 - smoothstep(0.3, 0.8, t.r);
		col = mix(col, s.col, lies); r = mix(r, s.rough, lies); me *= 1.0 - lies; open = mix(open, s.open, lies); lean_ = mix(lean_, s.lean, lies);
	}
	vec3 up = normalize(vec3(-lean_.x, 1.0, -lean_.y)); if (let_in > 0.5) up = normalize(normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) + vec3(-lean_.x, 0.0, -lean_.y));
	ALBEDO = col; ROUGHNESS = clamp(r, 0.05, 1.0); METALLIC = me; SPECULAR = 0.42;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	AO = open * (1.0 - 0.35 * w.g); AO_LIGHT_AFFECT = 0.25;
	vec4 off = air_at(pos, vec3(0.0, 1.0, 0.0)); IRRADIANCE = vec4(off.rgb * mix(1.0, open, 0.4) * (1.0 - 0.30 * w.g), off.a);
}
