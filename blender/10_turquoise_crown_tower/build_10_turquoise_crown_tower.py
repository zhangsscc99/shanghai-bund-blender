import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import random
from harness import _parse_args
from math import pi, sin, cos, sqrt, exp

# ============================================================
# 上海陆家嘴 · 蓝绿色穹冠深色玻璃塔楼
# 根据两张远景照片估算比例，非测绘尺寸。
# 单位：米。正面 -Y，竖直 +Z，建筑底面中心位于原点。
# ============================================================

ASSET_ID = "turquoise_crown_dark_glass_tower"

PARAMS = {
    "seed": 1047,

    # 主体：约 30 层，包含双层入口、标准层和退台层。
    "shaft": (40.8, 35.6, 1.90),
    "lobby_h": 8.60,
    "floor_h": 3.95,
    "floors": 22,
    "front_bays": 7,
    "side_bays": 6,

    # 两级退台。
    "shoulder": (34.8, 30.4, 2.50),
    "shoulder_h": 8.40,
    "neck": (26.6, 24.4, 3.00),
    "neck_floors": 4,
    "neck_floor_h": 4.15,

    # 冠部。
    "crown_base_h": 1.50,
    "lantern_radius": 11.10,
    "lantern_h": 6.90,
    "lantern_bays": 24,
    "arch_segments": 6,

    "dome_radius": 11.55,
    "dome_h": 7.10,
    "dome_ribs": 16,
    "dome_steps": 10,
    "dome_segments": 64,

    "spire_h": 15.60,

    # 立面细节。
    "vertical_mullion": 0.125,
    "floor_sill": 0.105,
    "glass_offset": 0.045,
    "window_width_ratio": 0.325,
    "window_h": 1.24,
    "window_lit_even": 0.81,
    "window_lit_odd": 0.145,

    # 冠部构件分段。
    "ring_segments": 48,
    "rod_segments": 8,
}

P = PARAMS
RNG = random.Random(P["seed"])

SHAFT = P["shaft"]
SHOULDER = P["shoulder"]
NECK = P["neck"]

Z_LOBBY = P["lobby_h"]
Z_SHAFT = Z_LOBBY + P["floors"] * P["floor_h"]
Z_SHOULDER = Z_SHAFT + P["shoulder_h"]
Z_NECK = Z_SHOULDER + P["neck_floors"] * P["neck_floor_h"]
Z_LANTERN = Z_NECK + P["crown_base_h"]
Z_LANTERN_TOP = Z_LANTERN + P["lantern_h"]
Z_DOME = Z_LANTERN_TOP + 0.75
Z_FINIAL = Z_DOME + P["dome_h"]
Z_TOP = Z_FINIAL + P["spire_h"]

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 1.0
bpy.context.scene.unit_settings.length_unit = 'METERS'

# ============================================================
# 材质参数：基础色、金属度、粗糙度、自发光颜色、自发光强度。
# 色值为 Blender 线性 RGB。
# ============================================================

PALETTE = {
    "core": (
        (0.009, 0.017, 0.038), 0.36, 0.34,
        (0.003, 0.008, 0.021), 0.30
    ),
    "spandrel": (
        (0.014, 0.029, 0.060), 0.48, 0.28,
        (0.004, 0.012, 0.032), 0.30
    ),
    "black_steel": (
        (0.021, 0.030, 0.045), 0.73, 0.30,
        None, 0.0
    ),
    "blue_steel": (
        (0.045, 0.081, 0.125), 0.69, 0.26,
        (0.009, 0.024, 0.052), 0.24
    ),
    "silver": (
        (0.19, 0.25, 0.30), 0.76, 0.26,
        None, 0.0
    ),
    "granite": (
        (0.047, 0.058, 0.078), 0.25, 0.39,
        None, 0.0
    ),
    "glass_0": (
        (0.009, 0.021, 0.052), 0.48, 0.19,
        (0.004, 0.012, 0.035), 0.42
    ),
    "glass_1": (
        (0.013, 0.034, 0.078), 0.49, 0.20,
        (0.005, 0.020, 0.054), 0.40
    ),
    "glass_2": (
        (0.019, 0.052, 0.111), 0.48, 0.20,
        (0.008, 0.033, 0.083), 0.40
    ),
    "glass_3": (
        (0.029, 0.080, 0.153), 0.50, 0.22,
        (0.012, 0.055, 0.125), 0.48
    ),
    "glass_4": (
        (0.038, 0.122, 0.221), 0.44, 0.23,
        (0.018, 0.090, 0.185), 0.52
    ),
    "corner_glass": (
        (0.018, 0.048, 0.094), 0.57, 0.18,
        (0.006, 0.030, 0.075), 0.45
    ),
    "window_off": (
        (0.015, 0.033, 0.064), 0.35, 0.23,
        (0.008, 0.022, 0.044), 0.46
    ),
    "window_dim": (
        (0.085, 0.150, 0.235), 0.25, 0.25,
        (0.105, 0.245, 0.450), 0.72
    ),
    "window_ice": (
        (0.34, 0.51, 0.68), 0.14, 0.25,
        (0.43, 0.72, 1.00), 2.10
    ),
    "window_white": (
        (0.50, 0.61, 0.72), 0.10, 0.25,
        (0.76, 0.89, 1.00), 2.65
    ),
    "window_blue": (
        (0.16, 0.33, 0.53), 0.20, 0.23,
        (0.20, 0.48, 0.91), 1.55
    ),
    "window_warm": (
        (0.60, 0.46, 0.28), 0.10, 0.29,
        (1.00, 0.70, 0.39), 1.95
    ),
    "blue_line": (
        (0.055, 0.18, 0.33), 0.34, 0.22,
        (0.045, 0.24, 0.57), 1.12
    ),
    "lobby_glass": (
        (0.028, 0.076, 0.118), 0.38, 0.18,
        (0.022, 0.105, 0.166), 0.64
    ),
    "lobby_light": (
        (0.42, 0.37, 0.26), 0.15, 0.32,
        (1.00, 0.74, 0.45), 1.55
    ),
    "bronze": (
        (0.30, 0.155, 0.052), 0.74, 0.30,
        (0.13, 0.054, 0.011), 0.34
    ),
    "gold": (
        (0.62, 0.365, 0.115), 0.75, 0.23,
        (0.28, 0.119, 0.021), 0.56
    ),
    "gold_light": (
        (0.83, 0.575, 0.225), 0.49, 0.24,
        (1.00, 0.57, 0.155), 1.72
    ),
    "gold_white": (
        (0.87, 0.74, 0.46), 0.33, 0.25,
        (1.00, 0.79, 0.42), 2.05
    ),
    "teal_frame": (
        (0.018, 0.096, 0.108), 0.60, 0.23,
        (0.008, 0.072, 0.085), 0.43
    ),
    "teal_dark": (
        (0.018, 0.155, 0.185), 0.34, 0.21,
        (0.012, 0.29, 0.35), 0.84
    ),
    "teal": (
        (0.042, 0.35, 0.40), 0.24, 0.22,
        (0.018, 0.66, 0.75), 1.62
    ),
    "aqua": (
        (0.105, 0.53, 0.57), 0.20, 0.21,
        (0.070, 0.87, 0.95), 2.18
    ),
    "opal": (
        (0.33, 0.69, 0.68), 0.13, 0.24,
        (0.30, 1.00, 0.96), 2.35
    ),
    "roof_shadow": (
        (0.135, 0.102, 0.057), 0.67, 0.30,
        (0.18, 0.093, 0.022), 0.56
    ),
    "roof_gold": (
        (0.43, 0.285, 0.115), 0.65, 0.27,
        (0.56, 0.30, 0.075), 0.76
    ),
    "roof_pale": (
        (0.62, 0.47, 0.245), 0.55, 0.25,
        (0.78, 0.50, 0.20), 0.85
    ),
    "beacon": (
        (0.86, 0.83, 0.63), 0.16, 0.21,
        (1.00, 0.91, 0.65), 4.50
    ),
}

