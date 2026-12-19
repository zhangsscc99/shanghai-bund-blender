import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import math
import random
from harness import _parse_args


# ============================================================
# 金茂大厦 Jin Mao Tower
# 坐标单位：米；正面 -Y；底面中心 (0, 0, 0)
# ============================================================

PARAMS = {
    "id": "jin_mao_tower",
    "height": 420.5,
    "observation_z": 340.1,
    "roof_z": 370.0,
    "lobby_z": 14.4,
    "lobby_floors": 3,
    "floor_count": 88,

    # 宝塔形主体：下部16层，向上逐段缩短。
    "tier_floors": (16, 14, 12, 10, 8, 7, 6, 5, 4, 3, 2, 1),
    "tier_radii": (
        30.50, 29.10, 27.70, 26.30,
        24.90, 23.50, 22.10, 20.70,
        19.30, 17.90, 16.50, 15.10,
    ),
    "flat_ratio": 0.620,
    "spine_halfwidth": (8.65, 8.25, 7.85, 7.35, 6.65, 5.95),
    "spine_pier_width": (1.62, 1.56, 1.49, 1.42, 1.34, 1.24),
    "spine_projection": 1.28,
    "spine_window_count": (6, 6, 6, 6, 4, 4),

    "window_pitch": 2.27,
    "window_gap": 0.115,
    "window_sill": 0.63,
    "window_head": 0.51,
    "corner_fin_width": 0.92,
    "corner_fin_depth": 0.57,
    "mullion_width": 0.105,
    "eave_projection": 1.04,

    "crown_levels": (347.2, 354.7, 360.9, 365.95, 370.0),
    "crown_radii": (13.15, 10.85, 8.65, 6.55, 4.65),
    "lantern_radius": 14.28,
    "spire_levels": (370.0, 378.0, 384.5, 390.5, 399.0, 409.0, 419.85),

    # "gold": 暖金色灯光；"ruby": 参考图6的红色塔冠。
    "crown_scheme": "gold",
    "seed": 881688,

    "glass_probability": (0.34, 0.28, 0.39),
    "special_floors": (16, 30, 42, 52, 53, 54, 60, 67, 73, 78, 82, 85, 87, 88),

    "colors": {
        "back": (0.035, 0.052, 0.077),
        "dark_back": (0.012, 0.022, 0.038),
        "steel": (0.320, 0.365, 0.430),
        "silver": (0.570, 0.610, 0.680),
        "shadow_steel": (0.115, 0.150, 0.200),
        "champagne": (0.580, 0.435, 0.245),
        "bronze": (0.240, 0.150, 0.073),
        "granite": (0.145, 0.155, 0.175),
        "warm": (1.000, 0.630, 0.255),
        "gold": (1.000, 0.475, 0.105),
        "ivory": (1.000, 0.855, 0.605),
        "cool": (0.580, 0.775, 1.000),
        "ruby": (1.000, 0.038, 0.018),
        "beacon": (1.000, 0.009, 0.003),
    },
}

P = PARAMS
C = P["colors"]

assert sum(P["tier_floors"]) == P["floor_count"]
assert len(P["tier_floors"]) == len(P["tier_radii"])
assert len(P["spine_halfwidth"]) * 2 == len(P["tier_floors"])

PI = math.pi
SQRT2 = math.sqrt(2.0)
K = math.tan(PI / 8.0)
CARDINAL = tuple(i * PI / 2.0 for i in range(4))
OCTAGON = tuple(i * PI / 4.0 for i in range(8))

FLOOR_H = (
    (P["observation_z"] - P["lobby_z"])
    / (P["floor_count"] - P["lobby_floors"])
)

rng = random.Random(P["seed"])

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
scene.unit_settings.scale_length = 1.0


# ============================================================
# 材质：金属框架、深色幕墙、独立发光玻璃、自发光檐口
# ============================================================

BACK = mat(
    "JM_01_BlueGraphite",
    C["back"], metallic=0.46, roughness=0.34,
    emit=(0.025, 0.044, 0.076), emit_strength=0.15,
)

RECESS = mat(
    "JM_02_Recess",
    C["dark_back"], metallic=0.30, roughness=0.42,
    emit=(0.009, 0.017, 0.032), emit_strength=0.12,
)

STEEL = mat(
    "JM_03_BrushedSteel",
    C["steel"], metallic=0.66, roughness=0.32,
    emit=(0.250, 0.300, 0.390), emit_strength=0.085,
)

SILVER = mat(
    "JM_04_SilverFins",
    C["silver"], metallic=0.62, roughness=0.27,
    emit=(0.550, 0.620, 0.750), emit_strength=0.17,
)

DARK_STEEL = mat(
    "JM_05_ShadowSteel",
    C["shadow_steel"], metallic=0.69, roughness=0.36,
)

CHAMPAGNE = mat(
    "JM_06_ChampagneSteel",
    C["champagne"], metallic=0.64, roughness=0.30,
    emit=(0.830, 0.530, 0.230), emit_strength=0.14,
)

BRONZE = mat(
    "JM_07_ArchitecturalBronze",
    C["bronze"], metallic=0.70, roughness=0.31,
)

GRANITE = mat(
    "JM_08_Granite",
    C["granite"], metallic=0.13, roughness=0.43,
)

WARM_LINE = mat(
    "JM_09_WarmLinearLED",
    (0.860, 0.520, 0.190), metallic=0.20, roughness=0.28,
    emit=C["warm"], emit_strength=2.65,
)

GOLD_LINE = mat(
    "JM_10_GoldCornice",
    (0.920, 0.475, 0.095), metallic=0.25, roughness=0.27,
    emit=C["gold"], emit_strength=3.20,
)

IVORY_LINE = mat(
    "JM_11_IvoryEdge",
    (0.880, 0.760, 0.500), metallic=0.28, roughness=0.30,
    emit=C["ivory"], emit_strength=1.60,
)

WHITE_LINE = mat(
    "JM_12_WhiteFinLight",
    (0.680, 0.780, 0.900), metallic=0.34, roughness=0.27,
    emit=(0.760, 0.855, 1.000), emit_strength=1.00,
)

