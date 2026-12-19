import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import math
import random
from mathutils import Vector

# ============================================================
# Oriental Pearl Radio & TV Tower | 东方明珠广播电视塔
# 单位：米。塔轴位于原点，正面朝 -Y。
# ============================================================

P = {
    "id": "oriental_pearl_tower",
    "height": 468.0,
    "seed": 19941118,

    # 三根直径约 9 m 的钢筋混凝土主柱
    "column_radius": 4.50,
    "column_orbit": 10.35,
    "column_angles": (-90.0, 30.0, 150.0),
    "column_segments": 24,
    "column_bottom": 2.0,
    "column_top": 270.0,

    # 三根外张斜撑及其装饰球
    "leg_angles": (-30.0, -150.0, 90.0),
    "leg_radius": 3.50,
    "leg_foot_orbit": 46.70,
    "leg_head_orbit": 8.30,
    "leg_bottom": 4.0,
    "leg_top": 86.0,
    "leg_joint_z": 36.8,
    "leg_joint_radius": 6.15,
    "foot_radius": 5.90,

    # 两个主球体
    "lower": {
        "name": "Lower",
        "z": 93.0,
        "r": 25.0,
        "segments": 36,
        "phase": 2.5,
        "stud_radius": 0.73,
        "grid_width": 0.17,
    },
    "upper": {
        "name": "Upper",
        "z": 270.0,
        "r": 22.50,
        "segments": 36,
        "phase": 0.0,
        "stud_radius": 0.68,
        "grid_width": 0.16,
    },
    "glass_latitudes": (-28, -20, -12, -4, 4, 12, 20, 28, 36, 44),

    # 六道横向联结构架及五颗塔身小球
    "ties": (119.0, 142.5, 166.0, 189.5, 213.0, 236.5),
    "tie_height": 3.15,
    "hotel_radius": 5.90,
    "hotel_offset": 6.40,

    # 上部紫色塔颈、太空舱和天线
    "neck_bottom": 287.0,
    "neck_top": 350.0,
    "capsule_z": 350.0,
    "capsule_radius": 8.0,
    "mast_sections": (
        (355.0, 360.0, 4.80, 3.60, "gold"),
        (360.0, 384.5, 3.20, 2.65, "gold"),
        (384.5, 389.0, 2.90, 2.20, "silver"),
        (389.0, 413.5, 2.12, 1.65, "gold"),
        (413.5, 418.0, 1.85, 1.35, "silver"),
        (418.0, 433.0, 1.27, 1.02, "white"),
        (433.0, 447.0, 0.98, 0.75, "silver"),
        (447.0, 458.0, 0.72, 0.53, "white"),
        (458.0, 467.30, 0.50, 0.29, "silver"),
    ),

    # 可独立修改各部分的夜景发光强度
    "lighting": {
        "shaft": 1.00,
        "supports": 1.00,
        "lower": 1.00,
        "upper": 1.00,
        "hotel": 1.00,
        "neck": 1.00,
        "antenna": 1.00,
        "entrance": 1.00,
    },

    # 线性 RGB
    "palette": {
        "steel": (0.115, 0.145, 0.205),
        "dark_steel": (0.028, 0.040, 0.070),
        "edge": (0.300, 0.345, 0.420),
        "bronze": (0.290, 0.135, 0.058),
        "champagne": (0.610, 0.365, 0.145),
        "concrete": (0.335, 0.250, 0.185),
        "gold": (1.000, 0.405, 0.075),
        "warm": (1.000, 0.665, 0.245),
        "cream": (1.000, 0.845, 0.530),
        "rose": (1.000, 0.027, 0.165),
        "pink": (1.000, 0.065, 0.405),
        "magenta": (0.775, 0.018, 0.440),
        "violet": (0.315, 0.035, 1.000),
        "lavender": (0.550, 0.235, 1.000),
        "cyan": (0.020, 0.550, 1.000),
        "aqua": (0.075, 0.880, 1.000),
        "ice": (0.505, 0.790, 1.000),
        "white": (0.930, 0.965, 1.000),
    },
}

C = P["palette"]
rng = random.Random(P["seed"])

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 1.0

PI = math.pi
TAU = 2.0 * PI
RAD = math.radians
Z = Vector((0.0, 0.0, 1.0))

# ============================================================
# 材质
# ============================================================

def solid(name, rgb, metal=0.0, rough=0.45):
    return mat(name, color=rgb, metallic=metal, roughness=rough)


def glow(group, name, rgb, power, base=None, metal=0.15, rough=0.32):
    if base is None:
        base = tuple(v * 0.24 for v in rgb)
    return mat(
        name,
        color=base,
        metallic=metal,
        roughness=rough,
        emit=rgb,
        emit_strength=power * P["lighting"][group],
    )


steel = solid("01 | Titanium blue", C["steel"], 0.72, 0.30)
dark = solid("02 | Midnight structural steel", C["dark_steel"], 0.68, 0.30)
edge = solid("03 | Brushed silver", C["edge"], 0.82, 0.25)
bronze = solid("04 | Architectural bronze", C["bronze"], 0.65, 0.33)
champagne = solid("05 | Champagne alloy", C["champagne"], 0.69, 0.30)
concrete = solid("06 | Warm structural concrete", C["concrete"], 0.10, 0.53)
black = solid("07 | Shadow reveals", (0.010, 0.015, 0.028), 0.36, 0.40)
foundation = solid("08 | Dark granite footings", (0.105, 0.100, 0.115), 0.20, 0.54)

glass = [
    solid("Glass | Midnight sapphire", (0.009, 0.025, 0.066), 0.60, 0.20),
    solid("Glass | Cobalt blue", (0.014, 0.045, 0.108), 0.58, 0.19),
    solid("Glass | Deep petrol", (0.010, 0.062, 0.100), 0.62, 0.21),
    solid("Glass | Amethyst", (0.045, 0.019, 0.085), 0.54, 0.22),
    solid("Glass | Indigo", (0.025, 0.026, 0.086), 0.57, 0.18),
    solid("Glass | Steel reflection", (0.052, 0.085, 0.145), 0.65, 0.24),
]

shaft_dark = solid("Shaft | Shadowed bronze", (0.125, 0.069, 0.046), 0.46, 0.35)
shaft_side = glow("shaft", "Shaft | Honey wash", C["gold"], 0.41,
                  (0.405, 0.225, 0.095), 0.32, 0.39)
