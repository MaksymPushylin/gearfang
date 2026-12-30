shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
uniform vec3 deep : source_color = vec3(0.05, 0.22, 0.32);
uniform vec3 shine : source_color = vec3(1.0, 0.7, 0.45);
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = sin(w.x * 0.35 + TIME * 0.9) + sin(w.z * 0.27 - TIME * 0.7) + sin((w.x + w.z) * 0.6 + TIME * 1.3) * 0.6;
	float b = sin(w.x * 1.7 - TIME * 1.6 + a) * sin(w.z * 1.3 + TIME * 1.1);
	ALBEDO = mix(deep, deep * 1.6, a * 0.18 + 0.4);
	EMISSION = shine * smoothstep(0.86, 0.96, b) * 0.35;
	ROUGHNESS = 0.18;
	SPECULAR = 0.6;
}
