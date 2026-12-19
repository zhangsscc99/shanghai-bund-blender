import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import harness
import math
import numpy as np
from mathutils import Vector

# ============================================================
# Shanghai IFC Tower A / 上海国金中心左塔
# 单位：米。原点位于塔楼底面中心，正立面朝 -Y。
# 参考尺度：约260米，50个标准楼层，独立双层大堂及折面塔冠。
# ============================================================

ASSET_ID = "shanghai_ifc_tower_a"

PARAMS = {
    "height": 259.90,
    "width": 58.40,
    "depth": 51.20,
    "lobby_height": 10.80,
    "floor_count": 50,
    "floor_pitch": 4.68,
    "media_start": 11,
    "mechanical_floors": (10, 32),
    "crown_drop": 8.60,
    "wall_projection": 0.31,
    "lobby_recess": 2.45,
    "media_enabled": True,
    "media_strength": 3.85,
    "pixels_per_bay": 24,
    "pixels_per_floor": 48,
    "seed": 61025,

    # 每个四分之一平面的幕墙分格。
    "quarter_bays": (9, 1, 1, 3, 1, 1, 7),

    # 从主立面到侧立面的圆润多段切角。
    "corner_profile": (
        (10.80, 0.48),
        (8.25, 1.21),
        (6.52, 2.39),
        (2.39, 6.52),
        (1.21, 8.25),
        (0.48, 10.80),
    ),

    "colors": {
        "glass": (0.019, 0.040, 0.082),
        "glass_blue": (0.026, 0.063, 0.112),
        "glass_dark": (0.012, 0.025, 0.048),
        "spandrel": (0.025, 0.037, 0.062),
        "metal": (0.145, 0.185, 0.235),
        "silver": (0.335, 0.390, 0.470),
        "bronze": (0.345, 0.242, 0.135),
        "granite": (0.105, 0.118, 0.135),
        "gold": (1.000, 0.575, 0.205),
        "warm_white": (1.000, 0.795, 0.535),
        "cool_white": (0.630, 0.815, 1.000),
        "ice": (0.205, 0.485, 1.000),
        "red": (1.000, 0.025, 0.045),
        "pink": (1.000, 0.090, 0.305),
        "violet": (0.340, 0.110, 1.000),
    },
}

H = PARAMS["height"]
A = PARAMS["width"] * 0.5
B = PARAMS["depth"] * 0.5
L = PARAMS["lobby_height"]
NF = PARAMS["floor_count"]
PITCH = PARAMS["floor_pitch"]
SHOULDER = L + NF * PITCH
MEDIA_START = PARAMS["media_start"]
MECH = PARAMS["mechanical_floors"]
MEDIA = PARAMS["media_enabled"]
C = PARAMS["colors"]

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
scene.unit_settings.scale_length = 1.0

# ============================================================
# 材质
# ============================================================

def luminous(name, color, strength, base=None, metallic=0.22, roughness=0.28):
    if base is None:
        base = tuple(0.13 * x for x in color)
    return mat(
        name, color=base, metallic=metallic, roughness=roughness,
        emit=color, emit_strength=strength
    )

metal = mat("IFC | Anodized titanium", C["metal"], metallic=0.80, roughness=0.29)
silver = mat("IFC | Satin silver", C["silver"], metallic=0.84, roughness=0.24)
bronze = mat("IFC | Champagne bronze", C["bronze"], metallic=0.77, roughness=0.27)
dark = mat("IFC | Shadow joint", (0.008, 0.014, 0.025), metallic=0.40, roughness=0.38)
spandrel = mat("IFC | Blue enamel spandrel", C["spandrel"], metallic=0.56, roughness=0.28)
granite = mat("IFC | Honed granite", C["granite"], metallic=0.20, roughness=0.39)
roof_m = mat("IFC | Roof membrane", (0.045, 0.059, 0.078), metallic=0.29, roughness=0.56)
louver_m = mat("IFC | Plant room aluminium", (0.072, 0.093, 0.126), metallic=0.79, roughness=0.32)

gold = luminous("IFC | Amber linear light", C["gold"], 2.25)
warm = luminous("IFC | Warm white linear light", C["warm_white"], 2.05)
white = luminous("IFC | Neutral white LED", C["cool_white"], 1.65)
ice = luminous("IFC | Ice blue LED", C["ice"], 1.85)
red = luminous("IFC | Crown ruby", C["red"], 3.30)
pink = luminous("IFC | Crown rose", C["pink"], 2.40)
violet = luminous("IFC | Ultraviolet light", C["violet"], 1.65)

