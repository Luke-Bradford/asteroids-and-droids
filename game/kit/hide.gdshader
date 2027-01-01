shader_type spatial;
// The skin of the thing in the dark: a thick loose hide, nearly black, crazed all over as an old animal's is, rubbed grey
// where it leans on things, with ore grown out of its back. The folds that show from three metres off are in the shape itself;
// here is what shows from one. tools/blender/stalker.py says where: COLOR.r is how open a spot is,
// COLOR.g how much mineral is on it, COLOR.b a number of its own up to a half, 0.62 for a nail, or one for an eye,
// COLOR.a how firmly it is held: the hems of its loose skin hang and stir.
// The first three of the UVs hold where a point lay before anything bent, so nothing swims as it moves. The last is how far it is rubbed.
#include "res://kit/air.gdshaderinc"
uniform float wet = 0.80;        // how much its damp places shine
uniform float shine = 70.0;      // how hard the eyes throw a lamp back
uniform float fuzz = 0.20;       // how much light catches along its edges
uniform float lent = 1.6;        // what the nap takes from light that comes from all round: it creeps in between the hairs, and a side in shade is still a side
uniform vec3 shine_colour : source_color = vec3(0.80, 1.0, 0.66);
varying float eye;
varying vec3 rest;   // where it lay, and moved apart for pieces that must not share a pattern
varying vec3 lay;    // where it lay
varying float rub;
varying float horn;
varying vec3 plain;

void vertex() {
	eye = step(0.75, COLOR.b); horn = step(0.56, COLOR.b) - eye; rub = UV2.y; lay = vec3(UV.x, UV.y, UV2.x); rest = lay + step(COLOR.b, 0.7) * COLOR.b * vec3(7.3, 3.1, 5.7);
	float loose = 1.0 - COLOR.a; VERTEX += vec3(sin(TIME * 1.1 + UV2.x * 8.0 + UV.x * 5.0), 0.35 * sin(TIME * 0.8 + UV2.x * 5.0), cos(TIME * 0.9 + UV2.x * 6.0)) * loose * loose * 0.014;
	// Far away an eye would be smaller than a dot of the screen and flicker: it is never let get that small.
	VERTEX += NORMAL * eye * clamp((length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) - 2.0) * 0.0019, 0.0, 0.03);
}

float hash(vec3 p) { p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3)); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float lump(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

vec3 hash3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
// The hide cracks into cushions. How far a point is from the nearest groove, 0 in it, and a number for its cushion.
vec2 cushion(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); float a = 9.0; float b = 9.0; float own = 0.0;
	for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) {
		vec3 g = vec3(float(x), float(y), float(z)); vec3 h = hash3(i + g); vec3 r = g + h - f; float d = dot(r, r);
		if (d < a) { b = a; a = d; own = h.x; } else if (d < b) { b = d; }
	}
	return vec2(sqrt(b) - sqrt(a), own);
}

// Grooves that run one way: nought in one. Long across `p.x` and `p.y`, close together along `p.z`; they fork, and peter out.
float groove(vec3 p, float seed) {
	float a = abs(lump(p + seed) * 2.0 - 1.0); float b = abs(lump(p * vec3(1.7, 1.7, 1.45) + seed + 19.0) * 2.0 - 1.0); return min(a, b * 1.25 + 0.06);
}

