shader_type spatial;
// The skin of the thing in the dark. Nearly black, dry in its folds and wet on its high spots, with
// ore grown out of its back. tools/blender/stalker.py says where: COLOR.r is how open a spot is,
// COLOR.g how much mineral is on it, COLOR.b a number of its own up to a half, or one for an eye,
// COLOR.a how firmly it is held: the hems of its loose skin hang and stir.
// The two UVs hold where a point lay before anything bent, so nothing swims as it moves.
#include "res://kit/air.gdshaderinc"
uniform float wet = 0.45;         // how much of it shines
uniform float shine = 70.0;      // how hard the eyes throw a lamp back
uniform float fuzz = 0.55;       // how much light catches along its edges
uniform vec3 shine_colour : source_color = vec3(0.80, 1.0, 0.66);
varying float eye;
varying vec3 rest;

void vertex() {
	eye = step(0.75, COLOR.b); rest = vec3(UV.x, UV.y, UV2.x) + step(COLOR.b, 0.7) * COLOR.b * vec3(7.3, 3.1, 5.7);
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

void fragment() {
	// Folds too fine to see from here are left out, or they would sparkle.
	float dot_size = length(fwidth(rest)); float near = 1.0 - smoothstep(0.002, 0.012, dot_size);
	float broad = lump(rest * 11.0) * 0.65 + lump(rest * 27.0 + 5.0) * 0.35;
	float cords = 1.0 - abs(lump(rest * vec3(62.0, 62.0, 17.0)) * 2.0 - 1.0); float grain = lump(rest * vec3(210.0, 210.0, 150.0));
	float ore = smoothstep(0.30, 0.62, COLOR.g + (broad - 0.5) * 0.45 + (grain - 0.5) * 0.25 * near);
	float high = broad * 0.55 + cords * 0.45;
	float h = mix(cords * 0.0016 + grain * 0.0004, grain * 0.0018 + broad * 0.002, ore) * near * (1.0 - eye);
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec3 a = cross(dy, NORMAL); vec3 b = cross(NORMAL, dx); float det = dot(dx, a);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (dFdx(h) * a + dFdy(h) * b) + NORMAL * 1e-12);

	vec3 skin = mix(vec3(0.0065, 0.0062, 0.0075), vec3(0.021, 0.018, 0.018), broad * cords);
	float bloom = smoothstep(0.35, 0.65, lump(rest * 19.0 + 11.0) * 0.7 + grain * 0.3);
	vec3 mineral = mix(vec3(0.036, 0.040, 0.046), vec3(0.092, 0.042, 0.025), bloom) * mix(0.35, 1.35, COLOR.r * grain);
	ALBEDO = mix(skin, mineral, ore) * (1.0 - eye * 0.7);
	float slick = smoothstep(0.56, 0.74, high) * wet * COLOR.r * (0.35 + 0.65 * COLOR.a);
	ROUGHNESS = mix(mix(mix(0.82, 0.62, grain), 0.20, slick), mix(0.62, 0.92, grain), ore); ROUGHNESS = mix(ROUGHNESS, 0.12, eye);
	METALLIC = 0.0; SPECULAR = mix(mix(0.20, 0.85, slick), 0.2, ore); AO = mix(0.25, 1.0, COLOR.r); AO_LIGHT_AFFECT = 0.5;
	IRRADIANCE = air_at((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
}

void light() {
	float nl = max(dot(NORMAL, LIGHT), 0.0); float nv = max(dot(NORMAL, VIEW), 1e-3); vec3 half_way = normalize(LIGHT + VIEW + vec3(1e-6)); float nh = max(dot(NORMAL, half_way), 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * nl / PI;
	float r = max(ROUGHNESS * ROUGHNESS, 0.01); float d = nh * nh * (r * r - 1.0) + 1.0; float k = r * 0.5;
	float gloss = r * r / (PI * d * d) * 0.25 / ((nl * (1.0 - k) + k) * (nv * (1.0 - k) + k)); float bent = 0.04 + 0.96 * pow(1.0 - max(dot(VIEW, half_way), 0.0), 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * nl * min(gloss, 7.0) * bent * SPECULAR_AMOUNT * 2.0;
	// A nap finer than can be seen: light creeps round the edge of it.
	float edge = pow(1.0 - nv, 3.5); SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * edge * clamp((dot(NORMAL, LIGHT) + 0.35) / 1.35, 0.0, 1.0) * fuzz * 0.030 * (1.0 - eye);
	// An eye sends light straight back the way it came: seen only by whoever stands beside the lamp.
	float back = smoothstep(0.978, 0.9992, dot(LIGHT, VIEW)); vec3 thrown = LIGHT_COLOR * ATTENUATION * shine; thrown *= min(1.0, 9.0 / max(thrown.r, max(thrown.g, max(thrown.b, 1e-4))));
	SPECULAR_LIGHT += thrown * back * back * shine_colour * eye * smoothstep(0.05, 0.5, nv);
}
