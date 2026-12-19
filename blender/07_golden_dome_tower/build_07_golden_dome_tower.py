import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import random
from math import pi, sin, cos, tan, acos, sqrt
from harness import _parse_args

# ============================================================
# 金色穹顶阶梯双翼大厦
# 单位：米。根据参考照片的轮廓、窗层数及穹顶比例估算。
# 裙房约 4 层，主塔约 31 个标准层，顶部为鼓座、穹顶及灯亭。
# 预计总高约 165 m，裙房宽约 78 m。
# ============================================================

ASSET_ID = "golden_dome_stepped_wing_tower"

PARAMS = {
    "seed": 725031,
    "podium": {
        "width": 78.4,
        "depth": 43.2,
        "corner": 3.8,
        "upper_width": 73.6,
        "upper_depth": 40.8,
        "upper_corner": 3.1,
        "lobby_height": 7.4,
        "height": 16.8,
        "lower_bays": (14, 1, 7, 1, 14, 1, 7, 1),
        "upper_bays": (18, 2, 9, 2, 18, 2, 9, 2),
        "entry_width": 15.6,
        "entry_depth": 3.05,
    },
    "tower": {
        "floor_height": 3.88,
        "floors": 31,
        "width": 22.8,
        "half_depth": 17.2,
        "nose_depth": 19.15,
        "nose_half_width": 5.8,
        "shoulder_x": 7.65,
        "front_bays": (1, 1, 5, 1, 1),
        "side_bays": 12,
    },
    # 从中央向两侧依次退台：宽度、半进深、层数、正面开间、端面开间
    "wings": (
        (6.10, 15.50, 29, 2, 10),
        (5.70, 14.10, 27, 2, 10),
        (5.40, 12.80, 24, 2, 9),
        (5.05, 11.50, 20, 2, 8),
    ),
    "facade": {
        "pier_width": 0.43,
        "edge_pier_width": 0.57,
        "pier_projection": 0.36,
        "mullion_width": 0.082,
        "sill_height": 0.77,
        "window_top_gap": 0.50,
        "ledge_projection": 0.245,
        "ledge_height": 0.40,
        "light_strip": 0.145,
    },
    "dome": {
        "radius": 10.24,
        "height": 11.35,
        "drum_radius": 9.32,
        "drum_height": 6.15,
        "drum_bays": 24,
        "ribs": 16,
        "panel_subdivisions": 4,
        "latitude_steps": 12,
        "oculus_radius": 1.56,
        "rib_width": 0.49,
        "rib_projection": 0.225,
        "lantern_height": 3.25,
        "spire_height": 3.65,
    },
    "colors": {
        # 名称: (基础色, 金属度, 粗糙度, 发光色, 发光强度)
        "stone": (
            (0.405, 0.224, 0.089), 0.13, 0.46,
            (1.000, 0.396, 0.092), 0.19),
        "light_stone": (
            (0.655, 0.421, 0.190), 0.16, 0.40,
            (1.000, 0.494, 0.146), 0.32),
        "shadow_stone": (
            (0.204, 0.093, 0.037), 0.12, 0.56,
            (0.720, 0.213, 0.040), 0.075),
        "spandrel": (
            (0.157, 0.064, 0.025), 0.32, 0.38,
            (0.790, 0.229, 0.036), 0.085),
        "bronze": (
            (0.322, 0.143, 0.037), 0.75, 0.30,
            (1.000, 0.318, 0.045), 0.115),
        "gold": (
            (0.720, 0.397, 0.087), 0.74, 0.25,
            (1.000, 0.455, 0.078), 0.34),
        "dark_metal": (
            (0.052, 0.032, 0.024), 0.67, 0.33,
            None, 0.0),
        "granite": (
            (0.087, 0.061, 0.049), 0.24, 0.28,
            None, 0.0),
        "roof": (
            (0.105, 0.074, 0.058), 0.20, 0.60,
            None, 0.0),
        "glass": (
            (0.020, 0.037, 0.065), 0.38, 0.22,
            (0.035, 0.064, 0.114), 0.16),
        "glass_smoke": (
            (0.055, 0.047, 0.042), 0.41, 0.25,
            (0.330, 0.145, 0.052), 0.20),
        "glass_dim": (
            (0.172, 0.094, 0.036), 0.29, 0.28,
            (1.000, 0.369, 0.083), 0.37),
        "glass_honey": (
            (0.340, 0.183, 0.056), 0.20, 0.25,
            (1.000, 0.483, 0.123), 0.94),
        "glass_warm": (
            (0.520, 0.326, 0.125), 0.16, 0.26,
            (1.000, 0.624, 0.245), 1.54),
        "glass_cream": (
            (0.568, 0.432, 0.243), 0.13, 0.26,
            (1.000, 0.785, 0.444), 2.10),
        "glass_cool": (
            (0.114, 0.165, 0.210), 0.29, 0.23,
            (0.435, 0.625, 0.825), 0.52),
        "light_amber": (
            (0.760, 0.309, 0.046), 0.33, 0.30,
            (1.000, 0.324, 0.036), 2.02),
        "light_gold": (
            (0.900, 0.495, 0.097), 0.23, 0.27,
            (1.000, 0.502, 0.096), 2.58),
        "light_ivory": (
            (0.905, 0.736, 0.396), 0.15, 0.27,
            (1.000, 0.746, 0.320), 3.05),
        "dome_wine": (
            (0.197, 0.009, 0.014), 0.42, 0.31,
            (0.660, 0.012, 0.009), 0.28),
        "dome_red": (
            (0.345, 0.019, 0.016), 0.39, 0.30,
            (0.950, 0.028, 0.012), 0.42),
        "dome_ruby": (
            (0.470, 0.034, 0.019), 0.36, 0.28,
            (1.000, 0.055, 0.013), 0.55),
        "dome_rib": (
            (0.340, 0.149, 0.045), 0.80, 0.25,
            (1.000, 0.311, 0.046), 0.26),
        "beacon": (
            (0.750, 0.034, 0.009), 0.10, 0.25,
            (1.000, 0.015, 0.003), 4.50),
    },
}

POD = PARAMS["podium"]
TOWER = PARAMS["tower"]
WINGS = PARAMS["wings"]
FACADE = PARAMS["facade"]
DOME = PARAMS["dome"]

