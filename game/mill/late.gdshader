shader_type spatial;
render_mode unshaded, shadows_disabled, cull_back;
// What is seen in at the front of a hoop: what the other one saw some seconds ago. Its pictures were taken from the middle of that hoop, as wide
// as a lens goes, and are laid on a ball round it, so that what is near in them slides past the rim as it ought to.
uniform sampler2DArray kept : source_color, repeat_disable, filter_linear;
// The picture of just LATE ago lies between these two, this much of the way from the first.
uniform int first = 0;
uniform int second = 0;
uniform float between = 0.0;
// Half as wide as the picture sees, as a slope, and how big the ball is.
uniform float slope = 1.7;
uniform float ball = 3.0;
// Whether there is anything yet, how wide the way is, and what the pictures are to be multiplied by.
uniform float there = 1.0;
uniform float wide = 1.0;
uniform float gain = 2.0;
varying vec3 at;
varying vec3 eye;

void vertex() { at = VERTEX; eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }

void fragment() {
	float r = length(at.xy); if (r > 0.58 * wide) discard;
	// As this hoop has it, turned about to be as the other has it: that one looks down its own z.
	vec3 p = vec3(-at.x, at.y, -at.z); vec3 d = normalize(at - eye); d = vec3(-d.x, d.y, -d.z);
	float b = dot(p, d); float far = -b + sqrt(max(b * b - dot(p, p) + ball * ball, 0.0)); vec3 q = p + d * far; float ahead = max(q.z, 0.001);
	// The camera there looks along that z, so its right hand is that hoop's left.
	vec2 uv = 0.5 + vec2(-q.x, -q.y) / (ahead * slope) * 0.5; vec2 off = max(abs(uv - 0.5) - 0.5, 0.0); float gone = smoothstep(0.0, 0.05, off.x + off.y); uv = clamp(uv, 0.002, 0.998);
	vec3 c = mix(textureLod(kept, vec3(uv, float(first)), 0.0).rgb, textureLod(kept, vec3(uv, float(second)), 0.0).rgb, between) * gain * (1.0 - gone * 0.7);
	// The way in is not sharp at its rim: what comes through there has been drawn thin.
	float rim = smoothstep(0.58 * wide, 0.58 * wide - 0.10, r); ALBEDO = c * mix(0.25, 1.0, rim) * there;
}
