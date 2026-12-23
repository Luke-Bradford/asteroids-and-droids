shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled;
// The droid's ranging scan: the world as points of light on every surface, drawn from
// depth alone. It fills whatever the cameras cannot see.
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
uniform sampler2D colour_tex : hint_screen_texture, filter_nearest, repeat_disable;
uniform float amount = 0.2;       // overall presence of the scan
uniform float camera_loss = 0.0;  // 1: cameras dead, only the scan remains
uniform float lamp_reach = 0.0;   // within this many metres the droid's own lamp gives a true picture
uniform float edge_scan = 0.7;    // scan showing at the edges of view
uniform vec3 near_col : source_color = vec3(1.0, 0.62, 0.25);
uniform vec3 far_col : source_color = vec3(0.2, 0.65, 0.75);

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }

float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec3 world_at(vec2 uv, float depth, mat4 inv_proj, mat4 inv_view) {
	vec4 v = inv_proj * vec4(uv * 2.0 - 1.0, depth, 1.0); v.xyz /= v.w;
	return (inv_view * vec4(v.xyz, 1.0)).xyz;
}
void fragment() {
	float depth = texture(depth_tex, SCREEN_UV).r;
	vec3 here = world_at(SCREEN_UV, depth, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX);
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	float dist = distance(here, eye);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(texture(normal_tex, SCREEN_UV).xyz * 2.0 - 1.0, 0.0)).xyz);
	float glow = 0.0;
	// Points on a grid fixed to the surface, so they stay put as the droid moves.
	vec3 w = abs(n);
	float level = log2(max(dist, 0.4) * 0.55);
	for (int k = 0; k < 2; k++) {
		float l = floor(level) + float(k);
		float cell = 0.0125 * exp2(l);
		vec2 p = (w.y > w.x && w.y > w.z) ? here.xz : ((w.x > w.z) ? here.zy : here.xy);
		p /= cell;
		vec2 id = floor(p);
		vec2 off = 0.5 + 0.34 * (vec2(hash2(id), hash2(id + 17.0)) - 0.5);
		float spot = smoothstep(0.30, 0.12, length(fract(p) - off));
		float fade = k == 0 ? 1.0 - fract(level) : fract(level);
		glow += spot * step(0.22, hash2(id + 5.0)) * (0.35 + 0.65 * hash2(id + floor(TIME * 7.0))) * mix(0.25, 1.0, fade);
	}
	// Outlines where the depth breaks: this is what makes the shapes readable.
	vec2 px = 1.3 / VIEWPORT_SIZE;
	float dl = distance(world_at(SCREEN_UV - vec2(px.x, 0.0), texture(depth_tex, SCREEN_UV - vec2(px.x, 0.0)).r, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX), eye);
	float dr = distance(world_at(SCREEN_UV + vec2(px.x, 0.0), texture(depth_tex, SCREEN_UV + vec2(px.x, 0.0)).r, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX), eye);
	float du = distance(world_at(SCREEN_UV - vec2(0.0, px.y), texture(depth_tex, SCREEN_UV - vec2(0.0, px.y)).r, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX), eye);
	float dd = distance(world_at(SCREEN_UV + vec2(0.0, px.y), texture(depth_tex, SCREEN_UV + vec2(0.0, px.y)).r, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX), eye);
	float edge = smoothstep(0.012, 0.06, (abs(dl + dr - 2.0 * dist) + abs(du + dd - 2.0 * dist)) / dist);
	// A pulse travels outward from the droid and brightens what it touches.
	float wave = fract(TIME * 0.22) * 26.0;
	float pulse = exp(-pow((dist - wave) * 1.4, 2.0)) * (1.0 - wave / 26.0);
	vec3 col = mix(near_col, far_col, smoothstep(1.0, 14.0, dist));
	float seen = dot(texture(colour_tex, SCREEN_UV).rgb, vec3(0.33));
	float shape = 0.35 + 0.65 * max(dot(n, normalize(eye - here)), 0.0) + min(seen, 1.0) * 0.8;
	float far_fade = exp(-dist * 0.018) * step(0.00001, depth);
	float light = (glow * shape + edge * 1.1 + pulse * (0.12 + glow * 1.8)) * far_fade;
	float lost = camera_loss * (lamp_reach > 0.0 ? smoothstep(lamp_reach * 0.45, lamp_reach, dist + length((SCREEN_UV - 0.5) * vec2(1.7, 1.0)) * lamp_reach * 0.9) : 1.0);
	vec2 from_mid = (SCREEN_UV - 0.5) * vec2(1.0, 0.92);
	float rim = smoothstep(0.34, 0.60, length(from_mid)) * edge_scan;
	float reach = clamp(amount + rim + pulse * 0.5, 0.0, 1.0);
	float cover = max(lost, rim * 0.75);
	ALBEDO = col * light * mix(reach, 1.0, lost) * 1.3;
	ALPHA = clamp(cover + light * mix(reach, 1.0, lost), 0.0, 1.0);
}
