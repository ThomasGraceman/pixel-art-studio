extends Control
## Lower-left character portrait in an ornate replaceable frame.
## Swap the displayed character with set_character() or by assigning `portrait` / `character_name`.

signal portrait_clicked

@export var portrait: Texture2D:
	set(value):
		portrait = value
		_refresh()
@export var character_name: String = "High Priest":
	set(value):
		character_name = value
		_refresh()
@export var character_id: String = "high_priest"


func _ready() -> void:
	var btn := get_node_or_null("PortraitButton") as TextureButton
	if btn != null and not btn.pressed.is_connected(_on_pressed):
		btn.pressed.connect(_on_pressed)
	_refresh()


func _on_pressed() -> void:
	portrait_clicked.emit()


func _refresh() -> void:
	if not is_node_ready():
		return
	var img := get_node_or_null("PortraitImage") as TextureRect
	if img != null and portrait != null:
		img.texture = portrait
	var np := get_node_or_null("NamePlate") as Label
	if np != null:
		np.text = character_name
		np.add_theme_color_override("font_color", Color("#f1dfbb"))
		np.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.9))
		np.add_theme_constant_override("shadow_offset_x", 1)
		np.add_theme_constant_override("shadow_offset_y", 1)
		np.add_theme_font_size_override("font_size", 13)


## Replace the portrait at runtime.
func set_character(new_portrait: Texture2D, new_name: String, new_id: String = "") -> void:
	character_name = new_name
	if new_id != "":
		character_id = new_id
	portrait = new_portrait


func get_portrait_info() -> Dictionary:
	var img := get_node_or_null("PortraitImage") as TextureRect
	return {"character_id": character_id, "character_name": character_name, "texture": img.texture.resource_path if img != null and img.texture != null else ""}
