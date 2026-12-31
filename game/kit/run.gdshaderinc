// Where the sleds' run lies in the mill hall's deck: tools/blender/run.py and mill/mill_sleds.gd have the same numbers.
const float RUN_LANE = -6.3; const float RUN_FROM = 21.0; const float RUN_BENDS = 80.0; const float RUN_MEETS = 93.0; const float RUN_TO = 95.3;
const float RUN_TURN = 0.9025287; const float RUN_ROUND = 8.2813492; const float RUN_ARC = 7.4741552; const float RUN_LENGTH = 76.2483104;
const vec2 RUN_SLOT = vec2(0.5235, 0.570); // from the plate's cut edge to the rail
const vec2 RUN_HEAD = vec2(0.570, 0.630);

// x how far to one side of its middle, y how far along it, zw which way it goes there.
vec4 on_run(vec2 p) {
	float a = RUN_BENDS - RUN_FROM;
	if (p.y <= RUN_BENDS) return vec4(p.x - RUN_LANE, p.y - RUN_FROM, 0.0, 1.0);
	if (p.y >= RUN_MEETS) return vec4(p.x, a + 2.0 * RUN_ARC + p.y - RUN_MEETS, 0.0, 1.0);
	vec2 q = p - vec2(RUN_LANE + RUN_ROUND, RUN_BENDS); float t = atan(q.y, -q.x);
	if (dot(p - vec2(RUN_LANE, RUN_BENDS + RUN_MEETS) * 0.5, vec2(sin(RUN_TURN), cos(RUN_TURN))) < 0.0) return vec4(RUN_ROUND - length(q), a + RUN_ROUND * t, sin(t), cos(t));
	q = p - vec2(-RUN_ROUND, RUN_MEETS); t = atan(-q.y, q.x); return vec4(length(q) - RUN_ROUND, a + RUN_ARC + RUN_ROUND * (RUN_TURN - t), sin(t), cos(t));
}
