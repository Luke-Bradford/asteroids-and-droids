// Hair: strips of a few dozen hairs each, cut out along every one of them; or, cut nearly to the skin, thin skins with fewer hairs in each.
#include "res://kit/folk.gdshaderinc"
uniform sampler2D strands : repeat_disable, filter_linear_mipmap_anisotropic;
varying float open_; varying float tone; varying float along; varying vec3 facing; varying flat float nap;

void vertex() {
	other_way = turned_over(MODEL_MATRIX);
#ifdef STILL
	open_ = COLOR.r; tone = COLOR.b; along = COLOR.a; nap = CUSTOM0.x; facing = MODELVIEW_NORMAL_MATRIX * NORMAL;
#else
	vec4 now_ = when(MODEL_MATRIX, walks); mat4 a = bone(2, now_); vec3 p = (a * vec4(VERTEX, 1.0)).xyz; vec3 n = normalize((a * vec4(NORMAL, 0.0)).xyz); open_ = mix(COLOR.r, COLOR.g, then.w); tone = COLOR.b; along = COLOR.a; nap = CUSTOM0.x; turn_away(p, n, vec2(1.0), now_); VERTEX = p; NORMAL = n; facing = MODELVIEW_NORMAL_MATRIX * n;
#endif
}

void fragment() {
	vec4 t = texture(strands, UV); float a = t.a; float light = t.r; vec3 col = of_hair.rgb;
	if (nap > 0.5) { vec2 u = UV * 760.0; vec2 c = floor(u); float h = dice(c); float d = length(fract(u) - 0.5 - (vec2(dice(c + 7.0), dice(c + 13.0)) - 0.5) * 0.4); a = step(d, 0.62 - along * 0.30) * step(along * 0.95, h * tone + 0.12); light = 0.35 + 0.65 * along; if (dice(c + 3.0) < of_hair.a) col = mix(col, vec3(0.17, 0.165, 0.155), 0.35 + 0.45 * of_hair.a); }
	else { float one = dice(vec2(floor(UV.x * 260.0), 2.0 + tone * 57.0)); float some = dice(vec2(floor(UV.x * 40.0), tone * 31.0)); col = mix(col, vec3(0.165, 0.158, 0.148), clamp(of_hair.a * 1.1 + (one - 0.5) * 0.45 * smoothstep(0.0, 0.25, of_hair.a) + (some - 0.5) * 0.12 * step(0.02, of_hair.a) - 0.05, 0.0, 0.88)); light *= mix(0.45, 1.0, smoothstep(0.0, 0.35, along)); }
	ALPHA = a; ALPHA_SCISSOR_THRESHOLD = 0.50; NORMAL = normalize(facing);
	float graze = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5); ALBEDO = (col * mix(0.50, 1.65, light) + 0.006 * light) * (0.6 + 0.4 * tone) * (1.0 + 0.5 * graze); ROUGHNESS = 0.52; SPECULAR = 0.26;
	float open = max(open_ * mix(0.55, 1.0, light), 0.06); AO = open; AO_LIGHT_AFFECT = 0.45; vec3 way = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); IRRADIANCE = room_light((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, way, open);
}
