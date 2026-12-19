import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

from harness import _parse_args
import numpy as np
from math import sin, cos, pi, radians, exp, ceil, sqrt

# ============================================================
# 上海中心大厦 / Shanghai Tower
# 单位：米。Z=0 为首层地面，平面几何中心位于世界原点。
# 128 个楼层，9 个竖向功能区，外幕墙累计扭转 120 度。
# ============================================================

ASSET_ID = "shanghai_tower"

PARAMS = {
    "height": 632.0,
    "roof": 588.0,
    "base_radius": 58.8,
    "triangle": 0.126,
    "taper_linear": 0.642,
    "taper_quadratic": 0.082,
    "rotation_base": 11.5,
    "rotation_total": -120.0,
    "segments": 48,
    "fin_steps": 42,
    "crown_rows": 12,
    "crown_drop": 26.0,
    "crown_wall": 1.05,
    "seed": 632128,
    "zones": [
        (8, 48.0),
        (14, 112.0),
        (15, 180.0),
        (15, 248.0),
        (15, 316.0),
        (15, 384.0),
        (16, 456.0),
        (18, 538.0),
        (12, 588.0),
    ],
    "media_first_floor": 121,
    "lites_per_panel": 3,
    "lite_pixels": 10,
    "floor_pixels": 16,
    "window_emission": 2.15,
    "glass_colors": [
        (0.010, 0.031, 0.065),
        (0.014, 0.046, 0.089),
        (0.019, 0.059, 0.103),
        (0.012, 0.040, 0.081),
        (0.022, 0.064, 0.110),
    ],
    "frame": (0.045, 0.075, 0.110),
    "spandrel": (0.010, 0.023, 0.042),
    "steel": (0.235, 0.290, 0.350),
    "silver": (0.430, 0.500, 0.570),
    "black": (0.006, 0.012, 0.023),
    "gold": (0.630, 0.340, 0.095),
    "gold_light": (1.000, 0.635, 0.235),
    "white_light": (0.660, 0.825, 1.000),
    "warm_light": (1.000, 0.765, 0.430),
    "violet": (0.190, 0.105, 1.000),
    "blue": (0.040, 0.235, 1.000),
    "portal_width": 23.0,
    "portal_depth": 7.1,
    "portal_height": 8.2,
}

P = PARAMS
H = P["height"]
ROOF = P["roof"]
N = P["segments"]
TAU = 2.0 * pi
FLOORS = sum(n for n, z in P["zones"])

assert FLOORS == 128
assert N % 3 == 0

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'


# ============================================================
# 材质
# ============================================================

frame = mat(
    "ST_Titanium_Mullions", P["frame"],
    metallic=0.72, roughness=0.29
)
frame_light = mat(
    "ST_Bright_Aluminium", P["steel"],
    metallic=0.78, roughness=0.25
)
silver = mat(
    "ST_Silver_Edge", P["silver"],
    metallic=0.85, roughness=0.22
)
spandrel = mat(
    "ST_Insulated_Spandrel", P["spandrel"],
    metallic=0.48, roughness=0.32
)
spandrel_blue = mat(
    "ST_Blue_Spandrel", (0.019, 0.042, 0.074),
    metallic=0.52, roughness=0.28
)
reveal = mat(
    "ST_Deep_Shadow_Reveal", P["black"],
    metallic=0.32, roughness=0.42
)
louver = mat(
    "ST_Mechanical_Louver", (0.032, 0.050, 0.072),
    metallic=0.73, roughness=0.38
)
bronze = mat(
    "ST_Champagne_Anodized", P["gold"],
    metallic=0.84, roughness=0.25
)
dark_bronze = mat(
    "ST_Bronze_Shadow", (0.145, 0.076, 0.028),
    metallic=0.80, roughness=0.31
)

