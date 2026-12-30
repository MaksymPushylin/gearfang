// Boost pad: chevrons running forward. UV.y grows along the road.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never;
uniform vec3 color : source_color = vec3(0.1, 0.9, 0.8);
void fragment() {
	float x = abs(UV.x - 0.5) * 2.0;
	float v = fract((UV.y * 3.0 - x * 0.55) - TIME * 2.2);
	float ch = smoothstep(0.0, 0.08, v) * (1.0 - smoothstep(0.42, 0.5, v));
	float rim = smoothstep(0.90, 0.94, max(x, abs(UV.y - 0.5) * 2.0));
	ALBEDO = mix(vec3(0.05, 0.12, 0.14), color, max(ch, rim));
	ALPHA = mix(0.55, 0.95, max(ch, rim));
}