lobby_glass = mat(
    "IFC | Lobby amber glass",
    color=(0.075, 0.072, 0.061), metallic=0.44, roughness=0.19,
    emit=(1.0, 0.553, 0.220), emit_strength=0.48
)
lobby_glass_dark = mat(
    "IFC | Lobby smoked glass",
    color=(0.018, 0.037, 0.054), metallic=0.59, roughness=0.18,
    emit=(0.58, 0.395, 0.205), emit_strength=0.19
)
door_glass = mat(
    "IFC | Entry glass",
    color=(0.026, 0.055, 0.075), metallic=0.55, roughness=0.16,
    emit=(0.56, 0.662, 0.725), emit_strength=0.21
)
crown_glass = mat(
    "IFC | Crown night glass",
    color=(0.026, 0.029, 0.073), metallic=0.54, roughness=0.21,
    emit=(0.159, 0.054, 0.345) if MEDIA else (0.335, 0.201, 0.078),
    emit_strength=0.31
)
crown_glass_alt = mat(
    "IFC | Crown faceted glass",
    color=(0.054, 0.044, 0.092), metallic=0.60, roughness=0.20,
    emit=(0.355, 0.049, 0.176) if MEDIA else (0.490, 0.302, 0.092),
    emit_strength=0.29
)

# ============================================================
# 多面平面轮廓
# 从背面中央开始，沿逆时针方向展开幕墙UV，接缝置于背立面。
# ============================================================

quarter = [(0.0, -B)]
quarter += [(A - dx, -B + dy) for dx, dy in PARAMS["corner_profile"]]
quarter += [(A, 0.0)]

front_half = quarter[:-1] + [(x, -y) for x, y in reversed(quarter[1:])]
outline = [(-x, -y) for x, y in front_half] + front_half

N = len(outline)
QB = list(PARAMS["quarter_bays"])
BAYS = (QB + QB[::-1]) * 2
NB = sum(BAYS)

assert N == len(BAYS)

U = [0.0]
for n in BAYS:
    U.append(U[-1] + n / NB)
U[-1] = 1.0

XY = [Vector((x, y)) for x, y in outline]
EDGE = []
NORMAL = []
MITER = []

for i in range(N):
    e = (XY[(i + 1) % N] - XY[i]).normalized()
    EDGE.append(e)
    NORMAL.append(Vector((e.y, -e.x)))

for i in range(N):
    n0 = NORMAL[(i - 1) % N]
    n1 = NORMAL[i]
    bisector = (n0 + n1).normalized()
    MITER.append(bisector / max(0.25, bisector.dot(n1)))


def interp(a, b, t):
    return a * (1.0 - t) + b * t


def ring(z, offset=0.0):
    result = []
    for i in range(N):
        p = XY[i] + MITER[i] * offset
        zz = z[i] if isinstance(z, (list, tuple, np.ndarray)) else z
        result.append((float(p.x), float(p.y), float(zz)))
    return result


def offset_height(heights, dz):
    return [h + dz for h in heights]


def bay_positions(offset=0.0):
    k = 0
    for i in range(N):
        j = (i + 1) % N
        p0 = XY[i] + MITER[i] * offset
        p1 = XY[j] + MITER[j] * offset
        for b in range(BAYS[i]):
            t = b / BAYS[i]
            p = interp(p0, p1, t)
            if b == 0:
                n = MITER[i].normalized()
                tangent = Vector((-n.y, n.x))
            else:
                n = NORMAL[i]
                tangent = EDGE[i]
            angle = math.atan2(tangent.y, tangent.x)
            yield k, i, b, t, p, n, angle
            k += 1


# ============================================================
# 批量折面网格构造器
# 每条环带直接生成连续四边形，避免大量独立楼层对象。
# ============================================================

class Surface:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.uv_faces = []
        self.indices = []
        self.materials = []
        self.material_map = {}
        self.vertex_map = {}

    def vertex(self, co):
        key = tuple(round(float(x), 6) for x in co)
        if key not in self.vertex_map:
            self.vertex_map[key] = len(self.vertices)
            self.vertices.append(tuple(float(x) for x in co))
        return self.vertex_map[key]

    def material_index(self, material):
        key = material.name
        if key not in self.material_map:
            self.material_map[key] = len(self.materials)
            self.materials.append(material)
        return self.material_map[key]

    def face(self, points, material, uv=None):
        ids = tuple(self.vertex(p) for p in points)
        if len(set(ids)) < 3:
            return
        self.faces.append(ids)
        self.indices.append(self.material_index(material))
        if uv is None:
            if len(points) == 4:
                uv = ((0, 0), (1, 0), (1, 1), (0, 1))
            else:
                uv = tuple(
                    (0.5 + p[0] / (2.0 * A + 2.0),
                     0.5 + p[1] / (2.0 * B + 2.0))
                    for p in points
                )
        self.uv_faces.append(uv)

    def strip(self, lower, upper, material, v0=0.0, v1=1.0):
        for i in range(N):
            j = (i + 1) % N
            m = material[i] if isinstance(material, (list, tuple)) else material
            self.face(
                (lower[i], lower[j], upper[j], upper[i]),
                m,
                ((U[i], v0), (U[i + 1], v0),
                 (U[i + 1], v1), (U[i], v1))
            )

    def profile(self, levels):
        for i in range(len(levels) - 1):
            z0, d0, m = levels[i]
            z1, d1, _ = levels[i + 1]
            self.strip(ring(z0, d0), ring(z1, d1), m)

    def cap(self, points, material, upward=True):
        pts = points if upward else list(reversed(points))
        self.face(pts, material)

    def finish(self, uv_name="UVMap"):
        if not self.faces:
            return None

        mesh = bpy.data.meshes.new(self.name + " Mesh")
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()

        for m in self.materials:
            mesh.materials.append(m)

        for face, index in zip(mesh.polygons, self.indices):
            face.material_index = index
            face.use_smooth = False

        uv_layer = mesh.uv_layers.new(name=uv_name)
        flat_uv = []
        for uv_face in self.uv_faces:
            for u, v in uv_face:
                flat_uv.extend((float(u), float(v)))
        uv_layer.data.foreach_set("uv", flat_uv)

        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def consolidate(objects, name):
    objects = [o for o in objects if o is not None]
    if not objects:
        return None
    result = join(objects, name) if len(objects) > 1 else objects[0]
    result.name = name
    bpy.ops.object.select_all(action='DESELECT')
    result.select_set(True)
    bpy.context.view_layer.objects.active = result
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return result


