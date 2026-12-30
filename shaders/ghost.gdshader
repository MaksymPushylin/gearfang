// A car that is hidden or has just come back: only its edges glow.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back;
uniform vec3 color : source_color = vec3(0.6, 0.8, 1.0);
uniform float power = 1.0;
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = color * (0.10 + f * 1.1) * power;
}
