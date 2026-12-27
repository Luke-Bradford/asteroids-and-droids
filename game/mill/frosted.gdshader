shader_type canvas_item;
// Ice on a droid's own eye. It grows in from the rim, fern by fern; what is seen through it is smeared, and the middle is the last to go.
// tools/frost_eye.py draws it: red is how bright it is, green is when each part of it grows.
uniform float cold : hint_range(0.0, 1.0) = 0.0;
uniform float wide = 1.78;
uniform sampler2D ice : repeat_disable, filter_linear_mipmap;
uniform sampler2D seen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
void fragment() {
	vec2 t = texture(ice, UV).rg; vec2 q = vec2(wide, 1.0) * 0.5 - abs((UV - 0.5) * vec2(wide, 1.0)); float rim = min(min(q.x, q.y), 0.42 - length(max(vec2(0.42) - q, 0.0)));
	float age = cold * 1.12 - (t.g * 0.62 + clamp(rim * 1.5, 0.0, 0.62)); float there = smoothstep(0.0, 0.03, age);
	// First the ferns, clear glass between them. Later that fills with a skin of its own.
	float fern = t.r * there; float skin = smoothstep(0.02, 0.45, age); float haze = there * (0.25 + 0.75 * skin);
	vec2 bent = vec2(dFdx(t.r), dFdy(t.r)) * 0.012 * there; vec3 through = textureLod(seen, SCREEN_UV + bent, haze * 4.2).rgb;
	// It is lit by whatever is lit in front of it, spread wide, and a little by the droid's own lamp.
	float light = 0.045 + dot(textureLod(seen, mix(SCREEN_UV, vec2(0.5), 0.35), 6.5).rgb, vec3(0.75));
	vec3 lit = vec3(0.74, 0.86, 0.95) * light * (0.55 + 1.9 * fern); float cover = clamp(fern * 0.85 + skin * 0.50, 0.0, 0.94);
	COLOR = vec4(mix(through, lit, cover), smoothstep(0.0, 0.02, age));
}
