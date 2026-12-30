// Behind the screens without a garage: night asphalt with worn paint, big arrows
// of a road marking on the right, light falling from above.
shader_type canvas_item;
uniform vec3 low : source_color = vec3(0.045, 0.055, 0.075);
uniform vec3 high : source_color = vec3(0.115, 0.135, 0.175);
uniform float aspect = 1.78;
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
	vec2 p = UV * vec2(aspect, 1.0);
	float grain = hash(floor(UV * vec2(aspect, 1.0) * 540.0));
	float patchy = noise(p * 3.0) * 0.6 + noise(p * 9.0) * 0.4;
	vec3 c = mix(high, low, smoothstep(-0.1, 1.0, UV.y));
	c *= 0.90 + 0.14 * patchy + 0.10 * (grain - 0.5);
	float q = p.x - abs(p.y - 0.52) * 0.8;
	float aa = fwidth(q) * 1.5;
	float f = fract(q * 1.9);
	float band = smoothstep(0.0, aa * 1.9, f) * (1.0 - smoothstep(0.40, 0.40 + aa * 1.9, f));
	float worn = smoothstep(0.30, 0.62, noise(p * 26.0) * 0.5 + noise(p * 7.0) * 0.5);
	c += vec3(0.95, 0.93, 0.86) * band * worn * smoothstep(0.25, aspect, p.x) * 0.050;
	COLOR = vec4(c, 1.0);
}