RED_LIGHT = mat(
    "JM_13_AviationRed",
    (0.740, 0.012, 0.006), metallic=0.12, roughness=0.23,
    emit=C["beacon"], emit_strength=8.5,
)

GLASS_DARK = [
    mat(
        "JM_Glass_DeepBlue",
        (0.019, 0.041, 0.077), metallic=0.55, roughness=0.19,
        emit=(0.022, 0.052, 0.104), emit_strength=0.28,
    ),
    mat(
        "JM_Glass_BlueGrey",
        (0.044, 0.079, 0.118), metallic=0.51, roughness=0.22,
        emit=(0.042, 0.086, 0.153), emit_strength=0.32,
    ),
    mat(
        "JM_Glass_Midnight",
        (0.008, 0.019, 0.038), metallic=0.50, roughness=0.21,
        emit=(0.014, 0.029, 0.065), emit_strength=0.22,
    ),
    mat(
        "JM_Glass_Smoke",
        (0.072, 0.089, 0.113), metallic=0.53, roughness=0.24,
        emit=(0.067, 0.099, 0.147), emit_strength=0.30,
    ),
]

GLASS_WARM = [
    mat(
        "JM_Window_WarmDim",
        (0.280, 0.157, 0.063), metallic=0.18, roughness=0.27,
        emit=(1.000, 0.530, 0.190), emit_strength=0.65,
    ),
    mat(
        "JM_Window_WarmOffice",
        (0.490, 0.300, 0.130), metallic=0.15, roughness=0.25,
        emit=(1.000, 0.670, 0.315), emit_strength=1.48,
    ),
    mat(
        "JM_Window_WarmBright",
        (0.640, 0.410, 0.190), metallic=0.13, roughness=0.25,
        emit=(1.000, 0.735, 0.430), emit_strength=2.42,
    ),
    mat(
        "JM_Window_HotelAmber",
        (0.340, 0.180, 0.058), metallic=0.17, roughness=0.29,
        emit=(1.000, 0.465, 0.135), emit_strength=1.15,
    ),
]

GLASS_COOL = [
    mat(
        "JM_Window_CoolDim",
        (0.100, 0.180, 0.260), metallic=0.27, roughness=0.24,
        emit=(0.495, 0.720, 1.000), emit_strength=0.55,
    ),
    mat(
        "JM_Window_CoolOffice",
        (0.240, 0.360, 0.480), metallic=0.21, roughness=0.23,
        emit=(0.670, 0.825, 1.000), emit_strength=1.27,
    ),
    mat(
        "JM_Window_Neutral",
        (0.420, 0.445, 0.455), metallic=0.19, roughness=0.25,
        emit=(0.960, 0.930, 0.825), emit_strength=1.62,
    ),
]

LOBBY_GLASS = mat(
    "JM_Lobby_GoldenGlass",
    (0.235, 0.135, 0.057), metallic=0.35, roughness=0.20,
    emit=(1.000, 0.580, 0.205), emit_strength=1.26,
)

LOBBY_DARK = mat(
    "JM_Lobby_ReflectiveGlass",
    (0.033, 0.062, 0.085), metallic=0.63, roughness=0.17,
    emit=(0.090, 0.145, 0.215), emit_strength=0.40,
)

if P["crown_scheme"] == "ruby":
    CROWN_LIGHT = mat(
        "JM_Crown_Ruby",
        (0.840, 0.055, 0.023), metallic=0.22, roughness=0.27,
        emit=C["ruby"], emit_strength=4.3,
    )
    CROWN_METAL = mat(
        "JM_Crown_RoseMetal",
        (0.510, 0.105, 0.065), metallic=0.54, roughness=0.29,
        emit=(1.000, 0.080, 0.035), emit_strength=0.90,
    )
    CROWN_GLASS = mat(
        "JM_Crown_RedGlass",
        (0.235, 0.022, 0.017), metallic=0.29, roughness=0.26,
        emit=(1.000, 0.028, 0.011), emit_strength=1.90,
    )
else:
    CROWN_LIGHT = mat(
        "JM_Crown_ImperialGold",
        (0.980, 0.565, 0.135), metallic=0.23, roughness=0.27,
        emit=(1.000, 0.580, 0.135), emit_strength=4.3,
    )
    CROWN_METAL = mat(
        "JM_Crown_GildedMetal",
        (0.690, 0.475, 0.195), metallic=0.56, roughness=0.28,
        emit=(1.000, 0.595, 0.195), emit_strength=0.75,
    )
    CROWN_GLASS = mat(
        "JM_Crown_AmberGlass",
        (0.380, 0.200, 0.046), metallic=0.27, roughness=0.26,
        emit=(1.000, 0.575, 0.165), emit_strength=1.90,
    )


# ============================================================
# 批量网格工具
# 局部 u 为立面横向，v 为离开核心筒的方向。
# 重复玻璃、肋条、檐口直接批量写入网格，避免数千个独立物体。
# ============================================================

def local_pt(a, u, v, z):
    ca = math.cos(a)
    sa = math.sin(a)
    return (
        ca * u + sa * v,
        sa * u - ca * v,
        z,
    )


def oct_ring(r, h, z):
    ring = []
    for a in CARDINAL:
        ring.append(local_pt(a, -h, r, z))
        ring.append(local_pt(a,  h, r, z))
    return ring


