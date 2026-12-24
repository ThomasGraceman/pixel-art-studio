@tool
extends RefCounted
## Pixel Art Studio project tools: validation of scenes, references and pixel settings.
## Registered by Godot MCP as godot_project_validate_*.

const Lib = preload("res://tools/mcp/scene_lib.gd")


## Check every scene in the layout manifest (or one scene) for missing textures/resources.
## @mcp_tool safety=read_only
func asset_references(scene_path: String = "", layout_path: String = "res://data/scene/layout.json") -> Dictionary:
	var paths: Array = []
	if scene_path != "":
		paths.append(scene_path)
	else:
		var layout = Lib.read_json(layout_path)
		if layout == null:
			return {"ok": false, "error": "layout not readable: " + layout_path}
		for k in layout.get("scenes", {}).keys():
			paths.append(str(layout["scenes"][k].get("path", "")))
	var missing: Array = []
	var missing_scenes: Array = []
	var textures: Dictionary = {}
	var node_total := 0
	var per_scene: Array = []
	for p in paths:
		if not ResourceLoader.exists(p):
			missing_scenes.append(p)
			continue
		var ps = load(p)
		if ps == null or not (ps is PackedScene):
			missing_scenes.append(p)
			continue
		var inst: Node = (ps as PackedScene).instantiate()
		var refs: Array = []
		Lib.list_resources(inst, refs)
		var bad := 0
		for t in refs:
			if not textures.has(t):
				var res = ResourceLoader.load(t) if ResourceLoader.exists(t) else null
				textures[t] = res != null
				if res == null:
					missing.append(t)
			if not bool(textures[t]):
				bad += 1
		node_total += Lib.count_nodes(inst)
		per_scene.append({"path": p, "nodes": Lib.count_nodes(inst), "textures": refs.size(), "missing": bad})
		inst.free()
	return {"ok": missing.is_empty() and missing_scenes.is_empty(), "scenes_checked": per_scene.size(), "nodes_total": node_total, "textures_unique": textures.size(), "missing_textures": missing, "missing_scenes": missing_scenes, "per_scene": per_scene}


## Verify pixel-art rendering settings (nearest filtering, pixel snap, target viewport, GL Compatibility).
## @mcp_tool safety=read_only
func pixel_settings() -> Dictionary:
	var w := int(ProjectSettings.get_setting("display/window/size/viewport_width", 0))
	var h := int(ProjectSettings.get_setting("display/window/size/viewport_height", 0))
	var issues: Array = []
	var filter := int(ProjectSettings.get_setting("rendering/textures/canvas_textures/default_texture_filter", 1))
	if filter != 0:
		issues.append("default_texture_filter is %d, expected 0 (Nearest)" % filter)
	if not bool(ProjectSettings.get_setting("rendering/2d/snap/snap_2d_transforms_to_pixel", false)):
		issues.append("snap_2d_transforms_to_pixel is disabled")
	if not bool(ProjectSettings.get_setting("rendering/2d/snap/snap_2d_vertices_to_pixel", false)):
		issues.append("snap_2d_vertices_to_pixel is disabled")
	if w != 1402 or h != 1122:
		issues.append("viewport is %dx%d, expected 1402x1122" % [w, h])
	var method := str(ProjectSettings.get_setting("rendering/renderer/rendering_method", ""))
	if method != "gl_compatibility":
		issues.append("rendering_method is %s, expected gl_compatibility" % method)
	var stretch := str(ProjectSettings.get_setting("display/window/stretch/mode", ""))
	var aspect := str(ProjectSettings.get_setting("display/window/stretch/aspect", ""))
	return {"ok": issues.is_empty(), "issues": issues, "settings": {"viewport": [w, h], "default_texture_filter": filter, "renderer": method, "stretch_mode": stretch, "stretch_aspect": aspect, "snap_transforms": bool(ProjectSettings.get_setting("rendering/2d/snap/snap_2d_transforms_to_pixel", false)), "snap_vertices": bool(ProjectSettings.get_setting("rendering/2d/snap/snap_2d_vertices_to_pixel", false))}}