M = {
    key: mat(
        "TC_" + key,
        color=values[0],
        metallic=values[1],
        roughness=values[2],
        emit=values[3],
        emit_strength=values[4],
    )
    for key, values in PALETTE.items()
}

# ============================================================
# 批量网格构造器。
# 复用 harness.box() 生成的立方体模板，批量写入立面构件，
# 避免数千次 bpy.ops 调用。曲面和玻璃分格直接生成网格。
# ============================================================

_box_template = box(
    "__UnitBoxTemplate",
    size=(1.0, 1.0, 1.0),
    loc=(0.0, 0.0, 0.0)
)
_BOX_VERTS = [tuple(v.co) for v in _box_template.data.vertices]
_BOX_FACES = [tuple(f.vertices) for f in _box_template.data.polygons]
_template_mesh = _box_template.data
bpy.data.objects.remove(_box_template, do_unlink=True)
bpy.data.meshes.remove(_template_mesh)


class Acc:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.face_mats = []
        self.materials = []
        self.mat_ids = {}

    def material_index(self, material):
        key = material.name
        if key not in self.mat_ids:
            self.mat_ids[key] = len(self.materials)
            self.materials.append(material)
        return self.mat_ids[key]

    def add(self, verts, faces, material):
        base = len(self.verts)
        self.verts.extend(tuple(v) for v in verts)
        mi = self.material_index(material)

        for face in faces:
            self.faces.append(tuple(base + i for i in face))
            self.face_mats.append(mi)

    def quad(self, a, b, c, d, material):
        self.add((a, b, c, d), ((0, 1, 2, 3),), material)

    def block(self, center, size, material, angle=0.0):
        cx, cy, cz = center
        sx, sy, sz = size

        if min(sx, sy, sz) <= 0.00001:
            return

        co, si = cos(angle), sin(angle)
        verts = []

        for x, y, z in _BOX_VERTS:
            x *= sx
            y *= sy
            verts.append((
                cx + x * co - y * si,
                cy + x * si + y * co,
                cz + z * sz,
            ))

        self.add(verts, _BOX_FACES, material)

    def loft(self, rings, material, caps=False):
        if len(rings) < 2:
            return

        n = len(rings[0])
        verts = []
        faces = []

        for ring in rings:
            verts.extend(ring)

        for j in range(len(rings) - 1):
            for i in range(n):
                k = (i + 1) % n
                faces.append((
                    j * n + i,
                    j * n + k,
                    (j + 1) * n + k,
                    (j + 1) * n + i,
                ))

        if caps:
            faces.append(tuple(reversed(range(n))))
            off = (len(rings) - 1) * n
            faces.append(tuple(off + i for i in range(n)))

        self.add(verts, faces, material)

    def wire(self, points, radius, material, sides=6, caps=True):
        pts = [Vector(p) for p in points]

        if len(pts) < 2:
            return

        clean = [pts[0]]
        for pt in pts[1:]:
            if (pt - clean[-1]).length > 0.00001:
                clean.append(pt)

        pts = clean
        if len(pts) < 2:
            return

        rings = []
        previous_u = None

        for j, p in enumerate(pts):
            if j == 0:
                tangent = pts[1] - p
            elif j == len(pts) - 1:
                tangent = p - pts[j - 1]
            else:
                tangent = pts[j + 1] - pts[j - 1]

            tangent.normalize()

            if previous_u is None:
                ref = Vector((0, 0, 1))
                if abs(tangent.dot(ref)) > 0.92:
                    ref = Vector((1, 0, 0))
                u = tangent.cross(ref).normalized()
            else:
                u = previous_u - tangent * previous_u.dot(tangent)
                if u.length < 0.00001:
                    u = tangent.orthogonal()
                u.normalize()

            v = tangent.cross(u).normalized()
            previous_u = u

            ring = []
            for k in range(sides):
                t = 2.0 * pi * k / sides
                q = p + radius * (cos(t) * u + sin(t) * v)
                ring.append(tuple(q))
            rings.append(ring)

        self.loft(rings, material, caps=caps)

    def finish(self):
        if not self.faces:
            return None

        me = bpy.data.meshes.new(self.name + "_Mesh")
        me.from_pydata(self.verts, [], self.faces)

        for material in self.materials:
            me.materials.append(material)

        me.polygons.foreach_set("material_index", self.face_mats)
        me.update()

        obj = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(obj)

        self.verts.clear()
        self.faces.clear()
        self.face_mats.clear()

        return obj


# ============================================================
# 平面轮廓与立面坐标系。
# ============================================================

def expanded(spec, offset):
    w, d, c = spec
    return (
        w + 2.0 * offset,
        d + 2.0 * offset,
        max(0.20, c + (2.0 - sqrt(2.0)) * offset),
    )


def outline(spec, z=0.0):
    w, d, c = spec
    x = w * 0.5
    y = d * 0.5

    return [
        (-x + c, -y, z),
        ( x - c, -y, z),
        ( x, -y + c, z),
        ( x,  y - c, z),
        ( x - c, y, z),
        (-x + c, y, z),
        (-x, y - c, z),
        (-x, -y + c, z),
    ]


def prism(acc, spec, z0, z1, material, offset=0.0):
    s = expanded(spec, offset)
    acc.loft(
        [outline(s, z0), outline(s, z1)],
        material,
        caps=True,
    )


def shaped_prism(acc, spec, profile, material):
    rings = [
        outline(expanded(spec, offset), z)
        for z, offset in profile
    ]
    acc.loft(rings, material, caps=True)


