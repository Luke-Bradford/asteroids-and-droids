shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Feathers of frost: thin plates of ice that light comes through as much as it comes off, and that flash one at a time as one moves.

// How far it has grown, 0 to 1. The first of them stand almost whole before the last have begun.
uniform float tall : hint_range(0.0, 1.0) = 1.0;
varying flat float own;

void vertex() { own = fract(sin(float(INSTANCE_ID) * 12.9898) * 43758.5453); float begins = fract(own * 7.31) * 0.55; VERTEX *= smoothstep(begins, begins + 0.45, tall); }

void fragment() {
	NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL); float tip = clamp(COLOR.r, 0.0, 1.0);
	ALBEDO = mix(vec3(0.42, 0.50, 0.56), vec3(0.86, 0.90, 0.93), tip * 0.8 + own * 0.2); ROUGHNESS = 0.16 + 0.25 * own; SPECULAR = 0.55; BACKLIGHT = vec3(0.42, 0.50, 0.55);
}
