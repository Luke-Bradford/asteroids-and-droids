shader_type spatial;
// What is in the cold pot, from the first glow to all of it running. In a vacuum the top can only lose heat by shining, so it skins over; the skin breaks
// into plates as what is under it stirs, and the light is in the breaks. The coil heats the outside of the charge, a hand in from the wall, so it opens
// there first. Right at the wall it never does: the copper has water in it, and a rind stays frozen on it (that is what holds the melt). When all of it
// runs the plates that are left are slag, swept out toward the rind. The way of the cracks is as on a lake of lava by night, which skins over alike:
// commons.wikimedia.org/wiki/File:October_10,_2021_%E2%80%94_K%C4%ABlauea,_Halema%E2%80%98uma%E2%80%98u_lava_lake_at_dusk_(96987).jpg; rind: patents.google.com/patent/US4923508A
uniform float heat = 0.0;
// How high over the middle of the pot this stands, and how much of its own height it has now; and how high the old slag stands beside it, drawn by
// slab_seen in tools/blender/melt.py: what is dark there is SLAB.x up, what is white SLAB.y more, and it is SLAB.z either way from the middle.
uniform float sits = 0.62;
uniform float humps = 1.0;
uniform sampler2D slab : repeat_disable, filter_linear;
const vec3 SLAB = vec3(0.40, 0.60, 0.75);
const float WIDE = 0.72;
varying vec3 at;

float dice(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec2 dice2(vec2 p) { return vec2(dice(p), dice(p + vec2(41.3, 17.9))); }
float lump(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y);
}
float rough(vec2 p) { return lump(p) * 0.5 + lump(p * 2.1 + 3.7) * 0.3 + lump(p * 4.3 + 8.1) * 0.2; }
// How far to the nearest break between plates, and a number for the plate.
vec2 plates(vec2 p, float sway) {
	vec2 i = floor(p), f = fract(p), near = vec2(0.0), to = vec2(0.0); float least = 9.0;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		vec2 g = vec2(float(x), float(y)), o = dice2(i + g); vec2 r = g + 0.5 + 0.42 * sin(sway + TAU * o) - f; float d = dot(r, r);
		if (d < least) { least = d; near = g; to = r; }
	}
	float edge = 9.0;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		vec2 g = near + vec2(float(x), float(y)), o = dice2(i + g); vec2 r = g + 0.5 + 0.42 * sin(sway + TAU * o) - f;
		if (dot(to - r, to - r) > 0.00001) edge = min(edge, dot(0.5 * (to + r), normalize(r - to)));
	}
	return vec2(edge, dice(i + near + 5.5));
}
// The pot stands a quarter turn round from this.
float slag(vec2 p) { return SLAB.x + SLAB.y * textureLod(slab, vec2(-p.y, p.x) / (2.0 * SLAB.z) + 0.5, 0.0).r; }
vec3 shine(float t) {
	vec3 c = mix(vec3(0.0), vec3(0.030, 0.0025, 0.0), smoothstep(0.12, 0.36, t));
	c = mix(c, vec3(0.42, 0.050, 0.004), smoothstep(0.34, 0.56, t));
	c = mix(c, vec3(1.05, 0.29, 0.038), smoothstep(0.54, 0.78, t));
	return mix(c, vec3(1.60, 0.74, 0.20), smoothstep(0.78, 1.08, t));
}

void vertex() { at = VERTEX; }
// The lamp that stands for its own light hangs a finger over the middle of it, and there it must not burn a spot.
void light() { DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * min(ATTENUATION, 1.0) * LIGHT_COLOR / PI; }