BASE_Z = POD["height"]
FLOOR = TOWER["floor_height"]
TOWER_TOP = BASE_Z + TOWER["floors"] * FLOOR
HALF_CORE = TOWER["width"] * 0.5
RNG = random.Random(PARAMS["seed"])

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 1.0
bpy.context.scene.unit_settings.length_unit = 'METERS'

M = {}
for key, values in PARAMS["colors"].items():
    color, metallic, roughness, emission, strength = values
    M[key] = mat(
        "GD_" + key,
        color=color,
        metallic=metallic,
        roughness=roughness,
        emit=emission,
        emit_strength=strength,
    )

# ============================================================
# 批量几何：使用 harness 的单位 box 作为重复构件原型。
# 同一建筑分区内的窗格、壁柱和檐线合并写入一个多材质网格。
# ============================================================

_unit = box("__GD_unit_box", (1, 1, 1), (0, 0, 0))
_BOX_VERTS = [tuple(v.co) for v in _unit.data.vertices]
_BOX_FACES = [tuple(p.vertices) for p in _unit.data.polygons]
_unit_mesh = _unit.data
bpy.data.objects.remove(_unit, do_unlink=True)
bpy.data.meshes.remove(_unit_mesh)


class Batch:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.indices = []
        self.materials = []
        self.lookup = {}

    def material_index(self, key):
        if key not in self.lookup:
            self.lookup[key] = len(self.materials)
            self.materials.append(M[key])
        return self.lookup[key]

    def face(self, indices, key):
        self.faces.append(tuple(indices))
        self.indices.append(self.material_index(key))

    def polygon(self, points, key):
        start = len(self.vertices)
        self.vertices.extend(points)
        self.face(range(start, start + len(points)), key)

    def quad(self, p0, p1, p2, p3, key):
        self.polygon((p0, p1, p2, p3), key)

    def block(self, x, y, z0, z1, width, depth, key, axis=(1.0, 0.0)):
        if width <= 0 or depth <= 0 or z1 <= z0:
            return
        ux, uy = axis
        start = len(self.vertices)
        mid_z = (z0 + z1) * 0.5
        height = z1 - z0
        for vx, vy, vz in _BOX_VERTS:
            dx = vx * width
            dy = vy * depth
            self.vertices.append((
                x + dx * ux - dy * uy,
                y + dx * uy + dy * ux,
                mid_z + vz * height,
            ))
        mi = self.material_index(key)
        for face in _BOX_FACES:
            self.faces.append(tuple(start + i for i in face))
            self.indices.append(mi)

    def loft(self, rings, bottom=None, top=None):
        # 每个环为 (二维逆时针轮廓, 高度, 连接到此环的材质)。
        if not rings:
            return
        count = len(rings[0][0])
        previous = None
        for pts, z, key in rings:
            if len(pts) != count:
                raise ValueError("Loft ring vertex count mismatch")
            start = len(self.vertices)
            self.vertices.extend((x, y, z) for x, y in pts)
            if previous is None:
                if bottom is not None:
                    self.face(
                        tuple(start + k for k in reversed(range(count))),
                        bottom,
                    )
            else:
                for i in range(count):
                    j = (i + 1) % count
                    self.face((
                        previous + i, previous + j,
                        start + j, start + i
                    ), key)
            previous = start
        if top is not None:
            self.face(tuple(previous + k for k in range(count)), top)

    def finish(self):
        if not self.vertices:
            return None
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        mesh.from_pydata(self.vertices, [], self.faces)
        for material in self.materials:
            mesh.materials.append(material)
        mesh.polygons.foreach_set("material_index", self.indices)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


class Wall:
    # 轮廓逆时针行进，局部正法向指向建筑外部。
    def __init__(self, batch, p, q):
        self.b = batch
        self.x, self.y = p
        dx, dy = q[0] - p[0], q[1] - p[1]
        self.length = sqrt(dx * dx + dy * dy)
        self.tx = dx / self.length
        self.ty = dy / self.length
        self.nx = self.ty
        self.ny = -self.tx

    def pt(self, u, out, z):
        return (
            self.x + u * self.tx + out * self.nx,
            self.y + u * self.ty + out * self.ny,
            z,
        )

    def panel(self, u0, u1, out, z0, z1, key):
        if u1 <= u0 or z1 <= z0:
            return
        self.b.quad(
            self.pt(u0, out, z0),
            self.pt(u1, out, z0),
            self.pt(u1, out, z1),
            self.pt(u0, out, z1),
            key,
        )

    def solid(self, u, width, back, front, z0, z1, key):
        if front <= back:
            return
        x, y, _ = self.pt(u, (front + back) * 0.5, 0)
        self.b.block(
            x, y, z0, z1, width, front - back,
            key, (self.tx, self.ty)
        )


def rect_points(width, depth, cx=0.0, cy=0.0):
    x, y = width * 0.5, depth * 0.5
    return [
        (cx - x, cy - y), (cx + x, cy - y),
        (cx + x, cy + y), (cx - x, cy + y),
    ]


def chamfer_points(width, depth, corner):
    x, y, c = width * 0.5, depth * 0.5, corner
    return [
        (-x + c, -y), (x - c, -y),
        (x, -y + c), (x, y - c),
        (x - c, y), (-x + c, y),
        (-x, y - c), (-x, -y + c),
    ]


def core_points(expand=0.0):
    x = HALF_CORE + expand
    y = TOWER["half_depth"] + expand
    shoulder = TOWER["shoulder_x"] + expand * 0.44
    nose = TOWER["nose_half_width"] + expand * 0.44
    d = TOWER["nose_depth"] + expand
    front = [
        (-x, -y), (-shoulder, -y), (-nose, -d),
        (nose, -d), (shoulder, -y), (x, -y),
    ]
    rear = [(-a, -b) for a, b in front]
    return front + rear


def circle_points(radius, segments, phase=0.0):
    return [
        (radius * cos(phase + 2 * pi * i / segments),
         radius * sin(phase + 2 * pi * i / segments))
        for i in range(segments)
    ]


