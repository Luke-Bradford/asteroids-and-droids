shader_type spatial;
// The Parasol's steel road and all that is steel beside it: plate that boots have kept bright down its middle and nowhere else. The arc goes over it as over the cloth.
// UV2.x: how far in from its own edge a place is, metres; UV2.y: which plate, or how far along a strip.
#include "res://kit/parasol_ground.gdshaderinc"
uniform float kind = 0.0;      // 0: a plate that is walked on, 1: a folded strip, 2: a bolt
uniform vec3 polished = vec3(0.44, 0.435, 0.42);
uniform float oxide = 1.0;
uniform float paint_ = 0.0;     // 1: painted, and chalked by the light

void vertex() { pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }

void fragment() {
	vec3 here = lies * (pos - ground); vec3 way = normalize(lies * nrm); vec2 p = abs(way.y) > 0.6 ? here.xz : abs(way.x) > abs(way.z) ? here.zy : here.xy; vec2 g = here.xz;
	vec2 dx = dFdx(p); vec2 dy = dFdy(p); float px = max(length(dx), length(dy)); vec2 lot = lot2(floor(UV2.y * (1.0 - step(0.5, kind)) + 0.5) + 5.0);
	vec4 far = textureGrad(age, p * 0.13 + 0.31, dx * 0.13, dy * 0.13); vec4 near = textureGrad(age, p * 0.71 + lot, dx * 0.71, dy * 0.71); vec4 fine = textureGrad(age, p * 2.7 + lot.yx, dx * 2.7, dy * 2.7);
	vec4 w = texture(plan, on_plan(g + (vec2(fine.b, fine.a) - 0.35) * 0.008)); vec4 t = texture(told, on_plan(g)); float floor_ = smoothstep(0.8, 0.95, way.y);
	w.r = mix(textureLod(plan, on_plan(g), 3.4).r * 1.15, w.r, 0.22); // steel takes a shine from every sole that slid, not a print
	vec3 a = textureGrad(arm, p / metres + lot, dx / metres, dy / metres).rgb; vec3 bend = textureGrad(nor, p / metres + lot, dx / metres, dy / metres).xyz; vec3 mean = textureLod(diff, vec2(0.5), 16.0).rgb; float even = textureLod(arm, vec2(0.5), 16.0).g;
	float scan = dot(textureGrad(diff, p / metres + lot, dx / metres, dy / metres).rgb, vec3(0.333)) / max(dot(mean, vec3(0.333)), 0.004);
	// Dull: a skin of grey oxide it was given in the yard, darker in one plate than in the next.
	vec3 col = colour * mix(1.0, scan, grain) * mix(0.84, 1.14, lot.x) * mix(0.88, 1.10, far.b + 0.15); float r = clamp(rough * mix(1.0, a.g / max(even, 0.05), 0.6) + (near.b - 0.35) * 0.14, 0.2, 1.0); float me = 0.55 * oxide;
	float edge = UV2.x; float worn = 0.0;
	// Boots: bright, down the middle, in what they reached; each scratch of it the way they went.
	vec4 grit = textureGrad(age, p * 7.3 + lot, dx * 7.3, dy * 7.3); float rub = (scan - 1.0) * 0.18 + (fine.b - 0.35) * 0.16 + (grit.b - 0.35) * 0.30 + (grit.g - 0.1) * 0.5;
	float trod = floor_ * w.r * (1.0 - step(0.5, kind) * 0.5); worn = smoothstep(0.02, 1.02, trod + rub * trod * 1.2) * 0.80;
	worn = max(worn, floor_ * smoothstep(0.012, 0.001, edge) * smoothstep(0.05, 0.4, w.r) * 0.9 * step(kind, 0.5));                    // and every edge on the way
	worn = max(worn, step(0.5, kind) * smoothstep(0.0075, 0.0015, edge + (fine.b - 0.35) * 0.010 + (near.b - 0.35) * 0.012) * (0.30 + 0.9 * t.a));    // a kerb by knees, along its two folds
	col = mix(col, polished * mix(0.86, 1.06, near.b + 0.2), worn); r = mix(r, 0.40 + 0.14 * fine.a, worn); me = mix(me, 0.92, worn);
	// Beside that, where nobody trod, what boots brought: packed along the kerb, and in every joint.
	float grime = floor_ * clamp(smoothstep(0.84, 0.99, w.a) * step(kind, 0.5) * 0.8 + smoothstep(0.018, 0.004, edge) * step(kind, 0.5) * 0.5, 0.0, 1.0) * clamp(0.35 + (near.b - 0.3) * 1.5 + (fine.b - 0.35), 0.0, 1.0);
	col = mix(col, vec3(0.050, 0.046, 0.041), grime * 0.8); r = mix(r, 0.95, grime); me *= 1.0 - grime * 0.8;
	// Twenty-four beds: hard rubber, laid down thin.
	float wheel = floor_ * w.g * clamp(0.80 + (fine.b - 0.35) * 0.8 + (near.a - 0.35) * 0.4, 0.0, 1.0); col = mix(col, vec3(0.022, 0.021, 0.020), wheel * 0.88); r = mix(r, 0.55, wheel * 0.8); me *= 1.0 - wheel * 0.75;
	float scratch = fine.g * smoothstep(0.25, 0.6, near.b); col = mix(col, polished * 0.8, scratch * 0.35 * floor_); r = mix(r, 0.36, scratch * 0.4);
	// The light: it took the grey off to a straw colour, and chalked what was painted.
	float sun = baked(here, way, w.b, (fine.b - 0.35) * 0.010) * (1.0 - 0.55 * worn) * (1.0 - 0.85 * wheel);
	vec3 straw = kind > 0.5 && kind < 1.5 ? vec3(0.40, 0.305, 0.19) : vec3(0.205, 0.140, 0.082); straw = mix(straw, vec3(0.34, 0.30, 0.235), in_room(here) * floor_); straw *= mix(vec3(1.0), scan * vec3(0.55, 0.56, 0.58), paint_); col = mix(col, straw * mix(0.78, 1.22, scan * 0.5 + near.b * 0.5) * mix(0.86, 1.14, lot.y), sun * 0.72); r = mix(r, 0.70, sun * 0.6); me = mix(me, 0.40, sun * 0.7);
	col = mix(col, col * vec3(0.40, 0.33, 0.25), t.b * floor_ * 0.8); r = mix(r, 0.42, t.b * floor_ * 0.6);
	col *= mix(1.0, 0.52, struck(here) * smoothstep(0.2, 0.7, way.y));
	// Down beside a kerb, and down a joint, there is less sky.
	float see = kind < 0.5 ? mix(1.0, 0.46, floor_ * smoothstep(0.88, 1.0, w.a)) : mix(1.0, 0.55, smoothstep(0.7, 0.2, way.y) * smoothstep(0.07, 0.0, here.y)); see *= mix(1.0, 0.4, smoothstep(0.0, -0.010, here.y));
	ALBEDO = col; ROUGHNESS = r; METALLIC = me; SPECULAR = 0.5; NORMAL_MAP = bend; NORMAL_MAP_DEPTH = bump; AO = see * a.r; AO_LIGHT_AFFECT = 0.45;
	vec3 lit = thrown(here, way) * see; IRRADIANCE = vec4(lit, 1.0); RADIANCE = vec4(mix(lit, thrown(here, vec3(0.0, 1.0, 0.0)), 0.5) * 0.9, 1.0);
}