# ============================================================
# 程序化媒体立面
# 在内存中生成无缝、独立UV展开的自发光遮罩。
# 蓝紫色云带、红色流光、冰白色斜向光弧及逐窗办公室灯光。
# 图像直接打包进Blend，不读取任何外部贴图。
# ============================================================

def build_facade_image():
    px = PARAMS["pixels_per_bay"]
    py = PARAMS["pixels_per_floor"]
    width = NB * px
    height = NF * py

    rng = np.random.default_rng(PARAMS["seed"])
    pixels = np.empty((height, width, 4), dtype=np.float32)

    u = (np.arange(width, dtype=np.float32)[None, :] + 0.5) / width
    bay_x = u * NB
    fx = bay_x - np.floor(bay_x)
    theta = (u - 0.5) * (2.0 * math.pi)

    fy = (np.arange(py, dtype=np.float32)[:, None] + 0.5) / py
    bay_index = np.minimum(bay_x.astype(np.int32), NB - 1)

    steel_edge = np.clip(
        (np.minimum(fx, 1.0 - fx) - 0.017) / 0.036, 0.0, 1.0
    )

    vertical_led = (
        0.60 * np.exp(-((fx - 0.155) / 0.049) ** 2) +
        0.38 * np.exp(-((fx - 0.830) / 0.038) ** 2)
    )

    subtle_lines = 0.945 + 0.055 * np.cos(2.0 * math.pi * fx * 4.0)
    floor_mask = (
        np.clip((fy - 0.165) / 0.046, 0.0, 1.0) *
        np.clip((0.997 - fy) / 0.048, 0.0, 1.0)
    )

    transom = 1.0 - 0.56 * np.exp(-((fy - 0.795) / 0.018) ** 2)
    pane_mask = floor_mask * steel_edge * transom

    # 主色带关键帧。色值为显示立面的相对线性发光亮度。
    palette_t = np.array([
        -0.30, -0.03, 0.035, 0.115, 0.205,
        0.300, 0.410, 0.510, 0.585, 0.685,
        0.780, 0.870, 0.945, 1.035, 1.30
    ], dtype=np.float32)

    palette = np.array([
        (0.022, 0.010, 0.080),
        (0.060, 0.016, 0.135),
        (0.180, 0.016, 0.110),
        (0.610, 0.014, 0.041),
        (0.250, 0.025, 0.220),
        (0.041, 0.040, 0.340),
        (0.010, 0.078, 0.460),
        (0.017, 0.036, 0.160),
        (0.009, 0.030, 0.064),
        (0.038, 0.175, 0.285),
        (0.185, 0.102, 0.295),
        (0.350, 0.105, 0.145),
        (0.078, 0.024, 0.135),
        (0.130, 0.012, 0.060),
        (0.045, 0.008, 0.022),
    ], dtype=np.float32)

    office_colors = np.array([
        (1.000, 0.620, 0.245),
        (1.000, 0.805, 0.535),
        (0.675, 0.790, 1.000),
        (0.835, 0.915, 1.000),
        (1.000, 0.455, 0.145),
    ], dtype=np.float32)

    bay_gain = rng.uniform(0.79, 1.09, NB).astype(np.float32)
    bay_screen = rng.uniform(0.85, 1.16, NB).astype(np.float32)

    for floor in range(NF):
        y0 = floor * py
        y1 = y0 + py

        rgb = np.zeros((py, width, 3), dtype=np.float32)

        probability = 0.34 if floor < MEDIA_START else 0.145
        if not MEDIA:
            probability = 0.45

        lit_bays = (rng.random(NB) < probability).astype(np.float32)
        lit_bays *= rng.uniform(0.25, 1.0, NB).astype(np.float32)
        lit_bays *= bay_gain

        color_ids = rng.choice(
            len(office_colors), NB, p=[0.25, 0.30, 0.14, 0.21, 0.10]
        )
        office = office_colors[color_ids][bay_index]
        office_power = lit_bays[bay_index]

        # 办公室内侧进深、百叶及窗头灯箱。
        blind_level = rng.uniform(0.48, 1.13, NB).astype(np.float32)[bay_index]
        blind = np.where(fy > blind_level, 0.20, 1.0)
        interior = (
            0.36 + 0.64 * np.exp(-((fy - 0.766) / 0.245) ** 2)
        ) * blind

        office_gain = 0.165
        if floor >= MEDIA_START and MEDIA:
            office_gain = 0.058

        rgb += (
            office * office_power[..., None] *
            (interior * pane_mask)[..., None] * office_gain
        ).astype(np.float32)

        rgb += (
            office * office_power[..., None] *
            (np.exp(-((fy - 0.885) / 0.037) ** 2) *
             steel_edge)[..., None] * office_gain * 0.82
        ).astype(np.float32)

        rgb += (
            np.array((0.0019, 0.0041, 0.0092), dtype=np.float32) *
            pane_mask[..., None]
        )

        if MEDIA and floor >= MEDIA_START and floor not in MECH:
            t = (floor + fy - MEDIA_START) / (NF - MEDIA_START)

            # 展开圆周上的周期函数确保背面UV接缝连续。
            flow = (
                t
                - 0.072 * np.sin(2.0 * theta + 0.40)
                - 0.028 * np.sin(4.0 * theta - 0.55 + t * 5.1)
                + 0.023 * np.sin(3.0 * theta + t * 10.2)
            )

            art = np.stack([
                np.interp(flow, palette_t, palette[:, channel])
                for channel in range(3)
            ], axis=-1).astype(np.float32)

            def add_ribbon(center, sigma, color, gain):
                distance = (t - center) / sigma
                weight = np.exp(-(distance * distance))
                art[:] += (
                    weight[..., None] *
                    np.array(color, dtype=np.float32) *
                    gain
                ).astype(np.float32)

            def add_cloud(cx, cy, sx, sy, color, gain, slope=0.0):
                dx = np.arctan2(
                    np.sin(theta - cx), np.cos(theta - cx)
                )
                distance = (dx / sx) ** 2 + (
                    (t - cy - slope * dx) / sy
                ) ** 2
                weight = np.exp(-distance)
                art[:] += (
                    weight[..., None] *
                    np.array(color, dtype=np.float32) * gain
                ).astype(np.float32)

            # 下半部的红紫色流动光场。
            add_cloud(
                0.48, 0.112, 0.60, 0.105,
                (1.000, 0.014, 0.032), 0.43, 0.075
            )
            add_cloud(
                -0.58, 0.285, 0.48, 0.140,
                (0.018, 0.140, 1.000), 0.34, -0.055
            )
            add_cloud(
                1.70, 0.345, 0.62, 0.165,
                (0.190, 0.020, 0.940), 0.32, 0.085
            )
            add_cloud(
                -2.10, 0.145, 0.72, 0.140,
                (0.980, 0.042, 0.220), 0.33, 0.060
            )

            # 斜向流光及柔和的多层光晕。
            arc1 = (
                0.259 - 0.093 * np.sin(2.0 * theta + 0.12)
                + 0.022 * np.sin(5.0 * theta - 0.45)
            )
            arc2 = (
                0.428 + 0.079 * np.sin(3.0 * theta + 0.48)
                + 0.024 * np.cos(2.0 * theta)
            )
            arc3 = (
                0.748 + 0.081 * np.sin(2.0 * theta - 0.40)
                - 0.035 * np.cos(5.0 * theta + 0.25)
            )

            add_ribbon(arc1, 0.060, (0.280, 0.300, 0.900), 0.31)
            add_ribbon(arc1, 0.020, (0.820, 0.640, 0.800), 0.38)
            add_ribbon(arc1 + 0.026, 0.007, (0.400, 0.660, 1.000), 0.17)

            add_ribbon(arc2, 0.052, (0.060, 0.490, 1.000), 0.27)
            add_ribbon(arc2 - 0.012, 0.016, (0.360, 0.680, 1.000), 0.25)

            add_ribbon(arc3, 0.094, (0.200, 0.410, 0.620), 0.40)
            add_ribbon(arc3, 0.029, (0.660, 0.810, 0.900), 0.48)
            add_ribbon(arc3 + 0.041, 0.012, (0.980, 0.440, 0.480), 0.24)

            add_cloud(
                -0.48, 0.351, 0.34, 0.051,
                (1.000, 0.425, 0.046), 0.65, -0.075
            )
            add_cloud(
                0.26, 0.862, 0.59, 0.092,
                (0.950, 0.250, 0.320), 0.39, 0.090
            )
            add_cloud(
                -0.61, 0.788, 0.51, 0.147,
                (0.125, 0.630, 0.920), 0.37, 0.030
            )
            add_cloud(
                1.54, 0.670, 0.71, 0.089,
                (0.850, 0.380, 0.180), 0.41, -0.080
            )
            add_cloud(
                -2.22, 0.810, 0.63, 0.081,
                (0.960, 0.190, 0.450), 0.36, 0.030
            )

            # 媒体屏竖向灯珠阵列与幕墙分格。
            modulation = (
                subtle_lines *
                bay_screen[bay_index] *
                (0.94 + 0.06 * np.cos(2.0 * math.pi * fy * 4.0))
            )

            media_mask = (
                (0.32 + 0.68 * floor_mask) *
                (0.45 + 0.55 * steel_edge) *
                transom * modulation
            )

            rgb += art * media_mask[..., None]

            glow_tint = np.sqrt(np.clip(art, 0.0, 1.0))
            rgb += (
                (0.085 + 0.24 * glow_tint) *
                (vertical_led * floor_mask)[..., None]
            ).astype(np.float32)

            # 连续水平灯带的专用UV区域。
            line_rgb = (
                art * 1.03 +
                np.array((0.070, 0.097, 0.150), dtype=np.float32)
            )
            if floor % 4 == 0:
                line_rgb += np.array((0.052, 0.064, 0.085), dtype=np.float32)

            rgb = np.where(
                (fy < 0.145)[..., None], line_rgb, rgb
            ).astype(np.float32)

        elif floor in MECH:
            # 设备层保留局部青蓝反射和稀疏暖光。
            rgb *= 0.12
            rgb += (
                np.array((0.002, 0.005, 0.012), dtype=np.float32) *
                steel_edge[..., None]
            )
            if floor == MECH[-1] and MEDIA:
                rgb += (
                    np.array((0.008, 0.016, 0.047), dtype=np.float32) *
                    (0.5 + 0.5 * np.cos(theta * 6.0))[..., None]
                )

        # 将线性发光色转成可由标准sRGB图像节点读取的数据。
        rgb = np.clip(rgb, 0.0, 1.0)
        srgb = np.where(
            rgb <= 0.0031308,
            rgb * 12.92,
            1.055 * np.power(rgb, 1.0 / 2.4) - 0.055
        )
        pixels[y0:y1, :, :3] = srgb.astype(np.float32)
        pixels[y0:y1, :, 3] = 1.0

    image = bpy.data.images.new(
        "IFC_A | Procedural media emission",
        width=width, height=height,
        alpha=False, float_buffer=False
    )
    image.colorspace_settings.name = 'sRGB'
    image.pixels.foreach_set(np.ascontiguousarray(pixels).ravel())
    image.update()
    image.pack()
    return image


