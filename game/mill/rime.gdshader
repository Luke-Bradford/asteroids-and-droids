shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;
// Ferns of frost on the inside of a window: they come in from its rim, furthest where the seal leaks, and the middle is the last to go. UV is over the pane.
uniform float grown : hint_range(0.0, 1.0) = 0.0;
uniform vec2 size = vec2(2.4, 1.1);
// Where air gets by the seal: how far along and up from the middle of the pane, and how far round that is felt.
uniform vec3 leaks[5];
uniform sampler2D feathers : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;

float luck(float k) { return fract(sin(k * 91.17 + 3.1) * 4375.85); }
// The picture of it is three times as tall as it is wide, and does not repeat. It is laid along a side in lengths that lie over each other's ends, each
// from another place of the picture, some of them turned over, so that no two feathers stand opposite their own likeness.
float along(float t, float deep, float side) {
	float best = 0.0; float k0 = floor(t); vec2 dx = vec2(dFdx(t), dFdx(deep)) * vec2(0.62, 0.34); vec2 dy = vec2(dFdy(t), dFdy(deep)) * vec2(0.62, 0.34);
	for (int i = -1; i < 2; i++) {
		float k = k0 + float(i); float f = (t - k + 0.30) / 1.60; if (f < 0.0 || f > 1.0) { continue; }
		float r = luck(k + side * 17.0); float u = r > 0.5 ? f : 1.0 - f; float big = 0.8 + 0.5 * luck(k * 3.7 + side);
		float v = deep * 0.34 * big + 0.62 * luck(k * 1.9 + side * 5.0);
		best = max(best, textureGrad(feathers, vec2(u, fract(v)), dx, dy).r * smoothstep(0.0, 0.16, f) * smoothstep(1.0, 0.84, f));
	}
	return best;
}

void fragment() {
	vec2 p = (UV - 0.5) * size; p.y = -p.y; vec2 q = size * 0.5 - abs(p); float rim = min(q.x, q.y); float big = texture(grain, p * 0.7).r;
	float leak = 0.0; for (int k = 0; k < 5; k++) { vec2 d = (p - leaks[k].xy) / max(leaks[k].z, 0.01); leak = max(leak, exp(-dot(d, d))); }
	// Each side has its own, growing in from there.
	float side = along(p.y * 1.7 + 0.2, q.x * 2.4, step(p.x, 0.0) + 1.0); float end = along(p.x * 1.7 + 0.55, q.y * 2.4, step(p.y, 0.0) + 3.0);
	float fern = smoothstep(0.03, 0.62, mix(side, end, smoothstep(-0.10, 0.10, q.x - q.y + (big - 0.5) * 0.4)));
	float reach = grown * (0.07 + 0.62 * leak) + (big - 0.5) * 0.22 * smoothstep(0.0, 0.3, grown) * (0.25 + leak) - rim; float in_ = smoothstep(-0.02, 0.10, reach); float old = smoothstep(0.05, 0.50, reach);
	float ice = in_ * mix(fern, 0.45 + 0.55 * fern, old);
	ALBEDO = vec3(0.30, 0.345, 0.375) * (0.55 + 0.6 * fern); ROUGHNESS = 0.55; SPECULAR = 0.35; BACKLIGHT = vec3(0.16, 0.19, 0.21); ALPHA = ice * 0.92;
}