class Facade:
    def __init__(self, a, b, index):
        self.index = index
        self.corner = index % 2 == 1
        self.front_back = index in (0, 4)

        self.cx = (a[0] + b[0]) * 0.5
        self.cy = (a[1] + b[1]) * 0.5

        dx = b[0] - a[0]
        dy = b[1] - a[1]

        self.length = sqrt(dx * dx + dy * dy)
        self.ux = dx / self.length
        self.uy = dy / self.length
        self.nx = self.uy
        self.ny = -self.ux

        self.angle = math.atan2(self.uy, self.ux)

    def point(self, u, out, z):
        return (
            self.cx + self.ux * u + self.nx * out,
            self.cy + self.uy * u + self.ny * out,
            z,
        )

    def block(self, acc, u, out, z, width, depth, height, material):
        acc.block(
            self.point(u, out, z),
            (width, depth, height),
            material,
            self.angle,
        )

    def panel(self, acc, u0, u1, z0, z1, out, material):
        if u1 <= u0 or z1 <= z0:
            return
        acc.quad(
            self.point(u0, out, z0),
            self.point(u1, out, z0),
            self.point(u1, out, z1),
            self.point(u0, out, z1),
            material,
        )


def facades(spec):
    pts = outline(spec)
    return [
        Facade(pts[i], pts[(i + 1) % len(pts)], i)
        for i in range(len(pts))
    ]


def radial(radius, angle, z):
    return (radius * cos(angle), radius * sin(angle), z)


def circle_ring(radius, z, segments, phase=0.0):
    return [
        radial(radius, phase + 2.0 * pi * i / segments, z)
        for i in range(segments)
    ]


def round_band(acc, r0, r1, z0, z1, material, segments=48):
    acc.loft(
        [
            circle_ring(r0, z0, segments),
            circle_ring(r1, z1, segments),
        ],
        material,
        caps=True,
    )


# ============================================================
# 01. 底座、首层玻璃门厅和入口雨篷。
# ============================================================

base = Acc("01_Plinth_and_Lobby")
entrance = Acc("02_Entrance_and_Canopies")

shaped_prism(
    base, SHAFT,
    [
        (0.00, 0.42),
        (0.22, 0.42),
        (0.38, 0.26),
        (0.56, 0.26),
    ],
    M["granite"],
)

prism(base, SHAFT, 0.56, 0.76, M["silver"], 0.13)

LOBBY_SPEC = expanded(SHAFT, -0.48)
prism(base, LOBBY_SPEC, 0.75, Z_LOBBY - 0.30, M["core"])

for f in facades(LOBBY_SPEC):
    length = f.length

    if f.corner:
        f.panel(
            base, -length / 2 + 0.04, length / 2 - 0.04,
            0.85, Z_LOBBY - 0.50, 0.05,
            M["corner_glass"],
        )

        f.block(
            base, 0, 0.095, 4.35,
            0.15, 0.15, 7.12, M["silver"],
        )
        continue

    bays = P["front_bays"] if f.front_back else P["side_bays"]
    pitch = length / bays

    for i in range(bays):
        u = -length * 0.5 + (i + 0.5) * pitch

        for j in range(3):
            u0 = u - pitch * 0.5 + j * pitch / 3.0
            u1 = u0 + pitch / 3.0

            f.panel(
                base, u0 + 0.055, u1 - 0.055,
                0.89, 4.97, 0.046,
                M["lobby_glass"] if (i + j) % 4 else M["glass_3"],
            )

            f.panel(
                base, u0 + 0.055, u1 - 0.055,
                5.14, Z_LOBBY - 0.60, 0.046,
                M["glass_2"] if (i + j) % 3 else M["glass_3"],
            )

            if j > 0:
                f.block(
                    base, u0, 0.095, 4.40,
                    0.085, 0.13, 7.10, M["blue_steel"],
                )

        if i % 2 == 0:
            f.panel(
                base, u - pitch * 0.39, u + pitch * 0.39,
                6.98, 7.21, 0.061,
                M["lobby_light"],
            )

    for i in range(bays + 1):
        u = -length * 0.5 + i * pitch
        width = 0.62 if i in (0, bays) else 0.33

        f.block(
            base, u, 0.235, 4.42,
            width, 0.51, 7.34, M["granite"],
        )
        f.block(
            base, u, 0.505, 4.43,
            0.085, 0.045, 7.28, M["silver"],
        )

    f.block(
        base, 0.0, 0.13, 5.055,
        length, 0.22, 0.15, M["blue_steel"],
    )

    if f.front_back:
        canopy_w = pitch * 2.77
        canopy_depth = 2.95

        f.block(
            entrance, 0.0, 1.33, 5.18,
            canopy_w, canopy_depth, 0.37, M["black_steel"],
        )
        f.block(
            entrance, 0.0, 1.33, 5.39,
            canopy_w + 0.16, canopy_depth + 0.10,
            0.10, M["silver"],
        )
        f.block(
            entrance, 0.0, 2.835, 5.16,
            canopy_w - 0.12, 0.075, 0.14, M["gold_light"],
        )

        for i in range(5):
            u = (i - 2) * canopy_w / 5.5
            f.block(
                entrance, u, 1.35, 4.975,
                0.15, 2.52, 0.055, M["lobby_light"],
            )

        door_width = 2.05
        for i in range(4):
            u = (i - 1.5) * door_width
            f.panel(
                entrance, u - door_width * 0.46,
                u + door_width * 0.46,
                0.77, 4.56, 0.16,
                M["glass_4"],
            )
            f.block(
                entrance, u, 0.21, 4.55,
                door_width - 0.06, 0.16, 0.12,
                M["silver"],
            )
            f.block(
                entrance, u + 0.76, 0.275, 2.50,
                0.055, 0.09, 1.27, M["gold"],
            )

        for i in range(5):
            u = (i - 2.0) * door_width
            f.block(
                entrance, u, 0.20, 2.69,
                0.12, 0.19, 3.90, M["silver"],
            )

        for sign in (-1, 1):
            u = sign * (canopy_w / 2.0 - 0.52)
            f.block(
                entrance, u, 2.20, 2.88,
                0.26, 0.26, 4.25, M["bronze"],
            )
            f.block(
                entrance, u, 2.34, 2.88,
                0.055, 0.035, 4.18, M["gold_light"],
            )

shaped_prism(
    base, SHAFT,
    [
        (Z_LOBBY - 0.56, -0.28),
        (Z_LOBBY - 0.32, 0.24),
        (Z_LOBBY - 0.10, 0.24),
        (Z_LOBBY, 0.08),
    ],
    M["blue_steel"],
)

prism(
    base, SHAFT,
    Z_LOBBY - 0.33, Z_LOBBY - 0.255,
    M["blue_line"], 0.265,
)