void fragment() {
	vec2 p = at.xz; float r = length(p) / WIDE, px = max(length(dFdx(at)), length(dFdy(at)));
	float slow = TIME * 0.11, big = rough(p * 3.1 + 2.0), fine = rough(p * 38.0);
	float coil = smoothstep(0.35, 0.80, r) * (1.0 - smoothstep(0.86, 1.0, r));
	float warm = clamp(heat * 1.05 + (coil - 0.5) * 0.30 * (1.2 - heat) + (big - 0.5) * 0.55 * (1.15 - heat), 0.0, 1.1);
	vec2 q = p + (vec2(rough(p * 5.0), rough(p * 5.0 + 19.0)) - 0.5) * 0.17 + (vec2(lump(p * 31.0), lump(p * 31.0 + 7.0)) - 0.5) * 0.020;
	vec2 a = plates(q * 6.0, slow), b = plates(q * 17.0 + 4.0, slow * 1.7); a.x /= 6.0; b.x /= 17.0;

	float gap = mix(0.0012, 0.013, smoothstep(0.25, 1.0, warm)) * (0.35 + 1.3 * lump(p * 11.0 + 30.0)) * smoothstep(0.10, 0.30, warm);
	float swept = 0.50 * (smoothstep(0.50, 0.92, r) - 0.40) * smoothstep(0.6, 1.0, heat);
	float gone = clamp((warm - 0.50) / 0.68, 0.0, 1.0) - swept;
	float stays = smoothstep(gone - 0.05, gone + 0.05, a.y) * smoothstep(gone * 0.62 - 0.08, gone * 0.62 + 0.04, b.y + 0.12 * step(gone, 0.02));
	float skin = smoothstep(gap - px, gap + 0.004 + px, a.x) * stays;
	float split = (1.0 - smoothstep(gap * 0.22 - px * 0.5, gap * 0.22 + 0.003 + px, b.x)) * smoothstep(0.30, 0.62, warm + (lump(p * 7.0 + 50.0) - 0.5) * 0.4);
	// The rind on the copper, and the old slab that stands up out of it on one side.
	float rind = smoothstep(0.895 + 0.05 * big, 0.955 + 0.03 * big, r + 0.05 * smoothstep(0.3, 1.0, -p.x / WIDE));

	// Where it is open a thin film of oxide still forms, and is drawn out into threads and folds by the stirring: up in the middle, out over the top.
	vec2 w = vec2(rough(p * 4.2 + slow * 0.6), rough(p * 4.2 + 23.0 - slow * 0.5)) - 0.5; float film = rough(p * 5.5 + w * 3.2), thread = 1.0 - abs(2.0 * rough(p * 9.0 + w * 5.0 + 11.0) - 1.0);
	thread = smoothstep(0.86, 0.985, thread) * smoothstep(0.35, 0.65, film);
	// Where it comes up against the old slag some of it has frozen on, in bits the size of a finger or a palm, and between them the light gets out.
	float own = sits + at.y * humps, by = slag(p), e = 0.010; vec2 up = vec2(slag(p + vec2(e, 0.0)) - slag(p - vec2(e, 0.0)), slag(p + vec2(0.0, e)) - slag(p - vec2(0.0, e))) / (2.0 * e);
	float off = max(own - by, 0.0) / max(length(up), 0.45), bit = b.y * 0.6 + 0.4 * a.y;
	float holds = (0.008 + 0.105 * smoothstep(0.18, 0.80, bit)) * mix(1.25, 1.05, heat), stuck = 1.0 - smoothstep(holds - 0.004 - px, holds + 0.004 + px, off + 0.012 * (fine - 0.5));
	float shallow = 1.0 - smoothstep(0.06, 0.12, own - by);  // a step in it that lies deep under is no shore
	stuck *= shallow;
	float seam = shallow * (1.0 - smoothstep(0.003, 0.009 + px, off)) * smoothstep(0.34, 0.60, lump(p * 16.0 + 70.0)) + 0.8 * stuck * (1.0 - smoothstep(0.001, 0.004 + px, b.x)) * smoothstep(0.45, 0.65, lump(p * 13.0 + 90.0));
	float open = mix(0.54, 0.95, heat * heat) + 0.08 * coil + (0.34 * (film - 0.5) - 0.13 * thread) * smoothstep(0.2, 0.7, heat);
	float top = mix(0.04, 0.36, warm) + 0.17 * warm * exp(-max(a.x - gap, 0.0) / 0.010) + 0.10 * (fine - 0.5) * warm;
	top = mix(top, open * 0.86, split * 0.85); top = mix(top, 0.10 + 0.30 * heat + 0.12 * (fine - 0.5), rind);
	top = mix(top, 0.10 + 0.26 * heat + 0.12 * (fine - 0.5) + 0.16 * heat * exp(-max(holds - off, 0.0) / 0.012), stuck); top = mix(top, open * 0.92, clamp(seam, 0.0, 1.0) * smoothstep(0.08, 0.3, heat));
	skin = max(skin, max(stuck, clamp(seam, 0.0, 1.0)));
	float hot = mix(open, top, max(skin, rind)) * smoothstep(0.0, 0.10, heat);

	float high = max(skin, rind) * (0.006 + 0.008 * fine + 0.004 * a.y) * (1.0 - 0.6 * split) + 0.003 * lump(p * 9.0 + slow) * (1.0 - skin);
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX), u = cross(dy, NORMAL), v = cross(NORMAL, dx); float det = dot(dx, u);
	float hx = dFdx(high), hy = dFdy(high), far = 1.0 - smoothstep(0.004, 0.02, px);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (hx * u + hy * v) * far);
	ALBEDO = mix(vec3(0.0), mix(vec3(0.050, 0.047, 0.045), vec3(0.135, 0.122, 0.108), fine * 0.7 + 0.3 * a.y), max(skin, rind));
	ROUGHNESS = 0.88; SPECULAR = 0.3 * max(skin, rind);
	EMISSION = shine(hot);
}
