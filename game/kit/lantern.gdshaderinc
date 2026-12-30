// The boat's cloth passage has three work lamps in it, and people go through: how much light comes to a place on the cloth from within, with the
// shadows of whoever is between. Nothing else throws a shadow in there, so a person is a round thing that stands up, wide at the cloak and narrow at the hood.
uniform vec4 lamp_at[3];                      // where in the world each hangs, and which way across it looks: -1 or 1
uniform float burns = 0.0;
uniform vec4 walks[9];                        // where each one's feet are, and whether there is anybody
const vec3 TEA = vec3(1.0, 0.63, 0.30);
const float LETS = 0.74;                      // of what falls on it within, how much is seen from without, beside the cloth's own colour

float _behind(vec3 lamp, vec3 p) {
	float open = 1.0; vec2 d = p.xz - lamp.xz; float long = max(dot(d, d), 0.0001);
	for (int k = 0; k < 9; k++) {
		if (walks[k].w < 0.01) continue;
		vec2 c = walks[k].xz - lamp.xz; float t = clamp(dot(c, d) / long, 0.0, 1.0); float y = mix(lamp.y, p.y, t) - walks[k].y; float soft = 0.022 + 0.16 * (1.0 - t);
		float wide = mix(0.075, mix(0.265, 0.185, smoothstep(0.45, 1.20, y)), smoothstep(0.40 - soft * 0.3, 0.44 + soft * 0.3, y)); // two feet, a cloak
		wide = mix(wide, 0.088, smoothstep(1.24, 1.42, y)); wide = mix(wide, 0.122, smoothstep(1.42, 1.52, y)); wide *= sqrt(clamp((1.74 - y) / 0.16, 0.0, 1.0)); // shoulders, and a hood
		open *= 1.0 - 0.94 * walks[k].w * smoothstep(wide + soft, wide - soft, length(c - d * t)) * smoothstep(1.74 + soft, 1.74 - soft, y) * smoothstep(-0.06, 0.02, y);
	}
	return open;
}

// `out_`: which way the cloth faces there, away from the lamps.
float lantern(vec3 p, vec3 out_) {
	float sum = 0.0; if (burns <= 0.0) return sum;
	for (int k = 0; k < 3; k++) {
		vec3 d = p - lamp_at[k].xyz; float far = length(d); vec3 way = d / max(far, 0.01); if (far > 5.4) continue;
		float on = max(dot(way, out_), 0.0) * (0.10 + 0.90 * smoothstep(-0.15, 0.35, way.z * lamp_at[k].w)) / (0.55 + 0.50 * far * far) * smoothstep(5.4, 3.0, far);
		if (on > 0.002) sum += on * _behind(lamp_at[k].xyz, p);
	}
	return (sum + 0.012) * burns;            // and what goes from wall to wall
}