def radial_loft(batch, profile, segments, bottom=None, top=None, phase=0.0):
    batch.loft([
        (circle_points(r, segments, phase), z, key)
        for r, z, key in profile
    ], bottom=bottom, top=top)


def ring_wall(batch, radius, theta, width):
    tx, ty = -sin(theta), cos(theta)
    x, y = radius * cos(theta), radius * sin(theta)
    return Wall(
        batch,
        (x - tx * width * 0.5, y - ty * width * 0.5),
        (x + tx * width * 0.5, y + ty * width * 0.5),
    )


def choose_window(floor_bias=0.0, kind="wing"):
    r = RNG.random() + floor_bias
    if kind == "spine":
        r -= 0.10
    elif kind == "fold":
        r -= 0.16
    elif kind == "podium":
        r += 0.11
    elif kind == "crown":
        r += 0.15

    if r < 0.18:
        return "glass"
    if r < 0.35:
        return "glass_smoke"
    if r < 0.55:
        return "glass_dim"
    if r < 0.78:
        return "glass_honey"
    if r < 0.935:
        return "glass_warm"
    if r < 0.985:
        return "glass_cream"
    return "glass_cool" if RNG.random() < 0.38 else "glass_warm"


# ============================================================
# 裙房：花岗岩基座、切角平面、两级檐口、拱券及门廊
# ============================================================

podium_mass = Batch("01_Podium_Stonework")

pw, pd, pc = POD["width"], POD["depth"], POD["corner"]
uw, ud, uc = POD["upper_width"], POD["upper_depth"], POD["upper_corner"]
lobby_h = POD["lobby_height"]


def podium_section(w, d, c, expansion):
    return chamfer_points(
        w + expansion * 2,
        d + expansion * 2,
        c + expansion * 0.54
    )


lower_profile = [
    (0.42, 0.00, "granite"),
    (0.42, 0.34, "granite"),
    (0.22, 0.48, "light_stone"),
    (0.22, 0.83, "granite"),
    (0.02, 0.99, "bronze"),
    (0.00, 1.10, "gold"),
    (0.00, lobby_h - 1.13, "shadow_stone"),
    (0.18, lobby_h - 1.04, "light_stone"),
    (0.18, lobby_h - 0.70, "stone"),
    (0.38, lobby_h - 0.63, "gold"),
    (0.38, lobby_h - 0.47, "light_gold"),
    (0.53, lobby_h - 0.34, "light_stone"),
    (0.53, lobby_h - 0.10, "stone"),
    (0.40, lobby_h, "bronze"),
]

podium_mass.loft([
    (podium_section(pw, pd, pc, e), z, key)
    for e, z, key in lower_profile
], "granite", "roof")

upper_profile = [
    (0.18, lobby_h - 0.06, "stone"),
    (0.18, lobby_h + 0.32, "stone"),
    (0.00, lobby_h + 0.52, "gold"),
    (0.00, BASE_Z - 1.65, "spandrel"),
    (0.12, BASE_Z - 1.52, "light_stone"),
    (0.12, BASE_Z - 1.11, "stone"),
    (0.32, BASE_Z - 1.05, "bronze"),
    (0.32, BASE_Z - 0.85, "light_amber"),
    (0.51, BASE_Z - 0.72, "light_stone"),
    (0.51, BASE_Z - 0.34, "stone"),
    (0.58, BASE_Z - 0.22, "gold"),
    (0.58, BASE_Z - 0.08, "light_gold"),
    (0.42, BASE_Z, "light_stone"),
]

podium_mass.loft([
    (podium_section(uw, ud, uc, e), z, key)
    for e, z, key in upper_profile
], "stone", "roof")

podium_mass.finish()

arcade = Batch("02_Arcaded_Lobby_and_Podium_Windows")


def add_arch(wall, center, radius, spring, bottom, window_mat):
    # 带金色拱眉的半圆拱窗，拱券和窗面分别建模。
    steps = 8
    rise = min(radius * 0.76, 1.28)
    inner = []
    outer = []
    for k in range(steps + 1):
        angle = pi * k / steps
        inner.append((
            center + radius * cos(angle),
            spring + rise * sin(angle)
        ))
        outer.append((
            center + (radius + 0.135) * cos(angle),
            spring + (rise + 0.16) * sin(angle)
        ))

    wall.panel(center - radius, center + radius, 0.044,
               bottom, spring, window_mat)

    wall.b.polygon(
        [wall.pt(u, 0.044, z) for u, z in inner],
        window_mat
    )

    for i in range(steps):
        a, b = inner[i], inner[i + 1]
        c, d = outer[i + 1], outer[i]
        wall.b.quad(
            wall.pt(d[0], 0.117, d[1]),
            wall.pt(c[0], 0.117, c[1]),
            wall.pt(b[0], 0.117, b[1]),
            wall.pt(a[0], 0.117, a[1]),
            "gold" if i not in (3, 4) else "light_gold"
        )

    wall.panel(center - 0.052, center + 0.052, 0.086,
               bottom, spring + rise - 0.035, "bronze")
    wall.panel(center - radius, center + radius, 0.089,
               spring - 0.08, spring + 0.06, "gold")
    wall.panel(center - radius, center + radius, 0.087,
               bottom + 0.66, bottom + 0.75, "bronze")


lower_outline = chamfer_points(pw, pd, pc)
upper_outline = chamfer_points(uw, ud, uc)

for i, p in enumerate(lower_outline):
    wall = Wall(arcade, p, lower_outline[(i + 1) % len(lower_outline)])
    count = POD["lower_bays"][i]
    bay = wall.length / count

    for j in range(count):
        center = bay * (j + 0.5)
        radius = min(bay * 0.395, 2.04)
        glass_mat = RNG.choice((
            "glass_dim", "glass_honey", "glass_honey",
            "glass_warm", "glass_cream", "glass_smoke"
        ))
        add_arch(wall, center, radius, 4.76, 1.16, glass_mat)

    for j in range(count + 1):
        foot = j * bay
        pier_w = 0.49 if j not in (0, count) else 0.39
        if j == 0:
            foot += pier_w * 0.47
        elif j == count:
            foot -= pier_w * 0.47

        wall.solid(foot, pier_w, -0.035, 0.28,
                   0.83, lobby_h - 1.00, "light_stone")
        wall.panel(foot - 0.064, foot + 0.064, 0.287,
                   1.34, lobby_h - 1.30, "light_amber")

