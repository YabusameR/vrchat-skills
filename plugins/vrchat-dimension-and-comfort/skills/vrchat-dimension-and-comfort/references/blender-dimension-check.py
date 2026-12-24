"""VRChat向けの家の寸法を、Blenderのシーンから測って確かめる。読み取りだけで、シーンは変えない。

使い方（Blender MCP の execute_blender_code で実行する。結果は result に入る）:
    path = r"<このファイルの絶対パス>"
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"))

目安は references/dimensions-table.md と同じ値。ユーザーが寸法を指定したときは CONFIG を直して使う。

測る物は名前で見分ける（大文字と小文字は区別しない）:
    ドア  Door_<場所> / ドア / 扉        枠・取っ手・ガラスなどの部品は除く
    通路  Floor_Corridor_1F のように、床の名前に Corridor / Hallway / 廊下 / 通路 が入る物
    床    Floor_<場所> / 床              上の天井までの高さと、床の厚みを測る
    家具  カスタムプロパティ real_size = [幅, 奥行, 高さ]（実物の寸法、m）を付けた物

1枚の床に部屋と通路がまとまっているときは、測りたい場所の床の少し上に Empty を置く:
    Check_Corridor_<場所>  その場所の通路幅と天井高
    Check_Room_<場所>      その場所の天井高
Empty のX軸とY軸に沿って壁までを測るので、斜めの通路では Empty を通路の向きに回す。

判定: NG = 直す / 確認 = 意図どおりか見る / OK = 目安の範囲内
"""
import re

import bpy
from mathutils import Vector

CONFIG = {
    "door_height_min": 1.5,       # 120cmアバター基準。大きいアバターも通すなら 1.8〜2.1
    "door_width_min": 1.2,        # 主な開口の幅。収納などの小さい扉は外れてよい
    "door_thickness": 0.05,
    "corridor_width_min": 1.2,
    "ceiling_height": (2.1, 2.4),  # 居室の目安は2.2m前後。吹き抜けは外れてよい
    "floor_thickness_min": 0.05,
    "furniture_ratio": 0.9,
    "furniture_ratio_tolerance": 0.05,
    "probe_height": 1.0,          # 通路幅を測る高さ（床から）
    "sample_step": 0.5,           # 床の上で測る間隔
    "max_samples": 200,           # 床1つあたりの測る点の上限
    "ray_distance": 30.0,
    "tolerance": 0.005,           # 誤差として見逃す長さ
}

DOOR = re.compile(r"(?:^|[_\W])doors?(?:[_\W\d]|$)|ドア|扉", re.I)
DOOR_PART = re.compile(r"frame|handle|knob|hinge|glass|rail|枠|取っ手|ノブ|蝶番|ガラス|レール", re.I)
FLOOR = re.compile(r"(?:^|[_\W])floor(?:[_\W\d]|$)|床", re.I)
CORRIDOR = re.compile(r"corridor|hallway|廊下|通路", re.I)
PROBE = re.compile(r"^check_(corridor|room)", re.I)

UP = Vector((0, 0, 1))


def r3(value):
    return round(float(value), 3)


def world_corners(obj):
    return [obj.matrix_world @ Vector(c) for c in obj.bound_box]


def door_size(obj):
    """(高さ, 幅, 厚み)。縦に一番近いローカル軸を高さとし、残りの長いほうを幅とする。"""
    axes = [obj.matrix_world.to_3x3().col[i].normalized() for i in range(3)]
    dims = list(obj.dimensions)
    up = max(range(3), key=lambda i: abs(axes[i].z))
    rest = sorted((dims[i] for i in range(3) if i != up), reverse=True)
    return dims[up], rest[0], rest[1]


