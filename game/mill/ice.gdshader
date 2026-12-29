shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;
// Ice as it is found in the dark. Laid down slowly it is clear, and what is behind it is seen bent and a little drowned. Laid down fast it is
// white, for it is full of nothing. How thick it is under each point is had from the picture behind it.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depths : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler3D lumps : filter_linear_mipmap, repeat_enable;

// 0 is glass, 1 is milk.
uniform float white : hint_range(0.0, 1.0) = 0.0;
// How far it stands off what it grew on, in metres; and how uneven that is.
uniform float stands = 0.1;
uniform float uneven : hint_range(0.0, 1.0) = 0.35;
uniform float bends = 0.10;
// What a metre of it takes out of the light. Ice keeps the red.
uniform vec3 drinks = vec3(0.55, 0.22, 0.16);
// A lamp frozen in, in the world, and how bright; and the one that is carried, which shines the way it is looked.
uniform vec4 lamp = vec4(0.0);
uniform vec3 lamp_hue : source_color = vec3(1.0, 0.72, 0.42);
uniform vec4 torch = vec4(0.0);
// How much a clear metre of it hides, and how much of the carried lamp it throws back.
uniform float fogs = 0.10;
uniform float throws = 0.22;
// Blocks of it that somebody is at: where the middle of each is, and how far through the work is. It goes white along the breaks first.
uniform vec4 worked[4];
uniform float block = 0.6;
// 1 is ice that fills the Kettle's long way. Where it grips the steel it is white with air, and clears within a hand or two of it; and there are
// breaks inside it, that show as faces and not as lines, when a lamp stands right for them.
uniform float cracks : hint_range(0.0, 1.0) = 0.0;
// Where the sill of her hatch is, from which the way is measured; which blocks are left, one dot to each; and the middle, size and lie of each break.
uniform vec3 sill = vec3(0.0);
uniform sampler3D left : filter_linear, repeat_disable;
uniform vec4 breaks[3];
uniform vec3 lies[3];
// The way itself: from the middle of it to a side, how high, how round it is at the top; its axis along z; and where the blocks begin and how many.
const vec3 BORE = vec3(1.31, 2.50, 0.50);
const float AXIS = -16.575;
const vec3 FIRST = vec3(14.1, 0.0, -17.775);
const vec3 MANY = vec3(13.0, 4.0, 4.0);
// Her ribs: where one is, how far it is to the next, how far they stand in. And what runs along her: across, up, and how thick.
const vec3 RIBS = vec3(3.9, 1.5, 0.15);
const vec3 LINES[5] = {vec3(-0.30, 2.19, 0.105), vec3(0.06, 2.245, 0.06), vec3(0.45, 2.27, 0.12), vec3(-1.03, 1.06, 0.023), vec3(1.03, 1.06, 0.023)};

varying vec3 world;
varying vec3 world_n;
// How much is seen bent here: 1, or less where the maker of the mesh says so by the clearness of its corners.
varying float swerves;

float lump(vec3 p) { return texture(lumps, p * 0.31).r * 0.65 + texture(lumps, p * 1.13).r * 0.35; }

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	float e = 0.07; vec3 side = normalize(abs(n.y) < 0.9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))); vec3 up = cross(side, n);
	// Where it runs out to nothing at its rim is told by the colour of the corners.
	float here = stands * (1.0 + uneven * 2.4 * (lump(p) - 0.5)) * COLOR.r;
	float a = stands * (1.0 + uneven * 2.4 * (lump(p + side * e) - 0.5)); float b = stands * (1.0 + uneven * 2.4 * (lump(p + up * e) - 0.5));
	vec3 bent = normalize(n - side * (a - here) / e - up * (b - here) / e);
	VERTEX += NORMAL * here; NORMAL = normalize(transpose(mat3(MODEL_MATRIX)) * bent); world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; world_n = bent; swerves = COLOR.a;
}