for i, p in enumerate(upper_outline):
    wall = Wall(arcade, p, upper_outline[(i + 1) % len(upper_outline)])
    count = POD["upper_bays"][i]
    bay = wall.length / count
    z_start = lobby_h + 0.52
    z_end = BASE_Z - 1.55
    upper_pitch = (z_end - z_start) * 0.5

    for j in range(count):
        u0 = j * bay + 0.285
        u1 = (j + 1) * bay - 0.285
        mid = (u0 + u1) * 0.5

        for row in range(2):
            z0 = z_start + row * upper_pitch
            wall.panel(u0, u1, 0.042, z0 + 0.42,
                       z0 + upper_pitch - 0.30,
                       choose_window(0.0, "podium"))
            wall.panel(u0, u1, 0.070,
                       z0 + upper_pitch - 0.78,
                       z0 + upper_pitch - 0.69, "bronze")

        wall.panel(mid - 0.052, mid + 0.052, 0.087,
                   z_start + 0.22, z_end - 0.14, "gold")

    for j in range(count + 1):
        u = min(wall.length - 0.19, max(0.19, j * bay))
        wall.solid(u, 0.38, -0.025, 0.29, z_start,
                   z_end + 0.07, "light_stone")
        wall.panel(u - 0.052, u + 0.052, 0.295,
                   z_start + 0.17, z_end - 0.08, "light_amber")

    zm = z_start + upper_pitch
    wall.solid(wall.length * 0.5, wall.length,
               -0.015, 0.21, zm - 0.25, zm + 0.15, "stone")
    wall.panel(0, wall.length, 0.217,
               zm - 0.09, zm + 0.025, "light_gold")

arcade.finish()

# 正、背面入口为对称的深门廊，保持建筑底面中心位于原点。
portico = Batch("03_Bronze_Entrance_Porticos")

for side in (-1, 1):
    ew = POD["entry_width"]
    ed = POD["entry_depth"]
    if side == -1:
        wall = Wall(portico, (-ew / 2, -pd / 2), (ew / 2, -pd / 2))
    else:
        wall = Wall(portico, (ew / 2, pd / 2), (-ew / 2, pd / 2))

    mid = ew * 0.5
    wall.solid(mid, ew - 0.55, 0.00, 0.44, 0.40, 6.52, "granite")
    wall.solid(mid, ew + 0.34, 0.18, ed, 0.00, 0.17, "granite")
    wall.solid(mid, ew + 0.05, 0.18, ed - 0.34,
               0.17, 0.34, "granite")
    wall.solid(mid, ew - 0.24, 0.18, ed - 0.71,
               0.34, 0.51, "light_stone")

    portal_pitch = (ew - 2.1) / 3.0
    for j in range(3):
        c = 1.05 + (j + 0.5) * portal_pitch
        w = portal_pitch - 0.77
        wall.panel(c - w / 2, c + w / 2, 0.477,
                   0.52, 4.83, "glass_honey")
        wall.panel(c - w / 2, c + w / 2, 0.480,
                   4.95, 5.89, "glass_cream")

        for k in (-1, 0, 1):
            u = c + k * w * 0.486
            wall.solid(u, 0.105, 0.45, 0.58,
                       0.53, 5.94, "gold")
        wall.panel(c - w / 2, c + w / 2, 0.594,
                   4.78, 4.98, "bronze")
        wall.panel(c - 0.24, c + 0.24, 0.599,
                   2.07, 2.16, "light_ivory")

    for j in range(4):
        u = 1.05 + j * portal_pitch
        wall.solid(u, 1.00, 0.48, ed - 0.43,
                   0.50, 1.20, "granite")
        wall.solid(u, 0.75, ed - 1.33, ed - 0.47,
                   1.20, 5.50, "light_stone")
        wall.solid(u, 0.96, ed - 1.43, ed - 0.36,
                   5.50, 5.94, "gold")
        for off in (-0.225, 0.225):
            wall.panel(u + off - 0.046, u + off + 0.046,
                       ed - 0.458, 1.33, 5.42, "light_gold")

    wall.solid(mid, ew, 0.12, ed, 5.93, 6.16, "bronze")
    wall.solid(mid, ew + 0.18, 0.12, ed + 0.07,
               6.16, 6.73, "stone")
    wall.solid(mid, ew + 0.43, 0.12, ed + 0.19,
               6.73, 6.92, "light_gold")
    wall.solid(mid, ew + 0.51, 0.12, ed + 0.25,
               6.92, 7.11, "gold")
    wall.panel(0.2, ew - 0.2, ed + 0.081,
               6.29, 6.45, "light_amber")

    # 门楣中央的菱形铜饰。
    for offset, size, key in (
        (0.102, 0.82, "bronze"),
        (0.117, 0.59, "gold"),
        (0.132, 0.31, "light_ivory"),
    ):
        z = 6.47
        portico.polygon([
            wall.pt(mid, ed + offset, z - size * 0.48),
            wall.pt(mid + size, ed + offset, z),
            wall.pt(mid, ed + offset, z + size * 0.48),
            wall.pt(mid - size, ed + offset, z),
        ], key)

portico.finish()

# ============================================================
# 主塔与侧翼：连续体块、逐级退台及多层挑檐
# ============================================================

mass = Batch("04_Stepped_Tower_Masonry")
crowns = Batch("05_Terrace_Cornices_and_Crowns")


def tower_shell(footprint, top, central=False):
    mass.loft([
        (footprint(0.0), BASE_Z - 0.18, "spandrel"),
        (footprint(0.0), top - 0.26, "spandrel"),
    ], "shadow_stone", "roof")

    scale = 1.15 if central else 1.0
    profile = [
        (0.00, -0.32, "stone"),
        (0.12, -0.22, "light_stone"),
        (0.12,  0.08, "stone"),
        (0.29,  0.16, "gold"),
        (0.29,  0.32, "light_amber"),
        (0.43,  0.44, "light_stone"),
        (0.43,  0.70, "stone"),
        (0.52,  0.79, "gold"),
        (0.52,  0.94, "light_gold"),
        (0.34,  1.05, "light_stone"),
        (0.19,  1.19, "bronze"),
    ]
    crowns.loft([
        (footprint(e * scale), top + dz * scale, key)
        for e, dz, key in profile
    ], "stone", "roof")


