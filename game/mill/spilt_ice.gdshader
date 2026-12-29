shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_disabled;
// Water that ran and froze as it went, lobe over lobe, each as clear as glass: dark in the middle, with what is behind it squeezed into its rim, and
// a bright line round that. Only here and there is one clouded with air.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depths : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler3D lumps : filter_linear_mipmap, repeat_enable;
uniform vec4 lamp = vec4(0.0);
uniform vec3 lamp_hue : source_color = vec3(1.0, 0.72, 0.42);
uniform vec4 torch = vec4(0.0);
// How much of it is clouded, 0 to 1; and about how thick a lobe of it is, in metres.
uniform float cloudy : hint_range(0.0, 1.0) = 0.07;
uniform float thick = 0.11;

const vec3 DRINKS = vec3(3.0, 1.15, 0.70);
const vec3 COLD = vec3(0.80, 0.93, 1.0);
varying vec3 world;

vec3 rough(vec3 p) { return vec3(texture(lumps, p).r, texture(lumps, p + vec3(0.31, 0.57, 0.13)).r, texture(lumps, p + vec3(0.71, 0.19, 0.43)).r) - 0.5; }

void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec3 look = normalize(world - CAMERA_POSITION_WORLD); vec3 n0 = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 n = normalize(n0 + rough(world * 1.6) * 0.35 + rough(world * 5.3) * 0.16); vec3 seen = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float here = distance(world, CAMERA_POSITION_WORLD); float square = clamp(dot(n, -look), 0.0, 1.0); float deep = thick * (0.25 + 0.75 * square) * (0.6 + 0.8 * texture(lumps, world * 1.1).r);
	float falls = torch.w * smoothstep(0.70, 0.96, dot(look, -INV_VIEW_MATRIX[2].xyz)) / (1.0 + here * here * 0.10);
	vec2 to = clamp(SCREEN_UV + vec2(-seen.x, seen.y) * (0.05 + 0.16 * pow(1.0 - square, 1.5)) / max(0.8, here), 0.002, 0.998); vec4 v = INV_PROJECTION_MATRIX * vec4(to * 2.0 - 1.0, texture(depths, to).r, 1.0); if (-v.z / v.w < -VERTEX.z - 0.02) { to = SCREEN_UV; }
	vec3 behind = textureLod(screen, to, 0.6).rgb * exp(-DRINKS * deep) * mix(1.0, 0.42, smoothstep(0.75, 0.40, square) * smoothstep(0.10, 0.35, square));
	// Its air was pushed to the middle, so that shows where one looks deepest; and each lobe ends in a paler line where it stopped.
	vec3 i = world + look * deep * 0.5; float heart = smoothstep(0.25, 0.95, square) * smoothstep(0.25, 0.95, texture(lumps, i * 1.9 + 0.2).r) * (0.55 + 0.9 * texture(lumps, i.zxy * 12.0).r); float white = clamp(cloudy * heart, 0.0, 0.9);
	float gives = 0.03 + 0.97 * pow(1.0 - square, 3.0); vec3 back = reflect(look, n); vec3 given = mix(vec3(0.03, 0.036, 0.04), vec3(0.27, 0.32, 0.35), smoothstep(-0.5, 0.8, back.y)) * (0.25 + torch.w * 0.75);
	float spark = pow(max(0.0, dot(normalize(n + rough(world * 9.0) * 0.12), -look)), 700.0) * 4.0 + pow(square, 50.0) * 0.10; vec3 aside = lamp.xyz - world; float off = length(aside); float ember = pow(max(0.0, dot(back, aside / off)), 60.0) * lamp.w / (1.0 + off * off);
	NORMAL = seen; ALBEDO = vec3(0.50, 0.54, 0.57) * white; ROUGHNESS = 0.6; EMISSION = mix(behind + COLD * falls * 0.035, given, gives) * (1.0 - white) + COLD * falls * spark + lamp_hue * ember; ALPHA = 1.0;
}
