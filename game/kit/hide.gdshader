shader_type spatial;
// The skin of the thing in the dark: a thick loose hide, nearly black, crazed all over as an old animal's is, rubbed grey
// where it leans on things, with ore grown out of its back. The folds that show from three metres off are in the shape itself;
// here is what shows from one. tools/blender/stalker.py says where: COLOR.r is how open a spot is,
// COLOR.g how much mineral is on it, COLOR.b a number of its own up to a half, 0.62 for a nail, or one for an eye,
// COLOR.a how firmly it is held: the hems of its loose skin hang and stir.
// The first three of the UVs hold where a point lay before anything bent, so nothing swims as it moves. The last is how far it is rubbed.
#include "res://kit/air.gdshaderinc"
uniform float wet = 0.30;        // how much of it shines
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

void fragment() {
	// Folds too fine to see from here are left out, or they would sparkle.
	float dot_size = length(fwidth(rest)); float near = 1.0 - smoothstep(0.0012, 0.0045, dot_size); float mid = 1.0 - smoothstep(0.0040, 0.0130, dot_size); float far = 1.0 - smoothstep(0.0140, 0.0380, dot_size);
	float broad = lump(rest * 11.0) * 0.65 + lump(rest * 27.0 + 5.0) * 0.35; float grain = lump(rest * vec3(330.0));
	vec3 bent = rest + (vec3(lump(rest * 23.0), lump(rest * 23.0 + 17.0), lump(rest * 23.0 + 41.0)) - 0.5) * 0.015;
	vec2 big = vec2(0.45, 0.5); vec2 small = vec2(0.45, 0.5);
	if (mid > 0.0) big = mix(big, cushion(bent * vec3(52.0, 52.0, 74.0)), mid);
	if (near > 0.0) small = mix(small, cushion(bent * vec3(150.0, 150.0, 190.0) + 7.0), near);
	// Every few fingers' width a deeper crack, long round a limb: the one that still shows from across a room.
	vec2 wide = far > 0.0 ? mix(vec2(0.45, 0.5), cushion((bent + (vec3(lump(rest * 9.0), lump(rest * 9.0 + 13.0), lump(rest * 9.0 + 29.0)) - 0.5) * 0.045) * vec3(15.0, 15.0, 23.0)), far) : vec2(0.45, 0.5);
	float deep = smoothstep(0.0, 0.30, wide.x);
	// It is strong where the hide works, and nearly gone on the plain stretches between.
	float works = clamp(smoothstep(0.38, 0.66, lump(rest * 4.3 + 31.0)) + rub * 0.8, 0.0, 1.0) * (1.0 - horn); deep = mix(1.0, deep, mix(0.42, 1.0, works));
	float plump = smoothstep(0.0, 0.50, big.x); float fine = smoothstep(0.0, 0.45, small.x);
	float ore = smoothstep(0.30, 0.62, COLOR.g + (broad - 0.5) * 0.45 + (grain - 0.5) * 0.25 * near);
	float h = mix(deep * 0.0050 * far + (plump * 0.0022 * mid * mix(0.4, 1.0, broad) * mix(0.55, 1.0, works) + fine * 0.0007 * near) * (1.0 - horn) + grain * 0.00022 * near, grain * 0.0012 * near + broad * 0.002, ore) * (1.0 - eye);
	plain = NORMAL; vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 a = cross(dy, NORMAL); vec3 b = cross(NORMAL, dx); float det = dot(dx, a);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (dFdx(h) * a + dFdy(h) * b) + NORMAL * 1e-12);

	// Old scratches, long and thin, from whatever it has squeezed past: thickest where the blotches are palest.
	float blotch = lump(rest * 5.5 + 3.0); vec3 slant = vec3(dot(rest, vec3(0.80, 0.52, 0.30)), dot(rest, vec3(-0.56, 0.83, 0.05)), dot(rest, vec3(-0.22, -0.21, 0.95)));
	float lines = max(smoothstep(0.90, 0.985, 1.0 - abs(lump(slant * vec3(3.0, 46.0, 9.0)) * 2.0 - 1.0)), smoothstep(0.92, 0.985, 1.0 - abs(lump(slant.yzx * vec3(5.0, 52.0, 8.0) + 9.0) * 2.0 - 1.0)));
	lines *= smoothstep(0.52, 0.72, lump(rest * 7.0 + 21.0)) * mid;
	// Black in the grooves, a dull brown black over the cushions, and grey only where it has been rubbed for a hundred years.
	float top = mix(0.80, smoothstep(0.02, 0.22, big.x), mid) * mix(0.85, 0.70 + 0.30 * smoothstep(0.0, 0.3, small.x), near); float worn = smoothstep(0.25, 1.25, rub + (broad - 0.5) * 0.8 + (blotch - 0.5) * 0.5 + (wide.y - 0.5) * 0.20) * mix(0.50, 1.0, top) * mix(0.45, 1.0, deep);
	vec3 skin = mix(vec3(0.0036, 0.0034, 0.0038), vec3(0.0145, 0.0124, 0.0112), top * mix(0.25, 1.0, smoothstep(0.30, 0.70, blotch * 0.6 + broad * 0.4)) * (0.88 + 0.24 * big.y) * mix(0.30, 1.0, deep) * (0.70 + 0.60 * wide.y));
	skin = mix(skin, vec3(0.052, 0.047, 0.042) * (0.80 + 0.40 * grain), max(worn, lines * 0.55));
	// Dust and dried mud, dull grey brown, on whatever faces up as it rests; dirt from the floors on its feet.
	float dust = smoothstep(-0.06, 0.20, lay.y + (blotch - 0.5) * 0.24) * mix(0.35, 1.0, smoothstep(0.30, 0.65, broad)) * COLOR.r; float floors = (1.0 - smoothstep(-0.42, -0.32, lay.y + (broad - 0.5) * 0.07)) * 0.7;
	skin = mix(skin, vec3(0.041, 0.035, 0.029) * mix(0.55, 1.0, top) * mix(0.45, 1.0, deep) * (0.80 + 0.40 * grain), max(dust, floors) * 0.80);
	// Ship's yellow, scraped off some edge it squeezed past, dragged along its left side and worn thin.
	vec3 off = (lay - vec3(-0.31, 0.02, 0.56)) / vec3(0.17, 0.065, 0.17); float drag = lump(lay * vec3(95.0, 150.0, 4.0) + 3.0) * 0.6 + lump(lay * vec3(240.0, 330.0, 9.0)) * 0.4;
	float smear = (1.0 - smoothstep(0.55, 1.0, length(off) + (lump(lay * vec3(9.0, 60.0, 5.0)) - 0.5) * 0.7)) * smoothstep(0.50, 0.66, drag) * mix(0.35, 1.0, top) * mix(0.5, 1.0, deep);
	skin = mix(skin, vec3(0.120, 0.074, 0.020), smear * 0.45 * (1.0 - eye));
	skin = mix(skin, vec3(0.054, 0.044, 0.032) * mix(0.22, 1.25, lump(rest * vec3(90.0, 14.0, 90.0)) * 0.6 + broad * 0.4), horn);
	float bloom = smoothstep(0.35, 0.65, lump(rest * 19.0 + 11.0) * 0.7 + grain * 0.3);
	vec3 mineral = mix(vec3(0.041, 0.039, 0.038), vec3(0.080, 0.043, 0.028), bloom) * mix(0.35, 1.35, COLOR.r * grain);
	ALBEDO = mix(skin, mineral, ore) * mix(0.18, 1.0, smoothstep(0.20, 0.88, COLOR.r)) * (1.0 - eye * 0.7);
	float slick = smoothstep(0.52, 0.74, broad) * top * wet * COLOR.r * mid;
	ROUGHNESS = mix(mix(mix(0.88, mix(0.80, 0.68, mid), top), 0.30, slick), mix(0.62, 0.92, grain), ore); ROUGHNESS = mix(mix(ROUGHNESS, 0.62, horn), 0.12, eye);
	METALLIC = 0.0; SPECULAR = mix(mix(0.08, 0.24, top * mix(0.4, 1.0, deep)) + 0.35 * slick, 0.2, ore); AO = mix(0.25, 1.0, COLOR.r); AO_LIGHT_AFFECT = 0.5;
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
