// Nobody sees this sky: it only gives long lamp reflections to the car paint.
shader_type sky;
void sky() {
	vec3 d = EYEDIR;
	vec3 c = mix(vec3(0.05, 0.055, 0.075), vec3(0.13, 0.15, 0.20), clamp(d.y * 0.5 + 0.5, 0.0, 1.0));
	if (d.y > 0.12) {
		vec2 p = d.xz / d.y;
		float a = smoothstep(0.34, 0.26, abs(abs(p.x) - 0.95)) * smoothstep(2.6, 2.2, abs(p.y));
		c += vec3(1.0, 0.97, 0.90) * a * 2.4;
	}
	float gate = smoothstep(-0.02, 0.05, d.y) * smoothstep(0.42, 0.2, d.y) * smoothstep(0.55, 0.85, -d.z);
	c += mix(vec3(1.0, 0.45, 0.18), vec3(1.0, 0.75, 0.4), d.y * 2.0) * gate * 1.2;
	COLOR = c;
}