class Acc:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.face_mats = []
        self.materials = []
        self.mat_ids = {}

    def mid(self, material):
        key = material.name
        if key not in self.mat_ids:
            self.mat_ids[key] = len(self.materials)
            self.materials.append(material)
        return self.mat_ids[key]

    def add_vertices(self, points):
        start = len(self.verts)
        self.verts.extend(points)
        return tuple(range(start, start + len(points)))

    def face(self, indices, material):
        self.faces.append(tuple(indices))
        self.face_mats.append(self.mid(material))

    def quad(self, p0, p1, p2, p3, material):
        self.face(self.add_vertices((p0, p1, p2, p3)), material)

    def panel(self, a, u0, u1, v, z0, z1, material):
        if u1 <= u0 or z1 <= z0:
            return
        self.quad(
            local_pt(a, u0, v, z0),
            local_pt(a, u1, v, z0),
            local_pt(a, u1, v, z1),
            local_pt(a, u0, v, z1),
            material,
        )

    def sloped_panel(self, a, u0, u1, v0, z0, w0, w1, v1, z1, material):
        self.quad(
            local_pt(a, u0, v0, z0),
            local_pt(a, u1, v0, z0),
            local_pt(a, w1, v1, z1),
            local_pt(a, w0, v1, z1),
            material,
        )

    def prism(self, bottom, top, material, caps=True):
        b = self.add_vertices(bottom)
        t = self.add_vertices(top)
        n = len(b)
        for i in range(n):
            j = (i + 1) % n
            self.face((b[i], b[j], t[j], t[i]), material)
        if caps:
            self.face(tuple(reversed(b)), material)
            self.face(t, material)

    def block(self, a, u0, u1, v0, v1, z0, z1, material):
        if u1 <= u0 or v1 <= v0 or z1 <= z0:
            return
        bottom = (
            local_pt(a, u0, v1, z0),
            local_pt(a, u1, v1, z0),
            local_pt(a, u1, v0, z0),
            local_pt(a, u0, v0, z0),
        )
        top = tuple((x, y, z1) for x, y, _ in bottom)
        self.prism(bottom, top, material)

    def loft(self, rows, bottom_mat=None, top_mat=None):
        # rows: (z, 正面半径, 正面半宽, 从上一截面至该截面的材质)
        rings = []
        for z, r, h, material in rows:
            rings.append(self.add_vertices(oct_ring(r, h, z)))

        for i in range(1, len(rows)):
            lo = rings[i - 1]
            hi = rings[i]
            material = rows[i][3]
            for j in range(8):
                k = (j + 1) % 8
                self.face((lo[j], lo[k], hi[k], hi[j]), material)

        if bottom_mat is not None:
            self.face(tuple(reversed(rings[0])), bottom_mat)
        if top_mat is not None:
            self.face(rings[-1], top_mat)

    def profile(self, r, h, levels, bottom_mat=None, top_mat=None):
        rows = [
            (z, r + off, h + off * K, material)
            for z, off, material in levels
        ]
        self.loft(rows, bottom_mat, top_mat)

    def beam(self, p0, p1, width, depth, material, outward=None):
        p = Vector(p0)
        q = Vector(p1)
        d = q - p
        if d.length < 0.0001:
            return
        d.normalize()

        if outward is None:
            ex = d.orthogonal().normalized()
        else:
            ex = d.cross(Vector(outward))
            if ex.length < 0.0001:
                ex = d.orthogonal()
            ex.normalize()

        ey = d.cross(ex).normalized()
        ex *= width * 0.5
        ey *= depth * 0.5

        offsets = (-ex - ey, ex - ey, ex + ey, -ex + ey)
        bottom = [tuple(p + v) for v in offsets]
        top = [tuple(q + v) for v in offsets]
        self.prism(bottom, top, material)

    def bake(self, name):
        if not self.faces:
            return None
        mesh = bpy.data.meshes.new(name + "_Mesh")
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()

        for material in self.materials:
            mesh.materials.append(material)

        mesh.polygons.foreach_set("material_index", self.face_mats)
        mesh.update()

        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def face_normal(a):
    return (math.sin(a), -math.cos(a), 0.0)


def front_box(name, a, u, v, z, width, depth, height, material):
    return box(
        name,
        size=(width, depth, height),
        loc=local_pt(a, u, v, z),
        material=material,
        rot=(0, 0, a),
    )


def floor_z(f):
    if f <= P["lobby_floors"]:
        return P["lobby_z"] * f / P["lobby_floors"]
    return P["lobby_z"] + (f - P["lobby_floors"]) * FLOOR_H


def window_material(floor_no, zone, previous=None):
    if floor_no < 53:
        prob = P["glass_probability"][0]
        warm_prob = 0.58
    elif floor_no < 86:
        prob = P["glass_probability"][1]
        warm_prob = 0.85
    else:
        prob = P["glass_probability"][2]
        warm_prob = 0.72

    if zone == "central":
        prob += 0.045
        warm_prob -= 0.10
    elif zone == "diagonal":
        prob -= 0.035

    if floor_no in P["special_floors"]:
        prob += 0.22

    if previous is not None and rng.random() < 0.31:
        return previous

    if rng.random() > prob:
        return rng.choices(GLASS_DARK, weights=(35, 26, 27, 12), k=1)[0]

    if rng.random() < warm_prob:
        return rng.choices(GLASS_WARM, weights=(32, 33, 13, 22), k=1)[0]

    return rng.choices(GLASS_COOL, weights=(40, 36, 24), k=1)[0]


# ============================================================
# 楼层分段数据
# ============================================================

tiers = []
floor_cursor = 0

for i, (count, radius) in enumerate(zip(P["tier_floors"], P["tier_radii"])):
    f0 = floor_cursor
    f1 = floor_cursor + count
    floor_cursor = f1

    tiers.append({
        "index": i,
        "f0": max(f0, P["lobby_floors"]),
        "f1": f1,
        "z0": floor_z(max(f0, P["lobby_floors"])),
        "z1": floor_z(f1),
        "r": radius,
        "h": radius * P["flat_ratio"],
        "pair": i // 2,
    })


# ============================================================
# 密集玻璃幕墙和竖向金属肋
# ============================================================

body = Acc()
glazing = Acc()
ribs = Acc()
spines = Acc()
details = Acc()