shaft_gold = glow("shaft", "Shaft | Golden facade", C["warm"], 0.85,
                  (0.465, 0.275, 0.105), 0.24, 0.38)
shaft_core = glow("shaft", "Shaft | Amber recess", C["gold"], 1.20,
                  (0.410, 0.185, 0.055), 0.21, 0.36)
shaft_line = glow("shaft", "Shaft | Vertical filament", C["cream"], 2.55)
shaft_trim = glow("shaft", "Shaft | Horizontal sill", C["warm"], 1.35)
shaft_window = glow("shaft", "Shaft | Smoked observation glass",
                    (0.125, 0.190, 0.320), 0.25,
                    (0.020, 0.031, 0.060), 0.55, 0.21)

base_rose = glow("supports", "Base | Ruby floodlight", C["rose"], 0.82,
                 (0.305, 0.027, 0.065), 0.37, 0.36)
base_pink = glow("supports", "Base | Rose filament", C["pink"], 2.20)
base_coral = glow("supports", "Base | Coral transition",
                  (1.0, 0.145, 0.100), 0.78,
                  (0.370, 0.085, 0.040), 0.28, 0.37)
base_gold = glow("supports", "Base | Warm upper struts", C["warm"], 0.72,
                 (0.430, 0.245, 0.112), 0.36, 0.35)
base_gold_line = glow("supports", "Base | Gold filament", C["cream"], 2.10)
base_dark = solid("Base | Wine lacquer", (0.115, 0.014, 0.041), 0.56, 0.28)
base_glass = solid("Base | Ruby glass", (0.100, 0.012, 0.069), 0.62, 0.20)
base_violet = glow("supports", "Base | Joint violet", C["magenta"], 0.70)

hotel_gold = glow("hotel", "Hotel | Gold anodized shell", C["gold"], 0.52,
                  (0.435, 0.225, 0.070), 0.52, 0.30)
hotel_light = glow("hotel", "Hotel | Suite lighting", C["warm"], 1.65)
hotel_glass = solid("Hotel | Smoke glass", (0.030, 0.044, 0.072), 0.59, 0.22)

entrance_warm = glow("entrance", "Lobby | Golden glazing", C["warm"], 1.12)
entrance_red = glow("entrance", "Lobby | Rose canopy", C["rose"], 1.48)
entrance_glass = solid("Lobby | Reflecting glass", (0.028, 0.031, 0.065), 0.58, 0.19)

neck_dark = solid("Neck | Violet titanium", (0.064, 0.024, 0.160), 0.51, 0.28)
neck_wash = glow("neck", "Neck | Purple floodlight", C["violet"], 0.85,
                 (0.106, 0.027, 0.255), 0.30, 0.34)
neck_line = glow("neck", "Neck | Violet vertical LED", C["lavender"], 2.40)
neck_pink = glow("neck", "Neck | Magenta gallery", C["magenta"], 1.75)
neck_ice = glow("neck", "Neck | Lavender-white trim",
                (0.680, 0.580, 1.000), 2.80)

mast_gold = glow("antenna", "Antenna | Amber mast", C["gold"], 0.94,
                 (0.455, 0.250, 0.070), 0.55, 0.30)
mast_silver = solid("Antenna | Galvanized steel", (0.360, 0.395, 0.440), 0.72, 0.29)
mast_white = glow("antenna", "Antenna | White radome", C["ice"], 0.72,
                  (0.435, 0.475, 0.545), 0.32, 0.35)
mast_line = glow("antenna", "Antenna | Amber running lights", C["warm"], 2.40)
mast_beacon = glow("antenna", "Antenna | Navigation beacon", C["white"], 7.30)
mast_blue = glow("antenna", "Antenna | Ice beacon", C["aqua"], 6.00)

# ============================================================
# 小型网格累加器：用于旋转剖面、幕墙、菱形格栅和点阵灯。
# 主要结构仍由 harness 的基础几何函数建造。
# ============================================================

def radial(a):
    return Vector((math.cos(a), math.sin(a), 0.0))


def tangent(a):
    return Vector((-math.sin(a), math.cos(a), 0.0))


def polar(a, r, z):
    return Vector((r * math.cos(a), r * math.sin(a), z))


def vec(v):
    return v if isinstance(v, Vector) else Vector(v)


class Acc:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.face_mats = []
        self.materials = []
        self.mat_index = {}
        self.lookup = {}

    def vertex(self, p):
        k = tuple(round(float(x), 6) for x in p)
        if k not in self.lookup:
            self.lookup[k] = len(self.verts)
            self.verts.append(tuple(float(x) for x in p))
        return self.lookup[k]

    def face(self, points, material):
        ids = []
        for p in points:
            i = self.vertex(p)
            if not ids or ids[-1] != i:
                ids.append(i)
        if len(ids) > 1 and ids[0] == ids[-1]:
            ids.pop()
        if len(set(ids)) < 3:
            return

        if material.name not in self.mat_index:
            self.mat_index[material.name] = len(self.materials)
            self.materials.append(material)

        self.faces.append(tuple(ids))
        self.face_mats.append(self.mat_index[material.name])

    def strip(self, p0, p1, width, normal, material):
        p0, p1 = vec(p0), vec(p1)
        d = p1 - p0
        if d.length < 1.0e-7:
            return
        side = d.cross(vec(normal))
        if side.length < 1.0e-7:
            return
        side.normalize()
        side *= width * 0.5
        self.face((p0 - side, p0 + side, p1 + side, p1 - side), material)

    def ring(self, center, profile, segments=24, phase=0.0):
        # profile: (半径, 相对高度, 从上一剖面点到该点的材质)
        center = vec(center)
        rings = []
        for r, z, _ in profile:
            rings.append([
                center + polar(phase + TAU * j / segments, r, z)
                for j in range(segments)
            ])

        for k in range(1, len(profile)):
            material = profile[k][2]
            for j in range(segments):
                q = (j + 1) % segments
                m = material(j) if callable(material) else material
                self.face(
                    (rings[k - 1][j], rings[k - 1][q],
                     rings[k][q], rings[k][j]),
                    m,
                )

    def stud(self, center, normal, horizontal, size, material):
        n = vec(normal).normalized()
        h = vec(horizontal).normalized()
        v = n.cross(h).normalized()
        c = vec(center)
        corners = (
            c + h * size,
            c + v * size,
            c - h * size,
            c - v * size,
        )
        apex = c + n * size * 0.48
        for j in range(4):
            self.face((corners[j], corners[(j + 1) % 4], apex), material)

    def build(self):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(self.name + " | Mesh")
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(obj)
        for material in self.materials:
            me.materials.append(material)
        for p, idx in zip(me.polygons, self.face_mats):
            p.material_index = idx
        return obj