tower_shell(core_points, TOWER_TOP, central=True)

wing_info = []
x_cursor = HALF_CORE

for index, (width, half_depth, floors, front_bays, side_bays) in enumerate(WINGS):
    inner = x_cursor
    outer = x_cursor + width
    x_cursor = outer
    z_top = BASE_Z + floors * FLOOR
    wing_info.append({
        "index": index,
        "inner": inner,
        "outer": outer,
        "width": width,
        "half_depth": half_depth,
        "floors": floors,
        "front_bays": front_bays,
        "side_bays": side_bays,
        "top": z_top,
    })

    for sign in (-1, 1):
        cx = sign * (inner + outer) * 0.5

        def wing_footprint(e, cx=cx, w=width, d=half_depth):
            return rect_points(w + 2 * e, 2 * d + 2 * e, cx, 0)

        tower_shell(wing_footprint, z_top)

mass.finish()

# ============================================================
# 高层幕墙：暗铜层间板、暖色随机窗灯、连续竖向壁柱
# ============================================================

core_glazing = Batch("06_Central_Faceted_Facade")
wing_glazing = Batch("07_Stepped_Wing_Facades")
end_glazing = Batch("08_End_Walls_and_Returns")


def facade_grid(batch, p, q, first_floor, rows, bays, style="wing"):
    if rows <= 0 or bays <= 0:
        return

    wall = Wall(batch, p, q)
    L = wall.length
    z0 = BASE_Z + first_floor * FLOOR
    z1 = z0 + rows * FLOOR

    folded = style == "fold"
    spine = style == "spine"
    flank = style == "flank"
    endwall = style == "end"

    edge_width = 0.34 if folded else FACADE["edge_pier_width"]
    if endwall:
        edge_width = 0.43
    if spine:
        edge_width = 0.54

    edge = edge_width * 0.5
    pitch = (L - 2 * edge) / bays

    div_width = FACADE["pier_width"]
    if spine:
        div_width = 0.36
    elif endwall:
        div_width = 0.32
    elif folded:
        div_width = 0.27

    projector = FACADE["pier_projection"]
    if spine:
        projector = 0.43
    if folded:
        projector = 0.24

    # 连续深色窗槽。
    for bay in range(bays):
        left = edge + bay * pitch
        right = left + pitch
        left_margin = (edge_width if bay == 0 else div_width) * 0.49
        right_margin = (
            edge_width if bay == bays - 1 else div_width
        ) * 0.49
        wall.panel(
            left + left_margin, right - right_margin,
            0.016, z0 + 0.12, z1 - 0.24,
            "dark_metal" if spine or folded else "shadow_stone"
        )

    for row in range(rows):
        h = z0 + row * FLOOR
        absolute_row = first_floor + row
        floor_bias = RNG.uniform(-0.115, 0.10)
        if absolute_row % 7 == 4:
            floor_bias += 0.08

        if row == rows - 1:
            floor_bias += 0.055

        for bay in range(bays):
            left = edge + bay * pitch
            right = left + pitch

            margin_l = (edge_width if bay == 0 else div_width) * 0.49
            margin_r = (
                edge_width if bay == bays - 1 else div_width
            ) * 0.49

            u0 = left + margin_l + 0.045
            u1 = right - margin_r - 0.045

            sill = FACADE["sill_height"]
            head_gap = FACADE["window_top_gap"]

            if spine:
                sill = 0.56
                head_gap = 0.39
            elif folded:
                sill = 0.45
                head_gap = 0.32
            elif endwall:
                sill = 0.81

            wb = h + sill
            wt = h + FLOOR - head_gap
            glass = choose_window(floor_bias, style)

            wall.panel(u0, u1, 0.043, wb, wt, glass)

            # 部分房间的百叶窗或上亮窗形成不同亮度。
            if RNG.random() < 0.245:
                blind_h = (wt - wb) * RNG.uniform(0.16, 0.37)
                if glass in ("glass_cream", "glass_warm"):
                    shade = "glass_honey"
                elif glass in ("glass_honey", "glass_dim"):
                    shade = "glass_smoke"
                else:
                    shade = "glass_dim"
                wall.panel(u0, u1, 0.049, wt - blind_h, wt, shade)

        # 侧翼密集水平金线；中央使用深色竖槽，减少水平切割。
        major = ((absolute_row + 1) % 5 == 0)
        raised = not folded and (not spine or major)
        ledge = FACADE["ledge_projection"]
        band_h = FACADE["ledge_height"]

        if major:
            ledge += 0.062
            band_h += 0.115

        if raised:
            wall.solid(
                L * 0.5, L + 0.028,
                -0.025, ledge,
                h + 0.055, h + band_h,
                "light_stone" if major else "stone",
            )
            lamp_out = ledge + 0.008
        else:
            wall.panel(0, L, 0.055,
                       h + 0.08, h + 0.34, "bronze")
            lamp_out = 0.064

        if not folded:
            light_width = FACADE["light_strip"]
            if major:
                light_width += 0.055
            if spine and not major:
                light_width *= 0.56

            lamp = "light_gold" if major else "light_amber"
            if spine and not major:
                lamp = "gold"

            wall.panel(
                0.0, L, lamp_out, h + 0.155,
                h + 0.155 + light_width, lamp
            )

        if not spine and not folded:
            wall.panel(
                0.0, L, 0.058,
                h + 0.565, h + 0.665, "gold"
            )

    # 每个开间的双分窗梃。
    for bay in range(bays):
        u = edge + (bay + 0.5) * pitch
        mw = FACADE["mullion_width"]
        wall.panel(
            u - mw / 2, u + mw / 2, 0.082,
            z0 + 0.39, z1 - 0.28,
            "bronze" if not spine else "gold"
        )

    for j in range(bays + 1):
        u = edge + j * pitch
        is_edge = j in (0, bays)
        width = edge_width if is_edge else div_width

        if folded:
            key = "bronze"
        elif spine:
            key = "light_stone"
        elif is_edge:
            key = "light_stone"
        else:
            key = "stone"

        front = projector + (0.045 if is_edge else 0.0)

        wall.solid(
            u, width, -0.032, front,
            z0 + 0.015, z1 - 0.15, key
        )

        if not endwall or is_edge or j % 2 == 0:
            light_w = 0.082 if not is_edge else 0.115
            if spine:
                light_w = 0.127
            if folded:
                light_w = 0.069

            stripe_key = "light_gold" if spine or flank else "light_amber"

            wall.panel(
                u - light_w / 2,
                u + light_w / 2,
                front + 0.008,
                z0 + 0.30, z1 - 0.23, stripe_key,
            )

        if is_edge and not folded:
            groove = 0.14 * width
            off = 0.27 * width
            wall.panel(
                u + off - groove / 2,
                u + off + groove / 2,
                front + 0.009,
                z0 + 0.23, z1 - 0.23, "bronze"
            )


