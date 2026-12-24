"""アクセサリーの読み取り専用検査。シーンは変更しない。
使い方: 末尾に inspect_accessory(["Ring"]) のように、書き出す物の名前を渡す。
"""
import bpy
import bmesh
from mathutils import Vector


def _parts(bm):
    left = set(bm.faces)
    while left:
        stack, part = [left.pop()], []
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in left:
                        left.remove(g)
                        stack.append(g)
        yield part


def _volume(part):
    o, total = part[0].verts[0].co.copy(), 0.0
    for f in part:
        a = f.verts[0].co - o
        for i in range(1, len(f.verts) - 1):
            total += a.dot((f.verts[i].co - o).cross(f.verts[i + 1].co - o))
    return total


def inspect_accessory(names, thin_mm=0.5):
    total, slots = 0, 0
    deps = bpy.context.evaluated_depsgraph_get()
    for name in names:
        o = bpy.data.objects[name]
        if o.type != "MESH":
            continue
        issues, me = [], o.data
        ev = o.evaluated_get(deps)
        m = ev.to_mesh()
        m.calc_loop_triangles()
        tris = len(m.loop_triangles)
        ev.to_mesh_clear()
        total += tris
        slots += max(1, len(o.material_slots))
        _, rot, scale = o.matrix_world.decompose()
        if o.matrix_world.determinant() < 0:
            issues.append("負のスケール")
        elif any(abs(s - 1) > 1e-4 for s in scale):
            issues.append("スケール未適用")
        if 1e-4 < rot.angle < 6.283:
            issues.append("回転未適用")

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        flipped = open_ = thin = 0
        for part in _parts(bm):
            if any(len(e.link_faces) != 2 for f in part for e in f.edges):
                open_ += 1
            elif _volume(part) < 0:
                flipped += 1
            vs = {v for f in part for v in f.verts}
            size = [max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3)]
            thin += sorted(size)[1] * 1000 < thin_mm
        counts = {"裏返った部品": flipped,
                  "開いた部品（片面だけ見える。向きは目で確認）": open_,
                  "隣と向きが逆の辺": sum(len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges),
                  "重複頂点": len(bmesh.ops.find_doubles(bm, verts=bm.verts[:], dist=1e-6)["targetmap"]),
                  f"太さ{thin_mm}mm未満の部品（遠目で消える）": thin,
                  "面積0の面": sum(f.calc_area() < 1e-13 for f in bm.faces)}
        bm.free()
        issues += [f"{k}: {v}" for k, v in counts.items() if v]
        if not me.uv_layers:
            issues.append("UVなし")
        if not o.material_slots or any(s.material is None for s in o.material_slots):
            issues.append("マテリアルなし")
        rig = next((x.object for x in o.modifiers if x.type == "ARMATURE" and x.object), None)
        if rig:
            bones = {g.index for g in o.vertex_groups if g.name in rig.data.bones}
            n = sum(not any(g.group in bones and g.weight > 1e-4 for g in v.groups) for v in me.vertices)
            if n:
                issues.append(f"ウェイトのない頂点: {n}")
        rest = [x.type for x in o.modifiers if x.type != "ARMATURE"]
        if rest:
            issues.append("未適用のモディファイア（書き出しに反映されない）: " + ", ".join(rest))

        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        off = (o.matrix_world.translation - (lo + hi) / 2) * 1000
        print(f"- {name}: {tris:,}面 / 大きさmm {[round(x * 1000, 1) for x in hi - lo]}"
              f" / 中心から原点までmm {[round(x, 1) for x in off]}")
        print("    " + ("; ".join(issues) or "問題なし"))
    print(f"合計: {total:,}面 / マテリアルスロット {slots} / メッシュ {len(names)}")
