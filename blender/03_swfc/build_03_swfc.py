import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import random
from bisect import bisect_right
from harness import _parse_args

# ============================================================
# Shanghai World Financial Center / 上海环球金融中心
# 单位：m；原点：建筑底面中心；正立面：-Y；竖直方向：+Z。
#
# 由参考照片及建筑公开尺度估算：
#   建筑高度 492 m，地上 101 层。
#   菱形平面基底的对角线宽度约 73 m。
#   两个相对的弧形切面由底向上展开，形成顶部薄板体量。
#   梯形贯穿开口约 44 m 高，下口 32.8 m，上口 49.6 m。
#   观光层及顶部水平横梁占据最后约 16 m。
# ============================================================

PARAMS = {
    "id": "shanghai_world_financial_center",
    "seed": 492101,
    "height": 492.0,
    "stories": 101,
    "half_width": 36.50,
    "side_tip_half_depth": 1.65,
    "base_cut_half_width": 2.30,
    "roof_half_depth": 6.00,
    "cut_exponent": 2.35,

    "opening_bottom": 432.0,
    "opening_top": 476.0,
    "opening_bottom_width": 32.80,
    "opening_top_width": 49.60,
    "opening_intervals": 11,
    "crown_intervals": 4,

    # (楼层编号，楼层顶标高)
    "floor_datums": (
        (0, 0.0),
        (1, 11.0),
        (4, 27.0),
        (18, 88.0),
        (30, 140.0),
        (42, 192.0),
        (54, 244.0),
        (66, 296.0),
        (78, 348.0),
        (90, 404.0),
        (94, 423.0),
        (96, 432.0),
        (97, 440.0),
        (99, 476.0),
        (100, 484.0),
        (101, 492.0),
    ),

    "mechanical_floors": (5, 18, 30, 42, 54, 66, 78, 90),
    "observation_floors": (94, 95, 96),
    "diagonal_pitch": 2.05,
    "front_pitch": 2.65,
    "mullion_gap": 0.135,
    "glass_offset": 0.034,
    "band_offset": 0.066,
    "frame_offset": 0.100,
    "led_offset": 0.145,

    "corner_frame_width": 1.12,
    "corner_led_width": 0.38,
    "cut_frame_width": 0.62,
    "cut_led_width": 0.265,
    "portal_frame_width": 1.48,
    "portal_led_width": 0.34,

    "lobby_canopy_width": 14.0,
    "lobby_canopy_depth": 3.25,
    "lobby_canopy_height": 6.45,

    # 开启后采用参考图 ref6 的红色外侧灯光方案。
    "red_outline": False,
    "red_side_accent": True,
    "compositor_glow": True,
}

P = PARAMS
H = P["height"]
W = P["half_width"]
TIP = P["side_tip_half_depth"]
K = W + TIP
A0 = P["base_cut_half_width"]
AT = K - P["roof_half_depth"]
OPEN_Z0 = P["opening_bottom"]
OPEN_Z1 = P["opening_top"]
OPEN_W0 = P["opening_bottom_width"] * 0.5
OPEN_W1 = P["opening_top_width"] * 0.5
SQRT2 = math.sqrt(2.0)
ISQRT2 = 1.0 / SQRT2
RNG = random.Random(P["seed"])

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# ============================================================
# 材质：深蓝幕墙、银蓝金属、分区办公窗以及建筑轮廓灯。
# ============================================================

# 名称: (基础色, 金属度, 粗糙度, 自发光色, 自发光强度)
PALETTE = {
    "Spandrel_Navy": (
        (0.009, 0.021, 0.049), 0.52, 0.29,
        (0.003, 0.009, 0.028), 0.42),
    "Spandrel_Cobalt": (
        (0.012, 0.036, 0.087), 0.54, 0.25,
        (0.005, 0.025, 0.077), 0.52),
    "Dark_Core": (
        (0.008, 0.014, 0.026), 0.38, 0.42,
        (0.003, 0.006, 0.015), 0.30),
    "Glass_Midnight": (
        (0.008, 0.022, 0.051), 0.54, 0.19,
        (0.004, 0.012, 0.036), 0.52),
    "Glass_Indigo": (
        (0.012, 0.034, 0.092), 0.57, 0.18,
        (0.007, 0.023, 0.087), 0.64),
    "Glass_Sapphire": (
        (0.014, 0.057, 0.135), 0.51, 0.19,
        (0.011, 0.053, 0.155), 0.75),
    "Glass_Petrol": (
        (0.019, 0.067, 0.094), 0.53, 0.21,
        (0.015, 0.059, 0.084), 0.62),
    "Glass_SilverBlue": (
        (0.065, 0.123, 0.174), 0.54, 0.22,
        (0.045, 0.096, 0.160), 0.70),
    "Glass_UpperBlue": (
        (0.012, 0.078, 0.196), 0.46, 0.19,
        (0.012, 0.103, 0.360), 0.92),
    "Glass_SkyReflection": (
        (0.024, 0.114, 0.252), 0.46, 0.20,
        (0.019, 0.168, 0.460), 0.90),

    "Office_CoolDim": (
        (0.074, 0.138, 0.195), 0.29, 0.28,
        (0.190, 0.350, 0.510), 0.64),
    "Office_Cool": (
        (0.140, 0.245, 0.320), 0.24, 0.28,
        (0.430, 0.710, 0.940), 0.96),
    "Office_White": (
        (0.250, 0.325, 0.370), 0.18, 0.31,
        (0.760, 0.890, 1.000), 1.55),
    "Office_WarmDim": (
        (0.170, 0.132, 0.078), 0.23, 0.31,
        (0.620, 0.435, 0.225), 0.57),
    "Office_Warm": (
        (0.290, 0.219, 0.123), 0.20, 0.30,
        (1.000, 0.750, 0.427), 1.08),
    "Office_Champagne": (
        (0.360, 0.292, 0.192), 0.17, 0.30,
        (1.000, 0.865, 0.645), 1.68),

    "Aluminum_Shadow": (
        (0.037, 0.060, 0.086), 0.78, 0.31,
        (0.012, 0.024, 0.043), 0.34),
    "Aluminum_Blue": (
        (0.091, 0.172, 0.253), 0.77, 0.26,
        (0.043, 0.100, 0.182), 0.51),
    "Aluminum_Silver": (
        (0.245, 0.330, 0.407), 0.79, 0.23,
        (0.085, 0.143, 0.210), 0.48),
    "Portal_Steel": (
        (0.132, 0.222, 0.329), 0.72, 0.24,
        (0.040, 0.118, 0.225), 0.71),
    "Portal_Interior": (
        (0.023, 0.047, 0.085), 0.66, 0.31,
        (0.011, 0.034, 0.089), 0.65),
    "Vent_Black": (
        (0.012, 0.022, 0.036), 0.59, 0.38,
        (0.005, 0.011, 0.023), 0.35),
    "Vent_Fin": (
        (0.084, 0.128, 0.178), 0.73, 0.32,
        (0.030, 0.055, 0.085), 0.47),
    "Roof_Titanium": (
        (0.105, 0.147, 0.197), 0.67, 0.34,
        (0.021, 0.047, 0.087), 0.53),

    "LED_FaintBlue": (
        (0.045, 0.132, 0.240), 0.40, 0.25,
        (0.045, 0.202, 0.480), 0.75),
    "LED_Floor": (
        (0.092, 0.224, 0.355), 0.32, 0.24,
        (0.142, 0.425, 0.780), 1.05),
    "LED_Blue": (
        (0.025, 0.139, 0.420), 0.27, 0.23,
        (0.018, 0.194, 1.000), 2.65),
    "LED_Cyan": (
        (0.064, 0.311, 0.555), 0.24, 0.22,
        (0.051, 0.505, 1.000), 3.25),
    "LED_Ice": (
        (0.245, 0.535, 0.750), 0.20, 0.21,
        (0.350, 0.770, 1.000), 3.40),
    "LED_Pearl": (
        (0.455, 0.570, 0.650), 0.19, 0.24,
        (0.710, 0.880, 1.000), 2.55),
    "LED_White": (
        (0.570, 0.650, 0.710), 0.15, 0.22,
        (0.880, 0.950, 1.000), 4.15),
    "LED_Gold": (
        (0.470, 0.306, 0.127), 0.20, 0.27,
        (1.000, 0.630, 0.255), 2.30),
    "LED_Red": (
        (0.390, 0.015, 0.025), 0.21, 0.23,
        (1.000, 0.012, 0.022), 3.40),
    "LED_RubyDim": (
        (0.157, 0.012, 0.024), 0.30, 0.26,
        (0.720, 0.012, 0.025), 1.35),

    "Lobby_Glass": (
        (0.031, 0.086, 0.120), 0.44, 0.19,
        (0.043, 0.118, 0.155), 0.65),
    "Lobby_Lit": (
        (0.228, 0.191, 0.126), 0.26, 0.25,
        (0.930, 0.706, 0.401), 0.73),
    "Lobby_Bronze": (
        (0.245, 0.171, 0.096), 0.76, 0.27,
        (0.106, 0.064, 0.031), 0.44),
    "Granite": (
        (0.042, 0.054, 0.071), 0.27, 0.44,
        (0.010, 0.017, 0.027), 0.28),
}

