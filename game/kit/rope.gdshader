shader_type spatial;
// The ropes at Long Tom, the four great ones (TomRopes, tools/blender/yards.py) and the works' own (TomRope): six strands
// of many wires each, laid round a core, worn bright where they stand out and black with old grease between. Worked out from metres along the rope, and let go of where it is finer than the screen.
uniform float spread = 2.7;             // how far each hangs from the middle, both ways (MillYards.SPREAD)
uniform float thick = 0.16;
uniform float lay = 2.100962;           // once round: a whole number of them to a length (MillYards.ROPE / 52), so that the next goes on from it
uniform bool wound = false;             // on a drum (MillPour._wound): its place round itself and along it is in UV, and the way it runs in TANGENT
instance uniform float cut = 1.0;       // how much is left of a length that was cut short
const float STRANDS = 6.0; const float WIRES = 7.0;
uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 spot; varying vec3 side; varying vec3 along;
void vertex() {
	spot = VERTEX * vec3(1.0, cut, 1.0); side = vec3(1.0, 0.0, 0.0); along = vec3(0.0, 1.0, 0.0);
	if (wound) { along = TANGENT; side = NORMAL * cos(UV.x) - cross(NORMAL, TANGENT) * sin(UV.x); spot = vec3(cos(UV.x) * thick, UV.y, sin(UV.x) * thick); }
}
void fragment() {
	vec2 q = spot.xz - sign(spot.xz) * spread; float a = atan(q.y, q.x); vec2 out_ = normalize(q + 1e-6); vec3 round_ = vec3(-out_.y, 0.0, out_.x);
	// How much of a strand one point of the screen covers, across it: the rope runs away from the eye, and along it that says nothing.
	vec3 over = round_ / (TAU * thick) + vec3(0.0, 1.0 / lay, 0.0); float px = length(vec2(dot(dFdx(spot), over), dot(dFdy(spot), over))) * STRANDS;
	// Where across its strand this is, from one groove to the next.
	float u = fract((a / TAU + spot.y / lay) * STRANDS) * 2.0 - 1.0; float near = smoothstep(0.80, 0.20, px); float fine = smoothstep(0.62, 0.20, px * WIRES);
	// The wires run nearly straight along her, the other way about from the strands.
	float w = fract((u * 0.5 + spot.y / lay * 1.6) * WIRES) * 2.0 - 1.0;
	float slope = tan(TAU * thick / lay); vec3 across = normalize(round_ + vec3(0.0, slope, 0.0)); vec3 n = normalize(vec3(out_.x, 0.0, out_.y) + across * (u * 0.95 * near + w * 0.62 * fine));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(side * n.x + along * n.y + cross(side, along) * n.z, 0.0)).xyz);
	float groove = mix(0.30, smoothstep(0.55, 1.0, abs(u)), near); float gap = smoothstep(0.55, 1.0, abs(w)) * fine; float old = texture(grime, vec2(a * 0.16, spot.y * 0.11)).r;
	float bright = clamp((1.0 - groove) * (1.0 - gap * 0.85) * smoothstep(0.25, 0.75, old + 0.12), 0.0, 1.0);
	ALBEDO = mix(vec3(0.016, 0.015, 0.014), vec3(0.098, 0.094, 0.087), bright * 0.85 + 0.05); METALLIC = 0.35 * bright; ROUGHNESS = mix(0.85, 0.58, bright); AO = 1.0 - groove * 0.7; AO_LIGHT_AFFECT = 0.8;
}
