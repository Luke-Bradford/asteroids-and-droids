shader_type spatial;
// The commons' floor: a mineral mix trowelled on to the steel in bays, ground flat, sealed. Nothing of it is on a page: what a place looks like goes by
// where in the room it is. tools/commons_plan.py's two pictures say what forty people did to each hand's breadth of it; whatever is smaller is here.
#include "res://kit/air.gdshaderinc"
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic; // the mix, tools/screed.py
uniform sampler2D nor : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;                // open, how the trowel left it shining, how high
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;                // chips, scratches, blotches, what has run down
uniform sampler2D trod : repeat_disable, filter_linear_mipmap_anisotropic;              // walked through, dirt at the foot of things, dust, bleached
uniform sampler2D left : repeat_disable, filter_linear_mipmap_anisotropic;              // water, scrapes, what a thing that lay there kept, how far the steel under it works
uniform vec3 colour = vec3(0.08);       // all of it together, for tools/blender/place.py
uniform vec3 sealed = vec3(0.060, 0.056, 0.049);
uniform vec3 worn = vec3(0.128, 0.127, 0.119);
uniform vec3 bleached = vec3(0.104, 0.103, 0.095);
uniform vec3 filler = vec3(0.105, 0.083, 0.060); // what the cracks were made good with, out of another tin
uniform vec3 bronze = vec3(0.42, 0.265, 0.135);
uniform float metres = 1.28;
uniform float bump = 1.0;
uniform vec2 stands = vec2(0.0, 108.0); // the room's nought in the world: MillView.CREW
const vec2 ROOM = vec2(28.0, 50.0);
const vec3 DUST = vec3(0.165, 0.152, 0.132);
const vec2 TREE = vec2(0.0, 27.0);
const float ROUND = 4.30;               // the strip round the garden
const float FRAMES = 1.25;              // under it, across the ship
const vec4 LIDS[5] = { vec4(2.532, 7.05, 0.62, 0.62), vec4(-2.532, 12.6, 0.62, 0.62), vec4(-5.063, 37.35, 0.62, 0.62), vec4(5.063, 43.2, 0.90, 0.62), vec4(-5.063, 30.2, 0.45, 0.45) }; // x, z, wide, long
varying vec3 pos;