base.finish()
entrance.finish()

# ============================================================
# 02. 深蓝黑色玻璃主体。
# 大面积低亮度幕墙、双层节奏的冷白点窗、局部蓝色反射。
# ============================================================

structure = Acc("03_Main_Shaft_and_Spandrels")
glazing = Acc("04_Main_Curtain_Wall_Glass")
mullions = Acc("05_Main_Mullions_and_Corner_Fins")
offices = Acc("06_Office_Window_Lights")

prism(structure, SHAFT, Z_LOBBY, Z_SHAFT, M["core"])

for floor in range(P["floors"]):
    z = Z_LOBBY + floor * P["floor_h"]

    prism(
        structure, SHAFT,
        z + 0.025, z + 0.315,
        M["spandrel"], 0.026,
    )

    prism(
        structure, SHAFT,
        z + 0.315,
        z + 0.315 + P["floor_sill"],
        M["blue_steel"], 0.085,
    )

    if floor in (0, 7, 15, P["floors"] - 1):
        prism(
            structure, SHAFT,
            z + 0.045, z + 0.105,
            M["black_steel"], 0.125,
        )


def reflection_material(face_index, bay_f, floor, sub):
    # 远景中玻璃幕墙反射的蓝色纵向光斑。
    h = floor / max(1.0, P["floors"] - 1)

    centers = {
        0: (0.69, 0.19),
        2: (0.27, 0.82),
        4: (0.39, 0.76),
        6: (0.65, 0.23),
    }

    main, secondary = centers.get(face_index, (0.5, 0.2))
    main += 0.036 * sin(h * 5.8 + face_index)

    width = 0.066 + 0.055 * (1.0 - h)
    reflection = exp(-((bay_f - main) / width) ** 2)
    reflection *= 2.85 * (1.0 - h) ** 1.15

    reflection += (
        exp(-((bay_f - secondary) / 0.060) ** 2)
        * (0.45 + 0.55 * (1.0 - h))
    )

    reflection += 0.18 * sin(
        bay_f * 18.0 + h * 3.2 + face_index * 1.35
    )

    reflection += RNG.uniform(-0.23, 0.26)
    reflection += (0.04, 0.18, -0.05)[sub]

    shade = max(0, min(4, int(0.62 + reflection)))
    return M["glass_" + str(shade)]


def office_material(floor, bay, side):
    # 主要发光窗集中在间隔一层的水平行中。
    row_from_top = P["floors"] - 1 - floor
    regular_row = row_from_top % 2 == 0

    probability = (
        P["window_lit_even"]
        if regular_row else P["window_lit_odd"]
    )

    if floor < 5:
        probability *= 0.82

    if side in (2, 6):
        probability *= 0.85

    if floor in (3, 10, 17):
        probability *= 0.70

    random_value = RNG.random()

    if random_value > probability:
        if RNG.random() < 0.16:
            return M["window_dim"]
        return M["window_off"]

    brightness = RNG.random()

    if brightness < 0.055:
        return M["window_warm"]
    if brightness < 0.245:
        return M["window_blue"]
    if brightness < 0.675:
        return M["window_ice"]
    if brightness < 0.93:
        return M["window_white"]
    return M["window_dim"]


for f in facades(SHAFT):
    length = f.length

    if f.corner:
        # 深色切角和略突出的金属竖框。
        for floor in range(P["floors"]):
            z = Z_LOBBY + floor * P["floor_h"]

            f.panel(
                glazing,
                -length * 0.5 + 0.065,
                length * 0.5 - 0.065,
                z + 0.44,
                z + P["floor_h"] - 0.48,
                0.054,
                M["corner_glass"] if floor % 4 else M["glass_2"],
            )

        for sign in (-1, 1):
            f.block(
                mullions,
                sign * (length * 0.5 - 0.085),
                0.13,
                (Z_LOBBY + Z_SHAFT) * 0.5,
                0.17, 0.24, Z_SHAFT - Z_LOBBY,
                M["blue_steel"],
            )

        f.block(
            mullions, 0.0, 0.086,
            (Z_LOBBY + Z_SHAFT) * 0.5,
            0.075, 0.12, Z_SHAFT - Z_LOBBY - 0.10,
            M["black_steel"],
        )

        for floor in range(1, P["floors"], 3):
            z = Z_LOBBY + floor * P["floor_h"]
            f.panel(
                offices, -0.29, 0.29,
                z + 1.08, z + 2.27, 0.075,
                M["window_dim"],
            )
        continue

    count = P["front_bays"] if f.front_back else P["side_bays"]
    pitch = length / count
    center_z = 0.5 * (Z_LOBBY + Z_SHAFT)

    # 主分格竖梃。
    for i in range(count + 1):
        u = -length * 0.5 + i * pitch
        edge = i in (0, count)

        f.block(
            mullions, u, 0.111, center_z,
            0.255 if edge else P["vertical_mullion"],
            0.26 if edge else 0.155,
            Z_SHAFT - Z_LOBBY - 0.06,
            M["blue_steel"] if edge or i % 2 == 0 else M["black_steel"],
        )

        if edge:
            f.block(
                mullions, u, 0.252, center_z,
                0.065, 0.050, Z_SHAFT - Z_LOBBY - 0.12,
                M["silver"],
            )

    for i in range(count):
        left = -length * 0.5 + i * pitch
        u = left + pitch * 0.5

        # 每个开间由三块玻璃构成，中间玻璃为室内亮窗所在位置。
        pane_edges = (0.0, 0.285, 0.715, 1.0)

        for k in (1, 2):
            s = left + pane_edges[k] * pitch
            f.block(
                mullions, s, 0.073, center_z,
                0.053, 0.078, Z_SHAFT - Z_LOBBY - 0.14,
                M["black_steel"],
            )

        for floor in range(P["floors"]):
            z = Z_LOBBY + floor * P["floor_h"]

            for sub in range(3):
                x0 = left + pitch * pane_edges[sub] + 0.040
                x1 = left + pitch * pane_edges[sub + 1] - 0.040

                bay_fraction = (
                    i + (pane_edges[sub] + pane_edges[sub + 1]) * 0.5
                ) / count

                gm = reflection_material(
                    f.index, bay_fraction, floor, sub
                )

                f.panel(
                    glazing, x0, x1,
                    z + 0.445,
                    z + P["floor_h"] - 0.49,
                    P["glass_offset"],
                    gm,
                )

            # 深色上横梁。
            f.panel(
                glazing,
                left + 0.080, left + pitch - 0.080,
                z + P["floor_h"] - 0.46,
                z + P["floor_h"] - 0.075,
                0.037, M["spandrel"],
            )

            light_mat = office_material(floor, i, f.index)
            window_w = pitch * P["window_width_ratio"]
            window_h = P["window_h"]
            wz = z + 1.22

            # 小型内嵌窗框和室内灯光。
            f.panel(
                offices,
                u - window_w * 0.5 - 0.095,
                u + window_w * 0.5 + 0.095,
                wz - 0.085, wz + window_h + 0.085,
                0.066, M["black_steel"],
            )

            f.panel(
                offices,
                u - window_w * 0.5, u + window_w * 0.5,
                wz, wz + window_h,
                0.078, light_mat,
            )

            if light_mat not in (M["window_off"], M["window_dim"]):
                # 窄小窗顶遮挡，形成不同房间的亮度层次。
                if RNG.random() < 0.37:
                    f.panel(
                        offices,
                        u - window_w * 0.5,
                        u + window_w * 0.5,
                        wz + window_h * 0.78,
                        wz + window_h,
                        0.088, M["window_dim"],
                    )

                if RNG.random() < 0.26:
                    f.panel(
                        offices,
                        u - 0.035, u + 0.035,
                        wz, wz + window_h,
                        0.095, M["blue_steel"],
                    )

            # 下部玻璃局部反射窄光线。
            if (
                floor < 10
                and i in (count - 3, count - 2)
                and RNG.random() < 0.46
            ):
                ru = left + pitch * 0.19
                f.panel(
                    glazing,
                    ru - 0.06, ru + 0.06,
                    z + 0.58, z + 3.28,
                    0.059, M["blue_line"],
                )