def assign_faces(obj, callback):
    materials = {m.name: i for i, m in enumerate(obj.data.materials)}
    for poly in obj.data.polygons:
        m = callback(poly)
        if m is None:
            continue
        if m.name not in materials:
            materials[m.name] = len(obj.data.materials)
            obj.data.materials.append(m)
        poly.material_index = materials[m.name]


def horizontal_beam(name, a, b, width, height, material):
    a, b = vec(a), vec(b)
    d = b - a
    return box(
        name,
        size=(d.length, width, height),
        loc=tuple((a + b) * 0.5),
        material=material,
        rot=(0.0, 0.0, math.atan2(d.y, d.x)),
    )


def collar(acc, center, radius, h, mats, segments=20):
    body, lip, reveal = mats
    r = radius
    acc.ring(center, [
        (r * 0.89, -h * 0.50, None),
        (r * 0.98, -h * 0.43, lip),
        (r,        -h * 0.29, body),
        (r,         h * 0.20, reveal),
        (r * 1.01,  h * 0.34, lip),
        (r * 0.91,  h * 0.50, body),
    ], segments)


# ============================================================
# 建筑入口：三柱之间的低层玻璃门厅与环形挑檐
# ============================================================

lobby = Acc("01 | Entrance podium and glazing")
lobby_detail = Acc("02 | Entrance mullions and illuminated canopy")

lobby_profile = [
    (0.00, 0.00, None),
    (15.30, 0.00, foundation),
    (15.30, 0.65, foundation),
    (14.90, 1.05, steel),
    (14.90, 1.35, entrance_warm),
    (14.30, 1.65, bronze),
    (14.30, 6.70, lambda j: entrance_warm if j % 8 in (1, 2) else entrance_glass),
    (14.85, 6.95, champagne),
    (16.10, 7.30, dark),
    (16.10, 7.68, entrance_red),
    (15.85, 8.04, bronze),
    (14.35, 8.62, champagne),
    (13.25, 9.02, dark),
    (0.00, 9.02, dark),
]

lobby.ring((0, 0, 0), lobby_profile, 36)

for j in range(36):
    a = TAU * j / 36
    n = radial(a)
    lobby_detail.strip(
        polar(a, 14.34, 1.60),
        polar(a, 14.34, 6.75),
        0.24 if j % 3 else 0.40,
        n,
        champagne if j % 3 else edge,
    )

for j in range(12):
    a = TAU * j / 12
    lobby_detail.strip(
        polar(a, 14.87, 6.98),
        polar(a, 16.12, 7.31),
        0.35,
        radial(a) + Z,
        entrance_warm,
    )

lobby.build()
lobby_detail.build()

# ============================================================
# 主柱：三角形布置、定向泛光、竖向金色灯槽
# ============================================================

column_angles = [RAD(a) for a in P["column_angles"]]
column_centers = [
    radial(a) * P["column_orbit"] for a in column_angles
]

column_objects = []
column_lights = Acc("04 | Vertical shaft lighting and reveal strips")
column_cuffs = Acc("05 | Shaft sockets and annular joints")

column_zones = [
    (P["column_bottom"], 25.0, "ruby"),
    (25.0, 42.0, "coral"),
    (42.0, 84.0, "warm"),
    (84.0, 116.5, "warm"),
    (116.5, P["column_top"], "gold"),
]

for index, (a, center) in enumerate(zip(column_angles, column_centers)):
    outside = radial(a)
    radius = P["column_radius"]

    for z0, z1, zone in column_zones:
        if zone == "ruby":
            default_material = base_rose
        elif zone == "coral":
            default_material = base_coral
        elif zone == "warm":
            default_material = base_gold
        else:
            default_material = shaft_side

        obj = cyl(
            "Main shaft %02d | %s" % (index + 1, zone),
            r=radius,
            height=z1 - z0,
            loc=(center.x, center.y, (z0 + z1) / 2),
            material=default_material,
            verts=P["column_segments"],
        )

        def shaft_face(poly, outward=outside, section=zone):
            if abs(poly.normal.z) > 0.5:
                return bronze
            d = poly.normal.dot(outward)
            if section == "ruby":
                return base_dark if d > 0.64 else base_rose
            if section == "coral":
                return bronze if d > 0.67 else base_coral
            if section == "warm":
                if d > 0.67:
                    return shaft_dark
                return base_gold if d > -0.30 else shaft_gold
            if d > 0.58:
                return shaft_dark
            if d > 0.13:
                return bronze
            if d > -0.34:
                return shaft_side
            if d > -0.85:
                return shaft_gold
            return shaft_core

        assign_faces(obj, shaft_face)
        column_objects.append(obj)

    # 金色内缘、暗色外缘和红色基部灯槽
    lighting_ranges = [
        (9.0, 25.0, base_pink),
        (25.0, 42.0, base_gold_line),
        (42.0, 72.0, base_gold_line),
        (112.0, 119.0, shaft_line),
    ]

    for k, z0 in enumerate(P["ties"]):
        z1 = P["ties"][k + 1] if k + 1 < len(P["ties"]) else 254.0
        lighting_ranges.append((z0 + 1.60, z1 - 1.60, shaft_line))

    for z0, z1, light_mat in lighting_ranges:
        for offset in (-125, -72, 72, 125):
            angle = a + RAD(offset)
            n = radial(angle)
            p0 = center + n * (radius + 0.035) + Z * z0
            p1 = center + n * (radius + 0.035) + Z * z1
            column_lights.strip(
                p0, p1,
                0.34 if abs(offset) == 125 else 0.20,
                n, light_mat,
            )

    for offset in (-26, 26):
        angle = a + RAD(offset)
        n = radial(angle)
        for z0, z1 in ((9.0, 72.0), (112.0, 252.0)):
            column_lights.strip(
                center + n * (radius + 0.035) + Z * z0,
                center + n * (radius + 0.035) + Z * z1,
                0.18, n, dark,
            )

    for z, r, h in (
        (10.5, 4.90, 1.50),
        (40.8, 4.82, 1.20),
        (71.0, 4.97, 1.40),
        (114.0, 4.95, 1.70),
        (249.0, 4.95, 1.50),
    ):
        collar(
            column_cuffs,
            center + Z * z,
            r, h,
            (bronze, champagne, dark),
            16,
        )