facade_image = build_facade_image()


def facade_material(name, base_color, metallic, roughness, strength):
    material = mat(
        name, color=base_color,
        metallic=metallic, roughness=roughness,
        emit=(1.0, 1.0, 1.0), emit_strength=strength
    )
    nt = material.node_tree
    shader = nt.nodes.get("Principled BSDF")

    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.name = "IFC Media UV"
    uv.uv_map = "IFC_MediaUV"
    uv.location = (-740, 110)

    texture = nt.nodes.new("ShaderNodeTexImage")
    texture.name = "Packed procedural emission mask"
    texture.label = "IFC | Media facade + office windows"
    texture.image = facade_image
    texture.interpolation = 'Linear'
    texture.extension = 'EXTEND'
    texture.location = (-490, 110)

    nt.links.new(uv.outputs["UV"], texture.inputs["Vector"])
    nt.links.new(texture.outputs["Color"], shader.inputs["Emission Color"])
    return material


media_strength = PARAMS["media_strength"]

glass_main = facade_material(
    "IFC | Media curtain wall",
    C["glass"], 0.48, 0.205, media_strength
)
glass_side = facade_material(
    "IFC | Media side glass",
    C["glass_blue"], 0.55, 0.235, media_strength * 0.84
)
glass_corner = facade_material(
    "IFC | Chamfered media glass",
    C["glass_dark"], 0.60, 0.185, media_strength * 0.91
)
media_strip = facade_material(
    "IFC | Programmable horizontal LED",
    (0.045, 0.055, 0.085), 0.33, 0.26, media_strength * 1.15
)