gold_core = mat(
    "ST_Helix_Gold_Core", (0.940, 0.550, 0.150),
    metallic=0.34, roughness=0.22,
    emit=P["gold_light"], emit_strength=4.8
)
gold_edge = mat(
    "ST_Helix_Amber_Halo", (0.680, 0.315, 0.065),
    metallic=0.52, roughness=0.26,
    emit=(1.0, 0.430, 0.085), emit_strength=1.38
)
gold_soft = mat(
    "ST_Secondary_Helix", (0.580, 0.365, 0.130),
    metallic=0.63, roughness=0.29,
    emit=(1.0, 0.615, 0.240), emit_strength=0.82
)
white_led = mat(
    "ST_White_Sky_Lobby_LED", (0.560, 0.705, 0.850),
    metallic=0.30, roughness=0.22,
    emit=P["white_light"], emit_strength=2.65
)
white_soft = mat(
    "ST_White_Sky_Lobby_Diffuser", (0.290, 0.410, 0.570),
    metallic=0.43, roughness=0.27,
    emit=(0.515, 0.720, 1.000), emit_strength=0.82
)
warm_led = mat(
    "ST_Atrium_Gold_LED", (0.700, 0.470, 0.230),
    metallic=0.32, roughness=0.28,
    emit=P["warm_light"], emit_strength=2.2
)
violet_led = mat(
    "ST_Crown_Indigo_LED", (0.105, 0.055, 0.540),
    metallic=0.28, roughness=0.25,
    emit=P["violet"], emit_strength=2.8
)
ice_led = mat(
    "ST_Crown_Ice_LED", (0.380, 0.540, 0.990),
    metallic=0.34, roughness=0.22,
    emit=(0.385, 0.590, 1.0), emit_strength=3.4
)
crown_inner = mat(
    "ST_Crown_Interior", (0.022, 0.031, 0.095),
    metallic=0.52, roughness=0.35,
    emit=(0.045, 0.045, 0.290), emit_strength=0.38
)
roof_mat = mat(
    "ST_Roof_Deck", (0.038, 0.052, 0.078),
    metallic=0.32, roughness=0.58
)
door_glass = mat(
    "ST_Entrance_Glass", (0.024, 0.078, 0.115),
    metallic=0.38, roughness=0.17,
    emit=(0.160, 0.245, 0.305), emit_strength=0.29
)
stone = mat(
    "ST_Entrance_Stone", (0.150, 0.172, 0.191),
    metallic=0.14, roughness=0.49
)


# ============================================================
# 楼层标高表
# ============================================================

floor_info = []
z_bottom = 0.0

for zone_index, (count, z_top) in enumerate(P["zones"]):
    if zone_index == 0:
        first_height = 8.6
        levels = [0.0, first_height]
        levels.extend(
            first_height + (z_top - first_height) * i / (count - 1)
            for i in range(1, count)
        )
    else:
        levels = [
            z_bottom + (z_top - z_bottom) * i / count
            for i in range(count + 1)
        ]

    for k in range(count):
        floor_info.append({
            "zone": zone_index,
            "local": k,
            "count": count,
            "bottom": levels[k],
            "top": levels[k + 1],
        })

    z_bottom = z_top

assert len(floor_info) == FLOORS
assert abs(floor_info[-1]["top"] - ROOF) < 0.001


# ============================================================
# 内嵌程序化窗光图集
# 每个幕墙分格再细分三个玻璃单元，独立生成室内灯光、
# 百叶阴影、办公室暗区、设备层泛光和顶部媒体墙。
# 不读取任何外部文件，图像直接打包进 blend。
# ============================================================