# 中央塔身为前后对称的五折面布置。
outline = core_points()
central_styles = ("flank", "fold", "spine", "fold", "flank")

for offset in (0, 6):
    for k in range(5):
        facade_grid(
            core_glazing,
            outline[offset + k],
            outline[offset + k + 1],
            0, TOWER["floors"],
            TOWER["front_bays"][k],
            central_styles[k],
        )

# 双翼端面中，只有高出外侧相邻退台的部分需要完整开窗。
for info in wing_info:
    inner = info["inner"]
    outer = info["outer"]
    d = info["half_depth"]
    n = info["floors"]
    idx = info["index"]

    for sign in (-1, 1):
        xl = min(sign * inner, sign * outer)
        xr = max(sign * inner, sign * outer)

        facade_grid(
            wing_glazing,
            (xl, -d), (xr, -d),
            0, n, info["front_bays"], "wing"
        )
        facade_grid(
            wing_glazing,
            (xr, d), (xl, d),
            0, n, info["front_bays"], "wing"
        )

        next_floors = (
            wing_info[idx + 1]["floors"]
            if idx + 1 < len(wing_info) else 0
        )

        if sign == 1:
            p, q = (outer, -d), (outer, d)
        else:
            p, q = (-outer, d), (-outer, -d)

        facade_grid(
            end_glazing, p, q,
            next_floors, n - next_floors,
            info["side_bays"], "end"
        )

        # 侧翼前后错进形成的窄回折面。
        if idx + 1 < len(wing_info):
            next_d = wing_info[idx + 1]["half_depth"]
            return_top = BASE_Z + next_floors * FLOOR
            for sy in (-1, 1):
                a = (sign * outer, sy * d)
                b = (sign * outer, sy * next_d)
                if sign * sy > 0:
                    a, b = b, a
                wall = Wall(end_glazing, a, b)
                L = wall.length
                wall.panel(
                    0.04, L - 0.04, 0.021,
                    BASE_Z, return_top, "shadow_stone"
                )
                wall.solid(
                    L * 0.47, 0.30, -0.025, 0.13,
                    BASE_Z, return_top, "light_stone"
                )
                wall.panel(
                    L * 0.47 - 0.046, L * 0.47 + 0.046,
                    0.139, BASE_Z + 0.25, return_top,
                    "light_amber"
                )

# 中央塔身两侧高出第一层退台的窗墙。
inner_wing = wing_info[0]
first_n = inner_wing["floors"]
cd = TOWER["half_depth"]

for sign in (-1, 1):
    x = sign * HALF_CORE
    if sign == 1:
        p, q = (x, -cd), (x, cd)
    else:
        p, q = (x, cd), (x, -cd)

    facade_grid(
        end_glazing, p, q,
        first_n, TOWER["floors"] - first_n,
        TOWER["side_bays"], "end"
    )

    for sy in (-1, 1):
        a = (x, sy * cd)
        b = (x, sy * inner_wing["half_depth"])
        if sign * sy > 0:
            a, b = b, a
        wall = Wall(end_glazing, a, b)
        L = wall.length
        wall.panel(0.025, L - 0.025, 0.025,
                   BASE_Z, inner_wing["top"], "bronze")
        wall.solid(L * 0.5, 0.38, -0.04, 0.19,
                   BASE_Z, inner_wing["top"], "light_stone")
        wall.panel(L * 0.5 - 0.065, L * 0.5 + 0.065,
                   0.198, BASE_Z + 0.25,
                   inner_wing["top"], "light_gold")

core_glazing.finish()
wing_glazing.finish()
end_glazing.finish()

# ============================================================
# 退台屋顶：连续女儿墙、石质顶饰及阶梯状竖向收头
# ============================================================

for info in wing_info:
    w = info["width"]
    d = info["half_depth"]
    z = info["top"]
    idx = info["index"]
    middle_x = (info["inner"] + info["outer"]) * 0.5

    for sign in (-1, 1):
        cx = sign * middle_x
        x_tip = sign * (info["outer"] - 0.53)

        for sy in (-1, 1):
            yy = sy * (d - 0.41)
            cap_height = 1.46 - 0.13 * idx

            crowns.block(
                cx, yy, z + 1.15, z + 1.58,
                w - 0.26, 0.51, "light_stone"
            )
            crowns.block(
                cx, yy, z + 1.58, z + 1.73,
                w - 0.17, 0.56, "gold"
            )

            crowns.block(
                x_tip, yy, z + 1.16, z + 1.16 + cap_height,
                0.98, 0.97, "stone"
            )
            crowns.block(
                x_tip, yy, z + 1.16 + cap_height,
                z + 1.36 + cap_height,
                1.12, 1.10, "light_gold"
            )
            crowns.block(
                x_tip, yy, z + 1.36 + cap_height,
                z + 1.66 + cap_height,
                0.81, 0.82, "gold"
            )

        # 各层退台端面上沿。
        crowns.block(
            sign * (info["outer"] - 0.26), 0,
            z + 1.13, z + 1.52,
            0.43, d * 2 - 0.88, "stone"
        )
        crowns.block(
            sign * (info["outer"] - 0.26), 0,
            z + 1.52, z + 1.64,
            0.49, d * 2 - 0.80, "gold"
        )

