"""VRChatアバターの読み取り専用検査。シーンは変更しない。
使い方: 末尾に print(report(inspect_avatar(collection=None, target="PC"))) を足して実行する。
"""
import os
import bpy
import bmesh
from mathutils import Vector

# Excellent / Good / Medium / Poor の上限 (2026-12 公式ドキュメント)
LIMITS = {
    "PC": {"triangles": (32000, 70000, 70000, 70000), "skinned": (1, 2, 8, 16),
           "bones": (75, 150, 256, 400)},
    "MOBILE": {"triangles": (7500, 10000, 15000, 20000), "skinned": (1, 1, 2, 2),
               "bones": (75, 90, 150, 150)},
}
RANKS = ("Excellent", "Good", "Medium", "Poor", "Very Poor")
VISEMES = ("sil", "pp", "ff", "th", "dd", "kk", "ch", "ss", "nn", "rr",
           "aa", "e", "ih", "oh", "ou")
VISEME_ALIAS = {"ee": "e", "i": "ih", "o": "oh", "u": "ou"}


def _rank(value, limits):
    return RANKS[next((i for i, m in enumerate(limits) if value <= m), 4)]


def _parts(bm):
    """つながった面ごとのまとまりを返す。"""
    seen, parts = set(), []
    for first in bm.faces:
        if first.index in seen:
            continue
        seen.add(first.index)
        stack, part = [first], []
        while stack:
            face = stack.pop()
            part.append(face)
            for edge in face.edges:
                for other in edge.link_faces:
                    if other.index not in seen:
                        seen.add(other.index)
                        stack.append(other)
        parts.append(part)
    return parts


def _flipped_parts(bm):
    """閉じた部品のうち、体積が負 (= 全体が裏返り) の数。"""
    count = 0
    for part in _parts(bm):
        if any(not e.is_manifold for f in part for e in f.edges):
            continue
        origin = part[0].verts[0].co.copy()
        volume = 0.0
        for f in part:
            a = f.verts[0].co - origin
            for i in range(1, len(f.verts) - 1):
                b, c = f.verts[i].co - origin, f.verts[i + 1].co - origin
                volume += a.dot(b.cross(c))
        count += volume < 0
    return count


def _armature_of(obj):
    for mod in obj.modifiers:
        if mod.type == "ARMATURE" and mod.object:
            return mod.object
    parent = obj.parent
    return parent if parent and parent.type == "ARMATURE" else None


def _mesh_info(obj, depsgraph, merge_dist):
    me = obj.data
    info = {"name": obj.name, "slots": max(1, len(obj.material_slots)), "issues": []}
    add = info["issues"].append

    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    mesh.calc_loop_triangles()
    info["triangles"] = len(mesh.loop_triangles)
    evaluated.to_mesh_clear()

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.transform(obj.matrix_world)
    if obj.matrix_world.determinant() < 0:
        add("負のスケール")
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    counts = {
        "重複頂点": len(bmesh.ops.find_doubles(bm, verts=bm.verts[:], dist=merge_dist)["targetmap"]),
        "開いた辺": sum(e.is_boundary for e in bm.edges),
        "3面以上が共有する辺": sum(len(e.link_faces) > 2 for e in bm.edges),
        "隣と向きが逆の辺": sum(len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges),
        "全体が裏返った部品": _flipped_parts(bm),
        "面積0の面": sum(f.calc_area() < 1e-10 for f in bm.faces),
        "面のない頂点": sum(not v.link_faces for v in bm.verts),
    }
    bm.free()
    for label, n in counts.items():
        if n:
            add(f"{label}: {n}")

    loc, rot, scale = obj.matrix_basis.decompose()
    if any(abs(s - 1) > 1e-4 for s in scale) and "負のスケール" not in info["issues"]:
        add("スケール未適用: " + ", ".join(f"{s:.3f}" for s in scale))
    if rot.angle > 1e-4 and abs(rot.angle - 6.283185) > 1e-4:
        add("回転未適用")
    if not me.uv_layers:
        add("UVなし")
    if any(s.material is None for s in obj.material_slots) or not obj.material_slots:
        add("マテリアルのないスロット")

    arm = _armature_of(obj)
    info["skinned"] = bool(arm or me.shape_keys)
    if arm:
        deform = {b.name for b in arm.data.bones if b.use_deform}
        groups = {g.index for g in obj.vertex_groups if g.name in deform}
        none = many = unnormal = 0
        for v in me.vertices:
            weights = [g.weight for g in v.groups if g.group in groups and g.weight > 1e-4]
            none += not weights
            many += len(weights) > 4
            unnormal += bool(weights) and abs(sum(weights) - 1) > 0.01
        for label, n in (("ウェイトのない頂点", none), ("影響ボーンが5本以上の頂点", many),
                         ("ウェイト合計が1でない頂点", unnormal)):
            if n:
                add(f"{label}: {n}")
    elif not (obj.parent and obj.parent_type == "BONE"):
        add("アーマチュアにつながっていない")

    if me.shape_keys:
        keys = me.shape_keys.key_blocks
        info["shape_keys"] = [k.name for k in keys]
        still = []
        for k in keys[1:]:
            base = k.relative_key.data
            if all((p.co - base[i].co).length < 1e-6 for i, p in enumerate(k.data)):
                still.append(k.name)
        # vrc.v_sil は無音の口なので動きがなくて正常
        still = [n for n in still if not n.lower().endswith("sil")]
        if still:
            add("動きのないシェイプキー: " + ", ".join(still[:10]))
        mods = [m.type for m in obj.modifiers if m.type != "ARMATURE"]
        if mods:
            add("シェイプキーと未適用モディファイアが同居: " + ", ".join(mods))
    return info