def build_light_atlas():
    rng = np.random.default_rng(P["seed"])

    panes = N * P["lites_per_panel"]
    pw = P["lite_pixels"]
    ph = P["floor_pixels"]
    rows = FLOORS + P["crown_rows"]
    width = panes * pw
    height = rows * ph

    rgb = np.zeros((height, width, 3), dtype=np.float32)

    pane_u = (np.arange(panes, dtype=np.float32) + 0.5) / panes
    pane_angle = TAU * pane_u

    corner_light = (
        0.5 + 0.5 * np.cos(3.0 * pane_angle - 0.22)
    ) ** 6

    vertical_variation = rng.uniform(0.82, 1.15, panes)
    vertical_variation *= (
        0.94 + 0.10 * np.cos(9.0 * pane_angle + 0.41)
    )

    palette = np.array([
        (1.000, 0.695, 0.345),
        (1.000, 0.805, 0.535),
        (0.930, 0.885, 0.730),
        (0.610, 0.785, 1.000),
        (0.440, 0.675, 1.000),
        (1.000, 0.610, 0.220),
    ], dtype=np.float32)

    pane_x = np.arange(pw, dtype=np.float32)
    pane_mask = np.ones(pw, dtype=np.float32)
    pane_mask[0] = 0.105
    pane_mask[-1] = 0.66
    pane_mask[1] = 0.83

    pane_y = np.arange(ph, dtype=np.float32)
    vertical_mask = 0.79 + 0.21 * (
        1.0 - np.abs(pane_y / (ph - 1) - 0.45)
    )
    vertical_mask[0] = 0.17
    vertical_mask[-1] = 0.20
    vertical_mask[-2] *= 0.78

    for fi, info in enumerate(floor_info):
        if fi >= P["media_first_floor"]:
            break

        zone = info["zone"]
        k = info["local"]
        count = info["count"]

        # 深蓝玻璃的微弱室内环境光。
        base = np.array((0.0032, 0.0102, 0.0245), dtype=np.float32)
        row = base[None, :] * vertical_variation[:, None]

        # 分区底部中庭的暖金色洗墙照明。
        lobby_factor = exp(-k / 2.65)
        if zone == 0:
            lobby_factor *= 1.55

        wash = lobby_factor * (0.022 + 0.180 * corner_light)
        wash += 0.006 * (0.5 + 0.5 * np.cos(pane_angle * 3.0))

        row += wash[:, None] * np.array(
            (1.000, 0.650, 0.270), dtype=np.float32
        )[None, :]

        # 邻近办公单元共享灯光状态，避免纯随机噪点式分布。
        if zone == 0:
            probability = 0.50
        elif zone < 6:
            probability = 0.235
        elif zone < 8:
            probability = 0.295
        else:
            probability = 0.335

        probability += 0.045 * sin(fi * 0.73 + 0.7)

        group_on = np.repeat(
            rng.random(N) < probability,
            P["lites_per_panel"]
        )

        group_on = np.roll(group_on, int(rng.integers(0, 3)))
        lit = np.logical_xor(
            group_on,
            rng.random(panes) < 0.058
        )

        hue = np.repeat(
            rng.choice(
                len(palette), N,
                p=[0.225, 0.220, 0.175, 0.180, 0.120, 0.080]
            ),
            P["lites_per_panel"]
        )

        hue = np.roll(hue, int(rng.integers(0, 3)))
        brightness = np.repeat(
            rng.uniform(0.095, 0.375, N),
            P["lites_per_panel"]
        )
        brightness *= rng.uniform(0.61, 1.13, panes)

        if fi < 2:
            lit = rng.random(panes) < 0.84
            brightness *= 1.26
            hue = rng.choice([0, 1, 2], panes)

        if k == count - 1 and zone < 8:
            lit = rng.random(panes) < 0.86
            brightness = rng.uniform(0.155, 0.405, panes)
            hue = rng.choice(
                [0, 1, 2, 3],
                panes,
                p=[0.22, 0.37, 0.21, 0.20]
            )

        if zone == 8 and k in (1, 4):
            lit = rng.random(panes) < 0.78
            brightness *= 1.20

        row += palette[hue] * (brightness * lit)[:, None]

        tile = (
            row[None, :, None, :]
            * vertical_mask[:, None, None, None]
            * pane_mask[None, None, :, None]
        )

        # 室内百叶与天花板灯槽。
        blinds = rng.random(panes) < 0.19
        blind_start = rng.integers(4, 13, panes)
        blind_mask = (
            (np.arange(ph)[:, None] >= blind_start[None, :])
            & blinds[None, :]
        )
        tile *= np.where(
            blind_mask[:, :, None, None],
            0.52, 1.0
        )

        strip_cells = (
            lit & (rng.random(panes) < 0.52)
        ).astype(np.float32)

        tile[ph - 4:ph - 3, :, 2:pw - 1, :] += (
            palette[hue][None, :, None, :]
            * strip_cells[None, :, None, None]
            * 0.105
        )

        rgb[fi * ph:(fi + 1) * ph, :, :] = tile.reshape(
            ph, width, 3
        )

    # 蓝紫色塔冠媒体幕墙，使用流动光谱和斜向光弧。
    media_start = P["media_first_floor"] * ph
    media_height = height - media_start

    u = (
        (np.arange(width, dtype=np.float32) + 0.5) / width
    )[None, :]
    v = (
        (np.arange(media_height, dtype=np.float32) + 0.5)
        / media_height
    )[:, None]

    phase = TAU * u
    wave_a = 0.530 + 0.165 * np.sin(phase * 2.0 + 0.30)
    wave_b = 0.635 + 0.120 * np.sin(phase * 3.0 - 0.92)
    wave_c = 0.360 + 0.125 * np.cos(phase * 2.0 + 1.28)

    bloom_a = np.exp(-((v - wave_a) / 0.155) ** 2)
    bloom_b = np.exp(-((v - wave_b) / 0.088) ** 2)
    bloom_c = np.exp(-((v - wave_c) / 0.065) ** 2)

    streak_a = np.exp(-((v - wave_a + 0.07) / 0.018) ** 2)
    streak_b = np.exp(-((v - wave_b - 0.035) / 0.014) ** 2)

    vertical_rays = (
        0.5 + 0.5 * np.cos(phase * 13.0 + 2.0 * v)
    ) ** 8
    vertical_rays *= np.exp(-((v - 0.64) / 0.30) ** 2)

    media = np.zeros((media_height, width, 3), dtype=np.float32)

    media[:, :, 0] = (
        0.010 + 0.145 * bloom_a + 0.075 * bloom_b
        + 0.320 * bloom_c + 0.410 * streak_a
        + 0.320 * streak_b + 0.065 * vertical_rays
    )
    media[:, :, 1] = (
        0.022 + 0.062 * bloom_a + 0.245 * bloom_b
        + 0.030 * bloom_c + 0.430 * streak_a
        + 0.305 * streak_b + 0.100 * vertical_rays
    )
    media[:, :, 2] = (
        0.095 + 0.400 * bloom_a + 0.380 * bloom_b
        + 0.200 * bloom_c + 0.410 * streak_a
        + 0.380 * streak_b + 0.265 * vertical_rays
    )

    media *= (
        0.36 + 0.64 * np.clip(v / 0.22, 0.0, 1.0)
    )[:, :, None]

    media *= (
        1.0 - 0.40 * np.clip((v - 0.90) / 0.10, 0.0, 1.0)
    )[:, :, None]

    media *= np.tile(pane_mask, panes)[None, :, None]

    led_grid = np.ones(media_height, dtype=np.float32)
    led_grid[::4] = 0.62
    led_grid[::ph] = 0.22
    media *= led_grid[:, None, None]

    rgb[media_start:, :, :] = media

    # 非浮点图像使用 sRGB 存储，材质节点读取后恢复线性值。
    rgb = np.clip(rgb, 0.0, 1.0)

    rgba = np.ones((height, width, 4), dtype=np.float32)
    rgba[:, :, :3] = np.where(
        rgb <= 0.0031308,
        rgb * 12.92,
        1.055 * np.power(rgb, 1.0 / 2.4) - 0.055
    )

    image = bpy.data.images.new(
        "ST_Procedural_Window_And_Media_Atlas",
        width=width,
        height=height,
        alpha=False,
        float_buffer=False
    )
    image.colorspace_settings.name = 'sRGB'
    image.file_format = 'PNG'
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()

    return image


