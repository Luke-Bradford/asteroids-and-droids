shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;
// Ferns of frost on the inside of a window: they come in from its rim, and the middle is the last to go. UV is over the pane.
uniform float grown : hint_range(0.0, 1.0) = 0.0;
uniform vec2 size = vec2(2.4, 1.1);
uniform sampler2D feathers : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
float back(float v) { return abs(fract(v * 0.5) * 2.0 - 1.0); }
void fragment() {
	vec2 p = (UV - 0.5) * size; vec2 q = size * 0.5 - abs(p); float rim = min(q.x, q.y); float big = texture(grain, p * 0.7).r;
	// The picture of it is three times as tall as it is wide. Each side has its own, growing in from there.
	float side = texture(feathers, vec2(back(p.y * 0.9), back(q.x * 0.75 + step(p.x, 0.0) * 0.37))).r; float end = texture(feathers, vec2(back(p.x * 0.9 + 0.31), back(q.y * 0.75 + step(p.y, 0.0) * 0.53))).r;
	float fern = smoothstep(0.03, 0.62, mix(side, end, smoothstep(-0.10, 0.10, q.x - q.y + (big - 0.5) * 0.4))); float reach = grown * 0.85 + (big - 0.5) * 0.30 * smoothstep(0.0, 0.3, grown) - rim; float in_ = smoothstep(-0.02, 0.10, reach); float old = smoothstep(0.05, 0.50, reach);
	float ice = in_ * mix(fern, 0.45 + 0.55 * fern, old);
	ALBEDO = vec3(0.30, 0.345, 0.375) * (0.55 + 0.6 * fern); ROUGHNESS = 0.55; SPECULAR = 0.35; BACKLIGHT = vec3(0.16, 0.19, 0.21); ALPHA = ice * 0.92;
}
