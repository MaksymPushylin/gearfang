shader_type sky;
uniform vec3 top : source_color;
uniform vec3 mid : source_color;
uniform vec3 glow : source_color;
uniform vec3 sun_c : source_color;
uniform float stars = 0.0;
uniform float clouds = 1.0;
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
void sky() {
	float y = max(EYEDIR.y, 0.0);
	vec3 c = mix(mid, top, pow(clamp(y * 1.8, 0.0, 1.0), 0.65));
	float sd = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
	c = mix(c, glow, pow(sd, 4.0) * 0.8 * (1.0 - y * 0.6) + (1.0 - smoothstep(0.0, 0.16, y)) * 0.35);
	if (!AT_CUBEMAP_PASS) {
		if (clouds > 0.0 && EYEDIR.y > 0.01) {
			vec2 p = EYEDIR.xz / (EYEDIR.y + 0.16);
			float n = noise(p * vec2(1.3, 2.6)) * 0.6 + noise(p * vec2(3.1, 6.0) + 7.0) * 0.4;
			float k = smoothstep(0.56, 0.62, n) * smoothstep(0.02, 0.16, y) * clouds;
			c = mix(c, mix(glow, vec3(1.0), 0.45), k * 0.55);
			c = mix(c, mix(glow, vec3(1.0), 0.8), smoothstep(0.66, 0.70, n) * smoothstep(0.02, 0.16, y) * clouds * 0.4);
		}
		if (stars > 0.0) {
			vec2 q = floor(EYEDIR.xz / (EYEDIR.y + 0.25) * 90.0);
			c += vec3(step(0.9965, hash(q))) * stars * y * 1.4;
		}
		c += sun_c * smoothstep(0.9982, 0.9990, sd) * (1.0 - stars * 0.4);
	}
	COLOR = c;
}
