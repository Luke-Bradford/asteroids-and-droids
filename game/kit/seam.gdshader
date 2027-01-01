shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Where the cutter has been through a skin: a dark line, that runs on from where it bites and glows behind it.
uniform vec3 bite; uniform float reach = 0.0; uniform float heat = 0.0;
varying vec3 here;
void vertex() { here = VERTEX; }
void fragment() {
	float behind = reach - distance(here, bite) - 0.02 * sin(here.x * 61.0 + here.y * 47.0 + here.z * 53.0);
	if (behind < 0.0) discard;
	float fresh = exp(-behind * 5.0); float mid = 1.0 - abs(UV.y * 2.0 - 1.0);
	ALBEDO = vec3(0.018, 0.015, 0.013); ROUGHNESS = 0.9; SPECULAR = 0.2;
	EMISSION = mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.55, 0.20), fresh * mid) * heat * (1.2 + 9.0 * fresh) * (0.35 + 0.65 * mid);
}