light_atlas = build_light_atlas()


def make_atlas_material(name, color, metallic, roughness, strength):
    m = mat(
        name,
        color=color,
        metallic=metallic,
        roughness=roughness,
        emit=(1.0, 1.0, 1.0),
        emit_strength=strength
    )

    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "Packed Procedural Illumination"
    tex.label = "128 floors / individual office lights"
    tex.image = light_atlas
    tex.interpolation = 'Linear'
    tex.extension = 'EXTEND'
    tex.location = (-510, -180)

    uv = nt.nodes.new("ShaderNodeTexCoord")
    uv.location = (-730, -180)

    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])

    return m


glass = [
    make_atlas_material(
        "ST_Curtain_Blue_%02d" % i,
        color,
        0.46 + 0.025 * (i % 3),
        0.225 + 0.017 * (i % 4),
        P["window_emission"]
    )
    for i, color in enumerate(P["glass_colors"])
]

media_glass = make_atlas_material(
    "ST_Crown_Media_Glass",
    (0.015, 0.021, 0.095),
    0.37,
    0.245,
    2.75
)


# ============================================================
# 批量网格构造器
# 所有曲面采用真实顶点放样，按材质分配面，控制对象数量。
# ============================================================

class Acc:
    def __init__(self, name, with_uv=False):
        self.name = name
        self.with_uv = with_uv
        self.vertices = []
        self.faces = []
        self.indices = []
        self.uvs = []
        self.lookup = {}
        self.materials = []
        self.material_map = {}

    def vertex(self, p):
        p = tuple(float(x) for x in p)
        key = tuple(round(x, 6) for x in p)
        idx = self.lookup.get(key)
        if idx is None:
            idx = len(self.vertices)
            self.vertices.append(p)
            self.lookup[key] = idx
        return idx

    def material_index(self, m):
        key = m.name
        if key not in self.material_map:
            self.material_map[key] = len(self.materials)
            self.materials.append(m)
        return self.material_map[key]

    def face(self, points, m, uv=None):
        ids = [self.vertex(p) for p in points]
        if len(set(ids)) < 3:
            return

        self.faces.append(ids)
        self.indices.append(self.material_index(m))

        if self.with_uv:
            if uv is None:
                self.uvs.extend([(0.0, 0.0)] * len(ids))
            else:
                self.uvs.extend(uv)

    def quad(self, a, b, c, d, m, uv=None):
        self.face((a, b, c, d), m, uv)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()

        for m in self.materials:
            mesh.materials.append(m)

        mesh.polygons.foreach_set(
            "material_index",
            np.asarray(self.indices, dtype=np.int32)
        )

        if self.with_uv:
            layer = mesh.uv_layers.new(name="FacadeUV")
            values = np.asarray(self.uvs, dtype=np.float32).ravel()
            layer.data.foreach_set("uv", values)

        mesh.update()

        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)

        return obj


# ============================================================
# 圆角三角形平面与塔身收分
#
# 参数曲线：
# x = R(cos(a) + k*cos(2a))
# y = R(sin(a) - k*sin(2a))
#
# 三重旋转对称的圆角曲线，沿高度连续缩小、扭转。
# ============================================================

def radius_at(z):
    t = max(0.0, min(1.0, z / H))
    return P["base_radius"] * (
        1.0
        - P["taper_linear"] * t
        + P["taper_quadratic"] * t * t
    )


def rotation_at(z):
    return radians(
        P["rotation_base"]
        + P["rotation_total"] * z / H
    )


