shader_type spatial;
render_mode cull_disabled;
// The ring, its yard and its house from fifty metres and more (tools/blender/ring_far.py). What a face is, its UVs say, which are metres: from 100
// black panels, from 200 cloth. Whether a blind keeps the sun off a place is worked out here, for shadows are not drawn so far off.
// INSTANCE_CUSTOM: how pale this one is beside its neighbours, 0.5 as drawn; which length it is on, or less than nothing.
uniform mat3 turn = mat3(1.0);                // how the place lies in the world
uniform vec3 middle = vec3(3000.0, 55.0, 6187.0); // the ring's middle, in the world
uniform float scale = 1.0;
uniform vec3 sun_way = vec3(0.225, 0.613, -0.757); // toward it, as the place has it
uniform bool alone = false;                   // it is on no length, and no blind stands before it
uniform vec3 way_light = vec3(0.0);            // what the open way in the middle throws on a face square to it, one metre off; see MillRingLook.SHINES
uniform float out_share = 0.0;                // how far the twelfth's blind is out, 0 to 1
const vec3 FACES = vec3(0.0, 0.6340, -0.7733); const vec3 FOOT = vec3(0.0, -0.7733, -0.6340);
#include "res://kit/ring_bounce.gdshaderinc"
varying flat vec2 which_; varying vec3 lit; varying vec3 nrm; varying vec3 from_mid;
float dice(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float grain(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
// A line `wide` across every `each`, as dark as it comes to when it is finer than a dot of the screen.
float line_(float at, float each, float wide) { float px = fwidth(at) + 1e-6; float w = max(wide, px); return smoothstep(w * 0.5 + px * 0.5, w * 0.5 - px * 0.5, abs(mod(at + each * 0.5, each) - each * 0.5)) * wide / w; }

void vertex() {
	which_ = alone ? vec2(0.5, -1.0) : INSTANCE_CUSTOM.xy; nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 p = transpose(turn) * ((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - middle) / scale;
	from_mid = p;
	float a = max(which_.y, 0.0) * TAU / 12.0; vec3 far = FOOT * cos(a) + vec3(1.0, 0.0, 0.0) * sin(a); vec3 runs = vec3(1.0, 0.0, 0.0) * cos(a) - FOOT * sin(a);
	lit = vec3(dot(p, runs), dot(p, FACES), 144.9 - dot(p, far)); // along its length, toward the sun, in toward the middle
}

void fragment() {
	vec3 col = COLOR.rgb; float r = 0.62; float s = 0.35; vec3 way = nrm * (FRONT_FACING ? 1.0 : -1.0); float dark_ = 0.0;
	if (UV.x >= 200.0) {
		vec2 at = UV - vec2(200.0, 0.0); float lot = which_.x * 91.0;
		bool newer = which_.x > 0.9 && which_.x < 1.5; float tone_ = clamp(which_.x, 0.0, 0.9); col *= (newer ? 2.0 : mix(1.20, 1.85, tone_)) * mix(vec3(1.0, 0.965, 0.90), vec3(1.0), smoothstep(0.35, 0.75, newer ? which_.x : tone_)); r = 0.9; s = 0.2;
		float px = max(length(dFdx(at)), length(dFdy(at)));
		vec2 q = vec2(at.x * 0.55, at.y * 0.9) + lot; float e = 0.08; float h = grain(q); vec2 lean = vec2(grain(q + vec2(e, 0.0)) - h, grain(q + vec2(0.0, e)) - h) / e * smoothstep(0.6, 0.1, px);
		way = normalize(way + (dFdx(vec3(0.0)) + turn * (vec3(1.0, 0.0, 0.0) * lean.x + FOOT * lean.y)) * 0.11);
		col *= 1.0 - 0.34 * max(line_(at.x + 0.75, 1.5, 0.07), line_(at.y + 0.75, 1.5, 0.07)); col *= 0.90 + 0.20 * grain(at * 1.7 + lot);
		// Every square of it was cut from another roll. Where one breadth is lapped on the next it is dark, and brown to either side. Ships went in and
		// out through the middle for a lifetime, and what they breathed out lies on the side toward it.
		col *= mix(0.84, 1.10, dice(floor((at + 0.75) / 1.5) + lot)); float join = 1.0 - smoothstep(0.10, 0.10 + max(px, 0.05), min(at.x, 6.0 - at.x)); col *= 1.0 - 0.62 * join; col *= 1.0 - 0.16 * smoothstep(0.9, 0.0, min(at.x, 6.0 - at.x));
		float soot = grain(vec2(lit.x * 0.11 + which_.y * 7.0, lit.z * 0.30)) * 0.7 + grain(vec2(lit.x * 0.42 + which_.y * 3.0, lit.z * 0.9)) * 0.3; soot = smoothstep(0.30, 0.80, soot + (lit.z + 4.5) * 0.060);
		// One length lay behind where ships stood to burn before they went in: a fan of it, from the edge out.
		if (which_.y == 2.0) { float out_ = 4.6 - lit.z; float aside = abs(lit.x - 9.0 - 0.25 * out_); float fan = (1.0 - smoothstep(0.25, 1.0, aside / (2.6 + 0.80 * out_) + 0.45 * (grain(vec2(lit.x * 0.8, lit.z * 0.35)) - 0.5))) * (1.0 - smoothstep(1.5, 10.5, out_)); col *= mix(vec3(1.0), vec3(0.13, 0.12, 0.11), fan); }
		col *= mix(vec3(1.0), vec3(0.46, 0.42, 0.37), 0.8 * soot * (newer ? 0.25 : 1.0));
		if (which_.x > 1.5) col *= vec3(0.70, 0.50, 0.31) * mix(0.75, 1.15, dice(floor(vec2(at.x / 3.0, at.y / 2.25)) + lot)); // canvas off some ship
		if (which_.x < -0.5) col = vec3(0.050, 0.053, 0.060) * mix(0.7, 1.3, h) * (1.0 - 0.5 * join); // foil: it shows the dark that it looks at
		if (!FRONT_FACING) { col = vec3(0.08, 0.077, 0.073); r = 0.5; }
	} else if (UV.x >= 100.0) {
		dark_ = 1.0; vec2 at = vec2(UV.x - 100.0, UV.y); vec2 cell = vec2(floor(at.x / 4.133), floor(at.y / 2.042)) + which_ * 31.0; float tone = dice(cell);
		col *= mix(0.86, 1.14, tone) * (tone > 0.95 ? 1.25 : 1.0); r = mix(0.50, 0.66, dice(cell + 4.0));
		float gap = max(line_(at.x, 4.133, 0.05), line_(at.y, 2.042, 0.05)); col *= 1.0 - 0.8 * gap;
		col += vec3(0.016) * (line_(at.x + 0.06, 4.133, 0.03) + line_(at.y + 0.05, 2.042, 0.025)) * 0.5;
	}
	else if (which_.y < -0.5) col *= 0.5 + which_.x; // stones, which were not all broken off one rock
	NORMAL = normalize((VIEW_MATRIX * vec4(way, 0.0)).xyz);
	float share = 1.0;
	if (which_.y > -0.5) { // the sun comes past the edge of its blind, or it does not
		float a = which_.y * TAU / 12.0; vec3 far = FOOT * cos(a) + vec3(1.0, 0.0, 0.0) * sin(a); vec3 runs = vec3(1.0, 0.0, 0.0) * cos(a) - FOOT * sin(a);
		vec3 sun = vec3(dot(sun_way, runs), dot(sun_way, FACES), -dot(sun_way, far)); float t = (5.85 - lit.y) / sun.y; vec3 q = lit + sun * t; float upto = which_.y < 0.5 ? mix(-37.4, 36.5, out_share) : 36.5;
		if (t > 0.0) { float edge = max(abs(q.z) - 4.45, max(-37.4 - q.x, q.x - upto)); float soft = t * 0.0025 + fwidth(edge) * 0.7 + 0.01; share = smoothstep(-soft, soft, edge); }
	}
	// There is one light, so what is kept from it is kept from the colour, and given back to what comes from elsewhere.
	float keep = max(share, 0.004); ALBEDO = col * keep; ROUGHNESS = r; SPECULAR = s * keep; METALLIC = 0.0;
	vec3 to_mid = turn * normalize(vec3(0.0, 0.28, 0.96));
	vec3 n_ = transpose(turn) * way; float d2 = max(dot(from_mid, from_mid), 400.0); vec3 way_in = way_light * max(dot(n_, -from_mid) / sqrt(d2), 0.0) / sqrt(d2);
	vec3 falls = way_in + vec3(0.050, 0.051, 0.055) + vec3(0.110, 0.110, 0.100) * pow(clamp(dot(way, to_mid) * 0.5 + 0.5, 0.0, 1.0), 2.0);
	vec3 near_by = abs(which_.y) < 0.5 ? bounced(lit.x, -n_.z, mix(-37.4, 36.5, out_share)) : vec3(0.0);
	if (which_.y < -0.5) falls = way_in + vec3(0.012, 0.012, 0.013) + vec3(0.190, 0.188, 0.172) * pow(clamp(dot(way, to_mid) * 0.5 + 0.5, 0.0, 1.0), 3.0) + vec3(0.200, 0.190, 0.176) * max(dot(way, turn * normalize(vec3(-0.72, -0.35, -0.60))), 0.0); // what hangs in the open has the white of the ring to one side of it and nothing to the other
	RADIANCE = vec4((falls * mix(1.0, 2.0, dark_) + near_by * 0.35) / keep, 1.0); IRRADIANCE = vec4((falls * mix(1.0, 12.0, dark_) + near_by * mix(1.0, 4.0, dark_)) / keep, 1.0); // black panels: see kit/skin.gdshaderinc
}