M = {}
for key, spec in PALETTE.items():
    base, metal, rough, emission, strength = spec
    M[key] = mat(
        "SWFC_" + key,
        color=base,
        metallic=metal,
        roughness=rough,
        emit=emission,
        emit_strength=strength,
    )

# ============================================================
# 批量网格构建器。曲面、斜切面和幕墙直接按顶点生成，
# 避免为数千块玻璃分别创建 Blender 对象。
# ============================================================

class Acc:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.indices = []
        self.lookup = {}
        self.materials = []
        self.mat_lookup = {}

    def vertex(self, co):
        key = tuple(round(float(c), 6) for c in co)
        i = self.lookup.get(key)
        if i is None:
            i = len(self.vertices)
            self.lookup[key] = i
            self.vertices.append(key)
        return i

    def face(self, points, material, reverse=False):
        ids = [self.vertex(p) for p in points]
        clean = []
        for i in ids:
            if not clean or clean[-1] != i:
                clean.append(i)
        if len(clean) > 1 and clean[0] == clean[-1]:
            clean.pop()
        if len(set(clean)) < 3:
            return
        if reverse:
            clean.reverse()
        if material not in self.mat_lookup:
            self.mat_lookup[material] = len(self.materials)
            self.materials.append(material)
        self.faces.append(clean)
        self.indices.append(self.mat_lookup[material])

    def build(self):
        if not self.faces:
            return None
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        for material in self.materials:
            mesh.materials.append(material)
        mesh.polygons.foreach_set("material_index", self.indices)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


shell = Acc("SWFC_01_Continuous_Structural_Shell")
glazing = Acc("SWFC_02_Office_Curtain_Wall")
front_glazing = Acc("SWFC_03_Curved_Cut_Glazing")
spandrels = Acc("SWFC_04_Transoms_and_Spandrels")
mechanicals = Acc("SWFC_05_Refuge_and_Mechanical_Floors")
frames = Acc("SWFC_06_Sweeping_Silver_Mullions")
lights = Acc("SWFC_07_Architectural_Light_Ribbons")
portal = Acc("SWFC_08_Trapezoid_Opening_Cladding")
crown = Acc("SWFC_09_Observation_Crown")
lobby = Acc("SWFC_10_Lobby_Glazing")
details = Acc("SWFC_11_Facade_Details")

# ============================================================
# 楼层标高与水平截面。
# ============================================================

def lerp(a, b, t):
    return a + (b - a) * t


def floor_height(n):
    datums = P["floor_datums"]
    for (f0, z0), (f1, z1) in zip(datums[:-1], datums[1:]):
        if f0 <= n <= f1:
            return lerp(z0, z1, (n - f0) / (f1 - f0))
    return H


STORY_Z = [floor_height(i) for i in range(P["stories"] + 1)]

LEVELS = list(STORY_Z[:97])
LEVELS.extend(
    lerp(OPEN_Z0, OPEN_Z1, i / P["opening_intervals"])
    for i in range(1, P["opening_intervals"] + 1)
)
LEVELS.extend(
    lerp(OPEN_Z1, H, i / P["crown_intervals"])
    for i in range(1, P["crown_intervals"] + 1)
)

CUTS = [
    A0 + (AT - A0) * (z / H) ** P["cut_exponent"]
    for z in LEVELS
]


def cut(z):
    if z <= 0.0:
        return CUTS[0]
    if z >= H:
        return CUTS[-1]
    i = min(len(LEVELS) - 2, max(0, bisect_right(LEVELS, z) - 1))
    t = (z - LEVELS[i]) / (LEVELS[i + 1] - LEVELS[i])
    return lerp(CUTS[i], CUTS[i + 1], t)


def depth(z):
    return K - cut(z)


def hole(z):
    t = max(0.0, min(1.0, (z - OPEN_Z0) / (OPEN_Z1 - OPEN_Z0)))
    return lerp(OPEN_W0, OPEN_W1, t)