join(column_objects, "03 | Three primary structural shafts")
column_lights.build()
column_cuffs.build()

# ============================================================
# 三脚斜撑、外侧基础、V 形内撑和三颗斜撑球
# ============================================================

leg_objects = []
leg_leds = []
leg_spheres = []
leg_braces = []

feet = Acc("06 | Three radial foundation shoes")
joint_details = Acc("10 | Spherical strut joint rings")
brace_details = Acc("11 | Inclined strut connection collars")

for index, degrees in enumerate(P["leg_angles"]):
    a = RAD(degrees)
    u = radial(a)
    v = tangent(a)

    p0 = u * P["leg_foot_orbit"] + Z * P["leg_bottom"]
    p1 = u * P["leg_head_orbit"] + Z * P["leg_top"]
    axis = (p1 - p0).normalized()

    t = ((P["leg_joint_z"] - p0.z) / (p1.z - p0.z))
    joint = p0.lerp(p1, t)

    foot_center = u * P["leg_foot_orbit"]
    fr = P["foot_radius"]

    feet.ring(foot_center, [
        (0.0, 0.00, None),
        (fr, 0.00, foundation),
        (fr, 0.70, foundation),
        (fr * 0.94, 1.15, edge),
        (fr * 0.90, 1.65, bronze),
        (fr * 0.89, 2.00, base_pink),
        (fr * 0.83, 3.90, base_dark),
        (fr * 0.75, 4.35, bronze),
        (0.0, 4.35, dark),
    ], 20, a)

    for start, end, material, led_mat in (
        (p0, joint, base_rose, base_pink),
        (joint, p1, base_gold, base_gold_line),
    ):
        obj = tube(
            "Inclined primary support",
            start, end,
            r=P["leg_radius"],
            material=material,
            verts=20,
        )
        leg_objects.append(obj)

        # 斜撑的连续双侧灯带
        for sign in (-1, 1):
            offset = v * sign * (P["leg_radius"] - 0.06)
            leg_leds.append(tube(
                "Inclined edge lighting",
                start + offset, end + offset,
                r=0.205,
                material=led_mat,
                verts=6,
            ))

        # 面向外侧的暗色中心槽
        side_normal = v.cross(axis).normalized()
        if side_normal.dot(u) < 0.0:
            side_normal.negate()

        offset = side_normal * (P["leg_radius"] - 0.055)
        leg_leds.append(tube(
            "Strut longitudinal reveal",
            start + offset, end + offset,
            r=0.26,
            material=base_dark if material == base_rose else bronze,
            verts=6,
        ))

    # 球形斜撑节点
    rj = P["leg_joint_radius"]
    obj = sphere(
        "Support pearl %02d" % (index + 1),
        r=rj,
        loc=tuple(joint),
        material=base_glass,
        segments=20,
        rings=10,
    )

    def support_pearl_face(poly):
        h = poly.center.z / rj
        if h > 0.63:
            return bronze
        if h > 0.27:
            return base_dark
        if h > -0.24:
            return base_glass
        if h > -0.67:
            return base_violet
        return base_rose

    assign_faces(obj, support_pearl_face)
    leg_spheres.append(obj)

    joint_details.ring(joint, [
        (rj * 0.935, -2.35, None),
        (rj * 0.985, -1.75, bronze),
        (rj * 1.012, -1.35, base_pink),
        (rj * 1.012, -0.88, base_dark),
        (rj * 1.003, 0.85, glass[3]),
        (rj * 0.992, 1.20, base_pink),
        (rj * 0.955, 1.80, bronze),
    ], 20)

    for j in range(10):
        b = TAU * j / 10
        joint_details.strip(
            joint + polar(b, rj * 1.012, -0.86),
            joint + polar(b, rj * 1.012, 0.85),
            0.18, radial(b), edge,
        )

    # 从球节点向主塔根部收拢的下部 V 形斜杆
    brace_anchor = u * 11.75 + Z * 8.25
    leg_braces.append(tube(
        "Lower diagonal return brace",
        brace_anchor, joint,
        r=1.42, material=bronze, verts=12,
    ))
    leg_braces.append(tube(
        "Return brace luminous edge",
        brace_anchor + v * 1.36,
        joint + v * 1.36,
        r=0.17, material=base_pink, verts=6,
    ))

    # 与相邻两根主柱形成空间三角形
    near_columns = sorted(column_centers, key=lambda c: -(c.dot(u)))[:2]
    for c in near_columns:
        anchor = c + Z * 43.4
        leg_braces.append(tube(
            "Transverse support tie",
            joint, anchor,
            r=0.88, material=bronze, verts=10,
        ))

    # 贴合斜撑轴线的金属抱箍
    for center, length, rr, m in (
        (p0 + axis * 2.6, 1.45, 3.78, bronze),
        (joint - axis * 6.1, 1.30, 3.79, dark),
        (joint + axis * 6.0, 1.25, 3.80, champagne),
        (p1 - axis * 10.5, 1.75, 3.84, bronze),
    ):
        leg_objects.append(tube(
            "Inclined socket",
            center - axis * length * 0.5,
            center + axis * length * 0.5,
            r=rr, material=m, verts=16,
        ))

    for c in near_columns:
        collar(
            brace_details,
            c + Z * 43.4,
            4.69, 1.10,
            (bronze, champagne, dark), 12,
        )

feet.build()
join(leg_objects, "07 | Three inclined structural legs")
join(leg_leds, "08 | Inclined leg lighting")
join(leg_spheres, "09 | Three foundation pearls")
joint_details.build()
brace_details.build()
join(leg_braces, "12 | Triangulated return supports")

# ============================================================
# 六层横梁：暗色观察窗、银色包边、环形梁端和细窄金线
# ============================================================

bridge_objects = []
bridge_cuffs = Acc("14 | Bridge-end column collars")
bridge_lights = Acc("15 | Horizontal bridge lighting")

