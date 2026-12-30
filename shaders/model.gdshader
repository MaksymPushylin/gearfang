// All models: the material is stored in the vertices (see docs/ART.md).
shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;

uniform vec3 paint : source_color = vec3(1.0);
uniform vec3 paint2 : source_color = vec3(1.0);
uniform float glow = 1.6;
uniform vec4 tint : source_color = vec4(0.0);   // rgb over the model, a = how much

varying vec3 base;
varying vec4 data;                 // metal, rough, emission, ao

void vertex() {
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	float m = 1.0 - UV2.y;
	base = c * (m > 0.75 ? paint : (m > 0.25 ? paint2 : vec3(1.0)));
	data = vec4(UV.x, 1.0 - UV.y, UV2.x, COLOR.a);
}

void fragment() {
	ALBEDO = mix(base, tint.rgb, tint.a);
	METALLIC = data.x;
	ROUGHNESS = clamp(data.y, 0.08, 1.0);
	AO = data.w;
	EMISSION = base * data.z * glow + tint.rgb * tint.a * 0.35;
}
