shader_type particles;
// Hot metal thrown out of a cut. Most of it is fine and quick and burns out in the air; some is heavy, falls, skips over the
// floor and lies there glowing. CUSTOM: x is 1 for a heavy one, y how long it lasts, z a number of its own, w how hot it still is.
// The second axis of the transform is the way it flies, for kit/streak.gdshader to draw it by.
uniform vec3 aim = vec3(0.0, 1.0, 0.0);
uniform float spread = 0.9;       // radians, to the edge of the cone
uniform float speed = 5.0;
uniform vec3 pull = vec3(0.0, -9.8, 0.0);
uniform float drag = 1.1;
uniform float heavy = 0.12;       // how many are heavy
uniform float wide = 0.01;        // how big a place they come from
uniform float even = 0.0;         // 1: all at much the same speed
uniform float ground = -1000.0;   // the height of the floor under it

float chance(uint n) { n = (n ^ 61u) ^ (n >> 16u); n *= 9u; n ^= n >> 4u; n *= 0x27d4eb2du; n ^= n >> 15u; return float(n) / 4294967295.0; }

void start() {
	uint s = NUMBER * 7u + RANDOM_SEED * 13u; float a = chance(s); float b = chance(s + 1u); float c = chance(s + 2u); float d = chance(s + 3u); float e = chance(s + 4u); float f = chance(s + 5u);
	vec3 y = normalize(aim + vec3(1e-5)); vec3 x = normalize(cross(y, abs(y.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))); vec3 z = cross(x, y);
	float lean = spread * sqrt(a); float turn = b * 6.2831853; vec3 way = y * cos(lean) + (x * cos(turn) + z * sin(turn)) * sin(lean); float big = step(d, heavy);
	if (RESTART_POSITION) { TRANSFORM = mat4(1.0); TRANSFORM[3].xyz = EMISSION_TRANSFORM[3].xyz + (vec3(e, f, chance(s + 6u)) - 0.5) * 2.0 * wide; }
	VELOCITY = way * speed * mix(mix(0.22, 1.0, c * c), 0.8 + 0.25 * c, even) * mix(1.0, 0.45, big);
	CUSTOM = vec4(big, mix(mix(0.25, 0.75, e * e), 1.0, max(big, even)), f, 1.0); TRANSFORM[1].xyz = VELOCITY;
}

void process() {
	VELOCITY += pull * DELTA; VELOCITY *= exp(-drag * (1.0 - 0.7 * CUSTOM.x) * DELTA);
	if (TRANSFORM[3].y < ground + 0.006 && VELOCITY.y < 0.0) {
		uint s = NUMBER * 31u + uint(TIME * 977.0); TRANSFORM[3].y = ground + 0.006;
		VELOCITY = vec3(VELOCITY.x * 0.62 + (chance(s) - 0.5) * 0.9 * -VELOCITY.y * 0.4, -VELOCITY.y * mix(0.22, 0.48, chance(s + 1u)), VELOCITY.z * 0.62 + (chance(s + 2u) - 0.5) * 0.9 * -VELOCITY.y * 0.4);
		if (VELOCITY.y < 0.25) { VELOCITY.y = 0.0; VELOCITY.xz *= 0.5; }
	}
	CUSTOM.w -= DELTA / (LIFETIME * CUSTOM.y); if (CUSTOM.w <= 0.0) { ACTIVE = false; }
	TRANSFORM[1].xyz = VELOCITY;
}