def section_point(a, z, offset=0.0):
    r = radius_at(z)
    k = P["triangle"]
    theta = rotation_at(z)

    x = r * (cos(a) + k * cos(2.0 * a))
    y = r * (sin(a) - k * sin(2.0 * a))

    # 由截面曲线导数求外法线。
    dx = -sin(a) - 2.0 * k * sin(2.0 * a)
    dy = cos(a) - 2.0 * k * cos(2.0 * a)
    inv = 1.0 / sqrt(dx * dx + dy * dy)

    x += offset * dy * inv
    y -= offset * dx * inv

    return (
        x * cos(theta) - y * sin(theta),
        x * sin(theta) + y * cos(theta),
        z
    )


def tangent_at(a, z):
    k = P["triangle"]
    theta = rotation_at(z)

    dx = -sin(a) - 2.0 * k * sin(2.0 * a)
    dy = cos(a) - 2.0 * k * cos(2.0 * a)

    inv = 1.0 / sqrt(dx * dx + dy * dy)
    dx *= inv
    dy *= inv

    return (
        dx * cos(theta) - dy * sin(theta),
        dx * sin(theta) + dy * cos(theta),
        0.0
    )


def ring(z, offset=0.0):
    return [
        section_point(TAU * j / N, z, offset)
        for j in range(N + 1)
    ]


def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def crown_height(a):
    # 高侧从主螺旋脊起始，绕塔一周后降至低侧。
    # 保留首尾的高度差，形成上海中心标志性的非对称开口。
    u = a / TAU
    drop = (
        0.22 * smoothstep(u / 0.30)
        + 0.62 * smoothstep((u - 0.23) / 0.43)
        + 0.16 * smoothstep((u - 0.60) / 0.40)
    )
    return H - P["crown_drop"] * drop


def facade_band(acc, lower, upper, materials, atlas_row=None):
    total_rows = FLOORS + P["crown_rows"]

    for j in range(N):
        m = materials[j] if isinstance(materials, (list, tuple)) else materials
        uv = None

        if atlas_row is not None:
            u0 = j / N
            u1 = (j + 1) / N
            v0 = (atlas_row + 0.012) / total_rows
            v1 = (atlas_row + 0.988) / total_rows

            uv = (
                (u0, v0),
                (u1, v0),
                (u1, v1),
                (u0, v1)
            )

        acc.quad(
            lower[j],
            lower[j + 1],
            upper[j + 1],
            upper[j],
            m,
            uv
        )


# ============================================================
# 128 层外幕墙
# ============================================================

shell = Acc("ST_01_Twisted_Double_Skin", with_uv=True)

ground_ring = ring(0.0)
shell.face(list(reversed(ground_ring[:-1])), reveal)

current_ring = ground_ring

for fi, info in enumerate(floor_info):
    z0 = info["bottom"]
    z1 = info["top"]
    dh = z1 - z0

    zone = info["zone"]
    local = info["local"]
    count = info["count"]

    panel_materials = []
    for j in range(N):
        a = TAU * (j + 0.5) / N
        orientation = a + rotation_at(0.5 * (z0 + z1))

        reflection = (
            0.53
            + 0.21 * cos(3.0 * a - 0.46)
            + 0.16 * cos(2.0 * orientation + 1.15)
            + 0.055 * sin(7.0 * a + zone * 0.66)
        )

        idx = min(
            len(glass) - 1,
            max(0, int(reflection * len(glass)))
        )
        panel_materials.append(glass[idx])

    floor_spandrel = (
        spandrel_blue
        if (fi + zone) % 4 == 0
        else spandrel
    )

    # 每段为：相对层高、材质、是否映射该层窗光。
    if fi >= P["media_first_floor"]:
        parts = [
            (0.914, media_glass, True),
            (1.000, frame, False),
        ]

    elif zone < 8 and local == count - 2:
        # 设备与避难层，带有多道水平金属百叶。
        parts = [
            (0.105, frame_light, False),
            (0.365, louver, False),
            (0.465, frame, False),
            (0.865, reveal, False),
            (1.000, frame_light, False),
        ]

    elif zone < 8 and local == count - 1:
        # 空中大堂和主分区灯带。
        parts = [
            (0.115, white_led, False),
            (0.785, panel_materials, True),
            (0.915, warm_led if zone in (0, 3, 6) else white_soft, False),
            (1.000, frame_light, False),
        ]

    elif zone == 8 and local in (1, 4):
        # 观光层。
        parts = [
            (0.095, white_led, False),
            (0.835, panel_materials, True),
            (0.935, white_soft, False),
            (1.000, silver, False),
        ]

    elif fi == 0:
        # 首层通高玻璃门厅。
        parts = [
            (0.055, stone, False),
            (0.870, panel_materials, True),
            (0.945, warm_led, False),
            (1.000, bronze, False),
        ]

    elif local == 0 and zone > 0:
        parts = [
            (0.805, panel_materials, True),
            (1.000, frame, False),
        ]

    else:
        glass_fraction = (
            0.782
            + 0.022 * sin(zone * 1.43)
            + (0.035 if zone >= 6 else 0.0)
        )

        parts = [
            (glass_fraction, panel_materials, True),
            (1.000, floor_spandrel, False),
        ]

    for fraction, material, textured in parts:
        z = z1 if fraction == 1.0 else z0 + fraction * dh
        next_ring = ring(z)

        facade_band(
            shell,
            current_ring,
            next_ring,
            material,
            fi if textured else None
        )

        current_ring = next_ring