def central_split(z):
    if z < OPEN_Z0:
        return cut(z) * OPEN_W0 / cut(OPEN_Z0)
    if z > OPEN_Z1:
        return cut(z) * OPEN_W1 / cut(OPEN_Z1)
    return hole(z)


def ring(z):
    a = cut(z)
    b = depth(z)
    c = central_split(z)
    return [
        (-a, -b, z),
        (-c, -b, z),
        ( c, -b, z),
        ( a, -b, z),
        ( W, -TIP, z),
        ( W,  TIP, z),
        ( a,  b, z),
        ( c,  b, z),
        (-c,  b, z),
        (-a,  b, z),
        (-W,  TIP, z),
        (-W, -TIP, z),
    ]


RINGS = [ring(z) for z in LEVELS]

# ============================================================
# 主体：封闭的连续实体，顶部开口不是贴图或黑色面片。
# 环形截面在开口区分成左右两条真实结构腿。
# ============================================================

for i in range(len(LEVELS) - 1):
    z0, z1 = LEVELS[i], LEVELS[i + 1]
    r0, r1 = RINGS[i], RINGS[i + 1]
    in_opening = z0 >= OPEN_Z0 - 1e-6 and z1 <= OPEN_Z1 + 1e-6

    for j in range(12):
        if in_opening and j in (1, 7):
            continue
        j1 = (j + 1) % 12
        if j in (4, 10):
            material = M["Aluminum_Shadow"]
        elif j in (0, 1, 2, 6, 7, 8):
            material = M["Spandrel_Cobalt"]
        else:
            material = M["Spandrel_Navy"]

        shell.face(
            [r0[j], r0[j1], r1[j1], r1[j]],
            material,
        )

    if in_opening:
        shell.face(
            [r0[1], r0[8], r1[8], r1[1]],
            M["Portal_Interior"],
        )
        shell.face(
            [r0[7], r0[2], r1[2], r1[7]],
            M["Portal_Interior"],
        )

# 底面与屋面。
shell.face(RINGS[0], M["Granite"], reverse=True)
shell.face(RINGS[-1], M["Roof_Titanium"])

# 开口的下槛和顶部横梁底面，分别朝上和朝下。
r_sill = RINGS[LEVELS.index(OPEN_Z0)]
r_head = RINGS[LEVELS.index(OPEN_Z1)]

shell.face(
    [r_sill[1], r_sill[2], r_sill[7], r_sill[8]],
    M["Portal_Steel"],
)
shell.face(
    [r_head[1], r_head[8], r_head[7], r_head[2]],
    M["Portal_Interior"],
)

# ============================================================
# 幕墙局部坐标。
#
# face=(0,sy)  表示弧形切面，u 为世界 X 坐标。
# face=(sx,sy) 表示四块菱形斜立面，u 为 X 的绝对值。
# ============================================================

FRONT_FACES = [(0, -1), (0, 1)]
DIAG_FACES = [(sx, sy) for sy in (-1, 1) for sx in (-1, 1)]


def value(v, z):
    return v(z) if callable(v) else v


def skin_point(face, u, z, offset=0.0):
    sx, sy = face
    if sx == 0:
        return (u, sy * (depth(z) + offset), z)
    return (
        sx * (u + offset * ISQRT2),
        sy * (K - u + offset * ISQRT2),
        z,
    )


def skin_quad(acc, face, lo0, hi0, lo1, hi1,
              z0, z1, material, offset=0.0):
    if z1 - z0 < 1e-5:
        return
    if hi0 - lo0 < 1e-5 and hi1 - lo1 < 1e-5:
        return
    sx, sy = face
    acc.face(
        [
            skin_point(face, lo0, z0, offset),
            skin_point(face, hi0, z0, offset),
            skin_point(face, hi1, z1, offset),
            skin_point(face, lo1, z1, offset),
        ],
        material,
        reverse=((sx if sx else 1) * sy > 0),
    )


def patch(acc, face, lo, hi, z0, z1, material, offset=0.0):
    skin_quad(
        acc, face,
        value(lo, z0), value(hi, z0),
        value(lo, z1), value(hi, z1),
        z0, z1, material, offset,
    )


def outer_bounds(face, inset=0.0):
    sx, sy = face
    if sx == 0:
        return (
            lambda z: -cut(z) + inset,
            lambda z: cut(z) - inset,
        )
    return (
        lambda z: cut(z) + inset,
        W - inset,
    )


def face_band(acc, face, z0, z1, material,
              offset=0.0, inset=0.0):
    lo, hi = outer_bounds(face, inset)
    patch(acc, face, lo, hi, z0, z1, material, offset)


def signed_interval(sign, low, high):
    if sign > 0:
        return low, high
    return (
        lambda z: -value(high, z),
        lambda z: -value(low, z),
    )


def edge_band(acc, face, sign, low, high,
              z0, z1, material, offset):
    lo, hi = signed_interval(sign, low, high)
    patch(acc, face, lo, hi, z0, z1, material, offset)


def clip_cell(left, right, low, high):
    if high <= low:
        return low, low
    return min(high, max(low, left)), min(high, max(low, right))


def weighted_choice(items):
    t = RNG.random()
    total = 0.0
    for key, weight in items:
        total += weight
        if t <= total:
            return M[key]
    return M[items[-1][0]]


DARK_OFFICE = (
    ("Glass_Midnight", 0.33),
    ("Glass_Indigo", 0.31),
    ("Glass_Sapphire", 0.15),
    ("Glass_Petrol", 0.14),
    ("Glass_SilverBlue", 0.07),
)

DARK_CENTRAL = (
    ("Glass_Indigo", 0.29),
    ("Glass_Sapphire", 0.33),
    ("Glass_Midnight", 0.23),
    ("Glass_Petrol", 0.09),
    ("Glass_SilverBlue", 0.06),
)

UPPER_CENTRAL = (
    ("Glass_UpperBlue", 0.42),
    ("Glass_SkyReflection", 0.23),
    ("Glass_Sapphire", 0.27),
    ("Glass_Indigo", 0.08),
)

LIT_OFFICE = (
    ("Office_CoolDim", 0.29),
    ("Office_Cool", 0.21),
    ("Office_White", 0.10),
    ("Office_WarmDim", 0.19),
    ("Office_Warm", 0.15),
    ("Office_Champagne", 0.06),
)

LIT_HOTEL = (
    ("Office_WarmDim", 0.30),
    ("Office_Warm", 0.30),
    ("Office_Champagne", 0.13),
    ("Office_CoolDim", 0.15),
    ("Office_Cool", 0.09),
    ("Office_White", 0.03),
)

LIT_SKY = (
    ("Glass_SkyReflection", 0.23),
    ("Office_CoolDim", 0.25),
    ("Office_Cool", 0.30),
    ("Office_White", 0.17),
    ("LED_Floor", 0.05),
)


