shader_type spatial;
render_mode cull_back, shadows_disabled;
// A few litres of water in a dish: rings run out from where it falls. `since` is how long ago the last drop landed; a thread keeps ringing it.
uniform float since = 9.0; uniform float clock = 0.0; uniform bool steady = false;
varying vec3 at;
void vertex() { at = VERTEX; }
void fragment() {
	float r = length(at.xz); vec2 way = r > 0.001 ? at.xz / r : vec2(0.0); float ring;
	if (steady) ring = sin(r * 46.0 - clock * 26.0) * exp(-r * 2.2) * 0.16; else ring = sin(r * 40.0 - since * 24.0) * exp(-abs(r - since * 1.1) * 5.0) * exp(-since * 2.4) * 0.30;
	vec3 n = normalize(vec3(-way.x * ring, 1.0, -way.y * ring)); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float low = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = vec3(0.010, 0.016, 0.018); ALPHA = mix(0.58, 0.94, low); ROUGHNESS = 0.03; SPECULAR = 0.6; METALLIC = 0.0;
}
