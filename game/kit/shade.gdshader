shader_type spatial;
render_mode cull_disabled;
// Five skins of foil with a tear in them, as MillGlare has it: what is torn, laced and cut is told, and nothing else is let through.
uniform float over = 60.0;
uniform float in_ = 20.0;
uniform float out_ = 50.0;
uniform float wide = 0.178;
uniform float hole = 1.3;
uniform float laced = 0.0;
uniform vec2 holes[12];
uniform int many = 0;
varying vec2 at;

void vertex() { at = VERTEX.xz; }

// How far inside what is left of the shade, in metres.
float left_(vec2 p) {
	float r = length(p);
	float torn = min(min(r - mix(in_, out_, laced), out_ - r), r * sin(clamp(wide - abs(atan(p.y, p.x)), -1.5, 1.5)));
	float d = min(over - r, -torn);
	for (int k = 0; k < many; k++) d = min(d, distance(p, holes[k]) - hole);
	return d;
}

void fragment() {
	float d = left_(at);
	if (d < 0.0) discard;
	float seam = smoothstep(0.03, 0.0, abs(fract(length(at) / 6.0) - 0.5) * 6.0);
	ALBEDO = mix(vec3(0.10, 0.075, 0.055), vec3(0.05, 0.04, 0.035), seam);
	ROUGHNESS = 0.45;
	METALLIC = 0.6;
}