facade_mats = []
for i in range(N):
    nx = abs(NORMAL[i].x)
    ny = abs(NORMAL[i].y)
    if ny > 0.97:
        facade_mats.append(glass_main)
    elif nx > 0.97:
        facade_mats.append(glass_side)
    else:
        facade_mats.append(glass_corner)

# ============================================================
# 塔楼主体幕墙及逐层挑出的金属、玻璃、LED连续横带
# ============================================================

wall = Surface("01 | IFC_A continuous media curtain wall")
belts = Surface("02 | IFC_A horizontal floor ribbons")
service = Surface("03 | IFC_A mechanical floor louvers")

for f in range(NF):
    z = L + f * PITCH
    z_next = z + PITCH
    v0 = f / NF
    v1 = (f + 1) / NF

    wall.strip(
        ring(z, 0.0), ring(z_next, 0.0),
        facade_mats, v0, v1
    )

    is_mech = f in MECH
    is_media = MEDIA and f >= MEDIA_START and not is_mech
    projection = PARAMS["wall_projection"]

    if is_mech:
        projection += 0.15

    # 楼板下缘、阴影缝、LED光槽、拉丝金属压顶。
    r0 = ring(z + 0.025, -0.012)
    r1 = ring(z + 0.080, projection)
    r2 = ring(z + 0.225, projection)
    r3 = ring(z + 0.465, projection + 0.018)
    r4 = ring(z + 0.735, projection)
    r5 = ring(z + 0.820, -0.012)

    belts.strip(r0, r1, metal)
    belts.strip(r1, r2, dark)

    if is_media:
        belts.strip(
            r2, r3, media_strip,
            (f + 0.026) / NF,
            (f + 0.120) / NF
        )
    else:
        if is_mech:
            strip_m = ice if MEDIA and f > MEDIA_START else warm
        elif MEDIA:
            strip_m = warm if f % 3 == 0 else gold
        else:
            strip_m = warm if f % 3 == 0 else gold
        belts.strip(r2, r3, strip_m)

    belts.strip(r3, r4, spandrel)
    belts.strip(r4, r5, silver if f % 4 == 0 else metal)

    if is_mech:
        # 两个明显内收的设备转换层，带实体铝合金百叶。
        for j in range(6):
            zh = z + 1.025 + j * 0.548
            service.profile([
                (zh, -0.010, dark),
                (zh + 0.035, 0.355, louver_m),
                (zh + 0.160, 0.290, metal if j % 3 == 0 else louver_m),
                (zh + 0.185, -0.010, dark),
            ])

        trim_light = white if MEDIA and f > MEDIA_START else gold
        service.profile([
            (z_next - 0.385, -0.010, metal),
            (z_next - 0.315, 0.405, trim_light),
            (z_next - 0.145, 0.405, silver),
            (z_next - 0.060, -0.010, dark),
        ])