def draw_window_row(acc, face, lo, hi, z0, z1,
                    pitch, floor_no, style="office"):
    if z1 <= z0:
        return

    low0, low1 = value(lo, z0), value(lo, z1)
    high0, high1 = value(hi, z0), value(hi, z1)

    if max(high0 - low0, high1 - low1) < 0.18:
        return

    sx, sy = face
    origin = -pitch * 0.5 if sx == 0 else W - 0.92
    gap = P["mullion_gap"] * (1.0 if sx == 0 else ISQRT2)

    first = math.floor((min(low0, low1) - origin) / pitch)
    last = math.floor((max(high0, high1) - origin) / pitch)

    if style == "lobby":
        density = 0.48
    elif style == "crown":
        density = 0.62
    elif style == "observation":
        density = 0.58
    elif style == "portal":
        density = 0.18
    elif floor_no >= 79:
        density = RNG.uniform(0.14, 0.36)
    else:
        density = RNG.uniform(0.16, 0.42)

    if floor_no % 11 == 3:
        density *= 0.55

    run_left = 0
    lit = False
    material = M["Glass_Midnight"]

    for cell in range(first, last + 1):
        left = origin + cell * pitch + gap * 0.5
        right = origin + (cell + 1) * pitch - gap * 0.5

        u00, u01 = clip_cell(left, right, low0, high0)
        u10, u11 = clip_cell(left, right, low1, high1)

        if max(u01 - u00, u11 - u10) < 0.10:
            continue

        if run_left <= 0:
            lit = RNG.random() < density

            if style == "lobby":
                material = M["Lobby_Lit"] if lit else M["Lobby_Glass"]
                run_left = RNG.randint(1, 3)

            elif style in ("crown", "observation"):
                material = weighted_choice(LIT_SKY if lit else UPPER_CENTRAL)
                run_left = RNG.randint(1, 3)

            elif style == "portal":
                material = M["Glass_SkyReflection"] if lit else weighted_choice(UPPER_CENTRAL)
                run_left = RNG.randint(1, 2)

            elif sx == 0 and floor_no >= 68:
                material = weighted_choice(LIT_SKY if lit else UPPER_CENTRAL)
                run_left = RNG.randint(1, 4)

            elif lit:
                material = weighted_choice(LIT_HOTEL if floor_no >= 79 else LIT_OFFICE)
                run_left = RNG.randint(1, 3 if floor_no >= 79 else 4)

            else:
                material = weighted_choice(DARK_CENTRAL if sx == 0 else DARK_OFFICE)
                run_left = RNG.randint(1, 5)

        run_left -= 1

        # 大面玻璃上的纵向反射分区。
        use_mat = material
        if not lit and style == "office" and sx != 0:
            if (abs(cell) + (1 if sx > 0 else 3)) % 9 == 0:
                use_mat = M["Glass_SilverBlue"] if floor_no < 68 else M["Glass_Sapphire"]

        skin_quad(
            acc, face,
            u00, u01, u10, u11, z0, z1, use_mat,
            P["glass_offset"],
        )

        # 局部办公室天花灯：与窗面分离，避免整片均匀发光。
        if (lit and style == "office"
                and RNG.random() < 0.32
                and min(u01 - u00, u11 - u10) > 0.65):
            za = lerp(z0, z1, 0.82)
            zb = lerp(z0, z1, 0.91)
            l0 = lerp(u00, u10, 0.82)
            r0 = lerp(u01, u11, 0.82)
            l1 = lerp(u00, u10, 0.91)
            r1 = lerp(u01, u11, 0.91)

            warm = use_mat in (
                M["Office_WarmDim"],
                M["Office_Warm"],
                M["Office_Champagne"],
            )
            skin_quad(
                details, face,
                l0 + 0.12, r0 - 0.12,
                l1 + 0.12, r1 - 0.12,
                za, zb,
                M["Office_Champagne"] if warm else M["Office_White"],
                P["glass_offset"] + 0.015,
            )


# ============================================================
# 首层挑高大堂。
# ============================================================

for face in DIAG_FACES + FRONT_FACES:
    sx, sy = face
    lo, hi = outer_bounds(face, 0.52)
    if sx:
        hi = W - 1.13

    face_band(
        lobby, face, 0.06, 0.76,
        M["Granite"], 0.065, 0.06,
    )

    draw_window_row(
        lobby, face, lo, hi, 0.82, 6.27,
        1.65 if sx else 1.56, 1, "lobby",
    )
    draw_window_row(
        lobby, face, lo, hi, 6.58, 10.47,
        1.65 if sx else 1.56, 1, "lobby",
    )

    for za, zb, material in (
        (0.74, 0.85, "Aluminum_Silver"),
        (6.27, 6.57, "Lobby_Bronze"),
        (10.48, 10.79, "Aluminum_Silver"),
        (10.79, 10.94, "LED_Pearl"),
    ):
        face_band(
            lobby, face, za, zb, M[material],
            P["band_offset"], 0.12,
        )

# ============================================================
# 标准层、酒店层、避难层与低位观景层。
# ============================================================

