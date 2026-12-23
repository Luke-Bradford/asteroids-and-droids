shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
// Specks of grit drifting past, so the ship's own movement can be felt.
uniform vec3 ship = vec3(0.0);
uniform mat3 turn = mat3(1.0);          // from the world to the ship
uniform float light = 0.4;
const float BOX = 160.0;
varying float fade;
void vertex() {
	vec3 at = turn * (mod(MODEL_MATRIX[3].xyz - ship + BOX * 0.5, BOX) - BOX * 0.5);
	fade = smoothstep(BOX * 0.5, 30.0, length(at)) * smoothstep(9.0, 24.0, length(at + vec3(0.0, 0.0, 12.0)));
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(at, 1.0) + vec4(VERTEX * 0.03, 0.0));
}
void fragment() { ALBEDO = vec3(0.75, 0.68, 0.6) * fade * light; if (fade < 0.02) discard; }