for level, z in enumerate(P["ties"]):
    for i in range(3):
        c0 = column_centers[i]
        c1 = column_centers[(i + 1) % 3]

        a = c0 + Z * z
        b = c1 + Z * z
        along = (b - a).normalized()
        outward = Vector((along.y, -along.x, 0.0))

        if outward.dot((c0 + c1) * 0.5) < 0.0:
            outward.negate()

        for dz, w, h, material in (
            (-1.26, 6.95, 0.56, steel),
            (0.00, 6.54, 2.05, shaft_window),
            (1.28, 6.90, 0.51, dark),
        ):
            bridge_objects.append(horizontal_beam(
                "Inter-column skybridge",
                a + Z * dz, b + Z * dz,
                w, h, material,
            ))

        # 仅在柱间净跨部分设置窗框
        span_a = a + along * 3.66 + outward * 3.29
        span_b = b - along * 3.66 + outward * 3.29

        for dz, width, material in (
            (-0.85, 0.16, shaft_trim),
            (0.82, 0.13, edge),
        ):
            bridge_lights.strip(
                span_a + Z * dz,
                span_b + Z * dz,
                width, outward, material,
            )

        for j in range(1, 6):
            point = span_a.lerp(span_b, j / 6.0)
            bridge_lights.strip(
                point - Z * 0.82, point + Z * 0.82,
                0.125, outward, steel,
            )

        collar(
            bridge_cuffs,
            c0 + Z * z,
            4.89, P["tie_height"] + 0.16,
            (dark, edge, shaft_window),
            16,
        )

join(bridge_objects, "13 | Six triangular skybridge frames")
bridge_cuffs.build()
bridge_lights.build()

# ============================================================
# 五颗塔身酒店球：暗色腰窗、金色上壳和环形套房灯带
# ============================================================

hotel_objects = []
hotel_bands = Acc("17 | Hotel pearl observation rings")
hotel_stems = []

for i, level in enumerate(P["ties"][:-1]):
    z = level + P["hotel_offset"]
    r = P["hotel_radius"]
    center = Vector((0.0, 0.0, z))

    obj = sphere(
        "Hotel pearl %02d" % (i + 1),
        r=r,
        loc=tuple(center),
        material=hotel_gold,
        segments=20,
        rings=10,
    )

    def hotel_face(poly):
        h = poly.center.z / r
        if h > 0.70:
            return champagne
        if h > 0.19:
            return hotel_gold
        if h > -0.26:
            return hotel_glass
        if h > -0.65:
            return bronze
        return shaft_side

    assign_faces(obj, hotel_face)
    hotel_objects.append(obj)

    hotel_bands.ring(center, [
        (r * 0.955, -1.80, None),
        (r * 1.008, -1.30, bronze),
        (r * 1.017, -1.05, hotel_light),
        (r * 1.017, 0.96,
         lambda j: hotel_light if (j + i) % 5 == 1 else hotel_glass),
        (r * 1.008, 1.23, champagne),
        (r * 0.962, 1.72, bronze),
    ], 20, i * PI / 20)

    for j in range(10):
        a = TAU * j / 10 + i * PI / 20
        hotel_bands.strip(
            center + polar(a, r * 1.025, -1.01),
            center + polar(a, r * 1.025, 0.95),
            0.14, radial(a), edge,
        )

    hotel_stems.append(cyl(
        "Hotel pearl lower bearing",
        r=2.42,
        height=2.05,
        loc=(0, 0, level + 1.35),
        material=bronze,
        verts=12,
    ))
    hotel_stems.append(cyl(
        "Hotel pearl upper suspension",
        r=1.15,
        height=5.10,
        loc=(0, 0, z + r + 2.1),
        material=steel,
        verts=10,
    ))

join(hotel_objects, "16 | Five suspended hotel pearls")
hotel_bands.build()
join(hotel_stems, "18 | Hotel pearl bearings and suspension")

# ============================================================
# 两颗主球体：错位纬线三角幕墙、交叉金属网格、
# 独立几何点阵 LED、全景观察层和发光球底
# ============================================================

def make_pearl_materials(group):
    lower = group == "lower"
    prefix = "Lower Pearl" if lower else "Upper Pearl"

    def light(label, color, power, base=None, metal=0.15):
        return glow(group, prefix + " | " + label, color, power, base, metal)

    return {
        "mesh": light(
            "Metal diagrid",
            (0.405, 0.480, 0.715) if lower else (0.305, 0.565, 0.750),
            0.31,
            (0.120, 0.165, 0.240),
            0.68,
        ),
        "mesh_high": light(
            "Silver diagrid",
            C["ice"], 0.52,
            (0.240, 0.295, 0.355),
            0.68,
        ),
        "under": light(
            "Illuminated lower hemisphere",
            (1.0, 0.095, 0.245) if lower else C["warm"],
            1.30 if lower else 1.38,
            (0.420, 0.085, 0.105) if lower else (0.460, 0.265, 0.110),
            0.24,
        ),
        "under2": light(
            "Fluted lower shell",
            (1.0, 0.285, 0.225) if lower else C["cream"],
            1.05,
            (0.400, 0.155, 0.110) if lower else (0.505, 0.320, 0.145),
            0.34,
        ),
        "rose": light(
            "Equatorial color wash",
            C["pink"] if lower else C["aqua"],
            1.24,
            (0.205, 0.025, 0.105) if lower else (0.012, 0.135, 0.215),
            0.31,
        ),
        "warm": light("Golden rim", C["warm"], 2.45),
        "rim": light(
            "Panorama rim",
            (1.0, 0.175, 0.455) if lower else (0.170, 0.780, 1.000),
            2.25,
        ),
        "window": light(
            "Lit panorama glazing",
            C["cream"] if lower else C["ice"],
            0.90,
            (0.115, 0.085, 0.075) if lower else (0.055, 0.105, 0.150),
            0.45,
        ),
        "cap": light(
            "Crown bronze",
            C["gold"],
            0.38 if lower else 0.20,
            (0.355, 0.185, 0.065),
            0.56,
        ),
        "dot_white": light("Pearl white LED", C["white"], 5.90),
        "dot_ice": light("Ice blue LED", C["ice"], 4.85),
        "dot_cyan": light("Aquamarine LED", C["aqua"], 4.30),
        "dot_blue": light("Cobalt LED", (0.055, 0.205, 1.000), 3.40),
        "dot_pink": light("Pink LED", (1.000, 0.135, 0.525), 4.25),
        "dot_violet": light("Violet LED", (0.475, 0.180, 1.000), 3.65),
        "dot_gold": light("Champagne LED", C["cream"], 4.80),
    }