for floor_no in range(2, 97):
    z0, z1 = STORY_Z[floor_no - 1], STORY_Z[floor_no]
    h = z1 - z0
    is_mech = floor_no in P["mechanical_floors"]
    is_obs = floor_no in P["observation_floors"]

    for face in DIAG_FACES + FRONT_FACES:
        sx, sy = face

        if sx:
            lo = lambda z: cut(z) + 0.50
            hi = W - P["corner_frame_width"] - 0.09
        else:
            lo, hi = outer_bounds(face, 0.53)

        # 设备层：暗色百叶、金属翅片和成对水平灯带。
        if is_mech:
            patch(
                mechanicals, face, lo, hi,
                z0 + 0.22, z1 - 0.27,
                M["Vent_Black"], 0.038,
            )

            for k in range(6):
                za = z0 + h * (0.155 + 0.119 * k)
                zb = za + min(0.115, h * 0.029)
                patch(
                    mechanicals, face, lo, hi,
                    za, zb, M["Vent_Fin"], 0.081,
                )

            face_band(
                mechanicals, face,
                z0 + 0.05, z0 + 0.23,
                M["Aluminum_Blue"], 0.085, 0.20,
            )
            face_band(
                mechanicals, face,
                z1 - 0.43, z1 - 0.21,
                M["Aluminum_Silver"], 0.085, 0.20,
            )
            face_band(
                lights, face,
                z1 - 0.20, z1 - 0.055,
                M["LED_Pearl"] if floor_no in (18, 42, 66, 90)
                else M["LED_Floor"],
                0.115, 0.25,
            )
            continue

        glass_bottom = z0 + h * (0.145 if is_obs else 0.185)
        glass_top = z1 - h * (0.105 if is_obs else 0.155)

        if sx == 0:
            pitch = P["front_pitch"]
            acc = front_glazing
        else:
            pitch = P["diagonal_pitch"]
            acc = glazing

        draw_window_row(
            acc, face, lo, hi,
            glass_bottom, glass_top,
            pitch, floor_no,
            "observation" if is_obs else "office",
        )

        # 逐层金属压条，在远景形成细密的楼板水平分割。
        patch(
            spandrels, face, lo, hi,
            z1 - 0.29, z1 - 0.115,
            M["Aluminum_Blue"] if sx else M["Aluminum_Silver"],
            P["band_offset"],
        )

        if is_obs:
            band_material = M["LED_Pearl"] if floor_no == 94 else M["LED_Ice"]
            band_height = 0.27
        elif sx == 0 and floor_no >= 68:
            band_material = M["LED_Floor"] if floor_no % 3 else M["LED_Cyan"]
            band_height = 0.15 if floor_no % 3 else 0.20
        elif floor_no % 6 == 0:
            band_material = M["LED_Floor"] if sx else M["LED_Pearl"]
            band_height = 0.135
        else:
            band_material = M["LED_FaintBlue"]
            band_height = 0.095

        patch(
            lights, face, lo, hi,
            z1 - band_height - 0.015, z1 - 0.015,
            band_material, 0.091,
        )

        # 上段中央玻璃切面的蓝色反射带。
        if sx == 0 and 74 <= floor_no <= 93 and floor_no % 2 == 0:
            patch(
                lights, face, lo, hi,
                glass_bottom - 0.16, glass_bottom - 0.045,
                M["LED_Floor"], 0.079,
            )

# ============================================================
# 连续的弧线切面边框，以及两侧垂直刀锋式外缘。
# ============================================================

for i in range(len(LEVELS) - 1):
    z0, z1 = LEVELS[i], LEVELS[i + 1]
    for sy in (-1, 1):
        front = (0, sy)

        for sx in (-1, 1):
            diagonal = (sx, sy)

            # 弧形切面正面的铝合金收边。
            edge_band(
                frames, front, sx,
                lambda z: cut(z) - P["cut_frame_width"],
                lambda z: cut(z) - 0.015,
                z0, z1, M["Portal_Steel"], 0.096,
            )

            # 相邻斜面上的金属包边。
            patch(
                frames, diagonal,
                lambda z: cut(z) + 0.012,
                lambda z: cut(z) + 0.49,
                z0, z1, M["Aluminum_Silver"], 0.092,
            )

            # 两侧展开曲线从基部细线逐渐过渡到上部冰蓝亮线。
            if z0 < 140.0:
                seam_mat = M["LED_FaintBlue"]
            elif z0 < 300.0:
                seam_mat = M["LED_Floor"]
            elif z0 < OPEN_Z0:
                seam_mat = M["LED_Cyan"]
            else:
                seam_mat = M["LED_Ice"]

            edge_band(
                lights, front, sx,
                lambda z: cut(z) - 0.39,
                lambda z: cut(z) - 0.39 + P["cut_led_width"],
                z0, z1, seam_mat, P["led_offset"],
            )

            if z0 >= 300.0:
                patch(
                    lights, diagonal,
                    lambda z: cut(z) + 0.115,
                    lambda z: cut(z) + 0.255,
                    z0, z1,
                    M["LED_Blue"], 0.139,
                )

# 垂直外侧框架采用整高面片，保证从基座至屋顶无断缝。
for sx, sy in DIAG_FACES:
    face = (sx, sy)

    patch(
        frames, face,
        W - P["corner_frame_width"], W - 0.025,
        0.02, H, M["Aluminum_Blue"], 0.102,
    )
    patch(
        frames, face,
        W - 0.35, W - 0.045,
        0.02, H, M["Aluminum_Silver"], 0.126,
    )

    edge_mat = M["LED_Red"] if P["red_outline"] else M["LED_Cyan"]

    patch(
        lights, face,
        W - 0.80, W - 0.80 + P["corner_led_width"],
        0.76, H - 0.06, edge_mat, 0.154,
    )

    patch(
        lights, face,
        W - 1.105, W - 0.975,
        10.95, H - 0.06, M["LED_Blue"], 0.151,
    )

    # 次级纵向铝合金龙骨，在切面扩展到相应位置时停止。
    for k in range(1, 5):
        u = W - 1.13 - k * P["diagonal_pitch"] * 3.0

        if u <= A0 + 0.5:
            continue

        end_z = H
        limit = u - 0.55
        if limit < AT:
            end_z = H * ((limit - A0) / (AT - A0)) ** (
                1.0 / P["cut_exponent"]
            )
        if end_z <= 12.0:
            continue

        patch(
            frames, face, u - 0.065, u + 0.065,
            11.0, end_z,
            M["Aluminum_Blue"], 0.068,
        )

# ============================================================
# 顶部开口的左右两条结构腿。
# ============================================================

opening_levels = [z for z in LEVELS if OPEN_Z0 <= z <= OPEN_Z1]