// How far a place in the long way is from the steel round it: less than nothing is in the steel. Across from the axis, and up.
float steel(vec2 q) {
	q.x = abs(q.x); vec2 c = q - BORE.xy + BORE.z; float d = c.x > 0.0 && c.y > 0.0 ? BORE.z - length(c) : min(BORE.x - q.x, BORE.y - q.y); return min(d, q.y);
}
float is_left(vec3 p) { return smoothstep(0.35, 0.60, texture(left, (p - FIRST) / (MANY * block)).r); }
// How far the white reaches in there, 0 to 1: in needles that stand on the steel, side by side, as long as the ice was quick to grow.
float tongues(vec3 p, float off) {
	float round_ = atan(p.y - 1.2, p.z - AXIS) * 1.3; float slow = lump(vec3(p.x, round_ * 0.9, 0.4) * 1.1); float thin = texture(lumps, vec3(p.x * 4.3, round_ * 4.7, off * 0.55)).r * 0.75 + texture(lumps, vec3(p.x * 11.0, round_ * 12.0, off * 1.1 + 0.5)).r * 0.25;
	return clamp(smoothstep(0.25, 0.75, slow) * 0.55 + smoothstep(0.28, 0.72, thin) * 0.45, 0.0, 1.0);
}
// How far one goes through what clings to a side, that gets thinner by `fades`, going away from it at such a rate.
float clings(float off, float rate, float fades, float far) { return exp(-max(0.0, off) / fades) * smoothstep(-0.12, 0.12, rate) / (1.0 / max(far, 0.01) + max(rate, 0.0) / fades); }

// A turn that lies along nothing, so that small lumps laid by it are not seen to come again.
const mat3 TURNED = mat3(vec3(0.36, 0.48, -0.80), vec3(-0.80, 0.60, 0.00), vec3(0.48, 0.64, 0.60));
// Which end of the line of sight most of the white is at.
vec3 sunk_at(vec3 p, vec3 last, float near_, float off_) { return near_ > off_ ? p : last; }

// What one lamp in the ice throws along a line of sight into the eye, from o along d for so far.
float haze(vec3 o, vec3 d, float far, vec3 at) {
	vec3 to = at - o; float along = dot(to, d); float off = max(0.14, length(to - d * along)); return (atan((far - along) / off) + atan(along / off)) / off;
}