def build_main_pearl(cfg, group):
    name = cfg["name"]
    zc = cfg["z"]
    r = cfg["r"]
    n = cfg["segments"]
    phase = RAD(cfg["phase"])
    center = Vector((0, 0, zc))
    lower = group == "lower"
    m = make_pearl_materials(group)

    structure = Acc(name + " Pearl | Faceted envelope")
    grid = Acc(name + " Pearl | Diamond steel lattice")
    lamps = Acc(name + " Pearl | Individually modeled LED array")
    terraces = Acc(name + " Pearl | Observation deck and illuminated trim")

    # 下半球逐渐过渡到突出球面的观察廊
    lower_profile = [
        (0.000, -1.000, None),
        (0.270, -0.962, m["under2"]),
        (0.435, -0.900, lambda j: m["under2"] if j % 3 == 0 else m["under"]),
        (0.570, -0.822, lambda j: m["under"] if j % 3 else m["under2"]),
        (0.675, -0.738, lambda j: m["under2"] if j % 2 else m["under"]),
        (0.755, -0.655, m["under"]),
        (0.791, -0.623, m["rose"] if lower else m["under2"]),
        (0.819, -0.605, bronze),
        (0.832, -0.586, m["warm"]),
        (0.838, -0.566, dark),
        (0.862, -0.520,
         lambda j: m["window"] if j % 7 in (1, 2) else glass[0]),
        (0.876, -0.510, edge),
        (0.883, -0.495, m["rim"]),
        (0.882, -0.482, dark),
        (math.cos(RAD(-28)), math.sin(RAD(-28)),
         m["rose"] if lower else glass[2]),
    ]

    structure.ring(
        center,
        [(rr * r, h * r, material) for rr, h, material in lower_profile],
        n, phase,
    )

    # 球面幕墙的错位经纬点
    rows = []
    angles = []
    latitudes = P["glass_latitudes"]

    for k, latitude in enumerate(latitudes):
        lat = RAD(latitude)
        row = []
        row_angles = []
        for j in range(n):
            a = phase + TAU * (j + 0.5 * k) / n
            row_angles.append(a)
            row.append(
                center + polar(a, r * math.cos(lat), r * math.sin(lat))
            )
        rows.append(row)
        angles.append(row_angles)

    def glass_material(k, j, half):
        pattern = (j * 13 + k * 7 + half * 5) % 17
        if lower:
            if k == 0:
                return glass[3] if pattern < 12 else glass[4]
            if k == 1 and pattern < 5:
                return glass[3]
            ids = (0, 1, 4, 0, 3, 1, 4, 0, 5)
        else:
            ids = (0, 2, 1, 0, 2, 5, 1, 0, 2)
        return glass[ids[pattern % len(ids)]]

    # 每一格拆成两个三角面，形成明确的菱形结构节奏
    for k in range(len(rows) - 1):
        for j in range(n):
            q = (j + 1) % n
            a, b = rows[k][j], rows[k][q]
            c, d = rows[k + 1][j], rows[k + 1][q]

            structure.face((a, b, c), glass_material(k, j, 0))
            structure.face((b, d, c), glass_material(k, j, 1))

            for edge_id, (p0, p1) in enumerate(((a, c), (b, c))):
                normal0 = (p0 - center).normalized()
                normal1 = (p1 - center).normalized()
                normal = (normal0 + normal1).normalized()
                material = (
                    m["mesh_high"]
                    if (j + k + edge_id) % 7 == 0
                    else m["mesh"]
                )
                grid.strip(
                    p0 + normal0 * 0.055,
                    p1 + normal1 * 0.055,
                    cfg["grid_width"],
                    normal,
                    material,
                )

    # 各纬线节点的实体 LED 棱锥
    for k, row in enumerate(rows):
        for j, point in enumerate(row):
            a = angles[k][j]
            normal = (point - center).normalized()
            pattern = (j * 11 + k * 19) % 23
            wave = math.sin(3.0 * a + k * 0.60)

            if lower:
                if k == 0:
                    light = m["dot_pink"] if j % 3 else m["dot_gold"]
                elif k == 1:
                    light = m["dot_pink"] if j % 2 else m["dot_violet"]
                elif k in (2, 3):
                    light = m["dot_violet"] if pattern < 7 else m["dot_ice"]
                elif k in (4, 5, 6) and wave > 0.62:
                    light = m["dot_cyan"]
                elif k >= 8 and pattern < 6:
                    light = m["dot_gold"]
                else:
                    light = (
                        m["dot_white"] if pattern < 9
                        else m["dot_ice"] if pattern < 19
                        else m["dot_blue"]
                    )
            else:
                if k == 0:
                    light = m["dot_cyan"] if j % 3 else m["dot_ice"]
                elif abs(k - (4.3 + 1.6 * math.sin(a * 3.0))) < 0.88:
                    light = m["dot_cyan"]
                elif k in (2, 3, 4) and pattern < 8:
                    light = m["dot_blue"]
                elif k >= 8 and pattern < 5:
                    light = m["dot_violet"]
                else:
                    light = (
                        m["dot_white"] if pattern < 10
                        else m["dot_ice"] if pattern < 20
                        else m["dot_cyan"]
                    )

            size = cfg["stud_radius"] * (0.87 + rng.random() * 0.24)
            if k in (0, 4, 8):
                size *= 1.07

            lamps.stud(
                point + normal * 0.095,
                normal,
                tangent(a),
                size,
                light,
            )

    # 球冠使用与最后一行错位幕墙一致的相位
    cap_phase = phase + TAU * 0.5 * (len(rows) - 1) / n

    upper_profile = [
        (math.cos(RAD(44)), math.sin(RAD(44)), None),
        (0.705, 0.712, steel),
        (0.690, 0.729, m["mesh_high"]),
        (0.665, 0.748, dark),
        (0.641, 0.770, m["cap"] if lower else glass[4]),
        (0.565, 0.826, lambda j: m["cap"] if j % 3 else bronze),
        (0.462, 0.887, lambda j: bronze if j % 3 else champagne),
        (0.331, 0.944, m["cap"]),
        (0.180, 0.983, dark),
        (0.000, 1.000, steel),
    ]

    structure.ring(
        center,
        [(rr * r, h * r, material) for rr, h, material in upper_profile],
        n, cap_phase,
    )

    # 观察层窗框、发光下壳竖肋与冠顶金属分缝
    for j in range(n):
        a = phase + TAU * j / n
        normal = radial(a)

        terraces.strip(
            center + polar(a, r * 0.840, -r * 0.565),
            center + polar(a, r * 0.865, -r * 0.518),
            0.22, normal, champagne if j % 3 else edge,
        )

        if j % 2 == 0:
            for rr0, zz0, rr1, zz1 in (
                (0.270, -0.962, 0.435, -0.900),
                (0.435, -0.900, 0.570, -0.822),
                (0.570, -0.822, 0.675, -0.738),
                (0.675, -0.738, 0.755, -0.655),
            ):
                terraces.strip(
                    center + polar(a, r * rr0 + 0.045, r * zz0 - 0.025),
                    center + polar(a, r * rr1 + 0.045, r * zz1 - 0.025),
                    0.16, normal - Z, bronze,
                )

        b = cap_phase + TAU * j / n
        if j % 2 == 0:
            terraces.strip(
                center + polar(b, r * 0.643, r * 0.771),
                center + polar(b, r * 0.465, r * 0.889),
                0.19, radial(b) + Z, edge,
            )

    # 下方结构收口
    socket_r = 0.405 * r if lower else 0.430 * r
    socket_z = zc - r * 0.933

    terraces.ring((0, 0, socket_z), [
        (socket_r * 0.83, -1.35, None),
        (socket_r * 0.94, -0.92, bronze),
        (socket_r * 1.03, -0.50, m["warm"]),
        (socket_r * 1.08, -0.12, champagne),
        (socket_r * 1.04, 0.35, bronze),
    ], 24)

    structure.build()
    grid.build()
    lamps.build()
    terraces.build()


