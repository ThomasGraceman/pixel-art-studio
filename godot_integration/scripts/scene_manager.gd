extends Node2D
## CathedralRPG main scene manager.
## Holds the live character registry, feeds the HUD and implements the QA capture
## mode used by the production pipeline (godot --path <project> -- --qa=<dir> --qa-quit=1).

@export var scene_title: String = "The Ember Crown - Morning Sermon"

var _qa_dir: String = ""
var _qa_quit: bool = false
var _frames: int = 0
var _captured: bool = false


func _ready() -> void:
	_parse_args()
	if _qa_dir != "":
		get_window().size = Vector2i(1402, 1122)
		RenderingServer.set_default_clear_color(Color(0.035, 0.035, 0.05, 1.0))
	set_process(true)


func _parse_args() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--qa="):
			_qa_dir = arg.substr(5)
		elif arg.begins_with("--qa-quit="):
			_qa_quit = arg.ends_with("1")
	if _qa_dir == "":
		for arg in OS.get_cmdline_args():
			if arg.begins_with("--qa="):
				_qa_dir = arg.substr(5)
			elif arg.begins_with("--qa-quit="):
				_qa_quit = arg.ends_with("1")


func _process(_delta: float) -> void:
	if _qa_dir == "" or _captured:
		return
	_frames += 1
	if _frames < 14:
		return
	_captured = true
	_run_qa()


func _run_qa() -> void:
	DirAccess.make_dir_recursive_absolute(_qa_dir)
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	var shot_path: String = _qa_dir.path_join("running_scene.png").replace("\\", "/")
	var err: int = img.save_png(shot_path)
	var report: Dictionary = build_report(shot_path, err == OK, img.get_size())
	var f := FileAccess.open(_qa_dir.path_join("qa_report.json").replace("\\", "/"), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(report, "  "))
		f.close()
	print("[QA] screenshot=", shot_path, " ok=", err == OK, " img=", img.get_size(), " report=", report.get("ok", false))
	if _qa_quit:
		get_tree().quit()


# ---------------------------------------------------------------------------
# public helpers
# ---------------------------------------------------------------------------
func get_characters() -> Array:
	return get_tree().get_nodes_in_group("characters")


func get_character(character_id: String) -> Node:
	for c in get_characters():
		if str(c.get("character_id")) == character_id:
			return c
	return null


func get_ui() -> CanvasLayer:
	return get_node_or_null("GameUI") as CanvasLayer


func focus_character(controller: Node) -> void:
	var ui := get_ui()
	if ui != null and ui.has_method("show_character"):
		ui.show_character(controller)


## Move one character without touching anything else (also works when called from QA tooling).
func move_character(node_name: String, new_position: Vector2) -> bool:
	var node := get_node_or_null("World/Characters/" + node_name) as Node2D
	if node == null:
		return false
	node.position = new_position
	return true


# ---------------------------------------------------------------------------
# QA report
# ---------------------------------------------------------------------------
func _rect_of(node: Control) -> Array:
	return [snappedf(node.global_position.x, 0.1), snappedf(node.global_position.y, 0.1), snappedf(node.size.x, 0.1), snappedf(node.size.y, 0.1)]


func _z_of(path: String) -> int:
	var n := get_node_or_null(path) as Node
	if n == null:
		return -9999
	if n is CanvasItem:
		return (n as CanvasItem).z_index
	return -9999


