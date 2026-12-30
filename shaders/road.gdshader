// The road: asphalt, lines, kerbs, verge and the start grid are drawn from the
// place on the lap. UV = metres right of the centre, metres along the lap;
// UV2 = half-width, curvature.
shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;

uniform vec3 road : source_color;
uniform vec3 road2 : source_color;
uniform vec3 line : source_color;
uniform vec3 verge : source_color;
uniform vec3 kerb1 : source_color;
uniform vec3 kerb2 : source_color;
uniform float wet = 0.0;
uniform float lap = 1000.0;
uniform int style = 0;             // 0 concrete, 1 dirt road, 2 ice, 3 wet city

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
float edge(float x, float at, float w, float aa) {
	return 1.0 - smoothstep(w, w + aa, abs(x - at));
}

void fragment() {
	float d = UV.x;
	float s = UV.y;
	float h = UV2.x;
	float ad = abs(d);
	float aa = fwidth(d) + 0.004;
	float as = fwidth(s) + 0.004;
	float n = noise(vec2(d * 0.55, s * 0.16));
	float fine = noise(vec2(d * 6.0, s * 3.0));
	vec3 c = mix(road, road2, smoothstep(0.35, 0.75, n) * 0.7 + fine * 0.16);
	float rough = 0.86 - wet * 0.45 * smoothstep(0.35, 0.7, n);
	float metal = 0.0;
	vec3 lit = vec3(0.0);

	// Dark band where everybody drives, two wheel tracks in it.
	float ruts = exp(-pow((ad - 2.2) / 1.2, 2.0));
	c *= 1.0 - 0.13 * ruts;

	if (style == 0) {
		// Concrete slabs.
		float jx = edge(fract(d / 5.0) * 5.0, 2.5, 0.015, aa);
		float js = edge(fract(s / 6.0) * 6.0, 3.0, 0.02, as);
		c *= 1.0 - 0.22 * max(jx, js) * (1.0 - smoothstep(0.05, 0.3, as));
	} else if (style == 2) {
		float crack = smoothstep(0.47, 0.5, noise(vec2(d * 0.35 + 9.0, s * 0.09))) * (1.0 - smoothstep(0.5, 0.53, noise(vec2(d * 0.35 + 9.0, s * 0.09))));
		c = mix(c, vec3(0.86, 0.93, 1.0), crack * 0.5 + 0.10 * fine);
		rough = 0.30 + 0.4 * n;
	} else if (style == 3) {
		rough = mix(0.62, 0.10, smoothstep(0.42, 0.62, n));
		c *= mix(1.0, 0.7, smoothstep(0.42, 0.62, n));
		metal = 0.15;
		// Pools of light under the street lamps: every 34 m, now right, now left.
		float li = floor(s / 34.0 + 0.5);
		float sd = mod(li, 2.0) < 0.5 ? 1.0 : -1.0;
		vec2 q = vec2((s - li * 34.0) / 9.0, (d - sd * (h - 1.6)) / 6.5);
		lit = vec3(1.0, 0.66, 0.30) * exp(-dot(q, q)) * 0.62 * (0.7 + 0.5 * n);
		// Shop signs in the wet asphalt.
		float pud = smoothstep(0.46, 0.66, n);
		lit += mix(vec3(1.0, 0.10, 0.55), vec3(0.05, 0.75, 1.0), step(0.5, hash(vec2(floor(s / 26.0), sign(d))))) * pud * smoothstep(1.5, h, ad) * 0.22;
	}

	// Centre dashes and edge lines.
	float dash = step(fract(s / 9.0), 0.42) * edge(d, 0.0, 0.09, aa);
	float side = edge(ad, h - 0.45, 0.10, aa);
	float worn = 0.75 + 0.25 * fine;
	c = mix(c, line, (dash * 0.8 + side) * worn * (style == 1 ? 0.55 : 0.9));

	// Kerbs where the road bends.
	float bend = smoothstep(0.006, 0.010, abs(UV2.y));
	float on = smoothstep(h - 0.02 - aa, h - 0.02 + aa, ad) * (1.0 - smoothstep(h + 0.72 - aa, h + 0.72 + aa, ad)) * bend;
	float blk = smoothstep(-as, as, abs(fract(s / 3.0) - 0.5) * 3.0 - 0.75);
	// Verge.
	float out_ = smoothstep(h - aa, h + aa, ad);
	vec3 vg = verge * (0.82 + 0.26 * noise(vec2(d * 2.0, s * 1.1)));
	c = mix(c, vg, out_);
	rough = mix(rough, 0.95, out_);
	c = mix(c, mix(kerb1, kerb2, blk), on);
	rough = mix(rough, 0.6, on);

	// Start line: two rows of squares, and the grid boxes behind it.
	float from_ = s > lap * 0.5 ? s - lap : s;
	if (from_ > -0.2 && from_ < 2.2 && ad < h) {
		float q = mod(floor(d / 1.1) + floor(from_ / 1.1), 2.0);
		c = mix(vec3(0.06), vec3(0.94), q);
	}
	if (from_ < -6.0 && from_ > -34.0 && ad < h) {
		float col = d < 0.0 ? 0.0 : 1.0;
		float at = mod(-from_ - 6.6 - col * 4.0, 9.0);
		float bx = abs(ad - 3.2);
		float front = step(at, 0.22) * step(bx, 1.35);
		float legs = step(at, 1.6) * step(abs(bx - 1.25), 0.1);
		c = mix(c, line, max(front, legs) * 0.85);
	}
	ALBEDO = c;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = 0.4 + wet * 0.3;
	EMISSION = lit * (1.0 - 0.6 * out_);
}
