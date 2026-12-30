// Shield: a thin shell with a moving hexagon-like ripple.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform vec3 color : source_color = vec3(0.25, 0.6, 1.0);
uniform float hit = 0.0;
varying vec3 p;
void vertex() { p = VERTEX; }
void fragment() {
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.4);
	float w = 0.5 + 0.5 * sin(p.y * 9.0 - TIME * 5.0) * sin(p.x * 7.0 + p.z * 7.0);
	ALBEDO = color * (f * 0.95 + 0.05 + w * 0.06 + hit * 0.5);
}
