"""アクセサリー制作の補助関数。長さの引数は、名前に _mm とある物はmm、それ以外はm。

ファイルの中身を読み、使う関数の呼び出しを末尾に足してBlender（4.1以降）で実行する。
rig_chain と loop_rotation と export_fbx は対象を変更する。先にバックアップを取る。
"""
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector


def _add(name, data):
    if name in bpy.data.objects:
        raise RuntimeError(f"{name} は既にある。別の名前にする")
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def measure_around_bone(body, armature, bone, at=0.5, width=0.15):
    """骨に垂直な断面の幅を測る（指輪・首・手首・握り用）。at: 根元0〜先端1。"""
    body, arm = bpy.data.objects[body], bpy.data.objects[armature]
    b = arm.data.bones[bone]
    head, tail = arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local
    axis, length = (tail - head).normalized(), (tail - head).length
    group = body.vertex_groups[bone].index
    points = []
    for v in body.data.vertices:
        if any(g.group == group and g.weight > 0.3 for g in v.groups):
            p = body.matrix_world @ v.co - head
            along = p.dot(axis)
            if abs(along / length - at) <= width:
                points.append(p - axis * along)
    if len(points) < 6:
        raise RuntimeError("測れる頂点が少ない。width を広げるか、骨の名前とウェイトを確認する")
    side = axis.orthogonal().normalized()
    other = axis.cross(side)
    spans = []
    for i in range(36):
        d = side * cos(pi * i / 36) + other * sin(pi * i / 36)
        s = [p.dot(d) for p in points]
        spans.append((max(s) - min(s)) * 1000)
    return {"最小幅_mm": round(min(spans), 2), "最大幅_mm": round(max(spans), 2), "頂点数": len(points)}


def make_ring(name, inner_mm, band_mm, thick_mm, segments=32, chamfer_mm=0.2):
    """原点が穴の中心、穴の軸がZの輪を作る。指輪・腕輪・首輪の土台。"""
    r0, r1 = inner_mm / 2000, inner_mm / 2000 + thick_mm / 1000
    h = band_mm / 2000
    c = min(chamfer_mm / 1000, (r1 - r0) / 3, h / 2)
    profile = [(r0, -h + c), (r0 + c, -h), (r1 - c, -h), (r1, -h + c),
               (r1, h - c), (r1 - c, h), (r0 + c, h), (r0, h - c)]
    n = len(profile)
    verts = [(r * cos(tau * i / segments), r * sin(tau * i / segments), z)
             for i in range(segments) for r, z in profile]
    faces = [(i * n + j, ((i + 1) % segments) * n + j,
              ((i + 1) % segments) * n + (j + 1) % n, i * n + (j + 1) % n)
             for i in range(segments) for j in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:                       # 帯として展開する
        i, j = divmod(p.index, n)
        for li, (u, v) in zip(p.loop_indices, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
            uv.data[li].uv = (u / segments, v / n)
        p.use_smooth = True
    me.set_sharp_from_angle(angle=radians(50))
    me.validate()
    return _add(name, me)


def rig_chain(name, joints, parts, tip=0.01):
    """揺れる骨の列を作り、部品を1つの骨に固定する（ピアス・チェーン・飾り紐）。

    joints: 揺れの支点を根元から順に [(x,y,z), ...]。parts: {オブジェクト名: 骨の番号}。
    番号0は揺れない根元（金具）、1〜が揺れる骨。
    """
    pts = [Vector(p) for p in joints]
    objs = {bpy.data.objects[n]: i for n, i in parts.items()}
    for o, i in objs.items():
        if not 0 <= i <= len(pts):
            raise RuntimeError(f"{o.name}: 骨の番号 {i} がない")
        if o.vertex_groups or o.parent:
            raise RuntimeError(f"{o.name}: 既に親かウェイトがある")
        if any(abs(o.matrix_world[r][c] - (r == c)) > 1e-5 for r in range(3) for c in range(3)):
            raise RuntimeError(f"{o.name}: 回転・スケールを先に適用する")
    arm = _add(name, bpy.data.armatures.new(name))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    root = eb.new(f"{name}_Root")
    root.head, root.tail = pts[0] + Vector((0, 0, tip)), pts[0]
    names, parent = [root.name], root
    last = pts[-1] + (pts[-1] - pts[-2] if len(pts) > 1 else Vector((0, 0, -1))).normalized() * tip
    for i, (a, b) in enumerate(zip(pts, pts[1:] + [last]), 1):
        bone = eb.new(f"{name}_Sway_{i}")
        bone.head, bone.tail, bone.parent = a, b, parent
        names.append(bone.name)
        parent = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    for o, i in objs.items():
        o.vertex_groups.new(name=names[i]).add(range(len(o.data.vertices)), 1.0, "REPLACE")
        o.parent = arm
        o.modifiers.new("Armature", "ARMATURE").object = arm
    return arm


def _fcurves(action):
    if hasattr(action, "fcurves"):              # Blender 4系まで
        return list(action.fcurves)
    return [f for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags for f in bag.fcurves]


def loop_rotation(name, axis="Z", seconds=2.0, fps=60):
    """1回転のループを作る。Unity用に、最後のコマは最初と同じ姿勢（360度）にする。"""
    o, scene = bpy.data.objects[name], bpy.context.scene
    if o.animation_data and o.animation_data.action:
        raise RuntimeError(f"{name}: 既にアニメーションがある")
    end = round(seconds * fps)
    scene.render.fps, scene.render.fps_base = fps, 1.0
    scene.frame_start, scene.frame_end = 0, end
    o.rotation_mode = "XYZ"
    i = "XYZ".index(axis)
    start = o.rotation_euler[i]
    for frame, angle in ((0, start), (end, start + tau)):
        o.rotation_euler[i] = angle
        o.keyframe_insert("rotation_euler", index=i, frame=frame)
    for f in _fcurves(o.animation_data.action):
        for k in f.keyframe_points:
            k.interpolation = "LINEAR"
    scene.frame_set(0)
    return end


def export_fbx(work, filename, names, animation=False):
    """ユーザー名を含まない空フォルダに複製を開き、そこからFBXを書き出す。

    元の .blend は変わらないが、画面は複製に切り替わる。未保存の変更は先に保存する。
    """
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise RuntimeError("作業フォルダが空でない")
    copy = str(work / "export.blend")
    bpy.ops.wm.save_as_mainfile(filepath=copy, copy=True)
    bpy.ops.wm.open_mainfile(filepath=copy)
    bpy.ops.object.select_all(action="DESELECT")
    for n in names:
        o = bpy.data.objects[n]
        o.hide_set(False)
        o.select_set(True)
    for img in bpy.data.images:
        if img.source == "FILE":
            img.filepath_raw = "//" + bpy.path.basename(img.filepath_raw)
    bpy.ops.export_scene.fbx(
        filepath=str(work / filename), use_selection=True, path_mode="STRIP",
        object_types={"ARMATURE", "MESH"}, apply_scale_options="FBX_SCALE_ALL",
        add_leaf_bones=False, use_mesh_modifiers=False, mesh_smooth_type="OFF",
        bake_anim=animation, bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False, bake_anim_simplify_factor=0.0)
    return str(work / filename)