def check_dimensions():
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    findings = []
    counts = {"door": 0, "floor": 0, "corridor": 0, "ceiling": 0, "furniture": 0}

    def add(level, item, name, measured, note):
        findings.append({"level": level, "item": item, "object": name,
                         "measured": measured, "note": note})

    def cast(origin, direction):
        hit, location, _, _, obj, _ = scene.ray_cast(
            depsgraph, origin, direction, distance=CONFIG["ray_distance"])
        return ((location - origin).length, obj.original) if hit else (None, None)

    def floor_points(floor):
        """床の上面で、真上が床自身でふさがれていない点を格子状に取る。"""
        corners = world_corners(floor)
        x0, x1 = min(c.x for c in corners), max(c.x for c in corners)
        y0, y1 = min(c.y for c in corners), max(c.y for c in corners)
        top = max(c.z for c in corners)
        step = CONFIG["sample_step"]
        while True:
            nx = max(1, int((x1 - x0) / step))
            ny = max(1, int((y1 - y0) / step))
            if nx * ny <= CONFIG["max_samples"]:
                break
            step *= 1.25
        points = []
        for i in range(nx):
            for j in range(ny):
                start = Vector((x0 + (x1 - x0) * (i + 0.5) / nx,
                                y0 + (y1 - y0) * (j + 0.5) / ny, top + 0.05))
                distance, hit = cast(start, -UP)
                if hit == floor:
                    points.append(start - UP * distance)
        return points

    def check_ceiling(name, points):
        heights = sorted(d + 0.1 for d, _ in (cast(p + UP * 0.1, UP) for p in points) if d is not None)
        if not heights:
            add("確認", "天井高", name, None, "上に天井が見つからない（屋外、または天井がまだない）")
            return
        counts["ceiling"] += 1
        height = heights[len(heights) // 2]
        low, high = CONFIG["ceiling_height"]
        inside = low - CONFIG["tolerance"] <= height <= high + CONFIG["tolerance"]
        add("OK" if inside else "確認", "天井高", name, r3(height),
            f"目安 {low}〜{high}m。{len(heights)}点の中央値" + ("" if inside else "。吹き抜けや開放部なら問題ない"))

    def check_corridor(name, points, axes):
        best = None
        for p in points:
            origin = p + UP * CONFIG["probe_height"]
            for axis in axes:
                a, b = cast(origin, axis)[0], cast(origin, -axis)[0]
                if a is not None and b is not None and (best is None or a + b < best[0]):
                    best = (a + b, p)
        if best is None:
            add("確認", "通路幅", name, None, "両側の壁が見つからず測れない")
            return
        counts["corridor"] += 1
        width, at = best
        limit = CONFIG["corridor_width_min"]
        ok = width >= limit - CONFIG["tolerance"]
        add("OK" if ok else "NG", "通路幅", name, r3(width),
            f"目安 {limit}m以上。一番狭い位置 ({at.x:.2f}, {at.y:.2f}, {at.z:.2f})")

    units = scene.unit_settings
    if units.system == "IMPERIAL" or abs(units.scale_length - 1.0) > 1e-6:
        add("NG", "単位", scene.name, r3(units.scale_length), "Metric、Unit Scale 1.0 にする（1 unit = 1m）")

    for obj in scene.objects:
        if not obj.visible_get():
            continue

        probe = PROBE.match(obj.name) if obj.type == "EMPTY" else None
        if probe:
            distance, _ = cast(obj.matrix_world.translation.copy(), -UP)
            if distance is None:
                add("確認", "測定点", obj.name, None, "下に床が見つからない。床の少し上に置く")
                continue
            point = obj.matrix_world.translation - UP * distance
            check_ceiling(obj.name, [point])
            if probe.group(1).lower() == "corridor":
                flat = [obj.matrix_world.to_3x3().col[i].copy() for i in range(2)]
                for axis in flat:
                    axis.z = 0
                check_corridor(obj.name, [point], [a.normalized() for a in flat if a.length > 1e-6])
            continue

        if obj.type != "MESH" or not obj.data.vertices:
            continue

        if obj.matrix_world.determinant() < 0:
            add("NG", "スケール", obj.name, [r3(s) for s in obj.scale], "反転している。Apply Scaleのあと法線を直す")
        elif any(abs(s - 1.0) > 1e-4 for s in obj.matrix_world.to_scale()):
            add("NG", "スケール", obj.name, [r3(s) for s in obj.matrix_world.to_scale()],
                "書き出し前にApply Scaleする（親のEmptyの分も含む）")

        if DOOR.search(obj.name) and not DOOR_PART.search(obj.name):
            counts["door"] += 1
            height, width, thickness = door_size(obj)
            low = height < CONFIG["door_height_min"] - CONFIG["tolerance"]
            narrow = width < CONFIG["door_width_min"] - CONFIG["tolerance"]
            note = ("。高さが足りない" if low else "") + (
                "。幅が足りない（主な開口でない扉や、両開き・引き違いの1枚なら問題ない）" if narrow else "")
            add("NG" if low else "確認" if narrow else "OK", "ドア", obj.name, [r3(height), r3(width), r3(thickness)],
                f"高さ・幅・厚み。目安 {CONFIG['door_height_min']}m以上・{CONFIG['door_width_min']}m以上・"
                f"{CONFIG['door_thickness']}m前後{note}")
        elif FLOOR.search(obj.name) or CORRIDOR.search(obj.name) and "floor" in obj.name.lower():
            counts["floor"] += 1
            zs = [c.z for c in world_corners(obj)]
            thickness = max(zs) - min(zs)
            if thickness < CONFIG["floor_thickness_min"] - CONFIG["tolerance"]:
                add("確認", "床の厚み", obj.name, r3(thickness),
                    f"目安 {CONFIG['floor_thickness_min']}m以上。UnityでBox Colliderを付けるなら問題ない")
            points = floor_points(obj)
            if not points:
                add("確認", "床", obj.name, None, "床の上面が見つからず、天井高と通路幅を測れない")
                continue
            check_ceiling(obj.name, points)
            if CORRIDOR.search(obj.name):
                check_corridor(obj.name, points, [Vector((1, 0, 0)), Vector((0, 1, 0))])

        real = obj.get("real_size")
        if real is not None:
            try:
                real = [float(v) for v in real]
            except (TypeError, ValueError):
                real = []
            if len(real) != 3 or min(real) <= 0:
                add("確認", "家具", obj.name, None, "real_size は [幅, 奥行, 高さ]（m）で入れる")
                continue
            counts["furniture"] += 1
            ratios = [d / v for d, v in zip(obj.dimensions, real)]
            target, margin = CONFIG["furniture_ratio"], CONFIG["furniture_ratio_tolerance"]
            ok = all(abs(v - target) <= margin + 1e-6 for v in ratios)
            add("OK" if ok else "確認", "家具", obj.name, [r3(v) for v in ratios], f"実物に対する倍率。目安 {target}倍前後")

    order = {"NG": 0, "確認": 1, "OK": 2}
    findings.sort(key=lambda f: (order[f["level"]], f["item"], f["object"]))
    return {
        "summary": {level: sum(f["level"] == level for f in findings) for level in order},
        "measured_counts": counts,
        "findings": findings,
        "not_checked": [
            "部屋の広さ（1.1倍の元になる寸法が必要）",
            "階段の幅・踏面・蹴上、座面の高さ、スイッチや棚の高さ",
            "鏡・動画プレイヤー・座席が動線を塞いでいないか",
            "非表示の物と、コレクションインスタンスの中身のスケール・ドア・床",
            "VRで入ったときの体感（最後は必ず実機で確かめる）",
        ] + [f"{label}（該当する名前や設定の物がなかった）" for key, label in (
            ("door", "ドア"), ("floor", "床"), ("corridor", "通路幅"), ("furniture", "家具の倍率")) if counts[key] == 0],
    }


result = check_dimensions()
