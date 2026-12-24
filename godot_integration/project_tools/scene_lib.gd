extends RefCounted
## Scene-building helper shared by the Pixel Art Studio project tools.
## Not a project tool itself (no @mcp_tool annotations).


static func read_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var txt := FileAccess.get_file_as_string(path)
	var data: Variant = JSON.parse_string(txt)
	return data


static func write_json(path: String, data: Variant) -> bool:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(data, "  "))
	f.close()
	return true


static func _is_num(v: Variant) -> bool:
	return typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT


static func _to_color(val: Variant) -> Color:
	if val is Array and val.size() >= 3:
		return Color(float(val[0]), float(val[1]), float(val[2]), float(val[3]) if val.size() > 3 else 1.0)
	if val is String:
		return Color(str(val))
	return Color.WHITE


static func _convert(cur: Variant, key: String, val: Variant) -> Variant:
	if val is Array:
		if key in ["position", "offset", "size", "custom_minimum_size", "zoom", "scale"]:
			if val.size() >= 2 and _is_num(val[0]) and _is_num(val[1]):
				return Vector2(float(val[0]), float(val[1]))
		if key in ["color", "modulate", "self_modulate"] or typeof(cur) == TYPE_COLOR:
			return _to_color(val)
		return val
	if val is String:
		if key.begins_with("texture") or key == "normal_texture" or key == "custom_cursor":
			if val.begins_with("res://"):
				var res = load(val)
				return res
			return null
		if key == "script":
			return null
		return str(val)
	if val is bool:
		return val
	if _is_num(val):
		match typeof(cur):
			TYPE_INT:
				return int(val)
			TYPE_FLOAT:
				return float(val)
		return val
	return val


static func apply_props(node: Object, props: Dictionary) -> Array:
	var errors: Array = []
	for raw_key in props.keys():
		var key := str(raw_key)
		var val: Variant = props[raw_key]
		if key in ["instance", "shape_type", "action_id", "owner"]:
			if key == "action_id":
				node.set_meta("action_id", str(val))
			continue
		if key == "script":
			if val != null and str(val) != "":
				var s = load(str(val))
				if s != null:
					node.set_script(s)
				else:
					errors.append("script not found: " + str(val))
			continue
		if key.begins_with("theme_override"):
			var hv: Variant = val
			if val is Array and val.size() == 4 and _is_num(val[0]):
				hv = _to_color(val)
			elif val is Array and val.size() == 2 and _is_num(val[0]):
				hv = Vector2(float(val[0]), float(val[1]))
			node.set_indexed(NodePath(key), hv)
			continue
		var cur: Variant = null
		if node is Object:
			cur = node.get(key)
		var conv: Variant = _convert(cur, key, val)
		if conv == null and val != null:
			# texture failed to load, or the property does not exist on this node type
			if typeof(cur) == TYPE_NIL:
				errors.append("%s: unknown property '%s'" % [node.get_class(), key])
			else:
				errors.append("%s: could not load resource for '%s'" % [node.get_class(), key])
			continue
		node.set(key, conv)
	return errors


static func create_node(def: Dictionary, errors: Array, ctx: String = "") -> Node:
	var node: Node = null
	if def.has("instance"):
		var ps = load(str(def["instance"]))
		if ps == null or not (ps is PackedScene):
			errors.append("%s: missing scene %s" % [ctx, str(def["instance"])])
			return null
		node = (ps as PackedScene).instantiate()
	else:
		var t := str(def.get("type", "Node2D"))
		if not ClassDB.class_exists(t):
			errors.append("%s: unknown node type %s" % [ctx, t])
			return null
		node = ClassDB.instantiate(t)
	var nm := str(def.get("name", ""))
	if nm != "":
		node.name = nm
	var props: Dictionary = def.get("props", {})
	# collision shape construction
	if node is CollisionShape2D and props.has("shape_type"):
		var st := str(props["shape_type"])
		if ClassDB.class_exists(st):
			var shape = ClassDB.instantiate(st)
			if props.has("size") and shape.get("size") != null:
				var sv: Array = props["size"]
				shape.set("size", Vector2(float(sv[0]), float(sv[1])))
			node.set("shape", shape)
		else:
			errors.append("%s: unknown shape %s" % [ctx, st])
	var errs := apply_props(node, props)
	for e in errs:
		errors.append("%s/%s: %s" % [ctx, nm, e])
	# optional simple mesh/material handling is not needed for 2D sprite scenes
	return node


static func add_children(parent: Node, def: Dictionary, root: Node, errors: Array) -> void:
	var kids: Array = def.get("children", [])
	for cdef in kids:
		if typeof(cdef) != TYPE_DICTIONARY:
			continue
		var child := create_node(cdef, errors, str(def.get("name", "?")) + "/" + str(cdef.get("name", "?")))
		if child == null:
			continue
		parent.add_child(child)
		child.owner = root
		add_children(child, cdef, root, errors)


static func build_scene(scene_def: Dictionary, errors: Array) -> PackedScene:
	var root_def: Dictionary = scene_def.get("root", {})
	var root := create_node(root_def, errors, "root")
	if root == null:
		return null
	add_children(root, root_def, root, errors)
	var ps := PackedScene.new()
	var perr := ps.pack(root)
	if perr != OK:
		errors.append("pack failed (%d) for %s" % [perr, str(scene_def.get("path", "?"))])
		root.free()
		return null
	# detach so the packed scene owns the nodes cleanly
	root.free()
	return ps


static func save_scene(scene_def: Dictionary, errors: Array) -> Dictionary:
	var path := str(scene_def.get("path", ""))
	var ps := build_scene(scene_def, errors)
	if ps == null:
		return {"path": path, "saved": false}
	var abs_dir := ProjectSettings.globalize_path(path.get_base_dir())
	DirAccess.make_dir_recursive_absolute(abs_dir)
	var err := ResourceSaver.save(ps, path)
	return {"path": path, "saved": err == OK, "error": err}


static func count_nodes(n: Node) -> int:
	var c := 1
	for ch in n.get_children():
		c += count_nodes(ch)
	return c


static func list_resources(node: Node, out: Array) -> void:
	if node is Sprite2D and node.texture != null:
		out.append(node.texture.resource_path)
	if node is TextureRect and node.texture != null:
		out.append(node.texture.resource_path)
	if node is TextureButton and node.texture_normal != null:
		out.append(node.texture_normal.resource_path)
	if node is PointLight2D and node.texture != null:
		out.append(node.texture.resource_path)
	for ch in node.get_children():
		list_resources(ch, out)