void vertex() { pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

float dice(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cloud(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y);
}
// How much of a dot `px` wide is covered by a stripe reaching `w` to either side of a line `d` away. True however far off it is, so that nothing glitters.
float stripe(float d, float w, float px) { float h = max(px, 1e-5) * 0.5; return clamp(min(d + h, w) - max(d - h, -w), 0.0, 2.0 * h) / (2.0 * h); }
vec2 lean(vec3 n) { return n.xy * 2.0 - 1.0; }

void fragment() {
	vec2 p = pos.xz - stands; vec2 dx = dFdx(p); vec2 dy = dFdy(p); vec2 wide = vec2(length(vec2(dx.x, dy.x)), length(vec2(dx.y, dy.y))); float px = max(wide.x, wide.y);
	vec2 on = vec2(p.x / ROOM.x + 0.5, p.y / ROOM.y);
	vec4 near = textureGrad(age, p * 0.71 + 0.07, dx * 0.71, dy * 0.71); vec4 fine = textureGrad(age, p * 2.3 + 0.17, dx * 2.3, dy * 2.3);
	float slow = cloud(p * 0.55 + 3.0); float mid = cloud(p * 2.1 + 11.0) * 0.6 + cloud(p.yx * 5.3) * 0.4; float small = mix(0.5, cloud(p * 17.0) * 0.6 + cloud(p.yx * 41.0) * 0.4, clamp(1.6 - px * 26.0, 0.0, 1.0));
	vec2 stray = (vec2(mid, cloud(p.yx * 2.3 + 5.0)) - 0.5) * 0.0024 + (vec2(small, cloud(p * 19.0 + 9.0)) - 0.5) * 0.0007;
	vec4 t = texture(trod, on + stray * vec2(1.0, 0.56)); vec4 l = texture(left, on + stray * vec2(0.4, 0.22));

	// The mix itself, twice over at different places, so that it does not show where it repeats.
	vec2 u = p / metres; vec2 ux = dx / metres; vec2 uy = dy / metres; float other = smoothstep(0.42, 0.58, slow);
	vec2 v = vec2(-u.y, u.x) + vec2(0.37, 0.71); vec2 vx = vec2(-ux.y, ux.x); vec2 vy = vec2(-uy.y, uy.x);
	float tone = mix(textureGrad(diff, u, ux, uy).g, textureGrad(diff, v, vx, vy).g, other) / 0.162;
	vec3 a = mix(textureGrad(arm, u, ux, uy).rgb, textureGrad(arm, v, vx, vy).rgb, other);
	vec2 b = lean(textureGrad(nor, v, vx, vy).xyz); vec2 grain = mix(lean(textureGrad(nor, u, ux, uy).xyz), vec2(b.y, -b.x), other);

	// Which bay of it, and how far from its strips. Round the garden the bays are cut by a ring, and inside it the mix is darker.
	float ax = abs(p.x); float from = length(p - TREE); float ring = ROUND - from; float inside = step(0.0, ring);
	float lines[6] = float[6](1.266, 3.797, 6.329, 11.55, 30.0, 30.0); float d_x = 30.0; float col_ = 0.0;
	for (int k = 0; k < 4; k++) { float d = ax - lines[k]; if (abs(d) < abs(d_x)) d_x = d; if (d > 0.0) col_ = float(k) + 1.0; }
	col_ *= sign(p.x); float row = floor(p.y / 5.0); float d_z = p.y - round(p.y / 5.0) * 5.0;
	float turn = atan(p.y - TREE.y, p.x) / TAU * 8.0 + 0.5; float d_r = (fract(turn) - 0.5) * TAU / 8.0 * from; float px_r = length(vec2(dFdx(from), dFdy(from)));
	vec2 id = inside > 0.5 ? vec2(40.0 + floor(turn), 9.0) : vec2(col_, row); float lot = dice(id * 3.7 + 1.3); float lot2 = dice(id * 5.1 + 8.1);
	float cover; float across; // the strips' share of this dot, and where across one it lies, -1 to 1
	const float W = 0.0045;
	if (inside > 0.5) { cover = stripe(d_r, W, px); across = d_r / W; } else {
		float cx = stripe(d_x, W, wide.x); float cz = stripe(d_z, W, wide.y); cover = max(cx, cz); across = cx > cz ? d_x / W : d_z / W; }
	float cr = stripe(ring, W, px_r); if (cr > cover) { cover = cr; across = ring / W; }

	// How far the seal is walked through. It goes slowly, and last out of what the trowel left hollow.
	float rub = t.r + ((slow - 0.5) * 0.16 + (mid - 0.5) * 0.15 + (small - 0.5) * 0.16 + (a.b - 0.5) * 0.55) * smoothstep(0.02, 0.4, t.r) + 0.14 * smoothstep(0.03, 0.0, min(abs(d_x), abs(d_z)));
	float through = smoothstep(0.10, 0.92, rub); float dull = smoothstep(0.03, 0.45, rub);
	vec3 col = sealed * mix(0.93, 1.07, lot) * mix(vec3(1.02, 1.0, 0.97), vec3(0.98, 1.0, 1.03), lot2) * mix(0.94, 1.06, slow); col *= mix(1.0, 0.70, inside);
	float r = 0.165 + (a.g - 0.5) * 0.30 + (mid - 0.5) * 0.08;
	float sun = t.a * (1.0 - 0.55 * inside); col = mix(col, bleached * mix(0.95, 1.05, lot) * mix(0.94, 1.06, slow), sun * 0.80); r = mix(r, 0.52 + (a.g - 0.5) * 0.35, sun * 0.7);
	col = mix(col, worn * mix(0.95, 1.05, lot) * mix(1.0, 0.82, inside) * mix(0.90, 1.08, mid), through * 0.88); r = mix(r, 0.80, max(through, dull * 0.45));
	col *= 1.0 - 0.13 * dull * (1.0 - through); // before it is through it is only dirty
	col *= mix(1.0, tone, 1.25);
	// What a rug, a table, the feet of a seat kept from feet and from the sun: dark, shining still, and a line of dirt that no broom got out of its edge.
	float kept = l.b; col = mix(col, sealed * mix(1.0, tone, 1.1) * 0.86, kept * 0.86); r = mix(r, 0.30 + (a.g - 0.5) * 0.4, kept); col *= 1.0 - 0.28 * smoothstep(0.0, 0.4, kept) * smoothstep(1.0, 0.5, kept);

	// Water stood here: the salts it brought up lie where it dried.
	float tide = smoothstep(0.30, 0.75, l.r + (small - 0.5) * 0.25); float stood = smoothstep(0.02, 0.20, l.r) * (1.0 - tide); col *= 1.0 - 0.26 * stood; r = mix(r, 0.62, stood * 0.6); col = mix(col, vec3(0.235, 0.225, 0.198), tide * 0.50 * (0.45 + 0.55 * mid)); r = mix(r, 0.90, tide);

	// The steel under it works, and it cracked over the frames. Most of that was cut out and filled.
	float relief = 1.0; vec2 slope = vec2(0.0);
	float n = round(p.y / FRAMES); float at_rib = step(abs(mod(n, 4.0)), 0.01); float works = l.a;
	float run = p.x * 0.42 + n * 7.31; float stray_ = (cloud(vec2(run * 1.7, n)) - 0.5) * 0.105 + (cloud(vec2(p.x * 4.3, n * 3.0)) - 0.5) * 0.026 + (cloud(vec2(p.x * 21.0, n + 0.5)) - 0.5) * 0.0065;
	float d = p.y - n * FRAMES - stray_; float bad = works + (cloud(vec2(run, n * 2.0)) - 0.5) * 0.95 + (cloud(vec2(p.x * 1.9, n * 5.0)) - 0.5) * 0.20 - 0.66 - at_rib * 2.0 - inside * 2.0;
	float edge = (cloud(vec2(p.x * 37.0, n * 2.0)) - 0.5) * 0.0030; float w = 0.0034 + 0.0042 * smoothstep(0.05, 0.40, bad); float fill = smoothstep(0.02, 0.05, bad);
	float filled = stripe(d + edge, w, wide.y) * fill; float hair = stripe(d + edge * 0.6, 0.0006, wide.y) * smoothstep(-0.15, -0.03, bad) * (1.0 - fill);
	hair = max(hair, stripe(d + edge - w * 0.96, 0.0005, wide.y) * fill * smoothstep(0.45, 0.62, cloud(vec2(p.x * 2.3, n + 31.0)))); // and it opened again beside the filling
	// Round the garden, where the water got under it: the same, but running round and out from the rim.
	{ float a_ = atan(p.y - TREE.y, p.x); float wet = smoothstep(0.62, 0.95, works) * step(from, 5.4) * step(3.0, from);
		float c1 = (from - 3.42 - 0.20 * sin(a_ * 3.0 + 0.6) - (cloud(vec2(a_ * 6.0, 2.0)) - 0.5) * 0.22 - (cloud(vec2(a_ * 31.0, 3.0)) - 0.5) * 0.035); float here = smoothstep(0.42, 0.50, cloud(vec2(a_ * 1.9 + 4.0, 8.0))) * wet;
		filled = max(filled, stripe(c1 + edge, 0.0048, px_r) * here); hair = max(hair, stripe(c1 + edge, 0.0007, px_r) * wet * (1.0 - here));
		float spoke = a_ * 11.0 / TAU + 0.3; float k_ = floor(spoke); float c2 = (fract(spoke) - 0.5 + (dice(vec2(k_, 4.0)) - 0.5) * 0.5) * TAU / 11.0 * from + (cloud(vec2(from * 3.1, k_)) - 0.5) * 0.16 + (cloud(vec2(from * 17.0, k_)) - 0.5) * 0.02;
		hair = max(hair, stripe(c2, 0.0007, px) * wet * step(0.45, dice(vec2(k_, 9.0))) * smoothstep(3.6 + 1.1 * dice(vec2(k_, 2.0)), 3.4, from));
		float rust = wet * (exp(-pow(c1 / 0.035, 2.0)) * (0.35 + 0.65 * smoothstep(0.35, 0.7, mid))) * smoothstep(0.45, 0.75, cloud(vec2(a_ * 2.7, 14.0))); col = mix(col, vec3(0.098, 0.046, 0.021) * mix(0.8, 1.2, small), rust * 0.65); r = mix(r, 0.85, rust); }
	col = mix(col, filler * mix(0.92, 1.10, cloud(vec2(p.x * 0.8, n * 9.0))) * mix(1.0, tone, 0.6), filled * 0.80); r = mix(r, 0.50, filled); relief *= 1.0 - 0.8 * filled;
	slope.y += -clamp(d / w, -1.0, 1.0) * 0.10 * filled * clamp(w / max(wide.y, w * 0.3), 0.0, 1.0);
	col *= 1.0 - 0.80 * hair; r = mix(r, 0.95, hair);

	// Lids over what has to be got at: trays filled with the same mix, so that all there is of most is two thin edges with a crack between, and two holes for a key.
	for (int k = 0; k < 5; k++) { vec2 q = p - LIDS[k].xy; vec2 e = abs(q) - LIDS[k].zw * 0.5; if (max(e.x, e.y) > 0.05) continue;
		float o = max(e.x, e.y); float pe = e.x > e.y ? wide.x : wide.y; float rim = max(stripe(o + 0.0015, 0.0017, pe), stripe(o + 0.0098, 0.0017, pe)); float crack_ = stripe(o + 0.0057, 0.0024, pe);
		col *= mix(1.0, 0.93 + 0.12 * dice(vec2(float(k), 3.0)), step(o, -0.011)); col = mix(col, bronze * vec3(0.42, 0.38, 0.34) * (0.7 + 0.6 * mid), rim); r = mix(r, 0.5, rim); col *= 1.0 - 0.88 * crack_; r = mix(r, 0.95, crack_);
		float hole = length(vec2(abs(q.x) - LIDS[k].z * 0.5 + 0.085, q.y)); float cup = clamp(0.5 - (hole - 0.012) / max(px, 0.0008), 0.0, 1.0) * clamp(0.02 / max(px, 0.02), 0.0, 1.0); float lip = clamp(0.5 - (hole - 0.0165) / max(px, 0.0008), 0.0, 1.0) * clamp(0.02 / max(px, 0.02), 0.0, 1.0) - cup;
		col = mix(col, bronze * 0.55, lip); col = mix(col, vec3(0.006), cup); }

	// Scraped by chairs, seats and whatever was dragged out of here; and the six feet of the long table, that stood in one place for forty years.
	float scraped = smoothstep(0.10, 0.65, l.g + (fine.g - 0.1) * 0.25 * step(0.02, l.g)); col = mix(col, worn * 1.35, scraped * 0.50); r = mix(r, 0.78, scraped * 0.8);
	{ vec2 q = vec2(abs(p.x - 7.45) - 0.31, p.y - 24.55); float k = clamp(round(q.y / 1.22), 0.0, 5.0); q.y = abs(q.y - k * 1.22) - 0.16; float e = length(q); const float R = 0.019; float dent = smoothstep(R + px * 0.6, R - px * 0.6 - 0.002, e) * clamp(R / max(px, R), 0.0, 1.0);
		col *= 1.0 - 0.45 * dent; r = mix(r, 0.42, dent); slope += normalize(q + 1e-5) * vec2(sign(p.x - 7.45), 1.0) * -0.35 * smoothstep(0.35 * R, 0.95 * R, e) * smoothstep(1.15 * R, R, e) * clamp(1.0 - px * 90.0, 0.0, 1.0); }

	// The strips. One side of each stands a hair higher than the mix beside it, and there feet have kept it bright; the rest has gone brown under the seal.
	float seg = dice(vec2(floor(p.x / 2.53) + 3.0 * inside, floor(p.y / 2.5))); float high = seg > 0.5 ? across : -across; float bright = clamp(smoothstep(-0.2, 0.9, high) * (0.35 + 0.9 * dull) + 0.7 * through, 0.0, 1.0) * (0.8 + 0.4 * mid);
	bright = mix(bright, 0.40 + 0.35 * dull, smoothstep(0.004, 0.012, px)); vec3 met = mix(bronze * vec3(0.34, 0.29, 0.25), bronze, clamp(bright, 0.0, 1.0)); float me = cover * mix(0.55, 0.92, bright);
	float shrunk = max(stripe(d_x - W - 0.0004, 0.0006, wide.x), max(stripe(d_z - W - 0.0004, 0.0006, wide.y), 0.0)) * (1.0 - inside) * smoothstep(0.40, 0.60, cloud(p * 1.3 + 40.0)); col *= 1.0 - 0.75 * shrunk;
	col = mix(col, met, cover); r = mix(r, mix(0.55, 0.30, bright), cover); relief *= 1.0 - cover;
	slope += (inside > 0.5 ? vec2(0.0) : (abs(d_x) < abs(d_z) ? vec2(sign(d_x), 0.0) : vec2(0.0, sign(d_z)))) * 0.10 * cover * (seg > 0.5 ? 1.0 : -1.0) * smoothstep(0.006, 0.001, px);

	// Dust, which lies thickest where nobody has been; and what was swept to the foot of everything and stayed there.
	float film = t.b * clamp(0.50 + 0.5 * (slow - 0.5) + 0.35 * (mid - 0.5), 0.0, 1.0) * (1.0 - 0.8 * smoothstep(0.1, 0.6, t.r)); col = mix(col, DUST, film * 0.17); r = mix(r, 0.90, film * 0.17); me *= 1.0 - film * 0.5; relief *= 1.0 - 0.3 * film;
	float pack = smoothstep(0.22, 0.80, t.g + (mid - 0.5) * 0.40 + (small - 0.5) * 0.22); col = mix(col, vec3(0.022, 0.019, 0.0155) * mix(0.8, 1.4, small), pack * 0.80); r = mix(r, 0.92, pack); me *= 1.0 - pack; relief *= 1.0 - 0.5 * pack;
	col *= 1.0 + 0.25 * smoothstep(0.15, 0.5, near.g) * smoothstep(0.45, 0.7, mid) * (0.2 + dull); // scuffs

	// Ground flat, by hand: it dishes a hair between the strips, which only a low light shows.
	vec2 dish = vec2(cloud(p * 1.15 + vec2(0.35, 0.0)) - cloud(p * 1.15 - vec2(0.35, 0.0)), cloud(p * 1.15 + vec2(0.0, 0.35)) - cloud(p * 1.15 - vec2(0.0, 0.35))) * 0.011;
	slope += dish + grain * bump * relief * mix(0.16, 1.0, max(through, sun * 0.8)) * smoothstep(0.012, 0.002, px);
	ALBEDO = col; ROUGHNESS = clamp(r, 0.12, 1.0); METALLIC = me; SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(slope.x, 1.0, slope.y)), 0.0)).xyz);
	AO = a.r * (1.0 - 0.35 * t.g); AO_LIGHT_AFFECT = 0.25;
	vec4 off = air_at(pos, vec3(0.0, 1.0, 0.0)); IRRADIANCE = vec4(off.rgb * (1.0 - 0.30 * t.g), off.a);
}