# 主体顶部水平收口。
shaped_prism(
    structure, SHAFT,
    [
        (Z_SHAFT - 0.74, 0.025),
        (Z_SHAFT - 0.50, 0.22),
        (Z_SHAFT - 0.25, 0.22),
        (Z_SHAFT - 0.08, 0.08),
        (Z_SHAFT + 0.12, 0.08),
    ],
    M["black_steel"],
)

prism(
    structure, SHAFT,
    Z_SHAFT - 0.50, Z_SHAFT - 0.40,
    M["blue_steel"], 0.255,
)

structure.finish()
glazing.finish()
mullions.finish()
offices.finish()

# ============================================================
# 03. 第一级退台与金色竖向装饰机房层。
# ============================================================

shoulder = Acc("07_Setback_Shoulder")
shoulder_detail = Acc("08_Shoulder_Gilded_Fins")

prism(
    shoulder, expanded(SHAFT, -0.33),
    Z_SHAFT + 0.12, Z_SHAFT + 0.32,
    M["granite"],
)

prism(
    shoulder, SHOULDER,
    Z_SHAFT + 0.30, Z_SHOULDER,
    M["core"],
)

shaped_prism(
    shoulder, SHOULDER,
    [
        (Z_SHAFT + 0.31, 0.55),
        (Z_SHAFT + 0.54, 0.55),
        (Z_SHAFT + 0.78, 0.18),
    ],
    M["blue_steel"],
)

for f in facades(SHOULDER):
    length = f.length
    low = Z_SHAFT + 0.95
    high = Z_SHOULDER - 0.83
    h = high - low
    mid = 0.5 * (low + high)

    if f.corner:
        f.panel(
            shoulder_detail,
            -length / 2 + 0.08, length / 2 - 0.08,
            low, high, 0.055, M["glass_2"],
        )

        for s in (-1, 1):
            f.block(
                shoulder_detail,
                s * (length * 0.5 - 0.14), 0.13, mid,
                0.20, 0.28, h + 0.40, M["blue_steel"],
            )
        continue

    count = 7 if f.front_back else 6
    pitch = length / count

    for i in range(count):
        x = -length / 2 + (i + 0.5) * pitch

        f.panel(
            shoulder_detail,
            x - pitch * 0.46, x + pitch * 0.46,
            low, high, 0.060,
            M["glass_1"] if i % 2 else M["glass_2"],
        )

        # 暗色竖向格栅。
        for k in (-1, 1):
            f.block(
                shoulder_detail,
                x + k * pitch * 0.33, 0.13, mid,
                0.14, 0.23, h, M["black_steel"],
            )

        # 照片中退台下方的一排竖向暖白灯槽。
        light_h = h * (0.77 if i not in (0, count - 1) else 0.64)

        f.block(
            shoulder_detail,
            x, 0.115, mid,
            0.68, 0.19, light_h + 0.32,
            M["bronze"],
        )

        f.block(
            shoulder_detail,
            x, 0.229, mid,
            0.315, 0.055, light_h,
            M["gold_white"] if i % 3 else M["gold_light"],
        )

        f.block(
            shoulder_detail,
            x, 0.257, mid - light_h * 0.33,
            0.52, 0.065, 0.11,
            M["gold"],
        )

    for i in range(count + 1):
        x = -length / 2 + i * pitch
        f.block(
            shoulder_detail,
            x, 0.15, mid,
            0.24, 0.31, h + 0.36,
            M["blue_steel"],
        )

# 四角略高的退台端柱。
for sx in (-1, 1):
    for sy in (-1, 1):
        x = sx * (SHOULDER[0] / 2 - 2.57)
        y = sy * (SHOULDER[1] / 2 - 2.57)

        shoulder.block(
            (x, y, Z_SHAFT + 4.39),
            (2.26, 2.26, 8.14),
            M["spandrel"],
        )
        shoulder.block(
            (x, y, Z_SHOULDER + 0.12),
            (2.40, 2.40, 0.21),
            M["blue_steel"],
        )

shaped_prism(
    shoulder, SHOULDER,
    [
        (Z_SHOULDER - 0.72, 0.02),
        (Z_SHOULDER - 0.45, 0.34),
        (Z_SHOULDER - 0.18, 0.34),
        (Z_SHOULDER, 0.06),
    ],
    M["black_steel"],
)

prism(
    shoulder, SHOULDER,
    Z_SHOULDER - 0.42, Z_SHOULDER - 0.32,
    M["silver"], 0.365,
)

prism(
    shoulder, expanded(SHOULDER, -0.36),
    Z_SHOULDER, Z_SHOULDER + 0.20,
    M["granite"],
)

shoulder.finish()
shoulder_detail.finish()

# ============================================================
# 04. 第二级退台：较窄的中央玻璃冠楼。
# 横向灯窗带与主体的小点窗形成对比。
# ============================================================

neck = Acc("09_Upper_Glass_Pavilion")
neck_windows = Acc("10_Upper_Pavilion_Window_Bands")

prism(
    neck, NECK,
    Z_SHOULDER + 0.16, Z_NECK,
    M["core"],
)

shaped_prism(
    neck, NECK,
    [
        (Z_SHOULDER + 0.17, 0.58),
        (Z_SHOULDER + 0.48, 0.58),
        (Z_SHOULDER + 0.80, 0.12),
    ],
    M["blue_steel"],
)

