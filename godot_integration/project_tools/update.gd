@tool
extends RefCounted
## Pixel Art Studio project tools: transform edits for placed assets.
## Registered by Godot MCP as godot_project_update_*.

const Lib = preload("res://tools/mcp/scene_lib.gd")


## Update position / z_index / visibility / flip of a node inside an existing scene and save it.
## node_path is relative to the scene root ("World/Characters/L01_Pilgrim").
## @mcp_tool safety=mutating
func asset_transform(scene_path: String, node_path: String, position: Vector2, z_index: int = 0, visible: bool = true, flip_h: bool = false, dry_run: bool = false) -> Dictionary:
	if not FileAccess.file_exists(scene_path):
		return {"ok": false, "error": "scene not found: " + scene_path, "persisted": false}
	if dry_run:
		return {"ok": true, "dry_run": true, "scene_path": scene_path, "node_path": node_path, "position": [position.x, position.y], "persisted": false}
	var ps: PackedScene = load(scene_path)
	var root := ps.instantiate()
	var target: Node = root if node_path == "." or node_path == "" else root.get_node_or_null(NodePath(node_path))
	if target == null:
		root.free()
		return {"ok": false, "error": "node not found: " + node_path, "persisted": false}
	if not (target is Node2D):
		root.free()
		return {"ok": false, "error": "node is not a Node2D: " + node_path, "persisted": false}
	target.position = position
	target.z_index = z_index
	target.visible = visible
	if target is Sprite2D:
		target.flip_h = flip_h
	var out := PackedScene.new()
	out.pack(root)
	var err := ResourceSaver.save(out, scene_path)
	root.free()
	var fs := EditorInterface.get_resource_filesystem()
	if fs != null and err == OK:
		fs.update_file(scene_path)
	return {"ok": err == OK, "scene_path": scene_path, "node_path": node_path, "position": [position.x, position.y], "z_index": z_index, "visible": visible, "saved": err == OK, "error": err, "persisted": err == OK, "undoable": false, "reversible_by": "call godot_project_update_asset_transform with the previous values; data/scene/layout.json stays the source of truth for rebuilds"}