# ============================================================
# 非对称弧形塔冠
# 上缘从 632 米连续卷落到 606 米，非平顶、非尖顶。
# ============================================================

crown_high = [
    crown_height(TAU * j / N)
    for j in range(N + 1)
]

for row in range(P["crown_rows"]):
    t = (row + 1) / P["crown_rows"]

    next_ring = []
    for j in range(N + 1):
        a = TAU * j / N
        z = ROOF + (crown_high[j] - 0.72 - ROOF) * t
        next_ring.append(section_point(a, z))

    facade_band(
        shell,
        current_ring,
        next_ring,
        media_glass,
        FLOORS + row
    )

    current_ring = next_ring

rim_outer = [
    section_point(TAU * j / N, crown_high[j])
    for j in range(N + 1)
]

rim_materials = [
    ice_led if j % 5 in (0, 1) else violet_led
    for j in range(N)
]

facade_band(
    shell, current_ring, rim_outer, rim_materials
)

rim_inner = [
    section_point(
        TAU * j / N,
        crown_high[j],
        -P["crown_wall"]
    )
    for j in range(N + 1)
]

# 上缘铝合金压顶。
for j in range(N):
    shell.quad(
        rim_outer[j],
        rim_outer[j + 1],
        rim_inner[j + 1],
        rim_inner[j],
        silver
    )

inner_mid = []
inner_bottom = []

for j in range(N + 1):
    a = TAU * j / N
    inner_mid.append(
        section_point(
            a,
            ROOF + 0.5 * (crown_high[j] - ROOF),
            -P["crown_wall"]
        )
    )
    inner_bottom.append(
        section_point(a, ROOF, -P["crown_wall"])
    )

for j in range(N):
    inner_material = (
        crown_inner if j % 4 else frame
    )

    shell.quad(
        rim_inner[j],
        rim_inner[j + 1],
        inner_mid[j + 1],
        inner_mid[j],
        inner_material
    )
    shell.quad(
        inner_mid[j],
        inner_mid[j + 1],
        inner_bottom[j + 1],
        inner_bottom[j],
        crown_inner
    )

shell.face(inner_bottom[:-1], roof_mat)

# 封闭塔冠高低切口的竖向端板。
cut_steps = 8

for i in range(cut_steps):
    za = crown_high[-1] + (
        crown_high[0] - crown_high[-1]
    ) * i / cut_steps

    zb = crown_high[-1] + (
        crown_high[0] - crown_high[-1]
    ) * (i + 1) / cut_steps

    shell.quad(
        section_point(0.0, za, -P["crown_wall"]),
        section_point(0.0, za, 0.0),
        section_point(0.0, zb, 0.0),
        section_point(0.0, zb, -P["crown_wall"]),
        bronze if i % 3 else silver
    )

tower_object = shell.finish()


# ============================================================
# 连续竖向幕墙龙骨
# 龙骨沿扭转曲面放样，而非竖直圆柱。
# ============================================================

fins = Acc("ST_02_Helical_Curtain_Mullions")