for j in range(P["neck_floors"]):
    z = Z_SHOULDER + j * P["neck_floor_h"]

    prism(
        neck, NECK,
        z + 0.55, z + 0.87,
        M["spandrel"], 0.105,
    )

    prism(
        neck, NECK,
        z + 0.81, z + 0.92,
        M["silver"], 0.145,
    )

    prism(
        neck, NECK,
        z + 3.52, z + 3.81,
        M["black_steel"], 0.105,
    )

for f in facades(NECK):
    length = f.length

    if f.corner:
        count = 2
    else:
        count = 8 if f.front_back else 7

    pitch = length / count

    for i in range(count):
        x = -length * 0.5 + (i + 0.5) * pitch

        for j in range(P["neck_floors"]):
            z = Z_SHOULDER + j * P["neck_floor_h"]

            f.panel(
                neck_windows,
                x - pitch * 0.475, x + pitch * 0.475,
                z + 0.98, z + 3.48, 0.053,
                M["glass_2"] if (i + j) % 3 else M["glass_3"],
            )

            chance = (0.42, 0.84, 0.70, 0.88)[j]

            if f.corner:
                chance *= 0.61

            value = RNG.random()

            if value < chance:
                chosen = RNG.choices(
                    [
                        M["window_ice"],
                        M["window_white"],
                        M["window_blue"],
                        M["window_dim"],
                    ],
                    weights=(40, 22, 25, 13),
                    k=1,
                )[0]
            else:
                chosen = M["window_off"]

            f.panel(
                neck_windows,
                x - pitch * 0.39, x + pitch * 0.39,
                z + 1.43, z + 2.52,
                0.071, chosen,
            )

            if j in (1, 3):
                f.panel(
                    neck_windows,
                    x - pitch * 0.465, x + pitch * 0.465,
                    z + 3.03, z + 3.16,
                    0.077,
                    M["blue_line"] if i % 4 else M["window_dim"],
                )

    for i in range(count + 1):
        x = -length * 0.5 + i * pitch
        edge = i in (0, count)

        f.block(
            neck,
            x, 0.112,
            0.5 * (Z_SHOULDER + Z_NECK),
            0.215 if edge else 0.088,
            0.21 if edge else 0.115,
            Z_NECK - Z_SHOULDER - 0.35,
            M["blue_steel"] if edge else M["black_steel"],
        )

shaped_prism(
    neck, NECK,
    [
        (Z_NECK - 0.65, 0.07),
        (Z_NECK - 0.32, 0.43),
        (Z_NECK - 0.06, 0.43),
        (Z_NECK + 0.12, 0.20),
    ],
    M["black_steel"],
)

prism(
    neck, NECK,
    Z_NECK - 0.30, Z_NECK - 0.19,
    M["gold"], 0.455,
)

# 冠部由矩形退台过渡到切角底座。
CROWN_PEDESTAL = (
    NECK[0] - 1.30,
    NECK[1] - 0.48,
    4.28,
)

shaped_prism(
    neck, CROWN_PEDESTAL,
    [
        (Z_NECK + 0.10, 0.25),
        (Z_NECK + 0.40, 0.25),
        (Z_NECK + 0.95, -0.22),
        (Z_NECK + 1.12, -0.22),
    ],
    M["blue_steel"],
)

neck.finish()
neck_windows.finish()

# ============================================================
# 05. 青蓝色发光穹冠鼓座。
# 多层圆形檐口、青绿色弧窗、金属拱肋与细竖框。
# ============================================================

lantern = Acc("11_Turquoise_Lantern_Glass")
arches = Acc("12_Lantern_Arches_and_Gold_Tracery")
cornice = Acc("13_Crown_Cornices")

LR = P["lantern_radius"]
LN = P["lantern_bays"]
ARCH_N = P["arch_segments"]
RING_N = P["ring_segments"]

round_band(
    cornice,
    LR + 0.41, LR + 0.41,
    Z_NECK + 1.03, Z_NECK + 1.27,
    M["bronze"], RING_N,
)

round_band(
    cornice,
    LR + 0.57, LR + 0.57,
    Z_NECK + 1.27, Z_LANTERN - 0.08,
    M["gold"], RING_N,
)

round_band(
    cornice,
    LR + 0.55, LR + 0.25,
    Z_LANTERN - 0.08, Z_LANTERN + 0.20,
    M["teal_frame"], RING_N,
)

round_band(
    cornice,
    LR + 0.28, LR + 0.28,
    Z_LANTERN + 0.19, Z_LANTERN + 0.32,
    M["aqua"], RING_N,
)

# 内部实体避免冠座镂空漏光。
round_band(
    lantern, LR - 0.33, LR - 0.33,
    Z_LANTERN + 0.20, Z_LANTERN_TOP - 0.10,
    M["teal_dark"], RING_N,
)

arch_phase = -pi / 2.0 - pi / LN
arch_span = 2.0 * pi / LN
arch_bottom = Z_LANTERN + 0.41
arch_base = Z_LANTERN + 4.58
arch_rise = 1.47

