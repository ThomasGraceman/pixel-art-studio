extends PanelContainer
## Bottom toolbar with five independent icon buttons:
## Management, Journal, Divinity, Followers, Settings.

signal action_pressed(action: String)

const DEFAULT_ACTIONS := ["management", "journal", "divinity", "followers", "settings"]


func _ready() -> void:
	_apply_style()
	var box := get_node_or_null("Margin/Buttons")
	if box == null:
		return
	var i := 0
	for child in box.get_children():
		if child is TextureButton:
			var btn := child as TextureButton
			var action := str(btn.get_meta("action_id", DEFAULT_ACTIONS[i] if i < DEFAULT_ACTIONS.size() else btn.name.to_lower()))
			btn.set_meta("action_id", action)
			var cb := Callable(self, "_on_button_pressed").bind(action)
			if not btn.pressed.is_connected(cb):
				btn.pressed.connect(cb)
			btn.mouse_entered.connect(_on_hover.bind(btn, true))
			btn.mouse_exited.connect(_on_hover.bind(btn, false))
			i += 1


func _apply_style() -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.058, 0.052, 0.072, 0.92)
	sb.border_color = Color(0.50, 0.38, 0.19, 1.0)
	sb.border_width_left = 2
	sb.border_width_top = 2
	sb.border_width_right = 2
	sb.border_width_bottom = 4
	sb.set_corner_radius_all(12)
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.5)
	sb.shadow_size = 8
	sb.shadow_offset = Vector2(0, 4)
	add_theme_stylebox_override("panel", sb)


func _on_button_pressed(action: String) -> void:
	action_pressed.emit(action)


func _on_hover(btn: TextureButton, entered: bool) -> void:
	btn.modulate = Color(1.18, 1.10, 0.92) if entered else Color.WHITE


## Audit helper for QA: which actions exist and which buttons carry them.
func get_buttons_info() -> Array:
	var out: Array = []
	var box := get_node_or_null("Margin/Buttons")
	if box == null:
		return out
	for child in box.get_children():
		if child is TextureButton:
			var btn := child as TextureButton
			out.append({
				"name": btn.name,
				"action": str(btn.get_meta("action_id", "")),
				"texture": btn.texture_normal.resource_path if btn.texture_normal != null else "",
				"size": [btn.size.x, btn.size.y],
			})
	return out
