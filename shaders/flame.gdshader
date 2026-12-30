// Exhaust flame and fire on the road: a cone eaten by moving noise.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.7);
uniform vec3 tail : source_color = vec3(0.1, 0.7, 1.0);
uniform float power = 1.0;
float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void fragment() {
	float n = noise(vec2(UV.x * 9.0, UV.y * 4.0 + TIME * 9.0));
	float k = clamp(UV.y * 1.7 - n * 0.9, 0.0, 1.0);
	ALBEDO = mix(tail, core, k * k) * k * power;
}