# 中央塔顶的四组阶梯壁柱。
for sx in (-1, 1):
    for sy in (-1, 1):
        x = sx * 9.43
        y = sy * 16.36
        z = TOWER_TOP
        for w, d, za, zb, key in (
            (2.04, 1.70, 1.12, 1.67, "stone"),
            (1.66, 1.40, 1.67, 3.37, "light_stone"),
            (1.82, 1.55, 3.37, 3.60, "light_gold"),
            (1.37, 1.12, 3.60, 4.10, "gold"),
        ):
            crowns.block(x, y, z + za, z + zb, w, d, key)

        crowns.block(
            x, y + sy * 0.715,
            z + 1.76, z + 3.33,
            0.34, 0.06, "light_gold"
        )

# 中央屋顶通向鼓座的矩形收分基座。
for w, d, za, zb, key in (
    (20.76, 29.10, 1.22, 1.55, "stone"),
    (19.94, 27.80, 1.55, 1.86, "gold"),
    (19.31, 26.25, 1.86, 2.05, "roof"),
):
    crowns.block(
        0, 0, TOWER_TOP + za, TOWER_TOP + zb,
        w, d, key
    )

crowns.finish()

# ============================================================
# 穹顶鼓座：圆形多道檐口、24 开间金色柱廊
# ============================================================

drum = Batch("09_Illuminated_Dome_Drum")
drum_base = TOWER_TOP + 1.52
drum_top = drum_base + DOME["drum_height"]
dr = DOME["drum_radius"]
dome_r = DOME["radius"]
dome_h = DOME["height"]

drum_profile = [
    (10.26, drum_base - 0.18, "stone"),
    (10.26, drum_base + 0.24, "stone"),
    (10.55, drum_base + 0.42, "light_stone"),
    (10.55, drum_base + 0.64, "light_gold"),
    (10.03, drum_base + 0.84, "bronze"),
    (10.03, drum_base + 1.06, "gold"),
    (dr, drum_base + 1.24, "light_stone"),
    (dr, drum_top - 1.20, "dark_metal"),
    (9.66, drum_top - 1.08, "gold"),
    (9.66, drum_top - 0.81, "light_gold"),
    (10.05, drum_top - 0.64, "light_stone"),
    (10.05, drum_top - 0.43, "bronze"),
    (10.54, drum_top - 0.29, "gold"),
    (10.54, drum_top - 0.08, "light_ivory"),
    (10.36, drum_top + 0.09, "gold"),
    (dome_r, drum_top + 0.27, "dome_rib"),
]

radial_loft(
    drum, drum_profile, 48,
    bottom="stone", top="dark_metal"
)

drum_n = DOME["drum_bays"]
drum_pitch = 2 * dr * tan(pi / drum_n)
clerestory_low = drum_base + 1.24
clerestory_high = drum_top - 1.20

for i in range(drum_n):
    a = -pi / 2 + 2 * pi * i / drum_n
    wall = ring_wall(drum, dr + 0.018, a, drum_pitch)
    L = wall.length

    pane = ("glass_honey", "glass_warm", "glass_cream", "glass_warm")[i % 4]
    wall.panel(
        0.21, L - 0.21, 0.05,
        clerestory_low + 0.11, clerestory_high - 0.08,
        pane
    )
    wall.panel(
        L * 0.5 - 0.054, L * 0.5 + 0.054, 0.092,
        clerestory_low + 0.08, clerestory_high,
        "bronze"
    )
    wall.panel(
        0.19, L - 0.19, 0.098,
        clerestory_high - 0.68, clerestory_high - 0.56,
        "gold"
    )

    angle = a - pi / drum_n
    radius = dr / cos(pi / drum_n)
    tangent = (-sin(angle), cos(angle))
    x = radius * cos(angle)
    y = radius * sin(angle)

    drum.block(
        x, y, clerestory_low - 0.14, clerestory_high + 0.13,
        0.43, 0.52, "light_stone", tangent
    )
    drum.block(
        x, y, clerestory_high - 0.21, clerestory_high + 0.12,
        0.65, 0.68, "gold", tangent
    )

    lightwall = ring_wall(drum, radius + 0.267, angle, 0.43)
    lightwall.panel(
        0.147, 0.283, 0.01,
        clerestory_low + 0.06, clerestory_high - 0.27,
        "light_gold"
    )

drum.finish()

# ============================================================
# 深红色半球形穹顶：椭球曲面、分色玻璃瓦、立体金属肋骨
# ============================================================

cupola = Batch("10_Garnet_Segmented_Dome")
ribs = Batch("11_Gilded_Meridian_Ribs")

dome_z = drum_top + 0.23
rib_count = DOME["ribs"]
subdiv = DOME["panel_subdivisions"]
dome_segments = rib_count * subdiv
lat_steps = DOME["latitude_steps"]
phi_max = acos(DOME["oculus_radius"] / dome_r)
theta_start = -pi / 2 - pi / rib_count


def dome_point(theta, phi, offset=0.0):
    r = (dome_r + offset) * cos(phi)
    return (
        r * cos(theta),
        r * sin(theta),
        dome_z + (dome_h + offset) * sin(phi),
    )


# 共用环顶点形成连续的穹顶曲面。
dome_grid = []
for k in range(lat_steps + 1):
    phi = phi_max * k / lat_steps
    row = []
    for j in range(dome_segments):
        theta = theta_start + 2 * pi * j / dome_segments
        row.append(len(cupola.vertices))
        cupola.vertices.append(dome_point(theta, phi))
    dome_grid.append(row)

for k in range(lat_steps):
    for j in range(dome_segments):
        jj = (j + 1) % dome_segments
        panel = j // subdiv
        sub = j % subdiv

        if k < 2:
            key = "dome_wine"
        elif sub in (0, subdiv - 1):
            key = "dome_wine" if panel % 3 else "dome_red"
        elif panel % 4 == 0:
            key = "dome_ruby"
        else:
            key = "dome_red"

        if k >= lat_steps - 2 and sub not in (0, subdiv - 1):
            key = "dome_ruby"

        cupola.face((
            dome_grid[k][j],
            dome_grid[k][jj],
            dome_grid[k + 1][jj],
            dome_grid[k + 1][j],
        ), key)