def add_window_grid(
        acc, frame_acc, a, u0, u1, v, f0, f1, count,
        zone="wing", split_mullions=True):

    if count < 1 or u1 - u0 <= 0.2:
        return

    step = (u1 - u0) / count
    gap = P["window_gap"]
    z_base = floor_z(f0)
    z_cap = floor_z(f1) - 1.51

    for f in range(f0, f1):
        z0 = floor_z(f)
        z1 = floor_z(f + 1)
        last = f == f1 - 1

        sill = z0 + P["window_sill"]
        head = z1 - (1.65 if last else P["window_head"])

        if head <= sill + 0.1:
            continue

        previous = None

        for j in range(count):
            x0 = u0 + step * j
            x1 = u0 + step * (j + 1)

            material = window_material(f + 1, zone, previous)
            previous = material

            acc.panel(
                a, x0 + gap * 0.5, x1 - gap * 0.5,
                v + 0.032, sill, head, material,
            )

        sill_mat = STEEL
        if f + 1 in P["special_floors"]:
            sill_mat = CHAMPAGNE

        frame_acc.panel(
            a, u0, u1, v + 0.064,
            sill - 0.165, sill - 0.025, sill_mat,
        )

        if f + 1 in P["special_floors"] and not last:
            frame_acc.panel(
                a, u0, u1, v + 0.078,
                head + 0.055, head + 0.170,
                WARM_LINE if f < 53 else IVORY_LINE,
            )

    if z_cap <= z_base:
        return

    for j in range(1, count):
        u = u0 + step * j
        w = P["mullion_width"]

        frame_acc.panel(
            a, u - w * 0.5, u + w * 0.5,
            v + 0.085, z_base + 0.045, z_cap,
            SILVER if j % 2 == 0 else STEEL,
        )

    if split_mullions:
        for j in range(count):
            u = u0 + step * (j + 0.5)
            frame_acc.panel(
                a, u - 0.032, u + 0.032,
                v + 0.060, z_base + 0.05, z_cap,
                DARK_STEEL,
            )


def add_vertical_fin(
        acc, a, u, v, z0, z1, width, depth,
        material=STEEL, luminous=False, groove=True):
    if z1 <= z0:
        return

    l = u - width * 0.5
    r = u + width * 0.5
    outer = v + depth

    acc.block(a, l, r, v - 0.035, outer, z0, z1, material)

    if groove:
        acc.panel(
            a, u - width * 0.17, u + width * 0.17,
            outer + 0.014, z0 + 0.05, z1 - 0.05,
            DARK_STEEL,
        )

    edge_width = min(0.145, width * 0.21)
    acc.panel(
        a, l + 0.035, l + 0.035 + edge_width,
        outer + 0.023, z0 + 0.08, z1 - 0.08,
        WHITE_LINE if luminous else SILVER,
    )


# ============================================================
# 主体十二级退台，八角形截面和多层金属檐口
# ============================================================

for t in tiers:
    i = t["index"]
    pair = t["pair"]
    r = t["r"]
    h = t["h"]
    z0 = t["z0"]
    z1 = t["z1"]
    f0 = t["f0"]
    f1 = t["f1"]

    spine_half = P["spine_halfwidth"][pair]
    projection = P["eave_projection"] * (1.0 - 0.014 * i)
    lip_light = IVORY_LINE if i < 7 else WARM_LINE

    body.profile(
        r, h,
        [
            (z0,        0.000, BACK),
            (z1 - 1.57, 0.000, BACK),
            (z1 - 1.46, 0.43 * projection, DARK_STEEL),
            (z1 - 1.29, 0.43 * projection, SILVER),
            (z1 - 1.22, 0.24 * projection, STEEL),
            (z1 - 0.88, 0.24 * projection, RECESS),
            (z1 - 0.68, 0.32 * projection, lip_light),
            (z1 - 0.42, projection, CHAMPAGNE),
            (z1 - 0.16, projection, SILVER),
            (z1,        0.88 * projection, STEEL),
        ],
        bottom_mat=BACK,
        top_mat=DARK_STEEL,
    )

    diag_v = (r + h) / SQRT2
    diag_half = (r - h) / SQRT2

    for a in CARDINAL:
        for sign in (-1, 1):
            u_min = spine_half + 0.18
            u_max = h - 1.02

            if u_max > u_min + 0.4:
                count = max(1, int(round((u_max - u_min) / P["window_pitch"])))
                if sign < 0:
                    left, right = -u_max, -u_min
                else:
                    left, right = u_min, u_max

                add_window_grid(
                    glazing, details, a, left, right, r,
                    f0, f1, count, zone="wing",
                )

            fin_u = sign * (h - 0.505)

            add_vertical_fin(
                ribs, a, fin_u, r, z0, z1 - 1.405,
                P["corner_fin_width"], P["corner_fin_depth"],
                material=STEEL, luminous=(i >= 6),
            )

            # 侧翼与中央巨柱之间的暗槽。
            if u_max > u_min + 0.4:
                slot_u = sign * (spine_half + 0.085)
                details.panel(
                    a, slot_u - 0.085, slot_u + 0.085,
                    r + 0.080, z0, z1 - 1.55, RECESS,
                )

        # 倒角幕墙及其两侧独立的银灰色构架。
        da = a + PI / 4.0
        window_half = diag_half - 1.0
        diag_count = max(2, 2 * int(round(window_half / P["window_pitch"])))

        add_window_grid(
            glazing, details, da,
            -window_half, window_half, diag_v,
            f0, f1, diag_count, zone="diagonal",
        )

        for sign in (-1, 1):
            add_vertical_fin(
                ribs, da, sign * (diag_half - 0.505), diag_v,
                z0, z1 - 1.405, 0.915, 0.60,
                material=SILVER, luminous=False,
            )

        # 倒角中央纵肋使八角形轮廓在斜视角下仍有连续的竖向节奏。
        add_vertical_fin(
            ribs, da, 0.0, diag_v,
            z0, z1 - 1.46, 0.355, 0.315,
            material=STEEL, luminous=(i % 3 == 0), groove=False,
        )


# ============================================================
# 四组突出式中央幕墙与八根双层通高的巨型组合柱
# ============================================================

