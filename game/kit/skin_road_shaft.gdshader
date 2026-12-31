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
	float lane = textureLod(plan, on_plan(g), 4.6).r * 0.62 + textureLod(plan, on_plan(g), 3.2).r * 0.45; lane = mix(lane, textureLod(plan, on_plan(g), 6.0).r * 1.15, in_room(here)); // steel takes a shine from every sole that slid, not a print, and no seam stops it
	vec3 a = textureGrad(arm, p / metres + lot, dx / metres, dy / metres).rgb; vec3 bend = textureGrad(nor, p / metres + lot, dx / metres, dy / metres).xyz; vec3 mean = textureLod(diff, vec2(0.5), 16.0).rgb; float even = textureLod(arm, vec2(0.5), 16.0).g;
	float scan = dot(textureGrad(diff, p / metres + lot, dx / metres, dy / metres).rgb, vec3(0.333)) / max(dot(mean, vec3(0.333)), 0.004);
	// Dull: a skin of grey oxide it was given in the yard, darker in one plate than in the next.
	vec3 col = colour * mix(1.0, scan, grain) * mix(0.84, 1.14, lot.x) * mix(0.96, 1.03, far.b + 0.15); float inner = in_room(here); float r = clamp(rough * mix(1.0, a.g / max(even, 0.05), mix(0.5, 0.15, inner)) + (near.b - 0.35) * mix(0.05, 0.02, inner), 0.2, 1.0); float me = 0.55 * oxide;
	float edge = UV2.x; float worn = 0.0; float home = in_room(here) * floor_;
	// Boots: the grey is rubbed through, most in the middle and less and less to either side, and what is under it is bare and smooth.
	vec4 grit = textureGrad(age, p * 7.3 + lot, dx * 7.3, dy * 7.3); float trod = floor_ * lane * (1.0 - step(0.5, kind) * 0.5); worn = smoothstep(0.05, 0.62, trod + (near.b - 0.35) * 0.04 + (fine.b - 0.35) * 0.05 * smoothstep(0.0, 0.3, trod)) * smoothstep(0.015, 0.10, trod); float smooth_ = worn * (1.0 - home);
	{ // Indoors it was painted, and soles take the shine off paint: a dull lane from the door to the racks. Along the walls lies what nobody swept.
		float dulled = home * smoothstep(0.03, 0.42, trod + (near.b - 0.35) * 0.03); col = mix(col, col * 1.75 + vec3(0.036, 0.034, 0.030), dulled * 0.9); r = mix(r, 0.86, dulled); me *= 1.0 - 0.6 * dulled; worn *= 1.0 - home;
		float wall = min(in_of(g, room), 9.0); float lint = home * smoothstep(0.60, 0.04, wall + (near.b - 0.35) * 0.16 + (fine.b - 0.35) * 0.14); col = mix(col, vec3(0.27, 0.258, 0.228), lint * 0.85); r = mix(r, 0.97, lint); me *= 1.0 - lint; }
	worn = max(worn, floor_ * smoothstep(0.012, 0.001, edge) * smoothstep(0.05, 0.4, lane) * 0.5 * step(kind, 0.5));                    // and every edge on the way
	worn = max(worn, step(0.5, kind) * smoothstep(0.0075, 0.0015, edge + (fine.b - 0.35) * 0.010 + (near.b - 0.35) * 0.012) * (0.30 + 0.9 * t.a));    // a kerb by knees, along its two folds
	col = mix(col, polished * mix(0.90, 1.04, near.b + 0.2), worn); r = mix(r, 0.27 + 0.10 * fine.a + 0.10 * (grit.b - 0.2), worn); me = mix(me, 0.95, worn);
	// Beside that, where nobody trod, what boots brought: packed along the kerb, and in every joint.
	float grime = floor_ * (1.0 - 0.75 * home) * clamp(smoothstep(0.84, 0.99, w.a) * step(kind, 0.5) * 0.8 + smoothstep(0.018, 0.004, edge) * step(kind, 0.5) * 0.5, 0.0, 1.0) * clamp(0.45 + (near.b - 0.3) * 0.7 + (fine.b - 0.35) * 0.8, 0.0, 1.0);
	col = mix(col, vec3(0.050, 0.046, 0.041), grime * 0.8); r = mix(r, 0.95, grime); me *= 1.0 - grime * 0.8;
	// Twenty-four beds: hard rubber, laid down thin.
	float wheel = floor_ * w.g * clamp(0.80 + (fine.b - 0.35) * 0.8 + (near.a - 0.35) * 0.4, 0.0, 1.0); col = mix(col, vec3(0.030, 0.029, 0.027), wheel * 0.72); r = mix(r, 0.50, wheel * 0.7); me *= 1.0 - wheel * 0.7;
	float scratch = max(fine.g, grit.g * 0.7) * smoothstep(0.02, 0.3, trod + 0.10) * (1.0 - 0.7 * home); col = mix(col, polished * 0.8, scratch * 0.35 * floor_); r = mix(r, 0.36, scratch * 0.4);
	// The light: it took the grey off to a straw colour, and chalked what was painted.
	float sun = baked(here, way, w.b, (fine.b - 0.35) * 0.010) * mix((1.0 - 0.80 * worn) * (1.0 - 0.85 * wheel), 1.0, home);
	vec3 straw = kind > 0.5 && kind < 1.5 ? vec3(0.40, 0.305, 0.19) : vec3(0.205, 0.140, 0.082); straw = mix(straw, vec3(0.34, 0.30, 0.235), in_room(here) * floor_); straw *= mix(vec3(1.0), scan * vec3(0.55, 0.56, 0.58), paint_); col = mix(col, straw * mix(0.78, 1.22, scan * 0.5 + near.b * 0.5) * mix(0.86, 1.14, lot.y), sun * 0.72); r = mix(r, 0.70, sun * 0.6); me = mix(me, 0.40, sun * 0.7);
	col = mix(col, col * vec3(0.40, 0.33, 0.25), t.b * floor_ * 0.8); r = mix(r, 0.42, t.b * floor_ * 0.6);
	// Down beside a kerb, and down a joint, there is less sky.
	float see = kind < 0.5 ? mix(1.0, 0.46, floor_ * smoothstep(0.88, 1.0, w.a)) : mix(1.0, 0.55, smoothstep(0.7, 0.2, way.y) * smoothstep(0.07, 0.0, here.y)); see *= mix(1.0, 0.4, smoothstep(0.0, -0.010, here.y));
	see *= mix(1.0, foot(g), floor_); col *= mix(1.0, under(here), floor_);
	ALBEDO = col; ROUGHNESS = r; METALLIC = me; SPECULAR = 0.5; NORMAL_MAP = bend; NORMAL_MAP_DEPTH = bump; AO = see * a.r; AO_LIGHT_AFFECT = 0.45;
	vec3 lit = thrown(here, way) * see; vec3 shows = lit * 0.9; if (smooth_ > 0.02) { vec3 away = reflect(-normalize(lies * (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz), normalize(way + vec3(near.b - 0.35, 0.0, fine.b - 0.35) * 0.05)); shows = mix(shows, (met(here + way * 0.02, away, 0.24, 14.0) + along_it(here, away) * 2.6) * see, smooth_); }
	IRRADIANCE = vec4(lit, 1.0); RADIANCE = vec4(shows, 1.0);
}
