shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// An edge of film with the sun on the far side of it: the rim of the shade, the outline of the tear, and where a seam has parted. Each is a ribbon laid
// along the edge, turned to whoever looks, and as wide as it is or as wide as a pixel, and then so much the fainter: a line at any distance, and never
// dots. It falls off as light does and not as a drawn line does: so bright a thing with a hard edge would show every step of the screen. UV: metres along it, and which side of the middle. UV2: how wide it is, and how bright. NORMAL: which way it runs.
uniform vec3 colour = vec3(1.0, 0.90, 0.74);
uniform float strong = 8.0;
uniform float ahead = 0.0;        // 1: it throws light on past it, as film does, and little to the side: brightest in line with the sun
uniform float over = 0.0;         // so many metres nearer than it is, for what hangs from it not to break it
uniform vec2 near = vec2(0.0);   // nearer than this it is not drawn, for others draw it better; and from here on wholly
varying float off; varying float half_; varying float seen; varying float bright;
void vertex() {
	float size = length(MODEL_MATRIX[0].xyz); vec3 c = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 run = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); float far = length(c);
	float pixel = 2.0 * max(-c.z, 0.05) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float true_ = UV2.x * 0.5 * size; half_ = max(true_, pixel * 0.62) / pixel; bright = UV2.y * true_ / (half_ * pixel);
	float off_sun = acos(clamp(dot(c / far, normalize(MODELVIEW_MATRIX[1].xyz)), -1.0, 1.0)); bright *= mix(1.0, 0.32 + 1.15 * exp(-off_sun * off_sun / 0.55), ahead);
	vec3 side = normalize(cross(run, c)); off = UV.y * (half_ + 2.6); c += side * off * pixel; seen = near.y > 0.0 ? smoothstep(near.x, near.y, far / size) : 1.0; POSITION = PROJECTION_MATRIX * vec4(c, 1.0); vec4 to = PROJECTION_MATRIX * vec4(c * max(0.2, 1.0 - over / far), 1.0); POSITION.z = to.z / to.w * POSITION.w;
}
void fragment() { float out_ = max(0.0, abs(off) - max(half_ - 0.62, 0.0)); ALBEDO = colour * strong * bright * seen * max(0.0, exp(-out_ * out_ * 1.5) - 0.0002); }
