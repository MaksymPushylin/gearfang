// Walls along the road. UV = metres along the lap, height above the road.
shader_type spatial;
render_mode diffuse_lambert, cull_disabled;
uniform vec3 base : source_color;
uniform vec3 stripe : source_color;
uniform vec3 deep : source_color;
uniform int style = 0;
varying float vh;
void vertex() { vh = UV.y; }
void fragment() {
	float s = UV.x;
	float as = fwidth(s) + 0.003;
	vec3 c = base;
	vec3 e = vec3(0.0);
	float joint = 1.0 - smoothstep(0.03, 0.03 + as, abs(fract(s / 3.0) * 3.0 - 1.5));
	if (style == 0) {
		float dgl = step(0.5, fract((s + vh * 1.1) / 1.5));
		float band = step(0.42, vh) * step(vh, 0.72) * step(mod(floor(s / 3.0), 4.0), 0.5);
		c = mix(c, mix(stripe, vec3(0.08), dgl), band);
	} else if (style == 1) {
		c = mix(base * 0.78, base * 1.12, fract(sin(floor(s / 1.7) * 12.9898) * 43758.5453));
		joint = 1.0 - smoothstep(0.04, 0.04 + as, abs(fract(s / 1.7) * 1.7 - 0.85));
	} else if (style == 2) {
		c = mix(vec3(0.70, 0.79, 0.90), base, smoothstep(0.0, 0.8, vh));
		joint = 0.0;
		float pole = step(fract(s / 12.0) * 12.0, 0.16);
		c = mix(c, stripe, pole * step(0.3, vh));
	} else {
		float neon = step(0.60, vh) * step(vh, 0.72);
		float seg = step(fract(s / 6.0), 0.86);
		c = mix(c, vec3(0.05), neon);
		e = stripe * neon * seg * 1.8;
	}
	c *= 1.0 - joint * 0.35;
	c = mix(deep, c, smoothstep(-2.2, 0.0, vh));
	ALBEDO = c;
	ROUGHNESS = 0.9;
	EMISSION = e;
}