for pair in range(len(P["spine_halfwidth"])):
    ta = tiers[2 * pair]
    tb = tiers[2 * pair + 1]

    half = P["spine_halfwidth"][pair]
    pier_width = P["spine_pier_width"][pair]
    glass_half = half - pier_width
    front = ta["r"] + P["spine_projection"]
    back = tb["r"] - 0.15
    z_start = ta["z0"] if pair > 0 else 0.88
    z_end = tb["z1"]

    for a in CARDINAL:
        spines.block(
            a, -half, half, back, front,
            z_start, z_end - 0.43, BACK,
        )

        for sign in (-1, 1):
            u = sign * (half - pier_width * 0.5)
            l = u - pier_width * 0.5
            r = u + pier_width * 0.5

            spines.block(
                a, l, r, back - 0.025, front + 0.755,
                z_start, z_end - 0.39, SILVER,
            )

            spines.panel(
                a, u - pier_width * 0.205, u + pier_width * 0.205,
                front + 0.772, z_start + 0.06, z_end - 0.42,
                DARK_STEEL,
            )

            for edge in (-1, 1):
                strip_u = u + edge * pier_width * 0.350
                strip_halfwidth = 0.090 if pair < 4 else 0.073

                spines.panel(
                    a, strip_u - strip_halfwidth,
                    strip_u + strip_halfwidth,
                    front + 0.784,
                    z_start + 0.12, z_end - 0.48,
                    WHITE_LINE if edge == sign else CHAMPAGNE,
                )

            # 柱中央嵌入暖白色细灯槽。
            spines.panel(
                a, u - 0.053, u + 0.053,
                front + 0.793, z_start + 0.25, z_end - 0.59,
                IVORY_LINE,
            )

        for t in (ta, tb):
            z0 = t["z0"]
            z1 = t["z1"]
            f0 = t["f0"]
            f1 = t["f1"]
            last_in_pair = t["index"] % 2 == 1

            add_window_grid(
                glazing, details, a,
                -glass_half + 0.075, glass_half - 0.075,
                front, f0, f1,
                P["spine_window_count"][pair],
                zone="central",
            )

            # 中央细长的抛光钢肋。
            add_vertical_fin(
                ribs, a, 0.0, front,
                z0, z1 - 1.42,
                0.395, 0.325,
                material=SILVER, luminous=False, groove=False,
            )

            span = half + 0.25 if last_in_pair else glass_half + 0.10
            lip = 0.99 if last_in_pair else 0.48
            depth_back = back if last_in_pair else front - 0.075

            spines.block(
                a, -span, span,
                depth_back, front + lip * 0.61,
                z1 - 1.48, z1 - 0.51, DARK_STEEL,
            )

            spines.panel(
                a, -span, span,
                front + lip * 0.61 + 0.023,
                z1 - 1.32, z1 - 1.13, SILVER,
            )

            spines.panel(
                a, -span, span,
                front + lip * 0.61 + 0.027,
                z1 - 0.87, z1 - 0.625,
                WARM_LINE if last_in_pair else IVORY_LINE,
            )

            spines.block(
                a, -span - 0.085, span + 0.085,
                depth_back, front + lip,
                z1 - 0.51, z1 + 0.012,
                SILVER if last_in_pair else STEEL,
            )

            spines.panel(
                a, -span, span, front + lip + 0.014,
                z1 - 0.385, z1 - 0.225,
                CHAMPAGNE,
            )


body.bake("JM_01_Twelve_Octagonal_Setbacks")
spines.bake("JM_02_Eight_Composite_MegaColumns")
glazing.bake("JM_03_Office_Hotel_Glazing")
ribs.bake("JM_04_Stainless_Vertical_Fins")
details.bake("JM_05_CurtainWall_Mullions_and_Sills")


# ============================================================
# 基座与通高入口大厅
# ============================================================

lobby = Acc()
lobby_frames = Acc()
entrance_objects = []

base_r = P["tier_radii"][0]
base_h = base_r * P["flat_ratio"]
base_diag_v = (base_r + base_h) / SQRT2
base_diag_half = (base_r - base_h) / SQRT2
lobby_z = P["lobby_z"]

lobby.profile(
    base_r, base_h,
    [
        (0.00,             1.15, GRANITE),
        (0.28,             1.15, GRANITE),
        (0.43,             0.87, STEEL),
        (0.78,             0.87, GRANITE),
        (0.91,             0.42, SILVER),
        (1.12,             0.00, DARK_STEEL),
        (lobby_z - 1.85,   0.00, RECESS),
        (lobby_z - 1.57,   0.53, BRONZE),
        (lobby_z - 1.36,   0.53, IVORY_LINE),
        (lobby_z - 1.19,   0.34, STEEL),
        (lobby_z - 0.80,   0.34, RECESS),
        (lobby_z - 0.58,   0.73, CHAMPAGNE),
        (lobby_z - 0.27,   1.12, SILVER),
        (lobby_z,          0.94, STEEL),
    ],
    bottom_mat=GRANITE,
    top_mat=DARK_STEEL,
)


def lobby_grid(a, u0, u1, v, count, dark=False):
    step = (u1 - u0) / count
    levels = (1.03, 4.85, 8.83, lobby_z - 1.85)

    for i in range(count):
        l = u0 + step * i
        r = l + step

        for row in range(3):
            if dark:
                material = LOBBY_DARK if (i + row) % 3 else GLASS_COOL[0]
            else:
                material = (
                    LOBBY_GLASS if (i + row * 2) % 5
                    else GLASS_WARM[0]
                )

            lobby.panel(
                a, l + 0.075, r - 0.075,
                v + 0.042,
                levels[row] + 0.13,
                levels[row + 1] - 0.13,
                material,
            )

    for j in range(1, count):
        u = u0 + j * step
        lobby_frames.block(
            a, u - 0.075, u + 0.075,
            v + 0.01, v + 0.16,
            1.04, lobby_z - 1.84,
            CHAMPAGNE if j % 2 == 0 else STEEL,
        )

    for z in levels[1:-1]:
        lobby_frames.panel(
            a, u0, u1, v + 0.18,
            z - 0.11, z + 0.11, CHAMPAGNE,
        )


base_spine_half = P["spine_halfwidth"][0]
base_spine_front = base_r + P["spine_projection"]
base_clear = base_spine_half - P["spine_pier_width"][0]

