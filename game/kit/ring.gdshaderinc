// What is thrown on things at the Gate's ring by whatever the sun lies on there: the twelfth's blind, as far as it is out, the walk before it, and the
// eleven other blinds, which are white and look at the weigh house. Beyond that there are the stars. Lengths are metres from the weigh house's floor.
// Where all of it lies is MillRing's, and the two have to agree.
uniform vec3 ground = vec3(3000.0, 0.0, 6000.0);
uniform float out_to = -37.4;                // how far along the twelfth its blind reaches
const float OUT_FROM = -37.4;
const vec3 MIDDLE = vec3(0.0, 55.0, 187.0); const vec3 FACES = vec3(0.0, 0.6340, -0.7733); const vec3 FOOT = vec3(0.0, -0.7733, -0.6340);
const vec3 TWELVE = vec3(0.0, -57.05, 95.13); // the middle of it
const vec3 CLOTH = vec3(0.61, 0.61, 0.55);   // what sunlit cloth gives off, and the walk's plates, and what the eleven come to from down here
const vec3 PLATES = vec3(0.125, 0.135, 0.140); const vec3 ELEVEN = vec3(0.030, 0.030, 0.027); const vec3 STARS = vec3(0.150, 0.153, 0.162); // and the ringed planet, which is reckoned here for eight times what it gives, or nothing could be told in the shade
uniform float lets_by = 1.0;

// How much of all that a surface at nought looking along n can see is this four-cornered thing (Lambert, 1760).
float seen(vec3 n, vec3 a, vec3 b, vec3 c, vec3 d) {
	a = normalize(a); b = normalize(b); c = normalize(c); d = normalize(d); vec3 sum = vec3(0.0); vec3 q[5] = {a, b, c, d, a};
	for (int k = 0; k < 4; k++) { vec3 x = cross(q[k], q[k + 1]); float l = length(x); if (l > 1e-5) sum += x / l * acos(clamp(dot(q[k], q[k + 1]), -1.0, 1.0)); }
	return max(0.0, abs(dot(sum, n)) * step(0.0, dot(n, normalize(a + b + c + d)) + 0.35)) / TAU;
}

vec3 thrown(vec3 p, vec3 n) {
	vec3 sum = STARS + ELEVEN * pow(clamp(dot(n, normalize(MIDDLE - p)) * 0.5 + 0.5, 0.0, 1.0), 2.0);
	// Away from the walk nothing stands near: the white of the ring is to one side, and to the other there is nothing.
	float lone = smoothstep(26.0, 44.0, distance(p.yz, TWELVE.yz)) * step(abs(p.x), 60.0); sum = mix(sum, vec3(0.055, 0.056, 0.057) + vec3(0.190, 0.188, 0.172) * pow(clamp(dot(n, normalize(MIDDLE - p)) * 0.5 + 0.5, 0.0, 1.0), 3.0), lone);
	if (abs(p.x) > 70.0 || distance(p, TWELVE) > 75.0) return sum;
	vec3 o = TWELVE + FACES * 6.05 - p; float front = -dot(o, FACES);
#ifndef FOLDS // the cloth does not light itself: its waves stand to both sides of the plane it is reckoned as
	if (out_to > OUT_FROM + 0.2) {
		vec3 l = vec3(OUT_FROM, 0.0, 0.0); vec3 r = vec3(out_to, 0.0, 0.0); vec3 w = FOOT * 4.45;
		sum += (front > 0.03 ? CLOTH : CLOTH * 0.012) * (abs(front) < 0.03 ? 0.0 : seen(n, o + l + w, o + r + w, o + r - w, o + l - w));
	}
#endif
	{ // What is still wound up stands in the sun as well, as thick as a door is high, and looks at whoever is at the bar.
		float thick = sqrt(max(0.12, 1.2 * (1.0 - 0.9 * clamp((out_to - OUT_FROM) / 75.0, 0.0, 1.0)))); vec3 c = o + vec3(-37.6, 0.0, 0.0); vec3 across_ = vec3(0.974, 0.0, 0.0) - FACES * 0.225; vec3 sun = FACES * 0.974 + vec3(0.225, 0.0, 0.0);
		c += sun * thick * 0.5; if (dot(-c, sun) > 0.03) sum += CLOTH * 0.8 * seen(n, c + across_ * thick + FOOT * 4.4, c + across_ * thick - FOOT * 4.4, c - across_ * thick - FOOT * 4.4, c - across_ * thick + FOOT * 4.4);
	}
	if (p.y > -56.99) sum += PLATES * seen(n, vec3(-42.0, -57.0, 85.25) - p, vec3(42.0, -57.0, 85.25) - p, vec3(42.0, -57.0, 87.35) - p, vec3(-42.0, -57.0, 87.35) - p);
	return sum;
}

#include "res://kit/ring_bounce.gdshaderinc"
// The same for what stands within the frame of the twelfth, and for nothing past it.
vec3 on_coil(vec3 p, vec3 n) { vec3 q = p - TWELVE; return bounced(p.x, -n.z, out_to) * (1.0 - smoothstep(6.2, 7.6, length(q.yz))) * (1.0 - smoothstep(38.0, 41.0, abs(p.x))); }

float dice(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
// A hundred years of grit: holes no wider than a grain of rice, let go of where they are finer than the screen.
float pinholes(vec2 at) {
	float sum = 0.0; float px = max(length(dFdx(at)), length(dFdy(at)));
	for (int k = 0; k < 2; k++) {
		float each = k == 0 ? 0.22 : 0.61; vec2 q = at / each; vec2 cell = floor(q); if (dice(cell + float(k) * 17.0) < 0.62) continue;
		float wide = mix(0.0015, 0.0045, dice(cell + 3.3)); float far = length((q - cell - 0.2 - 0.6 * vec2(dice(cell + 1.7), dice(cell + 9.1))) * each); float fat = max(wide, px * 0.7);
		sum += smoothstep(fat, fat * 0.4, far) * (wide * wide) / (fat * fat);
	}
	return sum;
}