for i in range(len(opening_levels) - 1):
    z0, z1 = opening_levels[i], opening_levels[i + 1]
    h = z1 - z0

    for sy in (-1, 1):
        front = (0, sy)

        for sx in (-1, 1):
            diagonal = (sx, sy)

            # 外侧菱形立面的延续。
            draw_window_row(
                crown, diagonal,
                lambda z: cut(z) + 0.53,
                W - 1.20,
                z0 + 0.62, z1 - 0.57,
                1.70, 97 + i, "portal",
            )

            patch(
                spandrels, diagonal,
                lambda z: cut(z) + 0.50,
                W - 1.16,
                z1 - 0.30, z1 - 0.10,
                M["Aluminum_Blue"], 0.084,
            )

            # 正面结构腿玻璃，严格限制在开口以外。
            lo, hi = signed_interval(
                sx,
                lambda z: hole(z) + P["portal_frame_width"] + 0.10,
                lambda z: cut(z) - 0.69,
            )

            draw_window_row(
                crown, front, lo, hi,
                z0 + 0.55, z1 - 0.60,
                1.65, 97 + i, "portal",
            )

            patch(
                spandrels, front, lo, hi,
                z1 - 0.37, z1 - 0.12,
                M["Aluminum_Blue"], 0.085,
            )

            # 斜向开口边框：宽钢板、深蓝阴缝、冰蓝灯芯。
            edge_band(
                portal, front, sx,
                lambda z: hole(z),
                lambda z: hole(z) + P["portal_frame_width"],
                z0, z1, M["Portal_Steel"], 0.104,
            )

            edge_band(
                portal, front, sx,
                lambda z: hole(z) + 0.13,
                lambda z: hole(z) + 0.69,
                z0, z1, M["Aluminum_Shadow"], 0.126,
            )

            edge_band(
                lights, front, sx,
                lambda z: hole(z) + 0.185,
                lambda z: hole(z) + 0.185 + P["portal_led_width"],
                z0, z1, M["LED_Ice"], 0.161,
            )

            edge_band(
                lights, front, sx,
                lambda z: hole(z) + 1.08,
                lambda z: hole(z) + 1.26,
                z0, z1, M["LED_Blue"], 0.155,
            )

            # 真实开口内壁上的金属包边与纵向光带。
            def inner_point(zz, yy, inset):
                return (sx * (hole(zz) - inset), sy * yy, zz)

            def inner_strip(low, high, mat_name, inset):
                portal.face(
                    [
                        inner_point(z0, value(low, z0), inset),
                        inner_point(z0, value(high, z0), inset),
                        inner_point(z1, value(high, z1), inset),
                        inner_point(z1, value(low, z1), inset),
                    ],
                    M[mat_name],
                    reverse=(sx == sy),
                )

            inner_strip(
                lambda z: depth(z) - 1.23,
                lambda z: depth(z) - 0.035,
                "Portal_Steel", 0.047,
            )
            inner_strip(
                lambda z: depth(z) - 0.63,
                lambda z: depth(z) - 0.25,
                "LED_Blue", 0.080,
            )
            inner_strip(
                0.08, 0.29,
                "Aluminum_Silver", 0.038,
            )

            # 内壁的横向拼缝，强化贯穿式开口的深度。
            if i > 0:
                za = z0 + 0.025
                zb = z0 + 0.145
                portal.face(
                    [
                        inner_point(za, 0.28, 0.055),
                        inner_point(za, depth(za) - 1.21, 0.055),
                        inner_point(zb, depth(zb) - 1.21, 0.055),
                        inner_point(zb, 0.28, 0.055),
                    ],
                    M["Aluminum_Blue"],
                    reverse=(sx == sy),
                )

# ============================================================
# 顶部水平横梁：连续玻璃观光廊、金属压顶和冰蓝水平灯带。
# ============================================================

crown_levels = [z for z in LEVELS if z >= OPEN_Z1]

for i in range(len(crown_levels) - 1):
    z0, z1 = crown_levels[i], crown_levels[i + 1]
    h = z1 - z0

    for face in FRONT_FACES + DIAG_FACES:
        sx, sy = face
        if sx:
            lo = lambda z: cut(z) + 0.52
            hi = W - 1.19
            pitch = 1.55
        else:
            lo, hi = outer_bounds(face, 0.66)
            pitch = 2.15

        draw_window_row(
            crown, face, lo, hi,
            z0 + h * 0.20, z1 - h * 0.19,
            pitch, 100 + i, "crown",
        )

        patch(
            crown, face, lo, hi,
            z0 + 0.075, z0 + 0.49,
            M["Portal_Steel"], 0.093,
        )
        patch(
            crown, face, lo, hi,
            z1 - 0.47, z1 - 0.12,
            M["Aluminum_Silver"], 0.097,
        )

        band_mat = (
            M["LED_Ice"] if i == 0
            else M["LED_Cyan"] if i == 2
            else M["LED_Floor"]
        )
        patch(
            lights, face, lo, hi,
            z1 - 0.235, z1 - 0.025,
            band_mat, 0.152,
        )

        if sx == 0:
            # 上下两层亮线与中央深色横梁形成明显的冠部层次。
            patch(
                lights, face, lo, hi,
                z0 + 0.46, z0 + 0.61,
                M["LED_Pearl"] if i == 0 else M["LED_Blue"],
                0.126,
            )

for sy in (-1, 1):
    face = (0, sy)

    # 冠部竖向窗框分组。
    for k in range(-6, 7):
        x = k * 4.30
        patch(
            crown, face, x - 0.095, x + 0.095,
            OPEN_Z1 + 0.60, H - 0.65,
            M["Aluminum_Silver"], 0.107,
        )

    for z0, z1, material, offset in (
        (OPEN_Z1, OPEN_Z1 + 0.36, "LED_Ice", 0.170),
        (OPEN_Z1 + 0.36, OPEN_Z1 + 0.77, "Portal_Steel", 0.140),
        (H - 1.06, H - 0.51, "Aluminum_Silver", 0.142),
        (H - 0.50, H - 0.16, "LED_Red" if P["red_outline"] else "LED_Ice", 0.174),
        (H - 0.15, H, "Roof_Titanium", 0.151),
    ):
        face_band(crown, face, z0, z1, M[material], offset, 0.10)

# ============================================================
# 创建批量幕墙网格。
# ============================================================

asset_objects = []

for batch in (
    shell, glazing, front_glazing, spandrels,
    mechanicals, frames, lights, portal, crown,
    lobby, details,
):
    obj = batch.build()
    if obj is not None:
        asset_objects.append(obj)


def joined_group(objects, name):
    obj = join(objects, name)
    if obj is not None:
        asset_objects.append(obj)
    return obj


# ============================================================
# 实体金属收边及侧向垂直灯柱。
# 使用 harness 的 box / cyl / tube / sphere，并分组合并。
# ============================================================

side_objects = []

for sx in (-1, 1):
    side_objects.append(
        box(
            "SWFC_Side_Spine",
            (0.19, TIP * 1.77, H - 0.10),
            (sx * (W + 0.032), 0.0, H * 0.5),
            M["Aluminum_Shadow"],
        )
    )

    for sy in (-1, 1):
        side_objects.append(
            box(
                "SWFC_Side_Chrome_Edge",
                (0.23, 0.27, H - 0.14),
                (sx * (W + 0.062), sy * (TIP - 0.19), H * 0.5),
                M["Aluminum_Silver"],
            )
        )
        side_objects.append(
            box(
                "SWFC_Side_Ice_Edge",
                (0.10, 0.19, H - 0.55),
                (sx * (W + 0.194), sy * (TIP - 0.20), H * 0.5),
                M["LED_Red"] if P["red_outline"] else M["LED_Blue"],
            )
        )

    side_objects.append(
        box(
            "SWFC_Side_Center_Inlay",
            (0.10, 0.32, H - 1.10),
            (sx * (W + 0.166), 0.0, H * 0.5),
            M["LED_RubyDim"] if P["red_side_accent"] else M["LED_Cyan"],
        )
    )

    for n in P["mechanical_floors"] + (94, 96):
        z = STORY_Z[n] - 0.20
        side_objects.append(
            box(
                "SWFC_Spine_Separator",
                (0.14, 2.0 * TIP - 0.24, 0.26),
                (sx * (W + 0.218), 0.0, z),
                M["LED_Pearl"],
            )
        )