for a in CARDINAL:
    lobby.block(
        a, -base_spine_half - 0.22, base_spine_half + 0.22,
        base_r - 0.15, base_spine_front + 1.00,
        0.0, 0.88, GRANITE,
    )

    lobby_frames.panel(
        a, -base_spine_half - 0.20, base_spine_half + 0.20,
        base_spine_front + 1.014,
        0.58, 0.76, SILVER,
    )

    for sign in (-1, 1):
        if sign < 0:
            l = -base_h + 1.02
            r = -base_spine_half - 0.18
        else:
            l = base_spine_half + 0.18
            r = base_h - 1.02

        lobby_grid(a, l, r, base_r, 4)

        add_vertical_fin(
            lobby_frames, a,
            sign * (base_h - 0.505), base_r,
            0.80, lobby_z - 1.43,
            1.00, 0.64,
            material=SILVER, luminous=True,
        )

    da = a + PI / 4.0
    lobby_grid(
        da, -base_diag_half + 1.0,
        base_diag_half - 1.0,
        base_diag_v, 6, dark=True,
    )

    for sign in (-1, 1):
        add_vertical_fin(
            lobby_frames, da,
            sign * (base_diag_half - 0.505),
            base_diag_v, 0.80, lobby_z - 1.43,
            1.00, 0.62, material=SILVER,
        )

    lobby_grid(
        a, -base_clear + 0.085, base_clear - 0.085,
        base_spine_front, 6,
    )

    # 三开间青铜玻璃入口。
    for entrance_index in (-1, 0, 1):
        u = entrance_index * 3.45
        door_half = 1.48

        lobby.block(
            a, u - door_half, u + door_half,
            base_spine_front + 0.19,
            base_spine_front + 0.35,
            0.88, 4.82, BRONZE,
        )

        for side in (-1, 1):
            center = u + side * 0.705

            lobby.panel(
                a, center - 0.62, center + 0.62,
                base_spine_front + 0.368,
                1.00, 4.60, LOBBY_DARK,
            )

            lobby_frames.panel(
                a, center - 0.028, center + 0.028,
                base_spine_front + 0.39,
                1.95, 3.00, IVORY_LINE,
            )

        lobby_frames.panel(
            a, u - door_half, u + door_half,
            base_spine_front + 0.395,
            4.64, 4.78, WARM_LINE,
        )

    # 入口上方层叠式悬挑雨篷。
    canopy_levels = (
        (14.70, 4.05, 0.30, 5.12, 1.91, BRONZE),
        (15.15, 4.30, 0.18, 5.36, 2.00, WARM_LINE),
        (15.43, 4.48, 0.30, 5.60, 2.06, SILVER),
        (14.88, 4.21, 0.16, 5.83, 1.96, DARK_STEEL),
    )

    for width, depth, height, z, offset, material in canopy_levels:
        entrance_objects.append(
            front_box(
                "JM_Entrance_Canopy", a, 0.0,
                base_spine_front + offset, z,
                width, depth, height, material,
            )
        )

    for sign in (-1, 1):
        pos = local_pt(
            a, sign * 6.22,
            base_spine_front + 3.36,
            (0.88 + 4.98) * 0.5,
        )

        entrance_objects.append(
            cyl(
                "JM_Entrance_Support",
                r=0.185, height=4.10,
                loc=pos, material=CHAMPAGNE, verts=8,
            )
        )

        lobby_frames.block(
            a,
            sign * 6.22 - 0.32, sign * 6.22 + 0.32,
            base_spine_front + 3.05,
            base_spine_front + 3.66,
            0.00, 0.94, GRANITE,
        )

    # 门廊台阶，限定在建筑本身范围内。
    for j in range(3):
        lobby.block(
            a, -6.05, 6.05,
            base_spine_front + 0.85,
            base_spine_front + 2.82 - j * 0.48,
            j * 0.293, (j + 1) * 0.293,
            GRANITE,
        )

    # 大厅顶部的水平发光腰线。
    lobby_frames.block(
        a, -base_clear, base_clear,
        base_spine_front - 0.02,
        base_spine_front + 0.42,
        lobby_z - 1.72, lobby_z,
        DARK_STEEL,
    )

    for z, height, material in (
        (lobby_z - 1.48, 0.16, CHAMPAGNE),
        (lobby_z - 0.96, 0.23, IVORY_LINE),
        (lobby_z - 0.46, 0.29, SILVER),
    ):
        lobby_frames.panel(
            a, -base_clear, base_clear,
            base_spine_front + 0.445,
            z, z + height, material,
        )

lobby.bake("JM_06_Granite_Base_and_Lobby")
lobby_frames.bake("JM_07_Lobby_Bronze_Transoms")
join(entrance_objects, "JM_08_Four_Entrance_Canopies")


# ============================================================
# 88层观光厅：八角形高窗、观景带和突出式灯光檐口
# ============================================================

lantern = Acc()
lantern_frames = Acc()
lantern_r = P["lantern_radius"]
lantern_h = lantern_r * K
lantern_z0 = P["observation_z"]
lantern_z1 = P["crown_levels"][0]

lantern.profile(
    lantern_r, lantern_h,
    [
        (lantern_z0,        0.12, STEEL),
        (lantern_z0 + 0.24, 0.84, DARK_STEEL),
        (lantern_z0 + 0.48, 0.84, CROWN_LIGHT),
        (lantern_z0 + 0.67, 0.32, SILVER),
        (lantern_z0 + 0.82, 0.00, CROWN_METAL),
        (lantern_z1 - 1.36, 0.00, RECESS),
        (lantern_z1 - 1.14, 0.37, CROWN_METAL),
        (lantern_z1 - 0.97, 0.37, CROWN_LIGHT),
        (lantern_z1 - 0.76, 0.97, CROWN_METAL),
        (lantern_z1 - 0.52, 1.34, SILVER),
        (lantern_z1 - 0.26, 1.34, CROWN_LIGHT),
        (lantern_z1,        1.09, CROWN_METAL),
    ],
    bottom_mat=STEEL,
    top_mat=CHAMPAGNE,
)

