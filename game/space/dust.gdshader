shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
// Specks of grit drifting past, so the ship's own movement can be felt.
uniform vec2 ship = vec2(0.0);
uniform float heading = 0.0;
const float BOX = 160.0;
varying float fade;
void vertex() {
	vec3 home = MODEL_MATRIX[3].xyz;
	vec2 near = mod(home.xz - ship + BOX * 0.5, BOX) - BOX * 0.5;
	float c = cos(-heading); float s = sin(-heading);
	vec3 at = vec3(near.x * c - near.y * s, home.y, near.x * s + near.y * c);
	fade = smoothstep(BOX * 0.5, 30.0, length(at)) * smoothstep(9.0, 24.0, length(at + vec3(0.0, 0.0, 12.0)));
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(at, 1.0) + vec4(VERTEX * 0.035, 0.0));
}
void fragment() { ALBEDO = vec3(0.75, 0.68, 0.6) * fade * 0.8; if (fade < 0.02) discard; }