build_main_pearl(P["lower"], "lower")
build_main_pearl(P["upper"], "upper")

# ============================================================
# 球顶至太空舱的紫色塔颈
# ============================================================

neck_objects = []
neck_detail = Acc("28 | Vertical violet crown lighting")
neck_galleries = Acc("29 | Upper service galleries")

neck_profile = (
    (287.0, 294.0, 6.70, 5.40, neck_dark),
    (294.0, 307.0, 5.40, 5.00, neck_wash),
    (307.0, 311.0, 5.00, 5.35, neck_dark),
    (311.0, 327.0, 5.15, 4.80, neck_wash),
    (327.0, 342.5, 4.80, 4.53, neck_wash),
    (342.5, 350.0, 4.53, 4.20, neck_dark),
)

for z0, z1, r0, r1, material in neck_profile:
    obj = cone(
        "Upper tower neck",
        r1=r0, r2=r1,
        height=z1 - z0,
        loc=(0, 0, (z0 + z1) * 0.5),
        material=material,
        verts=24,
    )

    def neck_face(poly, original=material):
        if abs(poly.normal.z) > 0.75:
            return dark
        a = math.atan2(poly.normal.y, poly.normal.x)
        sector = int(round(a / TAU * 24)) % 24
        if sector % 4 == 0:
            return neck_dark
        return original

    assign_faces(obj, neck_face)
    neck_objects.append(obj)

    if z0 >= 294.0:
        for j in range(12):
            a = TAU * j / 12
            neck_detail.strip(
                polar(a, r0 + 0.035, z0 + 0.10),
                polar(a, r1 + 0.035, z1 - 0.10),
                0.24 if j % 3 else 0.43,
                radial(a),
                neck_line if j % 3 else neck_pink,
            )

for z, r, height, light_mat in (
    (293.4, 6.35, 1.30, neck_line),
    (309.0, 7.15, 2.80, neck_ice),
    (327.2, 5.18, 0.80, neck_line),
    (342.8, 5.82, 1.65, neck_pink),
):
    neck_galleries.ring((0, 0, z), [
        (r * 0.74, -height * 0.70, None),
        (r * 0.94, -height * 0.45, neck_dark),
        (r, -height * 0.24, light_mat),
        (r, height * 0.03, edge),
        (r * 0.96, height * 0.24, glass[3]),
        (r * 0.99, height * 0.37, light_mat),
        (r * 0.77, height * 0.62, neck_dark),
    ], 24)

join(neck_objects, "27 | Violet upper tower neck")
neck_detail.build()
neck_galleries.build()

# ============================================================
# 第十一颗球：约 350 m 的太空舱
# ============================================================

capsule_z = P["capsule_z"]
capsule_r = P["capsule_radius"]
capsule_center = Vector((0, 0, capsule_z))

capsule = sphere(
    "30 | Space capsule pearl",
    r=capsule_r,
    loc=tuple(capsule_center),
    material=neck_dark,
    segments=28,
    rings=14,
)

def capsule_face(poly):
    h = poly.center.z / capsule_r
    if h > 0.68:
        return champagne
    if h > 0.33:
        return bronze
    if h > -0.23:
        return glass[0]
    if h > -0.58:
        return neck_dark
    return neck_wash

assign_faces(capsule, capsule_face)

capsule_detail = Acc("31 | Space capsule panoramic cabin")

capsule_detail.ring(capsule_center, [
    (capsule_r * 0.825, -4.60, None),
    (capsule_r * 0.920, -3.35, neck_wash),
    (capsule_r * 0.966, -2.65, neck_pink),
    (capsule_r * 0.995, -2.10, edge),
    (capsule_r * 1.010, -1.62, neck_ice),
    (capsule_r * 1.010, 1.72,
     lambda j: neck_line if j % 7 == 0 else glass[0]),
    (capsule_r * 1.002, 2.12, champagne),
    (capsule_r * 0.975, 2.65, mast_line),
    (capsule_r * 0.902, 3.70, bronze),
    (capsule_r * 0.790, 4.98, champagne),
], 28)

for j in range(28):
    a = TAU * j / 28
    capsule_detail.strip(
        capsule_center + polar(a, capsule_r * 1.018, -1.60),
        capsule_center + polar(a, capsule_r * 1.018, 1.72),
        0.19 if j % 2 else 0.30,
        radial(a),
        champagne if j % 2 else mast_white,
    )

for j in range(14):
    a = TAU * j / 14
    capsule_detail.strip(
        capsule_center + polar(a, 7.40, 3.21),
        capsule_center + polar(a, 4.76, 6.51),
        0.24,
        radial(a) + Z,
        champagne,
    )