for a in OCTAGON:
    half = lantern_h - 0.39
    count = 5
    step = 2.0 * half / count

    for j in range(count):
        u0 = -half + j * step
        u1 = u0 + step

        material = CROWN_GLASS if j % 2 == 0 else GLASS_WARM[2]

        lantern.panel(
            a, u0 + 0.08, u1 - 0.08,
            lantern_r + 0.035,
            lantern_z0 + 1.00, lantern_z0 + 3.56,
            material,
        )

        lantern.panel(
            a, u0 + 0.08, u1 - 0.08,
            lantern_r + 0.035,
            lantern_z0 + 3.78, lantern_z1 - 1.52,
            CROWN_GLASS if j != 2 else GLASS_COOL[2],
        )

    for j in range(1, count):
        u = -half + j * step
        lantern_frames.block(
            a, u - 0.075, u + 0.075,
            lantern_r - 0.025, lantern_r + 0.21,
            lantern_z0 + 0.76, lantern_z1 - 1.25,
            CROWN_METAL,
        )

    for sign in (-1, 1):
        add_vertical_fin(
            lantern_frames, a, sign * (lantern_h - 0.215),
            lantern_r, lantern_z0 + 0.56, lantern_z1 - 1.07,
            0.40, 0.46, material=SILVER,
            luminous=True, groove=False,
        )

    lantern_frames.panel(
        a, -half, half, lantern_r + 0.26,
        lantern_z0 + 3.57, lantern_z0 + 3.75,
        CHAMPAGNE,
    )

    lantern_frames.panel(
        a, -half, half, lantern_r + 0.275,
        lantern_z0 + 0.87, lantern_z0 + 0.99,
        CROWN_LIGHT,
    )

lantern.bake("JM_09_Observation_Lantern")
lantern_frames.bake("JM_10_Observation_Gallery_Ribs")


# ============================================================
# 层叠式塔冠
# 四层逐级收分的八角形钢构灯笼，外露斜撑、金属格栅与金色檐口
# ============================================================

crown = Acc()
crown_truss = Acc()

for i in range(len(P["crown_levels"]) - 1):
    z0 = P["crown_levels"][i]
    z1 = P["crown_levels"][i + 1]
    r0 = P["crown_radii"][i]
    r1 = P["crown_radii"][i + 1]
    height = z1 - z0
    eave = 1.30 - i * 0.115

    lower = r0 - 0.12
    upper = r1 + 0.19

    crown.loft(
        [
            (z0,        r0 + 0.40, (r0 + 0.40) * K, CROWN_METAL),
            (z0 + 0.23, r0 + 0.40, (r0 + 0.40) * K, CROWN_LIGHT),
            (z0 + 0.43, lower, lower * K, CROWN_METAL),
            (z1 - 1.16, upper, upper * K, RECESS),
            (z1 - 1.02, upper + 0.38, (upper + 0.38) * K, CROWN_METAL),
            (z1 - 0.79, upper + 0.38, (upper + 0.38) * K, CROWN_LIGHT),
            (z1 - 0.51, r1 + eave, (r1 + eave) * K, CROWN_METAL),
            (z1 - 0.30, r1 + eave, (r1 + eave) * K, SILVER),
            (z1 - 0.12, r1 + eave, (r1 + eave) * K, CROWN_LIGHT),
            (z1,        r1 + eave * 0.77, (r1 + eave * 0.77) * K, CROWN_METAL),
        ],
        bottom_mat=BRONZE,
        top_mat=CROWN_METAL,
    )

    low_z = z0 + 0.44
    high_z = z1 - 1.12
    low_h = lower * K
    high_h = upper * K

    for a in OCTAGON:
        normal = face_normal(a)

        # 分格发光的倾斜玻璃幕墙。
        slots = 5 if i < 2 else 4

        for j in range(slots):
            fraction0 = j / slots
            fraction1 = (j + 1) / slots

            low_l = (-1.0 + 2.0 * fraction0) * low_h + 0.12
            low_r = (-1.0 + 2.0 * fraction1) * low_h - 0.12
            high_l = (-1.0 + 2.0 * fraction0) * high_h + 0.095
            high_r = (-1.0 + 2.0 * fraction1) * high_h - 0.095

            crown.sloped_panel(
                a, low_l, low_r, lower + 0.042, low_z,
                high_l, high_r, upper + 0.042, high_z,
                CROWN_GLASS if (j + i) % 3 else CROWN_METAL,
            )

        # 倾斜的八条角柱。
        low_corner = local_pt(a, -low_h, lower + 0.26, low_z - 0.12)
        high_corner = local_pt(a, -high_h, upper + 0.26, high_z + 0.17)

        crown_truss.beam(
            low_corner, high_corner,
            0.36 - i * 0.025, 0.37, SILVER,
            outward=normal,
        )

        # 正立面中央主肋。
        crown_truss.beam(
            local_pt(a, 0.0, lower + 0.25, low_z),
            local_pt(a, 0.0, upper + 0.25, high_z),
            0.215, 0.235, CROWN_LIGHT,
            outward=normal,
        )

        # 上收的对称人字形外露钢构。
        for sign in (-1, 1):
            crown_truss.beam(
                local_pt(
                    a, sign * low_h * 0.86,
                    lower + 0.31, low_z + 0.07,
                ),
                local_pt(
                    a, sign * high_h * 0.135,
                    upper + 0.31, high_z - 0.03,
                ),
                0.205 - i * 0.015, 0.21,
                CROWN_METAL if i < 2 else SILVER,
                outward=normal,
            )

            # 细密的二级金属竖肋。
            f = sign * 0.60
            crown.sloped_panel(
                a,
                f * low_h - 0.067, f * low_h + 0.067,
                lower + 0.125, low_z,
                f * high_h - 0.057, f * high_h + 0.057,
                upper + 0.125, high_z,
                SILVER,
            )

        # 每层塔冠中部的水平格栅。
        for fraction in (0.32, 0.66):
            z = low_z + fraction * (high_z - low_z)
            rr = lower + fraction * (upper - lower)
            hh = rr * K

            crown.panel(
                a, -hh, hh, rr + 0.155,
                z - 0.058, z + 0.058, CROWN_METAL,
            )