void fragment() {
	// Folds too fine to see from here are left out, or they would sparkle.
	float dot_size = length(fwidth(rest)); float near = 1.0 - smoothstep(0.0012, 0.0045, dot_size); float mid = 1.0 - smoothstep(0.0040, 0.0130, dot_size); float far = 1.0 - smoothstep(0.0140, 0.0380, dot_size);
	float broad = lump(rest * 11.0) * 0.65 + lump(rest * 27.0 + 5.0) * 0.35; float grain = lump(rest * vec3(330.0)); float blotch = lump(rest * 5.5 + 3.0);
	vec3 stray = vec3(lump(rest * 9.0), lump(rest * 9.0 + 13.0), lump(rest * 9.0 + 29.0)) - 0.5; vec3 bent = rest + (vec3(lump(rest * 23.0), lump(rest * 23.0 + 17.0), lump(rest * 23.0 + 41.0)) - 0.5) * 0.015;
	vec2 big = vec2(0.45, 0.5); vec2 small = vec2(0.45, 0.5);
	if (mid > 0.0) big = mix(big, cushion(bent * vec3(52.0, 52.0, 66.0)), mid);
	if (near > 0.0) small = mix(small, cushion(bent * vec3(150.0, 150.0, 190.0) + 7.0), near);
	// Wrinkles run round whatever they are on: round the barrel, and below that round the limbs.
	float limb = smoothstep(-0.13, -0.21, lay.y + stray.x * 0.05); vec3 run = rest + stray * 0.040; run = mix(run, run.xzy, step(0.5, limb));
	float seam = mix(0.5, groove(run * vec3(5.0, 5.0, 31.0), 0.0), far) + 0.5 * (1.0 - abs(limb * 2.0 - 1.0)); float crease = mix(0.5, groove(run * vec3(11.0, 11.0, 84.0), 53.0), mid);
	// Strong where the hide works, and nearly gone on the plain stretches between.
	float works = clamp(smoothstep(0.34, 0.62, lump(rest * 4.3 + 31.0)) + rub * 0.6, 0.0, 1.0) * (1.0 - horn); float deep = mix(1.0, smoothstep(0.0, 0.26, seam), mix(0.35, 1.0, works)); float fold = mix(1.0, smoothstep(0.0, 0.30, crease), mix(0.70, 1.0, works));
	// Its throat, chest and the front of its shoulders are armoured with warts, as an old bull seal's neck is: crowded, and worn flat on top.
	float shield = smoothstep(0.30, 0.55, (1.0 - smoothstep(0.30, 0.56, lay.z + stray.y * 0.16)) * smoothstep(0.07, 0.15, lay.z) * (1.0 - smoothstep(0.06, 0.20, lay.y + stray.z * 0.12)) * smoothstep(-0.24, -0.13, lay.y) + (blotch - 0.5) * 0.5) * (1.0 - horn);
	vec2 wart = vec2(0.3, 0.5); if (shield > 0.0) wart = mix(wart, cushion(bent * vec3(37.0, 37.0, 40.0) + 3.0), mix(mid, far, 0.5)); float knob = smoothstep(0.02, 0.42, wart.x);
	float plump = smoothstep(0.0, 0.50, big.x); float fine = smoothstep(0.0, 0.45, small.x);
	float ore = smoothstep(0.30, 0.62, COLOR.g + (broad - 0.5) * 0.45 + (grain - 0.5) * 0.25 * near);
	float hide = deep * 0.0062 * far + fold * 0.0023 * mid + plump * 0.0017 * mid * mix(0.5, 1.0, broad) + fine * 0.0006 * near;
	float h = mix(mix(hide, knob * 0.0085 * mix(0.55, 1.0, wart.y) + fine * 0.0006 * near, shield) * (1.0 - horn) + grain * 0.00022 * near, grain * 0.0012 * near + broad * 0.002, ore) * (1.0 - eye);
	plain = NORMAL; vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 a = cross(dy, NORMAL); vec3 b = cross(NORMAL, dx); float det = dot(dx, a);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (dFdx(h) * a + dFdy(h) * b) + NORMAL * 1e-12);

	// How high a spot stands among its neighbours: the grooves keep their dark and their damp, the tops are rubbed.
	float top = mix(mix(0.80, mix(0.45, 1.0, smoothstep(0.02, 0.22, big.x)) * mix(0.35, 1.0, fold), mid) * mix(0.25, 1.0, deep), mix(0.12, 1.0, knob), shield) * mix(0.85, 0.72 + 0.28 * smoothstep(0.0, 0.3, small.x), near);
	// Old scratches, long and thin, from whatever it has squeezed past: thickest where the blotches are palest.
	vec3 slant = vec3(dot(rest, vec3(0.80, 0.52, 0.30)), dot(rest, vec3(-0.56, 0.83, 0.05)), dot(rest, vec3(-0.22, -0.21, 0.95)));
	float lines = max(smoothstep(0.90, 0.985, 1.0 - abs(lump(slant * vec3(3.0, 46.0, 9.0)) * 2.0 - 1.0)), smoothstep(0.92, 0.985, 1.0 - abs(lump(slant.yzx * vec3(5.0, 52.0, 8.0) + 9.0) * 2.0 - 1.0)));
	lines *= smoothstep(0.52, 0.72, lump(rest * 7.0 + 21.0)) * mid;
	// It is damp, and dries in patches. Wet it is black and shines; the wet stands in beads on its back and runs down its flanks in streaks.
	float streak = lump(vec3(rest.x * 26.0, rest.y * 3.5, rest.z * 30.0) + 71.0); float damp = smoothstep(0.40, 0.58, blotch * 0.55 + lump(rest * 2.6 + 47.0) * 0.45 + (streak - 0.5) * 0.42 * smoothstep(0.16, -0.02, lay.y)) * (1.0 - horn) * (1.0 - ore);
	float worn = smoothstep(0.35, 1.25, rub + (broad - 0.5) * 0.8 + (blotch - 0.5) * 0.5) * top;
	// Black in the grooves, slate on the plain hide, brown where it thins, and flesh where two folds part.
	vec3 skin = mix(vec3(0.0030, 0.0027, 0.0030), mix(vec3(0.0165, 0.0135, 0.0125), vec3(0.0360, 0.0215, 0.0145), smoothstep(0.40, 0.66, lump(rest * 3.4 + 90.0))), top * (0.72 + 0.56 * big.y));
	float flesh = smoothstep(0.30, 0.48, COLOR.r) * (1.0 - smoothstep(0.56, 0.80, COLOR.r)) * smoothstep(0.38, 0.62, lump(rest * 6.1 + 15.0)); skin = mix(skin, vec3(0.072, 0.026, 0.019) * mix(0.5, 1.0, top), flesh * 0.70 * (1.0 - horn));
	skin = mix(skin, mix(vec3(0.034, 0.024, 0.020), vec3(0.105, 0.064, 0.048), smoothstep(0.30, 0.95, wart.y)) * mix(0.30, 1.0, knob), shield * smoothstep(0.35, 0.85, wart.y + (broad - 0.5) * 0.8));
	skin = mix(skin, vec3(0.072, 0.056, 0.045) * (0.80 + 0.40 * grain), max(worn * 0.85, lines * 0.60));
	// Soil of the garden, wet on its feet and dried and flaking higher up its limbs and on its belly; dust in handfuls on its back, never all over.
	float mud = (1.0 - smoothstep(-0.33, -0.13, lay.y + (broad - 0.5) * 0.24 + (blotch - 0.5) * 0.16)) * smoothstep(0.10, 0.34, big.x * 1.1 + (broad - 0.35)); float dust = smoothstep(0.06, 0.24, lay.y + (blotch - 0.5) * 0.24) * smoothstep(0.50, 0.68, broad) * COLOR.r;
	skin = mix(skin, mix(vec3(0.125, 0.088, 0.055), vec3(0.038, 0.025, 0.016), smoothstep(-0.36, -0.44, lay.y)) * mix(0.45, 1.0, top) * (0.75 + 0.50 * grain), mud * 0.85 * (1.0 - horn)); skin = mix(skin, vec3(0.072, 0.056, 0.042) * mix(0.55, 1.0, top) * (0.80 + 0.40 * grain), dust * 0.6);
	float soaks = damp * (1.0 - 0.75 * mud) * (1.0 - 0.5 * worn); skin *= mix(1.0, 0.42, soaks);
	// Ship's yellow, scraped off some edge it squeezed past, dragged along its left side and worn thin.
	vec3 off = (lay - vec3(-0.31, 0.02, 0.56)) / vec3(0.17, 0.065, 0.17); float drag = lump(lay * vec3(95.0, 150.0, 4.0) + 3.0) * 0.6 + lump(lay * vec3(240.0, 330.0, 9.0)) * 0.4;
	float smear = (1.0 - smoothstep(0.55, 1.0, length(off) + (lump(lay * vec3(9.0, 60.0, 5.0)) - 0.5) * 0.7)) * smoothstep(0.50, 0.66, drag) * mix(0.35, 1.0, top) * mix(0.5, 1.0, deep);
	skin = mix(skin, vec3(0.120, 0.074, 0.020), smear * 0.45 * (1.0 - eye));
	skin = mix(skin, vec3(0.054, 0.044, 0.032) * mix(0.22, 1.25, lump(rest * vec3(90.0, 14.0, 90.0)) * 0.6 + broad * 0.4), horn);
	float bloom = smoothstep(0.35, 0.65, lump(rest * 19.0 + 11.0) * 0.7 + grain * 0.3);
	vec3 mineral = mix(vec3(0.041, 0.039, 0.038), vec3(0.080, 0.043, 0.028), bloom) * mix(0.35, 1.35, COLOR.r * grain);
	ALBEDO = mix(skin, mineral, ore) * mix(0.18, 1.0, smoothstep(0.20, 0.88, COLOR.r)) * (1.0 - eye * 0.7);
	// A film of wet, broken by every wrinkle and quite gone from the tops that have dried.
	float slick = soaks * wet * mix(0.35, 1.0, COLOR.r) * mix(0.30, 1.0, top) * mix(0.40, 1.0, max(works, shield)) * mix(1.0, 0.45 + 0.90 * small.y, near) * mix(1.0, smoothstep(0.25, 0.60, streak) * 0.75 + 0.35, mid); float dull = mix(0.84, 0.66, top * mid);
	ROUGHNESS = mix(mix(dull, mix(0.58, 0.43, mid) + 0.16 * (grain - 0.5) * near + 0.14 * (broad - 0.5), slick), mix(0.62, 0.92, grain), ore); ROUGHNESS = mix(mix(ROUGHNESS, 0.62, horn), 0.12, eye);
	METALLIC = 0.0; SPECULAR = mix(mix(mix(0.04, 0.10, top), 0.23, slick), 0.2, ore); AO = mix(0.25, 1.0, COLOR.r) * mix(1.0, 0.55 + 0.45 * deep, far); AO_LIGHT_AFFECT = 0.5;
	IRRADIANCE = lent * air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
}

