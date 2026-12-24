extends Node2D
## CathedralRPG character controller.
## Attach to the root Node2D of a character scene. The exported properties are the
## single source of truth for which sprite is shown, where its feet anchor sits and
## how it idles - so any character can be swapped from the inspector or by code
## without touching the scene layout.

@export var character_id: String = "pilgrim_hooded"
@export var display_name: String = "Pilgrim"
@export var role: String = "believer"
@export_multiline var description: String = ""
@export var texture: Texture2D
@export var origin: Vector2 = Vector2(32, 190)
@export var idle_amplitude: float = 1.0
@export var idle_speed: float = 1.5
@export var idle_phase: float = 0.0
@export var idle_enabled: bool = true

var _sprite: Sprite2D
var _clock: float = 0.0
var _bobbed: bool = false


func _ready() -> void:
	add_to_group("characters")
	_sprite = get_node_or_null("Sprite") as Sprite2D
	if idle_phase == 0.0:
		idle_phase = float(absi(hash(character_id)) % 628) / 100.0
	_apply_visuals()


func _apply_visuals() -> void:
	if _sprite == null:
		return
	if texture != null:
		_sprite.texture = texture
	_sprite.centered = false
	_sprite.offset = Vector2(-origin.x, -origin.y)


## Replace the sprite shown by this character at runtime (portrait UI, events...).
func set_character(new_texture: Texture2D, new_origin: Vector2, new_id: String, new_name: String = "", new_role: String = "", new_description: String = "") -> void:
	texture = new_texture
	origin = new_origin
	character_id = new_id
	if new_name != "":
		display_name = new_name
	if new_role != "":
		role = new_role
	if new_description != "":
		description = new_description
	_apply_visuals()


func _process(delta: float) -> void:
	if not idle_enabled or _sprite == null:
		return
	_clock += delta * idle_speed
	# crisp 1-pixel breathing bob (no sub-pixel sampling, keeps the pixel grid)
	var bob: bool = sin(_clock + idle_phase) > 0.55 and _clock > 0.0
	var offset_y: float = -round(idle_amplitude) if bob else 0.0
	if bob != _bobbed or _sprite.position.y != offset_y:
		_bobbed = bob
		_sprite.position = Vector2(0.0, offset_y)


## Metadata used by the UI and by QA reports.
func get_metadata() -> Dictionary:
	return {
		"character_id": character_id,
		"display_name": display_name,
		"role": role,
		"description": description,
		"origin": [origin.x, origin.y],
		"has_sprite": _sprite != null,
		"texture": texture.resource_path if texture != null else "",
	}