def _images(objects):
    found, stack, seen = {}, [], set()
    for obj in objects:
        for slot in obj.material_slots:
            if slot.material and slot.material.node_tree:
                stack.append(slot.material.node_tree)
    while stack:
        tree = stack.pop()
        if tree.name_full in seen and tree.is_embedded_data is False:
            continue
        seen.add(tree.name_full)
        for node in tree.nodes:
            if node.type == "TEX_IMAGE" and node.image:
                found[node.image.name] = node.image
            elif node.type == "GROUP" and node.node_tree:
                stack.append(node.node_tree)
    return found.values()


def inspect_avatar(collection=None, target="PC", merge_dist=1e-5):
    target = target.upper()
    if target not in LIMITS:
        raise ValueError("target は PC か MOBILE")
    if collection:
        if collection not in bpy.data.collections:
            raise ValueError(f"コレクションがない: {collection}")
        source = bpy.data.collections[collection].all_objects
    else:
        source = [o for o in bpy.context.view_layer.objects if o.visible_get()]
    objects = list(source)
    mesh_objects = [o for o in objects if o.type == "MESH"]
    armatures = {o for o in objects if o.type == "ARMATURE"}
    armatures |= {a for a in map(_armature_of, mesh_objects) if a}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = [_mesh_info(o, depsgraph, merge_dist) for o in mesh_objects]
    scene_issues = []

    unit = bpy.context.scene.unit_settings
    if abs(unit.scale_length - 1) > 1e-6:
        scene_issues.append(f"Unit Scaleが1でない: {unit.scale_length}")
    if len(armatures) != 1:
        scene_issues.append(f"アーマチュアが1つでない: {len(armatures)}")
    for arm in armatures:
        _, rot, scale = arm.matrix_basis.decompose()
        if any(abs(s - 1) > 1e-4 for s in scale) or 1e-4 < rot.angle < 6.283:
            scene_issues.append(f"アーマチュアの回転・スケール未適用: {arm.name}")
        if arm.data.pose_position == "POSE" and any(
                max(abs(pb.matrix_basis[r][c] - (r == c)) for r in range(4) for c in range(4)) > 1e-4
                for pb in arm.pose.bones):
            scene_issues.append(f"Rest Poseに戻っていない: {arm.name}")

    images = []
    for img in _images(mesh_objects):
        images.append(f"{img.name} {img.size[0]}x{img.size[1]}")
        if img.source in {"FILE", "TILED"} and not img.packed_file:
            path = bpy.path.abspath(img.filepath, library=img.library)
            if img.source == "TILED":
                path = path.replace("<UDIM>", "1001")
            if not os.path.isfile(path):
                scene_issues.append(f"画像のリンク切れ: {img.name}")

    names = [k.lower() for m in meshes for k in m.get("shape_keys", [])]
    have = {n.split("v_", 1)[1] for n in names if n.startswith(("vrc.v_", "v_"))}
    have = {VISEME_ALIAS.get(n, n) for n in have}

    corners = [o.matrix_world @ Vector(c)
               for o in mesh_objects for c in o.bound_box]
    height = max(c.z for c in corners) - min(c.z for c in corners) if corners else 0.0
    totals = {"triangles": sum(m["triangles"] for m in meshes),
              "skinned": sum(m["skinned"] for m in meshes),
              "bones": sum(len(a.data.bones) for a in armatures)}
    return {"target": target, "height": height, "totals": totals,
            "ranks": {k: _rank(v, LIMITS[target][k]) for k, v in totals.items()},
            "static": sum(not m["skinned"] for m in meshes),
            "slots": sum(m["slots"] for m in meshes), "meshes": meshes, "images": images,
            "missing_visemes": [v for v in VISEMES if v not in have],
            "scene_issues": scene_issues}


def report(r):
    label = {"triangles": "三角面", "skinned": "Skinned Mesh", "bones": "ボーン"}
    out = [f"== アバター検査 ({r['target']}) ==", f"高さ: {r['height']:.3f} m"]
    out += [f"{label[k]}: {v:,} → {r['ranks'][k]}" for k, v in r["totals"].items()]
    out.append(f"通常のMesh: {r['static']} / マテリアルスロット: {r['slots']}")
    out.append("画像: " + (", ".join(r["images"]) or "なし"))
    missing = r["missing_visemes"]
    out.append("リップシンク: " + ("15種あり" if not missing else "不足 " + ", ".join(missing)))
    out.append("-- 要確認 (シーン) --")
    out += [f"- {i}" for i in r["scene_issues"]] or ["- なし"]
    out.append("-- 要確認 (メッシュ別) --")
    for m in sorted(r["meshes"], key=lambda m: -m["triangles"]):
        out.append(f"- {m['name']}: {m['triangles']:,}面 / " + ("; ".join(m["issues"]) or "問題なし"))
    out.append("※ランクは上の3項目のみ。テクスチャメモリやPhysBoneはUnityのSDKで確認する。")
    return "\n".join(out)