void light() {
	// The light is gone before the shape's own shadow begins, or that shadow shows the edges of its triangles.
	float nl = max(dot(NORMAL, LIGHT), 0.0) * smoothstep(0.0, 0.28, dot(plain, LIGHT)); float nv = max(dot(NORMAL, VIEW), 1e-3); vec3 half_way = normalize(LIGHT + VIEW + vec3(1e-6)); float nh = max(dot(NORMAL, half_way), 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * nl / PI;
	float r = max(ROUGHNESS * ROUGHNESS, 0.01); float d = nh * nh * (r * r - 1.0) + 1.0; float k = r * 0.5;
	float gloss = r * r / (PI * d * d) * 0.25 / ((nl * (1.0 - k) + k) * (nv * (1.0 - k) + k)); float bent = 0.04 + 0.96 * pow(1.0 - max(dot(VIEW, half_way), 0.0), 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * nl * min(gloss, 7.0) * bent * SPECULAR_AMOUNT * 2.0;
	// A nap finer than can be seen: light creeps round the edge of it.
	float edge = pow(1.0 - nv, 3.5); SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * edge * clamp((dot(NORMAL, LIGHT) + 0.35) / 1.35, 0.0, 1.0) * fuzz * min(SPECULAR_AMOUNT * 4.0, 1.0) * 0.030 * (1.0 - eye);
	// An eye sends light straight back the way it came: seen only by whoever stands beside the lamp.
	float back = smoothstep(0.978, 0.9992, dot(LIGHT, VIEW)); vec3 thrown = LIGHT_COLOR * ATTENUATION * shine; thrown *= min(1.0, 9.0 / max(thrown.r, max(thrown.g, max(thrown.b, 1e-4))));
	SPECULAR_LIGHT += thrown * back * back * shine_colour * eye * smoothstep(0.05, 0.5, nv);
}