void fragment() {
	vec3 look = normalize(world - CAMERA_POSITION_WORLD);
	// Small unevenness, from the same lumps, much finer.
	vec3 w = world * 2.6; float c = texture(lumps, w).r; vec3 fine = vec3(texture(lumps, w + vec3(0.02, 0, 0)).r, texture(lumps, w + vec3(0, 0.02, 0)).r, texture(lumps, w + vec3(0, 0, 0.02)).r) - c;
	vec3 n = normalize(normalize(world_n) - fine * mix(0.35, 1.2, white)); vec3 seen = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// What is lit in clear ice is lit inside it, whichever way its face looks. So a face seen nearly along itself is lit as if it leaned this way.
	NORMAL = normalize(seen + vec3(0.0, 0.0, (1.0 - max(0.0, seen.z)) * (1.0 - white)));

	// How much ice there is behind this point, and what is seen through it.
	float here = -VERTEX.z; vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depths, SCREEN_UV).r, 1.0); float deep = max(0.0, -q.z / q.w - here) / max(0.2, -normalize(VERTEX).z);
	// A face looked at along itself would have to show what is not in the picture, so it bends nothing.
	vec2 to = SCREEN_UV - seen.xy * max(0.0, seen.z) * bends * swerves * min(1.0, deep) / max(1.0, here * 0.7);
	// What stands before the ice is not seen through it: near its edge the bend dies away and leaves no torn rim.
	vec4 r = INV_PROJECTION_MATRIX * vec4(to * 2.0 - 1.0, texture(depths, to).r, 1.0); float past = -r.z / r.w - here; float bent = smoothstep(0.0, 0.12 + 0.02 * here, past); to = mix(SCREEN_UV, to, bent); deep = mix(deep, max(0.0, past) / max(0.2, -normalize(VERTEX).z), bent);
	deep = min(deep, 14.0);

	float flaws = 0.0; float grown = 0.0; vec3 glints = vec3(0.0); float sunk = 0.0; float pinned = 1.0;
	if (cracks > 0.0) {
		// Only so far as the ice goes.
		vec3 p = world - sill; vec2 from = vec2(p.z - AXIS, p.y); vec2 goes = vec2(look.z, look.y); float ends = look.x > 0.0 ? FIRST.x + MANY.x * block + 0.1 - p.x : p.x - FIRST.x + 0.1; float far = min(deep, max(0.0, ends) / max(0.02, abs(look.x)));
		vec3 last = p + look * far; vec2 to_ = from + goes * far; float still = is_left(last - look * 0.12);
		// White with air along the steel, at this end of the line of sight and at the other. It reaches in by tongues, as the cold did.
		float da = steel(from); float db = steel(to_); const float STEP = 0.03; float ra = (steel(from + goes * STEP) - da) / STEP; float rb = (steel(to_ - goes * STEP) - db) / STEP;
		float a = tongues(p, da); float b = tongues(last, db); float fa = mix(0.030, 0.125, a); float fb = mix(0.030, 0.090, b);
		float near_ = 8.5 * (0.45 + 1.0 * a) * clings(da, ra, fa, far); float off_ = mix(16.0, 2.5, smoothstep(0.05, 1.1, far)) * (0.60 + 0.7 * b) * mix(1.0, 0.15 + 1.25 * smoothstep(0.36, 0.60, lump(last * 0.8 + 0.3)), smoothstep(0.3, 1.3, far)) * clings(db, rb, fb, far) * still * exp(-far * 0.10);
		// And round each rib that is met on the way, and along the pipes and the rails.
		float k0 = ceil((min(p.x, last.x) - RIBS.x) / RIBS.y); for (int k = 0; k < 6; k++) {
			float x = RIBS.x + RIBS.y * (k0 + float(k)); if (x > max(p.x, last.x)) { break; } float t = (x - p.x) / look.x; vec3 at = p + look * t; float d = steel(from + goes * t) - RIBS.z;
			off_ += exp(-max(0.0, d) / 0.05) * smoothstep(-0.16, -0.02, d) * (0.35 + 0.8 * smoothstep(0.35, 0.70, lump(at * 2.3))) * 0.55 * is_left(at) * exp(-t * 0.12);
		}
		for (int k = 0; k < 5; k++) {
			vec2 c = LINES[k].xy - from; float t = clamp(dot(c, goes) / max(0.0004, dot(goes, goes)), 0.0, far); vec3 at = p + look * t; float d = length(c - goes * t) - LINES[k].z; if (d > 0.35) { continue; }
			off_ += exp(-max(0.0, d) / 0.022) * min(far, 0.06 / max(0.05, length(goes))) * 4.0 * (0.2 + 1.2 * smoothstep(0.35, 0.68, lump(at * 2.1))) * is_left(at) * exp(-t * 0.3);
		}
		// What makes it white is bubbles no bigger than pins, so close to it is grained.
		vec3 pins = sunk_at(p, last, near_, off_); pins += 0.030 * vec3(texture(lumps, pins * 0.83).r, texture(lumps, pins * 0.83 + 0.33).r, texture(lumps, pins * 0.83 + 0.67).r); float grain = texture(lumps, TURNED * pins * 8.7).r * 0.5 + texture(lumps, TURNED * (TURNED * pins) * 21.3 + 0.4).r * 0.5; grain = smoothstep(0.30, 0.70, grain); near_ *= 0.55 + 0.9 * grain; off_ *= 0.55 + 0.9 * grain; pinned = 0.72 + 0.56 * grain;
		grown = 1.0 - exp(-near_ - off_); sunk = off_ / max(0.001, near_ + off_) * far;
		// The breaks. Each bends a little and is rippled like a shell, ends short on the side it ran to and thins out to nothing on the other, and throws a lamp back only where it lies right.
		for (int k = 0; k < 3; k++) {
			vec3 v = lies[k]; float slant = dot(look, v); if (abs(slant) < 0.05) { continue; }
			float t = dot(breaks[k].xyz - p, v) / slant; vec3 at = p + look * t; t += (lump(at * 0.9 + float(k)) - 0.5) * 0.34 / (sign(slant) * max(0.35, abs(slant))); if (t <= 0.0 || t >= far) { continue; } at = p + look * t;
			vec3 arm = at - breaks[k].xyz; float out_ = length(arm) / breaks[k].w + (lump(at * 0.8 + float(k) * 0.31) - 0.5) * 1.2; float is = smoothstep(1.0, mix(0.93, 0.05, smoothstep(-0.35, 0.45, dot(arm, vec3(0.0, 0.8, 0.6 * sign(v.z))) / breaks[k].w)), out_) * is_left(at) * smoothstep(0.0, 0.40, far - t) * smoothstep(0.0, 0.15, t) * smoothstep(0.10, 0.45, steel(vec2(at.z - AXIS, at.y))); if (is <= 0.0) { continue; }
			vec3 w3 = at * 0.45; vec3 rip = vec3(texture(lumps, w3).r, texture(lumps, w3 + 0.33).r, texture(lumps, w3 + 0.67).r) - 0.5; vec3 m = normalize(v + rip * 0.50 + normalize(arm + 0.001) * sin(length(arm) * 38.0 + rip.x * 14.0) * 0.030);
			float lit = pow(abs(dot(look, m)), 26.0); float reach = distance(world, CAMERA_POSITION_WORLD) + t; glints += is * vec3(0.80, 0.93, 1.0) * torch.w * lit * 0.45 * smoothstep(0.2, 2.6, reach) / (1.0 + reach * reach * 0.10);
			vec3 away = lamp.xyz - sill - at; float off = length(away); glints += is * lamp_hue * lamp.w * pow(max(0.0, dot(reflect(look, m), away / off)), 10.0) * 0.35 / (0.4 + off * off);
			flaws += is * (0.12 + 0.32 * smoothstep(0.25, 1.0, out_) + 0.14 * smoothstep(0.35, 0.75, lump(at * 1.1)) + 0.20 * pow(1.0 - abs(slant), 2.0)) * exp(-t * 0.25);
		}
	} else {
		// Old breaks in it: flat veils at a few slants, each only here and there, brightest seen edge on. And bubbles in strings, the way it grew.
		const vec3 LIES[4] = {vec3(0.83, 0.31, 0.46), vec3(-0.52, 0.68, 0.52), vec3(0.22, -0.40, 0.89), vec3(-0.71, -0.15, 0.69)};
		for (int k = 0; k < 4; k++) {
			vec3 v = LIES[k]; float slant = dot(look, v); float every = 0.62 + 0.23 * float(k); float warp = (texture(lumps, world * 0.17 + float(k) * 0.29).r - 0.5) * 0.35;
			float d = mod((every - mod(dot(world, v) + warp, every)) * sign(slant) + (slant < 0.0 ? every : 0.0), every) / max(0.08, abs(slant)); if (d > deep) { continue; }
			vec3 at = world + look * d; float patchy = smoothstep(0.58, 0.68, texture(lumps, at * 0.33 + float(k) * 0.41).r); float grain = texture(lumps, at * vec3(2.2, 0.7, 2.2)).r;
			flaws += patchy * (0.10 + 0.55 * pow(1.0 - abs(slant), 3.0)) * smoothstep(0.30, 0.75, grain) * exp(-d * 0.5);
		}
		for (int k = 0; k < 3; k++) { float d = 0.05 + 0.17 * float(k); if (d > deep) { break; } vec3 at = world + look * d; flaws += smoothstep(0.76, 0.86, texture(lumps, at * vec3(6.1, 1.9, 5.3) + float(k) * 0.3).r) * smoothstep(0.56, 0.72, texture(lumps, at * 0.27 + 0.7).r) * 0.22; }
	}
	float broken = 0.0;
	for (int k = 0; k < 4; k++) {
		if (worked[k].w <= 0.0) { continue; }
		vec3 off = abs(world - worked[k].xyz); float edge = block * 0.5 - max(off.x, max(off.y, off.z)) + (texture(lumps, world * 3.1).r - 0.5) * 0.09; float two = block * 0.5 - (off.x + off.y + off.z - max(off.x, max(off.y, off.z)) - min(off.x, min(off.y, off.z)));
		broken = max(broken, smoothstep(-0.03, 0.02, edge) * (smoothstep(0.02 + 0.30 * worked[k].w, 0.0, abs(two) + 0.10 * texture(lumps, world * 7.0).r) * 0.75 * smoothstep(0.0, 0.25, worked[k].w) + 0.25 * worked[k].w));
	}
	flaws += broken * 1.6;
	float milk = 1.0 - (1.0 - white) * (1.0 - clamp(flaws * 0.8, 0.0, 0.75)); float hides = 1.0 - exp(-deep * mix(fogs, 46.0, white * white)) * (1.0 - clamp(flaws * 0.55, 0.0, 0.7));
	// What is white far in has less of the carried lamp than the face of the ice has, and what is near the lamp in there has that.
	float dim = 1.0;
	if (cracks > 0.0) { milk = max(milk, grown); hides = 1.0 - (1.0 - hides) * (1.0 - grown); dim = mix(1.0, pow(here / (here + sunk), 2.0) * pinned, grown); }
	vec3 behind = textureLod(screen, to, mix(0.0, 5.0, clamp(white * 1.6, 0.0, 1.0)) + min(1.6, deep * 0.25)).rgb * exp(-drinks * deep);

	vec3 glow = vec3(0.0); float thick = mix(0.045, 0.5, white);
	if (lamp.w > 0.0) { glow += lamp_hue * lamp.w * thick * haze(world, look, deep, lamp.xyz) * exp(-drinks * distance(world, lamp.xyz) * 0.8); }
	if (torch.w > 0.0) { float t = distance(world, torch.xyz); glow += torch.w * thick * throws * (1.0 - exp(-deep * 1.3)) / (1.0 + t * t * 0.35) * vec3(0.80, 0.93, 1.0) * smoothstep(0.72, 0.98, dot(look, normalize(-(INV_VIEW_MATRIX[2].xyz)))); }

	if (cracks > 0.0) { vec3 off = world + look * sunk - lamp.xyz; glow += glints + vec3(0.80, 0.93, 1.0) * torch.w * 0.14 * swerves * swerves * pow(1.0 - max(0.0, dot(n, -look)), 3.0) / (1.0 + here * here * 0.12) + lamp_hue * lamp.w * grown * 0.08 / (0.35 + dot(off, off)); }

	// Who stands before great clear ice sees their own lamp in it; but not so much of it that it hides what is inside.
	ALBEDO = mix(vec3(0.0), vec3(0.80, 0.84, 0.87), hides * mix(0.12, 1.0, milk) * dim); ROUGHNESS = mix(0.10, 0.62, white) + 0.12 * c; SPECULAR = cracks > 0.0 ? 0.07 : 0.32; METALLIC = 0.0;
	EMISSION = behind * (1.0 - hides) + glow; BACKLIGHT = vec3(0.10, 0.13, 0.15) * white; ALPHA = 1.0;
}