capsule_detail.build()

# ============================================================
# 分段天线、设备环台、格构杆件与顶部航空障碍灯
# ============================================================

mast_objects = []
mast_details = Acc("33 | Antenna galleries and equipment collars")
mast_lattice = Acc("34 | Antenna lattice and running lights")

mast_materials = {
    "gold": mast_gold,
    "silver": mast_silver,
    "white": mast_white,
}

for i, (z0, z1, r0, r1, kind) in enumerate(P["mast_sections"]):
    material = mast_materials[kind]

    mast_objects.append(cone(
        "Antenna mast segment %02d" % (i + 1),
        r1=r0, r2=r1,
        height=z1 - z0,
        loc=(0, 0, (z0 + z1) * 0.5),
        material=material,
        verts=16,
    ))

    if kind == "gold" and z1 - z0 > 10.0:
        divisions = 7 if z0 < 380 else 6
        count = 8

        for j in range(count):
            a = TAU * j / count
            mast_lattice.strip(
                polar(a, r0 + 0.055, z0 + 0.05),
                polar(a, r1 + 0.055, z1 - 0.05),
                0.18,
                radial(a),
                mast_line if j % 2 == 0 else champagne,
            )

        for k in range(divisions):
            f0 = k / divisions
            f1 = (k + 1) / divisions
            h0 = z0 + (z1 - z0) * f0
            h1 = z0 + (z1 - z0) * f1
            rr0 = r0 + (r1 - r0) * f0 + 0.045
            rr1 = r0 + (r1 - r0) * f1 + 0.045

            for j in range(count):
                a0 = TAU * j / count
                a1 = TAU * (j + 1) / count
                mid = (a0 + a1) * 0.5
                if (j + k) % 2 == 0:
                    pa = polar(a0, rr0, h0)
                    pb = polar(a1, rr1, h1)
                else:
                    pa = polar(a1, rr0, h0)
                    pb = polar(a0, rr1, h1)

                mast_lattice.strip(
                    pa, pb, 0.135, radial(mid), bronze,
                )

    elif kind == "white":
        for j in range(4):
            a = TAU * j / 4
            mast_lattice.strip(
                polar(a, r0 + 0.025, z0),
                polar(a, r1 + 0.025, z1),
                0.105, radial(a), mast_white,
            )

for z, r, h, light in (
    (357.20, 6.55, 2.50, mast_line),
    (360.00, 4.10, 1.05, mast_beacon),
    (385.90, 4.10, 1.95, mast_beacon),
    (388.85, 2.95, 0.90, mast_white),
    (415.65, 2.85, 1.70, mast_line),
    (418.05, 2.08, 0.80, mast_beacon),
    (433.00, 1.35, 0.75, mast_white),
    (447.00, 1.03, 0.60, mast_silver),
    (458.00, 0.79, 0.48, mast_white),
):
    mast_details.ring((0, 0, z), [
        (r * 0.67, -h * 0.62, None),
        (r * 0.94, -h * 0.42, bronze if z < 420 else steel),
        (r, -h * 0.22, light),
        (r, h * 0.20, light),
        (r * 0.95, h * 0.34, edge),
        (r * 0.68, h * 0.61, mast_silver),
    ], 16)

# 各段天线环形加强筋
for z0, z1, r0, r1, count in (
    (360.0, 384.5, 3.20, 2.65, 6),
    (389.0, 413.5, 2.12, 1.65, 5),
    (418.0, 433.0, 1.27, 1.02, 3),
):
    for k in range(1, count + 1):
        f = k / (count + 1)
        z = z0 + (z1 - z0) * f
        r = r0 + (r1 - r0) * f
        mast_details.ring((0, 0, z), [
            (r * 0.99, -0.15, None),
            (r * 1.065, -0.12, steel),
            (r * 1.065, 0.11, champagne if z < 415 else mast_silver),
            (r * 0.99, 0.15, steel),
        ], 12)

join(mast_objects, "32 | Segmented broadcast antenna")
mast_details.build()
mast_lattice.build()

beacons = []

for z, orbit, rr, material in (
    (357.75, 6.10, 0.43, mast_beacon),
    (386.40, 3.95, 0.48, mast_blue),
    (416.10, 2.65, 0.39, mast_beacon),
):
    for j in range(3):
        a = -PI * 0.5 + TAU * j / 3
        beacons.append(sphere(
            "Aviation warning light",
            r=rr,
            loc=tuple(polar(a, orbit, z)),
            material=material,
            segments=8,
            rings=4,
        ))

tip_radius = 0.70
beacons.append(sphere(
    "Summit beacon | 468 m",
    r=tip_radius,
    loc=(0, 0, P["height"] - tip_radius),
    material=mast_blue,
    segments=12,
    rings=6,
))

join(beacons, "35 | Aviation lights and summit beacon")

# ============================================================
# 几何检查与导出
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
triangle_count = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

print(
    "Oriental Pearl | mesh objects:",
    len(asset_meshes),
    "| triangles:",
    triangle_count,
)

if len(asset_meshes) > 40:
    raise RuntimeError("Asset exceeds the 40-mesh object budget.")

if not 3000 <= triangle_count <= 40000:
    raise RuntimeError(
        "Asset triangle count outside 3k-40k: %d" % triangle_count
    )

# 468 m 高的真实尺度模型在 harness 自动构图时，
# 相机距离可能超过 Blender 默认的 1000 m 远裁剪平面。
# 仅扩展远裁剪距离，不改变相机机位、视角或构图。
def ensure_metric_camera_range(scene, *args):
    cam = scene.camera
    if cam is not None and cam.type == 'CAMERA':
        cam.data.clip_end = max(cam.data.clip_end, P["height"] * 16.0)


bpy.app.handlers.render_init.append(ensure_metric_camera_range)
bpy.app.handlers.render_pre.append(ensure_metric_camera_range)

# harness 的显式参数优先于命令行，因此在给出命令行参数时
# 读取其现有解析函数，保留 --out / --views / --samples 的行为。
if "--" in sys.argv:
    from harness import _parse_args

    opts = _parse_args()
    finalize(
        "oriental_pearl_tower",
        out_dir=opts["out"] or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "renders"
        ),
        views=opts["views"],
        samples=int(opts["samples"]),
        ground=False,
    )
else:
    finalize("oriental_pearl_tower", out_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders"), views="front,threeq", samples=48)