joined_group(side_objects, "SWFC_12_Vertical_Edge_Spines")

# ============================================================
# 梯形开口下槛、横梁底部、观光廊和内部照明设备。
# 不跨越开口中部，不设置任何遮挡负空间的玻璃或假墙。
# ============================================================

portal_objects = []

for sy in (-1, 1):
    y_sill = sy * depth(OPEN_Z0)
    y_head = sy * depth(OPEN_Z1)

    portal_objects.append(
        box(
            "SWFC_Opening_Sill_Steel",
            (2.0 * OPEN_W0 + 3.10, 0.56, 0.86),
            (0.0, y_sill, OPEN_Z0 - 0.43),
            M["Portal_Steel"],
        )
    )
    portal_objects.append(
        box(
            "SWFC_Opening_Sill_LED",
            (2.0 * OPEN_W0 + 1.74, 0.15, 0.27),
            (0.0, y_sill + sy * 0.335, OPEN_Z0 - 0.20),
            M["LED_Ice"],
        )
    )
    portal_objects.append(
        box(
            "SWFC_Opening_Sill_Lower_Reveal",
            (2.0 * OPEN_W0 + 3.0, 0.13, 0.17),
            (0.0, y_sill + sy * 0.32, OPEN_Z0 - 0.76),
            M["LED_Blue"],
        )
    )

    portal_objects.append(
        box(
            "SWFC_Skybridge_Underside_Trim",
            (2.0 * OPEN_W1 + 2.50, 0.58, 0.66),
            (0.0, y_head, OPEN_Z1 + 0.33),
            M["Portal_Steel"],
        )
    )
    portal_objects.append(
        box(
            "SWFC_Skybridge_Lip",
            (2.0 * OPEN_W1 + 1.30, 0.16, 0.23),
            (0.0, y_head + sy * 0.34, OPEN_Z1 + 0.14),
            M["LED_Pearl"],
        )
    )

    # 下槛上的点状灯具。
    lamp_count = 9
    for j in range(lamp_count):
        x = lerp(
            -OPEN_W0 + 1.20,
            OPEN_W0 - 1.20,
            j / (lamp_count - 1),
        )

        portal_objects.append(
            box(
                "SWFC_Sill_Lamp_Housing",
                (0.93, 0.54, 0.42),
                (x, y_sill - sy * 0.50, OPEN_Z0 + 0.21),
                M["Aluminum_Shadow"],
            )
        )
        portal_objects.append(
            box(
                "SWFC_Sill_Lamp",
                (0.68, 0.17, 0.25),
                (x, y_sill - sy * 0.205, OPEN_Z0 + 0.28),
                M["LED_White"],
            )
        )

    # 开口内表面横向行走通道与嵌入式照明。
    for fraction in (0.36, 0.77):
        portal_objects.append(
            box(
                "SWFC_Sill_Deck_Inlay",
                (2.0 * OPEN_W0 - 0.66, 0.25, 0.072),
                (0.0, sy * depth(OPEN_Z0) * fraction, OPEN_Z0 + 0.037),
                M["Aluminum_Silver"],
            )
        )
        portal_objects.append(
            box(
                "SWFC_Ceiling_Light",
                (2.0 * OPEN_W1 - 1.0, 0.34, 0.095),
                (0.0, sy * depth(OPEN_Z1) * fraction, OPEN_Z1 - 0.047),
                M["LED_Floor"],
            )
        )

# 横梁底部的横向分隔肋。
for j in range(-5, 6):
    portal_objects.append(
        box(
            "SWFC_Skybridge_Soffit_Rib",
            (0.21, 2.0 * depth(OPEN_Z1) - 0.65, 0.14),
            (j * 4.05, 0.0, OPEN_Z1 - 0.07),
            M["Aluminum_Blue"],
        )
    )

joined_group(portal_objects, "SWFC_13_Skybridge_and_Opening_Trim")

# ============================================================
# 低调的屋顶金属压条、航空障碍灯、屋面检修盖板。
# 全部构件保持在 492 m 设计总高之内。
# ============================================================

roof_objects = []

for sy in (-1, 1):
    roof_objects.append(
        box(
            "SWFC_Roof_Coping",
            (2.0 * AT - 0.26, 0.42, 0.28),
            (0.0, sy * (depth(H) - 0.125), H - 0.14),
            M["Aluminum_Silver"],
        )
    )
    roof_objects.append(
        box(
            "SWFC_Roof_Hairline",
            (2.0 * AT - 0.44, 0.12, 0.16),
            (0.0, sy * (depth(H) + 0.13), H - 0.105),
            M["LED_Cyan"],
        )
    )

    for sx in (-1, 1):
        x = sx * (AT - 0.57)
        y = sy * (depth(H) + 0.24)

        roof_objects.append(
            cyl(
                "SWFC_Aviation_Beacon_Base",
                r=0.30, height=0.36,
                loc=(x, y, H - 0.59),
                material=M["Aluminum_Shadow"],
                verts=10,
            )
        )
        roof_objects.append(
            sphere(
                "SWFC_Aviation_Beacon",
                r=0.245,
                loc=(x, y, H - 0.27),
                material=M["LED_Red"],
                segments=10,
                rings=5,
                scale=(1.0, 1.0, 0.92),
            )
        )

for sx in (-1, 1):
    for sy in (-1, 1):
        roof_objects.append(
            tube(
                "SWFC_Roof_Diagonal_Fascia",
                (sx * (AT - 0.02), sy * depth(H), H - 0.32),
                (sx * (W - 0.04), sy * TIP, H - 0.32),
                r=0.158,
                material=M["LED_Ice"],
                verts=8,
            )
        )

joined_group(roof_objects, "SWFC_14_Roof_Coping_and_Beacons")

# ============================================================
# 四个斜立面上与主体一体化的入口雨棚、玻璃门与金属柱。
# 构件不超出主体的整体宽度和深度范围。
# ============================================================

def lobby_local(sx, sy, along, outward, z):
    u = (W + A0) * 0.5
    cx = sx * u
    cy = sy * (K - u)
    return (
        cx + sy * ISQRT2 * along + sx * ISQRT2 * outward,
        cy - sx * ISQRT2 * along + sy * ISQRT2 * outward,
        z,
    )