wall_obj = wall.finish("IFC_MediaUV")
belts_obj = belts.finish("IFC_MediaUV")
service.finish()

wall_obj["asset"] = ASSET_ID
wall_obj["floor_count"] = NF
wall_obj["media_uv"] = "IFC_MediaUV"
wall_obj["media_begin_floor"] = MEDIA_START + 1
wall_obj["media_end_floor"] = NF
wall_obj["emission_image"] = facade_image.name
wall_obj["media_enabled"] = MEDIA

# ============================================================
# 贯穿幕墙的竖向龙骨与多面折角的高亮压条
# ============================================================

mullions = []
corner_fins = []

for k, i, b, t, p, n, angle in bay_positions(0.105):
    primary = b == 0
    width = 0.165 if primary else 0.096
    depth = 0.215 if primary else 0.145
    m = silver if primary else (metal if k % 3 else louver_m)

    mullions.append(box(
        "Curtain wall mullion",
        size=(width, depth, SHOULDER - L - 0.04),
        loc=(p.x, p.y, (SHOULDER + L) * 0.5),
        material=m, rot=(0.0, 0.0, angle)
    ))

    if primary:
        p2 = p + n * 0.109
        corner_fins.append(box(
            "Chamfer polished blade",
            size=(0.062, 0.057, SHOULDER - L - 0.14),
            loc=(p2.x, p2.y, (SHOULDER + L) * 0.5),
            material=silver, rot=(0.0, 0.0, angle)
        ))

consolidate(mullions, "04 | IFC_A full-height mullion grid")
consolidate(corner_fins, "05 | IFC_A polished corner fins")

# ============================================================
# 双层大堂、内收幕墙、石材勒脚及暖色入口光檐
# ============================================================

recess = PARAMS["lobby_recess"]

base = Surface("06 | IFC_A recessed lobby and stone plinth")

base.cap(ring(0.0, -0.18), granite, upward=False)
base.profile([
    (0.000, -0.18, granite),
    (0.155, -0.18, granite),
    (0.285, -0.28, bronze),
    (0.345, -0.28, granite),
    (0.420, -0.46, granite),
    (0.420, -recess, bronze),
    (0.620, -recess, lobby_glass_dark),
])

lobby_panels = []
for i in range(N):
    if i % 7 in (1, 2, 4, 5):
        lobby_panels.append(lobby_glass_dark)
    else:
        lobby_panels.append(lobby_glass)

base.strip(
    ring(0.620, -recess),
    ring(4.750, -recess),
    lobby_panels
)

base.profile([
    (4.750, -recess, bronze),
    (4.835, -recess + 0.12, gold),
    (4.965, -recess + 0.12, bronze),
    (5.075, -recess, dark),
])

base.strip(
    ring(5.075, -recess),
    ring(9.305, -recess),
    lobby_panels[::-1]
)

base.profile([
    (9.305, -recess, bronze),
    (9.485, -recess, warm),
    (9.630, -recess + 0.16, bronze),
    (9.680, -0.430, dark),
    (9.815, -0.250, gold),
    (9.995, -0.250, bronze),
    (10.180, 0.120, metal),
    (10.340, 0.235, warm),
    (10.535, 0.235, silver),
    (10.675, 0.175, spandrel),
    (L, 0.000, dark),
])

base.finish()

lobby_frames = []
portico_columns = []

