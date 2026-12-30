// A wave along the ground: UV.y 0 inside, 1 outside.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform vec3 color : source_color = vec3(1.0);
uniform float power = 1.0;
void fragment() {
	float r = length(UV - vec2(0.5)) * 2.0;
	float k = smoothstep(0.55, 0.96, r) * (1.0 - smoothstep(0.97, 1.0, r));
	ALBEDO = color * k * power;
}