crown.bake("JM_11_Four_Tier_Golden_Crown")
crown_truss.bake("JM_12_Exposed_Crown_Trusses")


# ============================================================
# 顶部八角钢构尖塔、分段式天线与航空障碍灯
# ============================================================

spire_objects = []
spire_braces = []

spire_levels = P["spire_levels"]

# 各段底部半径、顶部半径、材质、截面边数。
spire_segments = (
    (370.00, 371.05, 5.30, 5.30, CROWN_METAL, 8),
    (371.05, 371.43, 5.36, 5.36, CROWN_LIGHT, 8),
    (371.43, 378.00, 4.55, 3.15, BRONZE, 8),
    (378.00, 378.36, 3.58, 3.58, CROWN_LIGHT, 8),
    (378.36, 379.12, 3.67, 3.02, CROWN_METAL, 8),
    (379.12, 384.50, 2.80, 1.98, CROWN_METAL, 8),
    (384.50, 384.88, 2.42, 2.42, CROWN_LIGHT, 8),
    (384.88, 385.45, 2.45, 1.63, SILVER, 8),
    (385.45, 390.50, 1.43, 1.08, CROWN_METAL, 12),
    (390.50, 391.10, 1.31, 1.31, CROWN_LIGHT, 12),
    (391.10, 399.00, 1.02, 0.73, SILVER, 12),
    (399.00, 399.50, 0.97, 0.97, CROWN_LIGHT, 12),
    (399.50, 409.00, 0.71, 0.42, SILVER, 12),
    (409.00, 409.42, 0.56, 0.56, IVORY_LINE, 12),
    (409.42, 419.85, 0.40, 0.115, SILVER, 10),
)

for z0, z1, r0, r1, material, sides in spire_segments:
    spire_objects.append(
        cone(
            "JM_Spire_Segment",
            r1=r0, r2=r1, height=z1 - z0,
            loc=(0.0, 0.0, (z0 + z1) * 0.5),
            material=material, verts=sides,
            rot=(0.0, 0.0, PI / sides),
        )
    )

for i, a in enumerate(OCTAGON):
    ca = math.cos(a)
    sa = math.sin(a)

    p0 = (5.05 * ca, 5.05 * sa, 371.31)
    p1 = (3.36 * ca, 3.36 * sa, 378.15)
    p2 = (2.18 * ca, 2.18 * sa, 384.75)

    spire_braces.append(
        tube(
            "JM_Finial_Rib", p0, p1,
            r=0.135, material=CROWN_LIGHT, verts=6,
        )
    )
    spire_braces.append(
        tube(
            "JM_Finial_Rib", p1, p2,
            r=0.11, material=IVORY_LINE, verts=6,
        )
    )

    next_a = a + PI / 4.0
    q1 = (
        3.36 * math.cos(next_a),
        3.36 * math.sin(next_a),
        378.10,
    )

    spire_braces.append(
        tube(
            "JM_Finial_CrossBrace", p0, q1,
            r=0.075, material=CROWN_METAL, verts=5,
        )
    )

# 分段式避雷针的金属箍和红色航空灯。
for z, radius, height, material in (
    (387.20, 1.53, 0.27, CHAMPAGNE),
    (390.82, 1.37, 0.20, RED_LIGHT),
    (395.15, 1.02, 0.21, CHAMPAGNE),
    (402.85, 0.78, 0.19, SILVER),
    (408.85, 0.62, 0.23, RED_LIGHT),
    (414.10, 0.37, 0.18, CHAMPAGNE),
):
    spire_objects.append(
        cyl(
            "JM_Antenna_Collar",
            r=radius, height=height,
            loc=(0.0, 0.0, z),
            material=material, verts=12,
        )
    )

for a in CARDINAL:
    spire_objects.append(
        sphere(
            "JM_Obstacle_Light",
            r=0.175,
            loc=local_pt(a, 0.0, 3.57, 378.42),
            material=RED_LIGHT,
            segments=8, rings=4,
        )
    )

spire_objects.append(
    cyl(
        "JM_Lightning_Rod",
        r=0.105, height=0.40,
        loc=(0.0, 0.0, 420.05),
        material=SILVER, verts=8,
    )
)

spire_objects.append(
    sphere(
        "JM_Tip_Beacon",
        r=0.20,
        loc=(0.0, 0.0, P["height"] - 0.20),
        material=RED_LIGHT,
        segments=10, rings=6,
    )
)

join(spire_objects, "JM_13_Tapered_Antenna_and_Beacons")
join(spire_braces, "JM_14_Octagonal_Finial_Cage")


# ============================================================
# 资产检查
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [o for o in bpy.data.objects if o.type == 'MESH']
triangle_count = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

print(
    "[Jin Mao Tower] floors=%d tiers=%d meshes=%d tris=%d height=%.2fm"
    % (
        P["floor_count"],
        len(tiers) + len(P["crown_levels"]) - 1,
        len(asset_meshes),
        triangle_count,
        P["height"],
    )
)

assert len(asset_meshes) <= 40, "Mesh object budget exceeded"
assert 3000 <= triangle_count <= 40000, "Triangle budget exceeded"


# ============================================================
# 超高层建筑在真实米制尺度下的远裁剪面适配
# 不改变 harness 的镜头、构图、灯光或渲染设置。
# ============================================================

def _ensure_tower_clip_distance(render_scene, *args):
    cam = render_scene.camera
    if cam is not None and cam.type == 'CAMERA':
        cam.data.clip_end = max(cam.data.clip_end, P["height"] * 12.0)


bpy.app.handlers.render_init.append(_ensure_tower_clip_distance)

opts = _parse_args()

try:
    finalize(
        "jin_mao_tower",
        out_dir=opts["out"] or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "renders"
        ),
        views=opts["views"] or "front,threeq",
        samples=int(opts["samples"] or 48),
        ground=False,
    )
finally:
    if _ensure_tower_clip_distance in bpy.app.handlers.render_init:
        bpy.app.handlers.render_init.remove(_ensure_tower_clip_distance)