for k, i, b, t, p, n, angle in bay_positions(-recess + 0.055):
    is_primary = b == 0
    frame_width = 0.15 if is_primary else 0.09

    lobby_frames.append(box(
        "Lobby bronze frame",
        size=(frame_width, 0.135, 8.85),
        loc=(p.x, p.y, 4.995),
        material=bronze if is_primary else metal,
        rot=(0.0, 0.0, angle)
    ))

    # 主立面、侧面及折角的承重柱，避开中央入口。
    is_corner = i % 7 in (2, 4)
    is_long_span = BAYS[i] >= 7 and b in (3, 6)

    if (is_corner and is_primary) or is_long_span:
        cp = p + n * 1.10
        if cp.y < -B + 5.0 and abs(cp.x) < 7.8:
            continue

        portico_columns.append(cyl(
            "Lobby column",
            r=0.355, height=9.22,
            loc=(cp.x, cp.y, 5.045),
            material=bronze, verts=12
        ))
        portico_columns.append(cyl(
            "Column shoe",
            r=0.460, height=0.31,
            loc=(cp.x, cp.y, 0.575),
            material=granite, verts=12
        ))
        portico_columns.append(cyl(
            "Column luminous capital",
            r=0.424, height=0.19,
            loc=(cp.x, cp.y, 9.385),
            material=warm, verts=12
        ))

consolidate(lobby_frames, "07 | IFC_A lobby glazing frames")
consolidate(portico_columns, "08 | IFC_A champagne lobby columns")

# 入口玻璃门、双层门楣及薄型挑檐。
entry = []
entry_y = -B + recess - 0.24
entrance_width = 14.20

for sign in (-1, 1):
    x = sign * (entrance_width * 0.5 - 0.18)

    entry.append(box(
        "Entrance portal",
        size=(0.40, 0.55, 5.10),
        loc=(x, entry_y, 2.970),
        material=bronze
    ))
    entry.append(box(
        "Portal illuminated reveal",
        size=(0.078, 0.050, 4.84),
        loc=(x - sign * 0.105, entry_y - 0.291, 2.965),
        material=warm
    ))

for j in range(6):
    x = (j - 2.5) * 2.12
    entry.append(box(
        "Lobby door glazing",
        size=(2.005, 0.120, 3.675),
        loc=(x, entry_y - 0.115, 2.285),
        material=door_glass
    ))
    for side in (-1, 1):
        entry.append(box(
            "Door stile",
            size=(0.055, 0.145, 3.755),
            loc=(x + side * 1.012, entry_y - 0.155, 2.302),
            material=bronze
        ))
    if j in (1, 2, 3, 4):
        hx = x + (0.795 if j % 2 == 0 else -0.795)
        entry.append(tube(
            "Door pull",
            (hx, entry_y - 0.305, 1.275),
            (hx, entry_y - 0.305, 2.485),
            r=0.033, material=silver, verts=8
        ))

for z, depth, h, material in (
    (4.215, 0.42, 0.155, bronze),
    (4.405, 0.45, 0.150, warm),
    (4.840, 0.42, 0.670, spandrel),
    (5.230, 0.50, 0.110, bronze),
):
    entry.append(box(
        "Entrance transom",
        size=(entrance_width, depth, h),
        loc=(0.0, entry_y, z),
        material=material
    ))

canopy_y = -B + 0.855
for z, dx, dy, h, material in (
    (5.365, 15.60, 2.750, 0.115, bronze),
    (5.505, 15.75, 2.825, 0.165, dark),
    (5.630, 15.83, 2.875, 0.085, gold),
    (5.745, 15.88, 2.910, 0.145, silver),
):
    entry.append(box(
        "Entrance canopy",
        size=(dx, dy, h),
        loc=(0.0, canopy_y, z),
        material=material
    ))

for x in (-5.65, -2.85, 0.0, 2.85, 5.65):
    entry.append(box(
        "Canopy soffit light",
        size=(1.85, 0.18, 0.045),
        loc=(x, canopy_y - 0.47, 5.292),
        material=warm
    ))

consolidate(entry, "09 | IFC_A illuminated entrance portal")

# ============================================================
# 塔冠
# 多个相交斜平面形成高低不同、连续转折的顶部轮廓。
# ============================================================

roof_scores = []

for x, y in outline:
    xn = x / A
    yn = y / B
    score = (
        0.46 * xn
        + 0.83 * abs(xn + 0.12 * yn)
        + 0.31 * yn
        + 0.095 * abs(yn)
    )
    roof_scores.append(score)

min_score = min(roof_scores)
max_score = max(roof_scores)

roof_top = [
    H - PARAMS["crown_drop"] * (s - min_score) / (max_score - min_score)
    for s in roof_scores
]

crown = Surface("10 | IFC_A folded crown and parapet")

crown.profile([
    (SHOULDER, 0.000, dark),
    (SHOULDER + 0.080, 0.370, silver),
    (SHOULDER + 0.225, 0.370, red if MEDIA else gold),
    (SHOULDER + 0.435, 0.370, metal),
    (SHOULDER + 0.610, 0.315, dark),
    (SHOULDER + 0.760, -0.230, louver_m),
    (SHOULDER + 1.035, -0.230, silver),
    (SHOULDER + 1.175, -0.145, dark),
])

crown_facets = [
    crown_glass_alt if i % 7 in (1, 2, 3, 4) else crown_glass
    for i in range(N)
]

crown.strip(
    ring(SHOULDER + 1.175, -0.145),
    ring(offset_height(roof_top, -1.580), -0.145),
    crown_facets
)

