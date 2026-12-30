shader_type spatial;
render_mode cull_disabled;
// A sleeve pulled over a lamp. What comes through it is brightest across from the bulb, less where a fold or a rib lies edge on and the light has more
// wool to go through, and the stitches stand dark in it.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 lamp;                        // where the bulb is, in the room's own axes
uniform vec3 wool : source_color = vec3(0.78, 0.60, 0.40);
uniform vec3 through : source_color = vec3(1.0, 0.68, 0.38);
uniform float glow = 3.4;
uniform float metres = 0.11;              // how many the scan is
varying vec3 spot;
varying vec3 out_;

void vertex() { spot = VERTEX - lamp; out_ = NORMAL; }

void fragment() {
	vec2 at = vec2(atan(spot.z, spot.x) * 0.10, spot.y) / metres;
	float knit = texture(diff, at).r / 0.29;
	ALBEDO = wool * clamp(knit, 0.3, 1.6) * 0.5; ROUGHNESS = 1.0; SPECULAR = 0.1;
	float far = length(spot); vec3 way = spot / max(far, 0.001);
	float thin = pow(clamp(abs(dot(normalize(out_), way)), 0.0, 1.0), 2.0) * pow(clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0), 0.6);
	EMISSION = through * glow * mix(0.12, 1.0, thin) * (0.0085 / (far * far + 0.0035)) * mix(0.35, 1.25, clamp(knit - 0.35, 0.0, 1.0));
}