cupola.face(tuple(dome_grid[-1]), "dome_rib")
cupola.finish()

# 每根肋骨由两侧斜面和中央较亮的冠面组成。
for j in range(rib_count):
    theta = theta_start + 2 * pi * j / rib_count
    rib_grid = []

    for k in range(lat_steps + 1):
        phi = phi_max * k / lat_steps
        radius = dome_r * cos(phi)
        actual_width = DOME["rib_width"] * (0.48 + 0.52 * cos(phi))

        row = []
        for lateral, relief in (
            (-0.50, 0.020),
            (-0.145, DOME["rib_projection"]),
            (0.145, DOME["rib_projection"]),
            (0.50, 0.020),
        ):
            da = lateral * actual_width / max(radius, 0.70)
            row.append(len(ribs.vertices))
            ribs.vertices.append(dome_point(theta + da, phi, relief))
        rib_grid.append(row)

    for k in range(lat_steps):
        for s in range(3):
            ribs.face((
                rib_grid[k][s],
                rib_grid[k][s + 1],
                rib_grid[k + 1][s + 1],
                rib_grid[k + 1][s],
            ), "gold" if s == 1 else "dome_rib")

# 两道沿纬线递减的铜制箍带。
for frac, half_angle, trim in (
    (0.205, 0.0140, "gold"),
    (0.605, 0.0115, "dome_rib"),
):
    phi = phi_max * frac
    strips = []
    for offset, relief in (
        (-half_angle, 0.038),
        (-half_angle * 0.50, 0.108),
        (half_angle * 0.50, 0.108),
        (half_angle, 0.038),
    ):
        row = []
        for j in range(dome_segments):
            theta = theta_start + 2 * pi * j / dome_segments
            row.append(len(ribs.vertices))
            ribs.vertices.append(dome_point(theta, phi + offset, relief))
        strips.append(row)

    for k in range(3):
        for j in range(dome_segments):
            jj = (j + 1) % dome_segments
            ribs.face((
                strips[k][j],
                strips[k][jj],
                strips[k + 1][jj],
                strips[k + 1][j],
            ), trim if k == 1 else "bronze")

ribs.finish()

# ============================================================
# 顶部灯亭、小型金色冠顶及尖饰，使用 harness 实体原语。
# ============================================================

oculus_z = dome_z + dome_h * sin(phi_max)
lantern_h = DOME["lantern_height"]
lantern_top = oculus_z + lantern_h
spire_h = DOME["spire_height"]

finial_parts = []


def crown_cylinder(name, radius, z0, z1, material, verts=24):
    finial_parts.append(cyl(
        name, r=radius, height=z1 - z0,
        loc=(0, 0, (z0 + z1) * 0.5),
        material=M[material], verts=verts
    ))


def crown_cone(name, r1, r2, z0, z1, material, verts=24):
    finial_parts.append(cone(
        name, r1=r1, r2=r2, height=z1 - z0,
        loc=(0, 0, (z0 + z1) * 0.5),
        material=M[material], verts=verts
    ))


crown_cone(
    "Oculus_Bronze_Flare", 1.89, 1.67,
    oculus_z - 0.17, oculus_z + 0.20, "bronze"
)
crown_cylinder(
    "Oculus_Gold_Ring", 1.79,
    oculus_z + 0.20, oculus_z + 0.43, "light_gold"
)
crown_cone(
    "Lantern_Plinth", 1.63, 1.29,
    oculus_z + 0.43, oculus_z + 0.75, "gold"
)
crown_cylinder(
    "Lantern_Glass", 1.15,
    oculus_z + 0.74, lantern_top - 0.70,
    "glass_cream", 16
)

for j in range(8):
    a = 2 * pi * j / 8
    x, y = 1.18 * cos(a), 1.18 * sin(a)
    finial_parts.append(tube(
        "Lantern_Column",
        (x, y, oculus_z + 0.64),
        (x, y, lantern_top - 0.52),
        r=0.117, material=M["gold"], verts=8
    ))

crown_cylinder(
    "Lantern_Architrave", 1.46,
    lantern_top - 0.72, lantern_top - 0.48, "gold", 24
)
crown_cylinder(
    "Lantern_Luminous_Eave", 1.51,
    lantern_top - 0.48, lantern_top - 0.33, "light_ivory", 24
)
crown_cone(
    "Lantern_Cap", 1.49, 0.49,
    lantern_top - 0.33, lantern_top + 0.49, "bronze"
)
crown_cone(
    "Lantern_Cap_Gold", 0.59, 0.26,
    lantern_top + 0.44, lantern_top + 0.87, "gold", 16
)

finial_parts.append(sphere(
    "Crown_Gold_Orb",
    r=0.355,
    loc=(0, 0, lantern_top + 0.93),
    material=M["gold"], segments=16, rings=8
))

crown_cone(
    "Crown_Spire", 0.162, 0.043,
    lantern_top + 1.06, lantern_top + spire_h,
    "gold", 12
)
finial_parts.append(sphere(
    "Crown_Beacon",
    r=0.105,
    loc=(0, 0, lantern_top + spire_h),
    material=M["beacon"], segments=12, rings=6
))

join(finial_parts, "12_Lantern_and_Gold_Finial")

# ============================================================
# 网格预算检查与输出
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [o for o in bpy.data.objects if o.type == 'MESH']
triangle_count = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

print(
    "Golden Dome Stepped-Wing Tower:",
    "mesh_objects =", len(asset_meshes),
    "triangles =", triangle_count,
    "estimated_height =", round(lantern_top + spire_h + 0.105, 2),
    "tower_width =", round(x_cursor * 2, 2),
)

if len(asset_meshes) > 40:
    raise RuntimeError("Mesh object budget exceeded: %d" % len(asset_meshes))

if not 3000 <= triangle_count <= 40000:
    raise RuntimeError("Triangle budget outside 3k-40k: %d" % triangle_count)

# harness 的显式参数优先于命令行参数，因此在此读取命令行覆盖值。
_opts = _parse_args()
finalize(
    "golden_dome_stepped_wing_tower",
    out_dir=_opts["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=_opts["views"] or "front,threeq",
    samples=int(_opts["samples"] or 48),
)