corner_indices = {0, N // 3, 2 * N // 3}

for j in range(N):
    if j in corner_indices:
        continue

    a = TAU * j / N
    z_end = crown_height(a) - 0.64

    width = 0.34 if j % 4 == 0 else 0.205
    material = frame_light if j % 4 == 0 else frame

    previous = None

    for s in range(P["fin_steps"] + 1):
        z = z_end * s / P["fin_steps"]
        taper = 1.0 - 0.28 * z / H

        center = section_point(a, z, 0.155)
        tangent = tangent_at(a, z)

        half_width = 0.5 * width * taper

        left = (
            center[0] - tangent[0] * half_width,
            center[1] - tangent[1] * half_width,
            z
        )
        right = (
            center[0] + tangent[0] * half_width,
            center[1] + tangent[1] * half_width,
            z
        )

        if previous is not None:
            fins.quad(
                previous[0],
                previous[1],
                right,
                left,
                material
            )

        previous = (left, right)

fin_object = fins.finish()


# ============================================================
# 三条螺旋建筑脊
# 主脊为多折面金属翼板，中心高亮香槟金，侧边深铜色。
# 另外两条为较窄的次级收边，强化三角形旋转轮廓。
# ============================================================

ridges = Acc("ST_03_Champagne_Spiral_Spine")

main_profile = [
    (-3.08, -0.30),
    (-3.08,  0.38),
    (-2.34,  0.68),
    (-1.92,  1.03),
    (-1.45,  1.28),
    (-0.88,  1.49),
    ( 0.88,  1.49),
    ( 1.45,  1.28),
    ( 1.92,  1.03),
    ( 2.34,  0.68),
    ( 3.08,  0.38),
    ( 3.08, -0.30),
]

main_materials = [
    reveal,
    dark_bronze,
    bronze,
    gold_edge,
    gold_edge,
    gold_core,
    gold_edge,
    gold_edge,
    bronze,
    dark_bronze,
    reveal,
    reveal,
]

secondary_profile = [
    (-0.97, -0.16),
    (-0.97,  0.33),
    (-0.42,  0.68),
    ( 0.42,  0.68),
    ( 0.97,  0.33),
    ( 0.97, -0.16),
]

secondary_materials = [
    reveal,
    bronze,
    gold_soft,
    bronze,
    reveal,
    reveal,
]

cool_secondary_materials = [
    reveal,
    frame_light,
    white_soft,
    frame_light,
    reveal,
    reveal,
]


def ridge_section(a, z, profile):
    center = section_point(a, z)
    tangent = tangent_at(a, z)

    normal = (tangent[1], -tangent[0], 0.0)

    scale_w = 1.0 - 0.32 * z / H
    scale_d = 1.0 - 0.25 * z / H

    points = []

    for width, depth in profile:
        points.append((
            center[0]
            + tangent[0] * width * scale_w
            + normal[0] * depth * scale_d,
            center[1]
            + tangent[1] * width * scale_w
            + normal[1] * depth * scale_d,
            z
        ))

    return points


for index in range(3):
    a = index * TAU / 3.0
    z_end = crown_height(a)

    if index == 0:
        profile = main_profile
        materials = main_materials
    else:
        profile = secondary_profile
        materials = (
            secondary_materials if index == 2
            else cool_secondary_materials
        )

    previous = None

    for s in range(P["fin_steps"] + 1):
        z = z_end * s / P["fin_steps"]
        current = ridge_section(a, z, profile)

        if previous is None:
            ridges.face(list(reversed(current)), reveal)
        else:
            for k in range(len(profile)):
                next_k = (k + 1) % len(profile)

                ridges.quad(
                    previous[k],
                    previous[next_k],
                    current[next_k],
                    current[k],
                    materials[k]
                )

        previous = current

    ridges.face(
        previous,
        bronze if index == 0 else silver
    )

ridge_object = ridges.finish()


# ============================================================
# 塔冠内部设备平台
# 低于最高幕墙边缘，避免形成传统尖顶。
# ============================================================

roof_objects = []

roof_objects.append(
    cyl(
        "ST_Roof_Drum",
        r=20.15,
        height=1.6,
        loc=(0.0, 0.0, ROOF + 0.80),
        material=roof_mat,
        verts=32
    )
)

roof_objects.append(
    cyl(
        "ST_Mechanical_Upper_Floor",
        r=16.55,
        height=4.2,
        loc=(0.0, 0.0, ROOF + 3.60),
        material=louver,
        verts=32
    )
)

roof_objects.append(
    cyl(
        "ST_Roof_Luminous_Ring",
        r=16.72,
        height=0.34,
        loc=(0.0, 0.0, ROOF + 5.73),
        material=violet_led,
        verts=32
    )
)

roof_objects.append(
    cone(
        "ST_Roof_Tapered_Housing",
        r1=15.75,
        r2=13.85,
        height=1.95,
        loc=(0.0, 0.0, ROOF + 6.875),
        material=frame,
        verts=32
    )
)

roof_objects.append(
    cyl(
        "ST_Roof_Inner_Access",
        r=8.55,
        height=1.5,
        loc=(0.0, 0.0, ROOF + 8.50),
        material=roof_mat,
        verts=24
    )
)

for i in range(8):
    a = TAU * i / 8.0 + radians(12.0)
    roof_objects.append(
        box(
            "ST_Roof_Louver_%02d" % i,
            size=(3.4, 1.4, 1.25),
            loc=(
                11.6 * cos(a),
                11.6 * sin(a),
                ROOF + 8.405
            ),
            rot=(0.0, 0.0, a + pi / 2.0),
            material=louver if i % 2 == 0 else frame
        )
    )

roof_object = join(roof_objects, "ST_04_Recessed_Crown_Mechanics")


# ============================================================
# 首层三组入口雨棚、门厅、金属支撑与线性灯
# 仅包含塔楼自身入口构件，不建立周围广场或裙房环境。
# ============================================================

entrance_objects = []

portal_w = P["portal_width"]
portal_h = P["portal_height"]
portal_d = P["portal_depth"]

for index in range(3):
    a = pi / 3.0 + index * TAU / 3.0

    theta = a + rotation_at(portal_h * 0.50)
    normal = Vector((cos(theta), sin(theta), 0.0))
    lateral = Vector((sin(theta), -cos(theta), 0.0))

    r = radius_at(portal_h * 0.50) * (1.0 - P["triangle"])

    def portal_point(x, y, z):
        p = lateral * x + normal * (r + y)
        return (p.x, p.y, z)

    def portal_box(label, sx, sy, sz, x, y, z, material):
        obj = box(
            "ST_Portal_%d_%s" % (index, label),
            size=(sx, sy, sz),
            loc=portal_point(x, y, z),
            rot=(0.0, 0.0, theta - pi / 2.0),
            material=material
        )
        entrance_objects.append(obj)

    # 基座门槛。
    portal_box(
        "Threshold",
        portal_w + 1.0, portal_d + 1.9, 0.30,
        0.0, 2.0, 0.15,
        stone
    )

    # 玻璃门厅。
    portal_box(
        "Vestibule",
        15.6, 3.25, 6.65,
        0.0, 0.78, 3.575,
        door_glass
    )

    # 上下双层悬挑式雨棚。
    portal_box(
        "Canopy",
        portal_w, portal_d + 2.05, 0.68,
        0.0, 2.18, portal_h,
        frame
    )

    portal_box(
        "Canopy_Cap",
        portal_w + 0.34, portal_d + 2.29, 0.18,
        0.0, 2.18, portal_h + 0.43,
        silver
    )

    portal_box(
        "Canopy_Fascia",
        portal_w - 0.12, 0.18, 0.29,
        0.0, 2.18 + (portal_d + 2.05) * 0.50,
        portal_h - 0.06,
        warm_led
    )

    portal_box(
        "Canopy_Soffit",
        portal_w - 1.25, portal_d - 0.25, 0.10,
        0.0, 2.60, portal_h - 0.38,
        bronze
    )

    portal_box(
        "Glass_Header",
        16.05, 0.28, 0.32,
        0.0, 2.45, 6.99,
        warm_led
    )

    # 门厅竖向门框。
    for n, x in enumerate((-7.55, -3.78, 0.0, 3.78, 7.55)):
        portal_box(
            "Door_Frame_%d" % n,
            0.20 if n not in (0, 4) else 0.36,
            0.32, 6.52,
            x, 2.46, 3.56,
            bronze if n in (0, 4) else frame_light
        )

    # 雨棚前侧两组细柱。
    for side in (-1, 1):
        for column_index, offset in enumerate((-0.58, 0.58)):
            x = side * (portal_w * 0.38 + offset)

            support = tube(
                "ST_Entrance_Column",
                portal_point(x, 4.79, 0.27),
                portal_point(x + side * 0.48, 4.42, portal_h - 0.28),
                r=0.225,
                material=bronze if column_index == 0 else silver,
                verts=8
            )
            entrance_objects.append(support)

        portal_box(
            "Soffit_Light_%d" % side,
            0.24, portal_d - 1.12, 0.11,
            side * 6.65, 2.75, portal_h - 0.45,
            white_led
        )

entrance_object = join(
    entrance_objects,
    "ST_05_Integrated_Entrance_Canopies"
)


# ============================================================
# 资产检查
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [
    obj for obj in bpy.context.scene.objects
    if obj.type == 'MESH'
]

triangle_count = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

    obj["asset_id"] = ASSET_ID
    obj["building_name"] = "上海中心大厦"
    obj["height_m"] = H
    obj["floors"] = FLOORS

assert len(asset_meshes) <= 40, (
    "Mesh object budget exceeded: %d" % len(asset_meshes)
)

assert 3000 <= triangle_count <= 40000, (
    "Triangle budget exceeded: %d" % triangle_count
)

print(
    "Shanghai Tower built: objects=%d, triangles=%d, height=%.1fm"
    % (len(asset_meshes), triangle_count, H)
)


# ============================================================
# 真实米制高度下，相机取景距离超过 Blender 默认 1000m 裁剪面。
# 只延长远裁剪面，不改变 harness 的镜头、视角和取景构图。
# ============================================================

def ensure_camera_clipping(render_scene, *args):
    camera = render_scene.camera
    if camera is not None and camera.type == 'CAMERA':
        camera.data.clip_start = 0.10
        camera.data.clip_end = max(10000.0, H * 20.0)


bpy.app.handlers.render_pre.append(ensure_camera_clipping)


# ============================================================
# 使用 harness 原有命令行解析和导出接口。
# ============================================================

options = _parse_args()

finalize(
    "shanghai_tower",
    out_dir=options["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=options["views"] or "front,threeq",
    samples=int(options["samples"] or 48),
    ground=False
)