for sx, sy in DIAG_FACES:
    entry = []
    rz = math.atan2(-sx, sy)
    canopy_w = P["lobby_canopy_width"]
    canopy_d = P["lobby_canopy_depth"]
    canopy_z = P["lobby_canopy_height"]

    def entry_box(name, size, along, outward, z, material):
        obj = box(
            name,
            size=size,
            loc=lobby_local(sx, sy, along, outward, z),
            material=M[material],
            rot=(0.0, 0.0, rz),
        )
        entry.append(obj)

    entry_box(
        "SWFC_Entry_Canopy",
        (canopy_w, canopy_d, 0.38),
        0.0, canopy_d * 0.44, canopy_z,
        "Aluminum_Blue",
    )
    entry_box(
        "SWFC_Entry_Canopy_Cap",
        (canopy_w + 0.22, canopy_d + 0.08, 0.12),
        0.0, canopy_d * 0.44, canopy_z + 0.21,
        "Aluminum_Silver",
    )
    entry_box(
        "SWFC_Entry_Warm_Light",
        (canopy_w - 0.14, 0.115, 0.14),
        0.0, canopy_d * 0.94 + 0.07, canopy_z - 0.13,
        "LED_Gold",
    )

    for x in (-5.94, 5.94):
        entry.append(
            cyl(
                "SWFC_Entry_Column",
                r=0.235,
                height=canopy_z - 0.19,
                loc=lobby_local(
                    sx, sy, x, canopy_d * 0.75,
                    (canopy_z - 0.19) * 0.5,
                ),
                material=M["Aluminum_Silver"],
                verts=12,
            )
        )
        entry.append(
            cyl(
                "SWFC_Entry_Column_Foot",
                r=0.33, height=0.34,
                loc=lobby_local(sx, sy, x, canopy_d * 0.75, 0.17),
                material=M["Granite"],
                verts=12,
            )
        )

    for x in (-3.60, -1.20, 1.20, 3.60):
        entry_box(
            "SWFC_Lobby_Door_Glass",
            (2.30, 0.085, 4.14),
            x, 0.151, 2.11,
            "Lobby_Glass",
        )

    for x in (-4.80, -2.40, 0.0, 2.40, 4.80):
        entry_box(
            "SWFC_Lobby_Door_Post",
            (0.115, 0.185, 4.34),
            x, 0.203, 2.17,
            "Lobby_Bronze",
        )

    entry_box(
        "SWFC_Lobby_Lintel",
        (9.84, 0.255, 0.26),
        0.0, 0.23, 4.39,
        "Lobby_Bronze",
    )
    entry_box(
        "SWFC_Lobby_Lintel_Light",
        (9.60, 0.135, 0.12),
        0.0, 0.32, 4.56,
        "LED_Gold",
    )

    for x in (-2.67, -2.13, 2.13, 2.67):
        entry_box(
            "SWFC_Door_Handle",
            (0.07, 0.105, 1.16),
            x, 0.308, 1.37,
            "Aluminum_Silver",
        )

    for x in (-4.3, 0.0, 4.3):
        entry_box(
            "SWFC_Canopy_Downlight",
            (1.78, 0.28, 0.085),
            x, 1.63, canopy_z - 0.225,
            "LED_Pearl",
        )

    joined_group(
        entry,
        "SWFC_Entrance_{}_{}".format(
            "East" if sx > 0 else "West",
            "North" if sy > 0 else "South",
        ),
    )

# ============================================================
# 资产检查。
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [o for o in bpy.data.objects if o.type == 'MESH']
triangle_count = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

    obj["asset_id"] = P["id"]
    obj["building_name"] = "Shanghai World Financial Center"
    obj["units"] = "m"

if len(asset_meshes) > 40:
    raise RuntimeError(
        "Mesh object budget exceeded: {}".format(len(asset_meshes))
    )

if not (3000 <= triangle_count <= 40000):
    raise RuntimeError(
        "Triangle budget outside [3000, 40000]: {}".format(triangle_count)
    )

print(
    "SWFC geometry: meshes={}, triangles={}, height={:.2f}m".format(
        len(asset_meshes), triangle_count, H
    )
)

# ============================================================
# 渲染辅助。
# 492 m 实际尺度下，harness 自动计算的相机距离超过默认
# 1000 m 远裁剪面。仅在渲染前调整相机裁剪，不改变其构图。
# ============================================================

def swfc_render_pre(render_scene, *args):
    camera = render_scene.camera
    if camera is not None and camera.type == 'CAMERA':
        camera.data.clip_start = 0.50
        camera.data.clip_end = max(10000.0, H * 25.0)


bpy.app.handlers.render_pre.append(swfc_render_pre)

scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 2
scene.cycles.transparent_max_bounces = 4
scene.cycles.sample_clamp_indirect = 3.0

# 轻量雾辉，仅作用于高亮灯带，不添加任何外部资源或环境几何。
if P["compositor_glow"]:
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()

    render_layers = nt.nodes.new("CompositorNodeRLayers")
    render_layers.location = (-520, 80)

    glow = nt.nodes.new("CompositorNodeGlare")
    glow.location = (-270, -75)
    glow.glare_type = 'FOG_GLOW'
    glow.quality = 'HIGH'

    if glow.inputs.get("Threshold") is not None:
        glow.inputs["Threshold"].default_value = 1.05
    elif hasattr(glow, "threshold"):
        glow.threshold = 1.05

    if glow.inputs.get("Strength") is not None:
        glow.inputs["Strength"].default_value = 0.65

    if glow.inputs.get("Size") is not None:
        size_socket = glow.inputs["Size"]
        try:
            size_socket.default_value = 0.30
        except (TypeError, ValueError):
            pass
    elif hasattr(glow, "size"):
        glow.size = 7

    mix = nt.nodes.new("CompositorNodeMixRGB")
    mix.location = (10, 80)
    mix.blend_type = 'MIX'
    mix.inputs[0].default_value = 0.28

    composite = nt.nodes.new("CompositorNodeComposite")
    composite.location = (260, 80)

    nt.links.new(render_layers.outputs["Image"], glow.inputs["Image"])
    nt.links.new(render_layers.outputs["Image"], mix.inputs[1])
    nt.links.new(glow.outputs["Image"], mix.inputs[2])
    nt.links.new(mix.outputs["Image"], composite.inputs["Image"])

# ============================================================
# 输出。显式读取 harness 已有的参数解析结果，以保证 --out、
# --views 和 --samples 能覆盖默认值；不创建展示地面。
# ============================================================

opts = _parse_args()

finalize(
    "shanghai_world_financial_center",
    out_dir=opts["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=opts["views"] or "front,threeq",
    samples=int(opts["samples"] or 48),
    ground=False,
)