extends PanelContainer
## Upper-left objective panel: golden diamond icon, editable title and description.

@export var title: String = "Acquiring Divinity":
	set(value):
		title = value
		_refresh()
@export var description: String = "Raise the piety of your followers through sermons and blessings.":
	set(value):
		description = value
		_refresh()


func _ready() -> void:
	_apply_style()
	_refresh()


func _apply_style() -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.062, 0.056, 0.078, 0.90)
	sb.border_color = Color(0.50, 0.38, 0.19, 1.0)
	sb.border_width_left = 2
	sb.border_width_top = 2
	sb.border_width_right = 2
	sb.border_width_bottom = 4
	sb.set_corner_radius_all(4)
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.45)
	sb.shadow_size = 6
	sb.shadow_offset = Vector2(2, 3)
	add_theme_stylebox_override("panel", sb)
	var t := get_node_or_null("Margin/VBox/Header/TitleLabel") as Label
	if t != null:
		t.add_theme_color_override("font_color", Color("#e8c067"))
		t.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.85))
		t.add_theme_constant_override("shadow_offset_x", 2)
		t.add_theme_constant_override("shadow_offset_y", 2)
		t.add_theme_font_size_override("font_size", 23)
	var d := get_node_or_null("Margin/VBox/DescriptionLabel") as Label
	if d != null:
		d.add_theme_color_override("font_color", Color("#ece4cf"))
		d.add_theme_font_size_override("font_size", 15)
		d.add_theme_constant_override("line_spacing", 3)


func _refresh() -> void:
	if not is_node_ready():
		return
	var t := get_node_or_null("Margin/VBox/Header/TitleLabel") as Label
	if t != null:
		t.text = title
	var d := get_node_or_null("Margin/VBox/DescriptionLabel") as Label
	if d != null:
		d.text = description


func set_objective(new_title: String, new_description: String) -> void:
	title = new_title
	description = new_description


func get_objective() -> Dictionary:
	return {"title": title, "description": description}