crown.profile([
    (offset_height(roof_top, -1.580), -0.145, metal),
    (offset_height(roof_top, -1.455), 0.035, violet if MEDIA else gold),
    (offset_height(roof_top, -1.285), 0.035, spandrel),
    (offset_height(roof_top, -0.945), 0.035, dark),
    (offset_height(roof_top, -0.820), 0.150, pink if MEDIA else warm),
    (offset_height(roof_top, -0.645), 0.150, bronze),
    (offset_height(roof_top, -0.565), 0.260, red if MEDIA else gold),
    (offset_height(roof_top, -0.245), 0.260, silver),
    (offset_height(roof_top, -0.085), 0.260, metal),
    (roof_top, 0.130, silver),
    (roof_top, -0.730, louver_m),
    (offset_height(roof_top, -0.300), -0.730, dark),
    (SHOULDER + 2.650, -0.730, roof_m),
])

crown.finish()

# 折面塔冠的垂直铝框和间隔布设的灯片。
crown_blades = []

for k, i, b, t, p, n, angle in bay_positions(-0.035):
    j = (i + 1) % N
    top = interp(roof_top[i], roof_top[j], t) - 1.565
    bottom = SHOULDER + 1.15
    height = top - bottom

    if height < 0.10:
        continue

    crown_blades.append(box(
        "Crown blade",
        size=(0.145 if b == 0 else 0.100, 0.205, height),
        loc=(p.x, p.y, 0.5 * (bottom + top)),
        material=silver if b == 0 else metal,
        rot=(0.0, 0.0, angle)
    ))

    if k % 2 == 0:
        pp = p + n * 0.114
        light_m = (
            (pink if k % 6 == 0 else violet)
            if MEDIA else (gold if k % 6 else warm)
        )
        crown_blades.append(box(
            "Crown luminous reed",
            size=(0.065, 0.054, max(0.05, height - 0.23)),
            loc=(pp.x, pp.y, 0.5 * (bottom + top)),
            material=light_m,
            rot=(0.0, 0.0, angle)
        ))

consolidate(crown_blades, "11 | IFC_A crown vertical light blades")

# ============================================================
# 内收屋顶与低矮机房
# 屋顶设备均处于折面女儿墙内部，不改变塔楼主轮廓。
# ============================================================

roof_z = SHOULDER + 2.650
roof = Surface("12 | IFC_A recessed rooftop")

roof.cap(ring(roof_z, -0.730), roof_m)
roof.profile([
    (roof_z + 0.015, -1.600, metal),
    (roof_z + 0.160, -1.600, silver),
    (roof_z + 0.160, -1.920, louver_m),
    (roof_z + 0.015, -1.920, roof_m),
])
roof.finish()

plant = []

plant_units = (
    (0.0, 2.50, 19.20, 12.50, 2.10),
    (-12.9, -7.80, 6.25, 7.60, 1.35),
    (12.9, -7.80, 6.25, 7.60, 1.35),
)

for x, y, sx, sy, sz in plant_units:
    plant.append(box(
        "Recessed plant enclosure",
        size=(sx, sy, sz),
        loc=(x, y, roof_z + sz * 0.5),
        material=louver_m
    ))

    plant.append(box(
        "Plant enclosure cap",
        size=(sx + 0.24, sy + 0.24, 0.15),
        loc=(x, y, roof_z + sz + 0.075),
        material=metal
    ))

    for sign in (-1, 1):
        for k in range(4):
            plant.append(box(
                "Plant ventilation grille",
                size=(sx * 0.90, 0.115, 0.085),
                loc=(
                    x,
                    y + sign * (sy * 0.5 + 0.045),
                    roof_z + (k + 1) * sz / 5.0
                ),
                material=dark
            ))

for x in (-5.50, 0.0, 5.50):
    for y in (0.10, 4.85):
        z = roof_z + 2.30
        plant.append(cyl(
            "Roof vent collar",
            r=1.54, height=0.30,
            loc=(x, y, z),
            material=metal, verts=16
        ))
        plant.append(cyl(
            "Roof vent recess",
            r=1.30, height=0.065,
            loc=(x, y, z + 0.175),
            material=dark, verts=16
        ))
        for k in range(3):
            angle = k * math.pi / 3.0
            plant.append(box(
                "Fan protective grille",
                size=(2.48, 0.065, 0.042),
                loc=(x, y, z + 0.228),
                material=louver_m,
                rot=(0.0, 0.0, angle)
            ))

consolidate(plant, "13 | IFC_A screened rooftop equipment")

# ============================================================
# 资产检查及导出
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [o for o in bpy.data.objects if o.type == 'MESH']
triangles = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangles += len(obj.data.loop_triangles)
    obj["asset_id"] = ASSET_ID

assert len(asset_meshes) <= 40, (
    f"Mesh object budget exceeded: {len(asset_meshes)}"
)
assert 3000 <= triangles <= 40000, (
    f"Triangle budget exceeded: {triangles}"
)

print(
    f"IFC_A geometry ready: {len(asset_meshes)} meshes, "
    f"{triangles} triangles, {NB} facade bays, "
    f"{NF} typical floors, height={H:.2f}m"
)

opts = harness._parse_args()

finalize(
    "shanghai_ifc_tower_a",
    out_dir=opts["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=opts["views"] or "front,threeq",
    samples=int(opts["samples"] or 48)
)