for bay in range(LN):
    a0 = arch_phase + bay * arch_span

    arch_path = []

    for k in range(ARCH_N + 1):
        t = k / ARCH_N
        a = a0 + t * arch_span

        # 半椭圆小拱窗上缘。
        arc_height = arch_base + arch_rise * sqrt(
            max(0.0, 1.0 - (2.0 * t - 1.0) ** 2)
        )

        arch_path.append(radial(LR + 0.095, a, arc_height))

    for k in range(ARCH_N):
        t0 = k / ARCH_N
        t1 = (k + 1) / ARCH_N
        a = a0 + t0 * arch_span
        b = a0 + t1 * arch_span

        h0 = arch_base + arch_rise * sqrt(
            max(0.0, 1.0 - (2.0 * t0 - 1.0) ** 2)
        )
        h1 = arch_base + arch_rise * sqrt(
            max(0.0, 1.0 - (2.0 * t1 - 1.0) ** 2)
        )

        # 鼓座底部深青色渐层。
        z1 = Z_LANTERN + 1.27
        z2 = Z_LANTERN + 2.05

        lantern.quad(
            radial(LR, a, arch_bottom),
            radial(LR, b, arch_bottom),
            radial(LR, b, z1),
            radial(LR, a, z1),
            M["teal_dark"],
        )

        lantern.quad(
            radial(LR, a, z1),
            radial(LR, b, z1),
            radial(LR, b, z2),
            radial(LR, a, z2),
            M["teal"],
        )

        # 中心亮、边缘暗的青蓝色弧窗。
        if k in (0, ARCH_N - 1):
            glass_mat = M["teal"]
        elif k in (1, ARCH_N - 2):
            glass_mat = M["aqua"]
        else:
            glass_mat = M["opal"] if bay % 3 else M["aqua"]

        lantern.quad(
            radial(LR, a, z2),
            radial(LR, b, z2),
            radial(LR, b, h1),
            radial(LR, a, h0),
            glass_mat,
        )

        # 拱窗以上的暗青色金属填板。
        lantern.quad(
            radial(LR, a, h0),
            radial(LR, b, h1),
            radial(LR, b, Z_LANTERN_TOP - 0.27),
            radial(LR, a, Z_LANTERN_TOP - 0.27),
            M["teal_frame"],
        )

    arches.wire(
        arch_path, 0.088,
        M["gold"] if bay % 2 else M["gold_light"],
        sides=6,
    )

    # 每个开间的金色外柱和底部柱脚。
    arches.wire(
        [
            radial(LR + 0.075, a0, arch_bottom - 0.05),
            radial(LR + 0.075, a0, Z_LANTERN_TOP - 0.22),
        ],
        0.135, M["gold"], sides=8,
    )

    arches.wire(
        [
            radial(LR + 0.212, a0, arch_bottom + 0.28),
            radial(LR + 0.212, a0, arch_base - 0.05),
        ],
        0.040, M["gold_white"], sides=5,
    )

    # 窗内细分框。
    middle_angle = a0 + 0.5 * arch_span
    arches.wire(
        [
            radial(LR + 0.038, middle_angle, arch_bottom),
            radial(
                LR + 0.038, middle_angle,
                arch_base + arch_rise - 0.08
            ),
        ],
        0.042, M["teal_frame"], sides=5,
    )

    for z, width, height, material in (
        (arch_bottom + 0.16, 0.41, 0.28, M["bronze"]),
        (arch_base - 0.02, 0.37, 0.17, M["gold_light"]),
        (Z_LANTERN_TOP - 0.37, 0.44, 0.23, M["gold"]),
    ):
        arches.block(
            radial(LR + 0.08, a0, z),
            (0.27, width, height),
            material,
            a0,
        )

# 环绕灯带和窗框横梁。
for z, r, h, material in (
    (Z_LANTERN + 0.42, LR + 0.115, 0.15, M["bronze"]),
    (Z_LANTERN + 1.27, LR + 0.070, 0.080, M["teal_frame"]),
    (Z_LANTERN + 2.05, LR + 0.075, 0.095, M["teal_frame"]),
    (Z_LANTERN_TOP - 0.30, LR + 0.11, 0.20, M["gold"]),
    (Z_LANTERN_TOP - 0.11, LR + 0.25, 0.16, M["aqua"]),
):
    # 窄环使用无封盖侧面，避免无用内部圆盘。
    cornice.loft(
        [
            circle_ring(r, z - h * 0.5, RING_N),
            circle_ring(r, z + h * 0.5, RING_N),
        ],
        material,
        caps=False,
    )

# 外挑的金色檐口。
round_band(
    cornice,
    LR + 0.24, LR + 0.66,
    Z_LANTERN_TOP - 0.04, Z_LANTERN_TOP + 0.19,
    M["bronze"], RING_N,
)

round_band(
    cornice,
    LR + 0.69, LR + 0.69,
    Z_LANTERN_TOP + 0.19, Z_LANTERN_TOP + 0.36,
    M["gold_light"], RING_N,
)

round_band(
    cornice,
    LR + 0.68, LR + 0.41,
    Z_LANTERN_TOP + 0.36, Z_DOME,
    M["gold"], RING_N,
)

lantern.finish()
arches.finish()
cornice.finish()

# ============================================================
# 06. 浅金色弧形小穹顶。
# 弧面由经纬分段网格生成，16 道凸起金色经向肋条。
# ============================================================

dome = Acc("14_Segmented_Golden_Cupola")
ribs = Acc("15_Cupola_Ribs_and_Seams")

DR = P["dome_radius"]
DH = P["dome_h"]
DS = P["dome_segments"]
DN = P["dome_steps"]
NR = P["dome_ribs"]

DOME_END = pi * 0.5 - 0.113


def dome_profile(t):
    phi = DOME_END * t
    radius = DR * cos(phi)

    # 复合曲线：下部圆弧、上部略向中央尖塔收拢。
    f = 0.62 * sin(phi) + 0.38 * (1.0 - cos(phi))
    f_end = (
        0.62 * sin(DOME_END)
        + 0.38 * (1.0 - cos(DOME_END))
    )

    z = Z_DOME + DH * f / f_end
    return radius, z


def dome_point(t, a, lift=0.0):
    r, z = dome_profile(t)
    phi = DOME_END * t

    return radial(
        r + lift * cos(phi),
        a,
        z + lift * sin(phi),
    )


