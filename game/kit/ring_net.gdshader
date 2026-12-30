shader_type spatial;
render_mode depth_draw_never, cull_disabled;
// Netting, knotted in squares. UV is metres along both its ways; a cord that is finer than the screen is let through by as much.
uniform float each = 0.30;
uniform float cord = 0.012;
uniform vec3 colour = vec3(0.10, 0.09, 0.066);
void fragment() {
	vec2 px = fwidth(UV) + 1e-5; vec2 w = max(vec2(cord), px); vec2 off = abs(mod(UV, each) - each * 0.5);
	vec2 on = smoothstep(w * 0.5 + px * 0.5, w * 0.5 - px * 0.5, off) * cord / w; float knot = smoothstep(cord * 1.7, cord * 1.2, length(off)) * step(px.x, cord * 1.5);
	ALPHA = clamp(max(max(on.x, on.y), knot), 0.0, 1.0); ALBEDO = colour * (0.8 + 0.4 * fract(sin(dot(floor(UV / each), vec2(12.9, 78.2))) * 43758.5)); ROUGHNESS = 0.9; SPECULAR = 0.2; IRRADIANCE = vec4(0.018, 0.018, 0.017, 1.0);
}
