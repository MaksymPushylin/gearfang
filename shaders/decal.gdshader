// Things poured on the road: 1 oil, 2 web, 4 ink, 5 ice, 0 a plain soft shadow.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled;
uniform int kind = 0;
uniform float seed = 0.0;
uniform float age = 1.0;           // 0..1 spreading
varying vec2 q;
void vertex() { q = UV * 2.0 - 1.0; }
void fragment() {
	float r = length(q);
	float a = atan(q.y, q.x);
	if (kind == 1 || kind == 4) {
		float edge = 0.74 + 0.10 * sin(a * 3.0 + seed) + 0.07 * sin(a * 7.0 + seed * 2.0) + 0.04 * sin(a * 13.0);
		edge *= age;
		float k = 1.0 - smoothstep(edge - 0.05, edge, r);
		float shine = smoothstep(0.10, 0.0, abs(length(q - vec2(-0.18, 0.2)) - 0.32 * age)) * 0.5;
		vec3 c = kind == 1 ? mix(vec3(0.02, 0.018, 0.015), vec3(0.45, 0.35, 0.55), shine) : mix(vec3(0.01, 0.05, 0.07), vec3(0.3, 0.95, 0.8), shine);
		ALBEDO = c;
		ALPHA = k * 0.93;
	} else if (kind == 2) {
		float spokes = 1.0 - smoothstep(0.0, 0.03, abs(fract(a / 6.2831853 * 14.0 + 0.5) - 0.5) * r * 0.45);
		float sag = r + 0.035 * cos(a * 14.0);
		float rings = 1.0 - smoothstep(0.0, 0.10, abs(fract(sag * 6.0) - 0.5) * 0.9 - 0.36 + 0.0);
		rings = smoothstep(0.40, 0.47, abs(fract(sag * 6.0) - 0.5));
		float k = max(spokes, rings) * (1.0 - smoothstep(0.95, 1.0, r));
		ALBEDO = vec3(0.95, 0.96, 1.0);
		ALPHA = k * 0.85 * age;
	} else if (kind == 5) {
		float s = sin(UV.x * 24.0 + seed) * 0.05;
		float k = smoothstep(0.0, 0.12, UV.y + s) * smoothstep(1.0, 0.88, UV.y + s);
		float cr = smoothstep(0.93, 1.0, abs(sin(UV.x * 17.0 + sin(UV.y * 23.0) * 2.0)));
		ALBEDO = mix(vec3(0.66, 0.86, 1.0), vec3(1.0), cr);
		ALPHA = k * 0.62 * age;
	} else {
		ALBEDO = vec3(0.0);
		ALPHA = (1.0 - smoothstep(0.45, 1.0, r)) * 0.55 * age;
	}
}