for j in range(DN):
    t0 = j / DN
    t1 = (j + 1) / DN

    for i in range(DS):
        a = -pi / 2 + 2.0 * pi * i / DS
        b = -pi / 2 + 2.0 * pi * (i + 1) / DS
        sector = int(i * NR / DS)
        pos = i % (DS // NR)

        if j == 0:
            roof_mat = M["roof_shadow"]
        elif pos in (0, DS // NR - 1):
            roof_mat = M["roof_gold"]
        elif sector % 4 == 1:
            roof_mat = M["roof_gold"]
        else:
            roof_mat = M["roof_pale"]

        dome.quad(
            dome_point(t0, a),
            dome_point(t0, b),
            dome_point(t1, b),
            dome_point(t1, a),
            roof_mat,
        )

for i in range(NR):
    a = -pi * 0.5 + 2.0 * pi * i / NR

    path = [
        dome_point(j / DN, a, 0.105)
        for j in range(DN + 1)
    ]

    ribs.wire(
        path,
        0.132 if i % 4 == 0 else 0.097,
        M["gold_light"] if i % 2 == 0 else M["gold"],
        sides=6,
    )

    # 肋条在檐口上的装饰脚。
    ribs.block(
        radial(DR + 0.015, a, Z_DOME + 0.18),
        (0.34, 0.42, 0.48),
        M["gold"],
        a,
    )

# 薄环状接缝。
for t in (0.23, 0.49, 0.735):
    r0, z0 = dome_profile(t - 0.0045)
    r1, z1 = dome_profile(t + 0.0045)

    ribs.loft(
        [
            circle_ring(r0 + 0.035, z0 + 0.032, DS),
            circle_ring(r1 + 0.035, z1 + 0.032, DS),
        ],
        M["bronze"] if t < 0.70 else M["gold"],
        caps=False,
    )

cap_radius, cap_z = dome_profile(1.0)

round_band(
    dome,
    cap_radius + 0.045, cap_radius + 0.045,
    cap_z - 0.15, cap_z + 0.075,
    M["gold"], 24,
)

dome.finish()
ribs.finish()

# ============================================================
# 07. 顶部金色装饰构架、短尖杆与航标灯。
# 使用 harness 的 cyl / cone / tube / sphere，并分组 join。
# ============================================================

spire_base = []
spire_rods = []
spire_tip = []

ZF = Z_FINIAL
SH = P["spire_h"]

# 穹顶中央叠层柱座。
base_profiles = [
    (1.76, 1.76, -0.12, 0.22, "bronze"),
    (1.81, 1.81,  0.22, 0.38, "gold_light"),
    (1.62, 1.42,  0.38, 0.98, "gold"),
    (1.43, 1.43,  0.98, 1.18, "bronze"),
    (1.48, 1.48,  1.18, 1.34, "gold_white"),
    (1.23, 1.03,  1.34, 2.04, "gold"),
]

for index, (r0, r1, z0, z1, mk) in enumerate(base_profiles):
    h = z1 - z0
    loc = (0.0, 0.0, ZF + (z0 + z1) * 0.5)

    if abs(r1 - r0) < 0.0001:
        obj = cyl(
            "Finial_Base_%02d" % index,
            r=r0, height=h, loc=loc,
            material=M[mk], verts=24,
        )
    else:
        obj = cone(
            "Finial_Base_%02d" % index,
            r1=r0, r2=r1, height=h, loc=loc,
            material=M[mk], verts=24,
        )
    spire_base.append(obj)

# 中央暗金属芯柱。
spire_base.append(
    cone(
        "Finial_Central_Core",
        r1=0.51, r2=0.31, height=6.20,
        loc=(0, 0, ZF + 5.05),
        material=M["bronze"], verts=16,
    )
)

# 四向开放式金色塔架。
frame_count = 4
frame_phase = pi / 4.0
frame_bottom = ZF + 1.26
frame_top = ZF + 7.75

for i in range(frame_count):
    a = frame_phase + i * 2.0 * pi / frame_count
    b = frame_phase + (i + 1) * 2.0 * pi / frame_count

    p0 = radial(1.18, a, frame_bottom)
    p1 = radial(0.69, a, frame_top)

    spire_rods.append(
        tube(
            "Gilded_Frame_Upright",
            p0, p1, r=0.117,
            material=M["gold_light"],
            verts=P["rod_segments"],
        )
    )

    # 细分斜撑。
    for j in range(2):
        t0 = j / 2.0
        t1 = (j + 1) / 2.0

        r0 = 1.18 + (0.69 - 1.18) * t0
        r1 = 1.18 + (0.69 - 1.18) * t1
        z0 = frame_bottom + (frame_top - frame_bottom) * t0
        z1 = frame_bottom + (frame_top - frame_bottom) * t1

        spire_rods.append(
            tube(
                "Finial_Diagonal",
                radial(r0, a, z0 + 0.13),
                radial(r1, b, z1 - 0.13),
                r=0.057, material=M["gold"], verts=6,
            )
        )

    spire_rods.append(
        tube(
            "Finial_Upper_Strut",
            radial(0.69, a, frame_top),
            radial(0.25, a, ZF + 9.24),
            r=0.080, material=M["gold_light"], verts=6,
        )
    )

    # 外围四枚短金色小尖柱，增强顶部辨识度。
    spire_rods.append(
        cone(
            "Finial_Satellite_Pinnacle",
            r1=0.125, r2=0.018, height=1.82,
            loc=radial(0.80, a, ZF + 8.52),
            material=M["gold"], verts=8,
        )
    )

# 塔架分层横向金属箍。
for index, (offset, radius, height, mk) in enumerate((
    (1.84, 1.25, 0.17, "gold"),
    (4.51, 1.05, 0.15, "gold_light"),
    (7.64, 0.91, 0.19, "gold"),
    (7.86, 0.84, 0.12, "gold_white"),
    (9.10, 0.50, 0.24, "gold"),
)):
    spire_base.append(
        cyl(
            "Finial_Collar_%02d" % index,
            r=radius, height=height,
            loc=(0, 0, ZF + offset),
            material=M[mk], verts=16,
        )
    )

# 顶端分段短尖杆。
mast_profile = [
    (0.35, 0.235, 8.00, 10.75, "gold"),
    (0.26, 0.190, 10.75, 12.05, "gold_light"),
    (0.19, 0.095, 12.05, 14.33, "silver"),
    (0.10, 0.026, 14.33, SH - 0.125, "gold"),
]

for i, (r0, r1, low, high, mk) in enumerate(mast_profile):
    spire_tip.append(
        cone(
            "Antenna_Section_%02d" % i,
            r1=r0, r2=r1, height=high - low,
            loc=(0, 0, ZF + 0.5 * (low + high)),
            material=M[mk], verts=12,
        )
    )

spire_tip.append(
    sphere(
        "Finial_Gold_Orb",
        r=0.37,
        loc=(0, 0, ZF + 10.85),
        material=M["gold_light"],
        segments=12, rings=8,
        scale=(1.0, 1.0, 1.18),
    )
)

spire_tip.append(
    sphere(
        "Finial_Beacon",
        r=0.125, loc=(0, 0, Z_TOP - 0.125),
        material=M["beacon"],
        segments=12, rings=6,
    )
)

join(spire_base, "16_Finial_Base_and_Collars")
join(spire_rods, "17_Golden_Openwork_Spire")
join(spire_tip, "18_Antenna_and_Beacon")

# ============================================================
# 08. 建模结果检查。
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [
    o for o in bpy.context.scene.objects
    if o.type == 'MESH'
]

tri_count = 0
min_z = float("inf")
max_z = -float("inf")

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    tri_count += len(obj.data.loop_triangles)

    for corner in obj.bound_box:
        world_corner = obj.matrix_world @ Vector(corner)
        min_z = min(min_z, world_corner.z)
        max_z = max(max_z, world_corner.z)

    obj["asset_id"] = ASSET_ID
    obj["units"] = "meters"

assert len(asset_meshes) <= 40, (
    "Mesh object budget exceeded: %d" % len(asset_meshes)
)

assert 3000 <= tri_count <= 40000, (
    "Triangle budget violated: %d" % tri_count
)

assert abs(min_z) < 0.001, (
    "The building must start at Z=0, found %.6f" % min_z
)

print(
    "Asset ready: %s | meshes=%d | triangles=%d | height=%.2fm"
    % (ASSET_ID, len(asset_meshes), tri_count, max_z)
)

# harness 的显式参数优先级高于命令行参数，因此先读取现有解析器，
# 使 --out、--views 和 --samples 在 headless 模式下正常生效。
opts = _parse_args()

finalize(
    "turquoise_crown_dark_glass_tower",
    out_dir=opts["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=opts["views"] or "front,threeq",
    samples=int(opts["samples"] or 48),
    ground=False,
)