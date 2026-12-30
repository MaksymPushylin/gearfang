## Enamel plate: a filled rounded box with a thin line inside its edge.
extends StyleBox

var fill := StyleBoxFlat.new()
var line := StyleBoxFlat.new()
var inset := 4.0


func _init(color := Color("1f5fb8"), ink := Color("f4f2ea"), radius := 12, width := 2, inset_ := 4.0, shadow := true) -> void:
	inset = inset_
	fill.bg_color = color
	fill.set_corner_radius_all(radius)
	fill.anti_aliasing_size = 1.0
	if shadow:
		fill.shadow_color = Color(0, 0, 0, 0.35)
		fill.shadow_size = 5
		fill.shadow_offset = Vector2(0, 3)
	line.draw_center = false
	line.border_color = ink
	line.set_border_width_all(width)
	line.set_corner_radius_all(maxi(1, radius - int(inset)))
	line.anti_aliasing_size = 1.0
	content_margin_left = 20
	content_margin_right = 20
	content_margin_top = 10
	content_margin_bottom = 10


func _draw(to: RID, rect: Rect2) -> void:
	fill.draw(to, rect)
	if line.border_width_left > 0:
		line.draw(to, rect.grow(-inset))
