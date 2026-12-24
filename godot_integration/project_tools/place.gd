@tool
extends RefCounted
## Pixel Art Studio project tools: place one asset into an existing scene.
## Registered by Godot MCP as godot_project_place_*.

const Lib = preload("res://tools/mcp/scene_lib.gd")


## Add a Sprite2D for a texture under parent_path in an existing scene and save it.
## @mcp_tool safety=mutating
func asset(scene_path: String, parent_path: String, node_name: String, texture_path: String, position: Vector2, offset: Vector2 = Vector2.ZERO, z_index: int = 0, flip_h: bool = false, dry_run: bool = false) -> Dictionary:
	if not FileAccess.file_exists(scene_path):
		return {"ok": false, "error": "scene not found: " + scene_path, "persisted": false}
	if not ResourceLoader.exists(texture_path):
		return {"ok": false, "error": "texture not found: " + texture_path, "persisted": false}
	if dry_run:
		return {"ok": true, "dry_run": true, "scene_path": scene_path, "parent_path": parent_path, "node_name": node_name, "position": [position.x, position.y], "persisted": false}
	var ps: PackedScene = load(scene_path)
	var root := ps.instantiate()
	var parent: Node = root if parent_path == "." or parent_path == "" else root.get_node_or_null(NodePath(parent_path))
	if parent == null:
		root.free()
		return {"ok": false, "error": "parent not found: " + parent_path, "persisted": false}
	var existing := parent.get_node_or_null(NodePath(node_name))
	if existing != null:
		parent.remove_child(existing)
		existing.free()
	var spr := Sprite2D.new()
	spr.name = node_name
	spr.texture = load(texture_path)
	spr.centered = false
	spr.offset = offset
	spr.position = position
	spr.z_index = z_index
	spr.z_as_relative = false
	spr.flip_h = flip_h
	parent.add_child(spr)
	spr.owner = root
	var out := PackedScene.new()
	out.pack(root)
	var err := ResourceSaver.save(out, scene_path)
	root.free()
	var fs := EditorInterface.get_resource_filesystem()
	if fs != null and err == OK:
		fs.update_file(scene_path)
	return {"ok": err == OK, "scene_path": scene_path, "node_path": str(parent_path) + "/" + node_name, "saved": err == OK, "error": err, "persisted": err == OK, "undoable": false, "reversible_by": "delete node " + node_name + " or re-run godot_project_build_scene_from_manifest"}