func build_report(shot_path: String, shot_ok: bool, shot_size: Vector2i) -> Dictionary:
	var report: Dictionary = {}
	report["scene"] = "res://scenes/main/cathedral.tscn"
	report["scene_title"] = scene_title
	report["godot_version"] = str(Engine.get_version_info().get("string", ""))
	report["viewport"] = [int(get_viewport_rect().size.x), int(get_viewport_rect().size.y)]
	report["screenshot"] = {"path": shot_path, "saved": shot_ok, "size": [shot_size.x, shot_size.y]}
	# ---- characters
	var chars: Array = []
	var ids: Dictionary = {}
	var all_have_sprite := true
	var textures_ok := 0
	for c in get_characters():
		if c == null or not is_instance_valid(c):
			continue
		var spr := c.get_node_or_null("Sprite") as Sprite2D
		var md: Dictionary = c.get_metadata() if c.has_method("get_metadata") else {}
		var entry := {
			"node": str(get_path_to(c)),
			"instance": str(c.name),
			"character_id": str(md.get("character_id", "")),
			"display_name": str(md.get("display_name", "")),
			"role": str(md.get("role", "")),
			"position": [c.position.x, c.position.y],
			"global_position": [c.global_position.x, c.global_position.y],
			"z_index": (c as CanvasItem).z_index,
			"flip_h": bool(spr.flip_h) if spr != null else false,
			"has_own_sprite": spr != null and spr.get_parent() == c,
			"texture": (spr.texture.resource_path if spr != null and spr.texture != null else ""),
			"visible": c.visible and (spr.visible if spr != null else false),
		}
		if entry["has_own_sprite"] and spr.texture != null:
			textures_ok += 1
		else:
			all_have_sprite = false
		ids[entry["instance"]] = true
		chars.append(entry)
	report["characters"] = {"count": chars.size(), "unique_nodes": ids.size(), "all_have_own_sprite": all_have_sprite, "textures_loaded": textures_ok, "instances": chars}
	# ---- layers / z-order
	var z := {
		"background": _z_of("World/Background/Backdrop"),
		"floor": _z_of("World/Floor/FloorPlane"),
		"carpet": _z_of("World/Floor/CarpetAisle"),
		"dais": _z_of("World/Platforms/AltarDais"),
		"priest": _z_of("World/Characters/HighPriest"),
		"altar": _z_of("World/Altar/AltarMain"),
		"decorations": _z_of("World/Decorations/SymbolL"),
		"characters_layer": _z_of("World/Characters"),
		"votive": _z_of("World/Decorations/VotiveCornerL"),
		"foreground": _z_of("World/Foreground/BalustradeL"),
		"ui_layer": int(get_node("GameUI").layer) if get_node_or_null("GameUI") != null else -1,
	}
	z["order_ok"] = z["background"] < z["floor"] and z["floor"] < z["carpet"] and z["carpet"] < z["dais"] and z["dais"] < z["priest"] and z["priest"] < z["altar"] and z["altar"] < z["characters_layer"] and z["characters_layer"] < z["foreground"] and z["ui_layer"] >= 1
	report["layers"] = z
	var chars_node := get_node_or_null("World/Characters") as Node2D
	report["y_sort_enabled"] = chars_node != null and chars_node.y_sort_enabled
	# ---- UI
	var ui := get_ui()
	if ui != null and ui.has_method("get_ui_report"):
		report["ui"] = ui.get_ui_report()
	report["ui_is_canvas_layer"] = ui != null and ui is CanvasLayer
	# ---- textures in use
	var tex_paths: Dictionary = {}
	_collect_textures(self, tex_paths)
	report["textures_in_use"] = tex_paths.size()
	# ---- verdict
	var checks := {
		"characters_28": chars.size() == 28,
		"characters_independent": all_have_sprite and ids.size() == chars.size(),
		"character_textures": textures_ok == chars.size(),
		"y_sort": report["y_sort_enabled"],
		"z_order": z["order_ok"],
		"ui_canvas_layer": report["ui_is_canvas_layer"],
		"screenshot_saved": shot_ok,
		"screenshot_size": shot_size.x == 1402 and shot_size.y == 1122,
	}
	var verdict := true
	for k in checks.keys():
		verdict = verdict and bool(checks[k])
	report["checks"] = checks
	report["ok"] = verdict
	return report


func _collect_textures(node: Node, out: Dictionary) -> void:
	if node is Sprite2D and (node as Sprite2D).texture != null:
		out[(node as Sprite2D).texture.resource_path] = true
	elif node is TextureRect and (node as TextureRect).texture != null:
		out[(node as TextureRect).texture.resource_path] = true
	elif node is TextureButton and (node as TextureButton).texture_normal != null:
		out[(node as TextureButton).texture_normal.resource_path] = true
	elif node is PointLight2D and (node as PointLight2D).texture != null:
		out[(node as PointLight2D).texture.resource_path] = true
	for ch in node.get_children():
		_collect_textures(ch, out)
