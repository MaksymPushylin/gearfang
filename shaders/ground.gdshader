// Land around the road: facets, two colours by a slow noise.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform vec3 a : source_color;
uniform vec3 b : source_color;
uniform int style = 0;
varying vec3 w;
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
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	float k = noise(w.xz * 0.045) * 0.7 + noise(w.xz * 0.35) * 0.3;
	vec3 c = mix(a, b, smoothstep(0.3, 0.7, k));
	if (style == 0) {
		vec2 g = abs(fract(w.xz / 8.0) - 0.5) * 8.0;
		vec2 fw = fwidth(w.xz) + 0.01;
		float l = max(1.0 - smoothstep(0.03, 0.03 + fw.x, 4.0 - g.x), 1.0 - smoothstep(0.03, 0.03 + fw.y, 4.0 - g.y));
		c *= 1.0 - 0.16 * l;
	} else if (style == 1) {
		c = mix(c, b * 0.8, smoothstep(0.80, 0.55, n.y == 0.0 ? 1.0 : abs((INV_VIEW_MATRIX * vec4(n, 0.0)).y)));
	} else if (style == 2) {
		c = mix(vec3(0.45, 0.50, 0.58), c, smoothstep(0.62, 0.82, abs((INV_VIEW_MATRIX * vec4(n, 0.0)).y)));
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
