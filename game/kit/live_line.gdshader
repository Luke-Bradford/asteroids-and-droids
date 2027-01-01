shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;
// The clear line moulded into a heavy lead, with what it carries running along it: see kit/cable.gdshader, which does the same for the ones that are laid by hand.
uniform vec3 hue : source_color = vec3(0.25, 0.85, 1.0);
float hash(float n) { return fract(sin(n * 78.233) * 43758.5453); }
float grain(float p) { float i = floor(p); float f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(hash(i), hash(i + 1.0), f); }
void fragment() {
	float pulse = pow(0.5 + 0.5 * cos((UV.y - TIME * 1.4) * 6.2831853 / 0.9), 3.0); float rubbed = smoothstep(0.22, 0.60, grain(UV.y * 5.3) * 0.6 + grain(UV.y * 19.0) * 0.4);
	ALBEDO = mix(vec3(0.02), mix(vec3(dot(hue, vec3(0.3, 0.6, 0.1))), hue, 0.75) * (0.35 + pulse * 2.3), (0.12 + 0.88 * rubbed) * smoothstep(1.0, 0.6, abs(UV.x)));
}
