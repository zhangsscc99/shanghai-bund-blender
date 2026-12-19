import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

from harness import _parse_args
from math import sin, cos, asin, atan2, sqrt, pi, radians, degrees
from mathutils import Vector

# ============================================================
# 上海国际会议中心 / Shanghai International Convention Center
# 单位：米。正面 -Y，建筑底面包围盒中心 (0, 0, 0)。
# 依据滨江夜景照片及双球直径资料估算：
# 总宽 224 m，进深 88 m，主楼檐口 39.8 m，最高点约 56 m。
# ============================================================

PARAMS = {
    "id": "shanghai_international_convention_center",
    "width": 224.0,
    "depth": 88.0,

    "arc_radius": 172.0,
    "arc_center_x": -4.4,
    "arc_front_y": -27.0,
    "arc_half_width": 74.0,
    "arc_bays": 16,
    "arc_back_y": 42.0,

    "main_roof": 39.8,
    "wing_roof": 35.8,
    "wing_outer_x": 106.5,
    "column_offset": 3.30,
    "column_width": 2.05,
    "column_depth": 2.55,

    "floor_bands": (
        (1.00, 5.85),
        (7.05, 10.95),
        (11.35, 15.25),
        (15.65, 19.55),
        (21.05, 24.25),
        (24.65, 27.85),
        (28.25, 31.45),
        (31.85, 35.05),
    ),

    "globes": (
        {
            "name": "West",
            "center": (-91.5, -23.5, 27.8),
            "radius": 19.5,
            "longitude": -78.0,
            "wing_front": -5.0,
        },
        {
            "name": "East",
            "center": (86.0, -18.0, 30.5),
            "radius": 25.0,
            "longitude": 103.0,
            "wing_front": 1.5,
        },
    ),

    "sphere_segments": 72,
    "sphere_rings": 36,
    "grid_longitude_step": 10,
    "grid_latitude_step": 10,
    "drum_segments": 32,
    "window_divisions": 4,
    "seed": 8491,
}

P = PARAMS
TAU = 2.0 * pi
R = P["arc_radius"]
CX = P["arc_center_x"]
FY = P["arc_front_y"]
NB = P["arc_bays"]
A = asin(P["arc_half_width"] / R)
BACK = P["arc_back_y"]
FLOORS = P["floor_bands"]

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
scene.unit_settings.scale_length = 1.0

# ============================================================
# 材质参数：线性色彩、自发光颜色、发光强度
# ============================================================

PALETTE = {
    # name: (base color, metallic, roughness, emission, strength)
    "granite": (
        (0.095, 0.105, 0.130), 0.18, 0.48, None, 0.0),
    "stone": (
        (0.430, 0.365, 0.270), 0.13, 0.36,
        (0.95, 0.66, 0.34), 0.22),
    "ivory": (
        (0.720, 0.645, 0.480), 0.12, 0.30,
        (1.00, 0.82, 0.51), 0.64),
    "lit_stone": (
        (0.840, 0.735, 0.550), 0.08, 0.29,
        (1.00, 0.835, 0.560), 1.55),
    "champagne": (
        (0.650, 0.440, 0.205), 0.64, 0.26,
        (1.00, 0.540, 0.180), 0.40),
    "gold": (
        (0.630, 0.385, 0.110), 0.68, 0.23,
        (1.00, 0.510, 0.120), 0.82),
    "bronze": (
        (0.245, 0.145, 0.065), 0.72, 0.30,
        (0.50, 0.220, 0.070), 0.12),
    "dark_metal": (
        (0.036, 0.049, 0.063), 0.73, 0.27, None, 0.0),
    "frame": (
        (0.055, 0.090, 0.102), 0.68, 0.25,
        (0.025, 0.075, 0.080), 0.17),
    "roof": (
        (0.175, 0.205, 0.225), 0.48, 0.43, None, 0.0),
    "roof_light": (
        (0.345, 0.365, 0.350), 0.48, 0.32, None, 0.0),
    "roof_glass": (
        (0.042, 0.135, 0.160), 0.47, 0.20,
        (0.055, 0.200, 0.230), 0.33),
    "recess": (
        (0.012, 0.025, 0.048), 0.33, 0.23,
        (0.012, 0.028, 0.052), 0.28),
    "glass_dark": (
        (0.018, 0.049, 0.078), 0.48, 0.16,
        (0.025, 0.078, 0.114), 0.34),
    "glass_blue": (
        (0.026, 0.090, 0.140), 0.39, 0.19,
        (0.065, 0.180, 0.255), 0.62),
    "glass_teal": (
        (0.024, 0.135, 0.150), 0.35, 0.17,
        (0.065, 0.255, 0.245), 0.65),
    "glass_warm": (
        (0.215, 0.140, 0.068), 0.21, 0.22,
        (1.000, 0.535, 0.180), 1.05),
    "glass_cream": (
        (0.350, 0.255, 0.140), 0.18, 0.20,
        (1.000, 0.760, 0.390), 1.52),
    "glass_lilac": (
        (0.135, 0.046, 0.175), 0.28, 0.22,
        (0.580, 0.145, 0.650), 0.82),
    "glass_rose": (
        (0.210, 0.055, 0.150), 0.24, 0.22,
        (0.870, 0.150, 0.485), 1.12),
    "glass_violet": (
        (0.077, 0.044, 0.135), 0.37, 0.20,
        (0.290, 0.115, 0.500), 0.62),
    "rose_stone": (
        (0.570, 0.335, 0.395), 0.11, 0.34,
        (1.000, 0.305, 0.480), 0.85),
    "led_warm": (
        (0.900, 0.650, 0.270), 0.12, 0.25,
        (1.000, 0.640, 0.225), 4.50),
    "led_white": (
        (0.860, 0.810, 0.610), 0.08, 0.23,
        (1.000, 0.865, 0.600), 3.40),
    "led_mint": (
        (0.175, 0.670, 0.525), 0.16, 0.22,
        (0.230, 1.000, 0.715), 3.20),
    "led_rose": (
        (0.590, 0.130, 0.350), 0.12, 0.24,
        (1.000, 0.190, 0.520), 3.00),

    # 球体海洋玻璃
    "sea_deep": (
        (0.013, 0.120, 0.130), 0.42, 0.17,
        (0.025, 0.300, 0.270), 0.83),
    "sea_jade": (
        (0.025, 0.250, 0.210), 0.37, 0.16,
        (0.055, 0.655, 0.470), 1.12),
    "sea_mint": (
        (0.040, 0.350, 0.275), 0.32, 0.17,
        (0.090, 0.850, 0.585), 1.32),
    "sea_turquoise": (
        (0.035, 0.250, 0.290), 0.38, 0.14,
        (0.065, 0.690, 0.680), 1.08),
    "sea_pale": (
        (0.100, 0.395, 0.305), 0.34, 0.18,
        (0.235, 0.880, 0.625), 1.38),

    # 球体大陆镶嵌玻璃
    "land_dark": (
        (0.230, 0.355, 0.155), 0.36, 0.19,
        (0.465, 0.745, 0.245), 1.05),
    "land_green": (
        (0.335, 0.465, 0.205), 0.31, 0.18,
        (0.590, 0.940, 0.365), 1.35),
    "land_gold": (
        (0.475, 0.485, 0.205), 0.35, 0.20,
        (0.900, 0.965, 0.410), 1.48),
    "land_light": (
        (0.485, 0.590, 0.300), 0.26, 0.21,
        (0.785, 1.000, 0.530), 1.70),

    "globe_rib": (
        (0.036, 0.135, 0.115), 0.76, 0.21,
        (0.040, 0.140, 0.090), 0.23),
    "globe_major": (
        (0.240, 0.330, 0.175), 0.74, 0.22,
        (0.310, 0.450, 0.180), 0.39),
    "globe_silver": (
        (0.395, 0.480, 0.365), 0.72, 0.20,
        (0.470, 0.665, 0.355), 0.66),
}

M = {}
for key, spec in PALETTE.items():
    color, metallic, roughness, emission, strength = spec
    M[key] = mat(
        "SICC_" + key,
        color=color,
        metallic=metallic,
        roughness=roughness,
        emit=emission,
        emit_strength=strength,
    )

# ============================================================
# 几何批处理
# 使用 harness 基础体生成模板，将重复构件按建筑分区烘焙为 Mesh。
# 弧形幕墙、球面网格等采用参数化顶点截面。
# ============================================================

def noise01(*values):
    h = P["seed"]
    for v in values:
        h = (h * 1664525 + int(v) * 1013904223 + 374761393) & 0xffffffff
        h ^= h >> 13
        h = (h * 1274126177) & 0xffffffff
    h ^= h >> 16
    return (h & 0xffffff) / 16777215.0


def extract_template(obj):
    me = obj.data
    verts = [tuple(v.co) for v in me.vertices]
    faces = [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(obj, do_unlink=True)
    if me.users == 0:
        bpy.data.meshes.remove(me)
    return verts, faces


UNIT_BOX = extract_template(box("_template_box", size=(1, 1, 1)))
UNIT_CYL = {}
UNIT_CONE = {}
UNIT_TUBE = {}

for n in (8, 12, 16, 24, 32):
    UNIT_CYL[n] = extract_template(
        cyl("_template_cylinder", r=1, height=1, verts=n)
    )

for n in (8, 12):
    UNIT_TUBE[n] = extract_template(
        tube("_template_tube", (0, 0, -0.5), (0, 0, 0.5), r=1, verts=n)
    )

UNIT_SPHERE = extract_template(
    sphere(
        "_template_globe",
        r=1.0,
        segments=P["sphere_segments"],
        rings=P["sphere_rings"],
    )
)


class Batch:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.indices = []
        self.smooth = []
        self.materials = []
        self.mat_ids = {}

    def material_id(self, key):
        if key not in self.mat_ids:
            self.mat_ids[key] = len(self.materials)
            self.materials.append(M[key])
        return self.mat_ids[key]

    def face(self, points, key, smooth=False):
        start = len(self.verts)
        self.verts.extend(points)
        self.faces.append(tuple(range(start, start + len(points))))
        self.indices.append(self.material_id(key))
        self.smooth.append(smooth)

    def indexed_face(self, indices, key, smooth=False):
        self.faces.append(tuple(indices))
        self.indices.append(self.material_id(key))
        self.smooth.append(smooth)

    def quad(self, a, b, c, d, key):
        self.face((a, b, c, d), key)

    def stamp(self, template, size, loc, key, angle=0.0):
        vv, ff = template
        sx, sy, sz = size
        x, y, z = loc
        ca, sa = cos(angle), sin(angle)
        base = len(self.verts)
        self.verts.extend(
            (
                x + vx * sx * ca - vy * sy * sa,
                y + vx * sx * sa + vy * sy * ca,
                z + vz * sz,
            )
            for vx, vy, vz in vv
        )
        mi = self.material_id(key)
        for f in ff:
            self.faces.append(tuple(base + i for i in f))
            self.indices.append(mi)
            self.smooth.append(False)

    def box(self, size, loc, key, angle=0.0):
        self.stamp(UNIT_BOX, size, loc, key, angle)

    def cylinder(self, r, z0, z1, x, y, key, n=16):
        self.stamp(
            UNIT_CYL[n], (r, r, z1 - z0),
            (x, y, (z0 + z1) * 0.5), key
        )

    def cone(self, r1, r2, z0, z1, x, y, key, n=16):
        ratio = round(r2 / r1, 7)
        ck = (n, ratio)
        if ck not in UNIT_CONE:
            UNIT_CONE[ck] = extract_template(
                cone(
                    "_template_cone", r1=1.0, r2=ratio,
                    height=1.0, verts=n
                )
            )
        self.stamp(
            UNIT_CONE[ck], (r1, r1, z1 - z0),
            (x, y, (z0 + z1) * 0.5), key
        )

    def tube(self, p0, p1, radius, key, n=8):
        p0 = Vector(p0)
        p1 = Vector(p1)
        direction = p1 - p0
        length = direction.length
        if length < 1e-6:
            return
        q = Vector((0, 0, 1)).rotation_difference(direction.normalized())
        midpoint = (p0 + p1) * 0.5
        vv, ff = UNIT_TUBE[n]
        base = len(self.verts)
        for vx, vy, vz in vv:
            p = midpoint + q @ Vector((vx * radius, vy * radius, vz * length))
            self.verts.append(tuple(p))
        mi = self.material_id(key)
        for f in ff:
            self.faces.append(tuple(base + i for i in f))
            self.indices.append(mi)
            self.smooth.append(False)

    def build(self):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(self.name + "_Mesh")
        me.from_pydata(self.verts, [], self.faces)
        for material in self.materials:
            me.materials.append(material)
        me.polygons.foreach_set("material_index", self.indices)
        me.polygons.foreach_set("use_smooth", self.smooth)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(obj)
        return obj


groups = []


def group(name):
    g = Batch(name)
    groups.append(g)
    return g


main_shell = group("01_Crescent_Main_Hall")
main_glass = group("02_Riverfront_Curtain_Wall")
main_piers = group("03_Illuminated_Colonnade")
main_trim = group("04_Champagne_Cornices")
entrance = group("05_Entrance_and_Canopy")
wing_shell = group("06_Hotel_Wings")
wing_glass = group("07_Wing_Glazing")
wing_piers = group("08_Wing_Pilasters")
rear = group("09_Rear_Elevation")
roof = group("10_Roof_and_Parapet")
roof_light = group("11_Convention_Hall_Skylight")

# ============================================================
# 弧形主楼
# ============================================================

def bow(t, offset, z):
    rr = R + offset
    return (
        CX + rr * sin(t),
        FY + R - rr * cos(t),
        z,
    )


def arc_block(g, z0, z1, outer, inner, key,
              t0=-A, t1=A, segments=NB, back_y=None):
    sections = []
    for i in range(segments + 1):
        t = t0 + (t1 - t0) * i / segments
        front0 = bow(t, outer, z0)
        front1 = bow(t, outer, z1)
        if back_y is None:
            rear0 = bow(t, inner, z0)
            rear1 = bow(t, inner, z1)
        else:
            rear0 = (front0[0], back_y, z0)
            rear1 = (front0[0], back_y, z1)
        sections.append((front0, rear0, rear1, front1))

    for i in range(segments):
        a, b, c, d = sections[i]
        e, f, h, j = sections[i + 1]
        g.quad(a, e, j, d, key)
        g.quad(b, c, h, f, key)
        g.quad(a, b, f, e, key)
        g.quad(d, j, h, c, key)

    g.face(tuple(reversed(sections[0])), key)
    g.face(sections[-1], key)


def arc_box(g, t, offset, width, depth, z0, z1, key):
    g.box(
        (width, depth, z1 - z0),
        bow(t, offset, (z0 + z1) * 0.5),
        key, t
    )


def interp(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def panel(g, p0, p1, z0, z1, key, gap=0.06, push=0.0):
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = sqrt(dx * dx + dy * dy)
    if length <= gap * 2.0:
        return
    ux, uy = dx / length, dy / length
    x0 = p0[0] + ux * gap + uy * push
    y0 = p0[1] + uy * gap - ux * push
    x1 = p1[0] - ux * gap + uy * push
    y1 = p1[1] - uy * gap - ux * push
    g.quad(
        (x0, y0, z0), (x1, y1, z0),
        (x1, y1, z1), (x0, y0, z1), key
    )


def window_material(bay, floor, section, style=0):
    val = noise01(bay + 101, floor + 17, section + 59, style * 43)
    band = noise01(bay + 201, floor + 3, style + 1)

    if style == 2:
        if floor == 0:
            return "glass_cream" if val > 0.52 else "glass_rose"
        if val < 0.13:
            return "glass_warm"
        if val < 0.31:
            return "glass_violet"
        if val < 0.70:
            return "glass_lilac"
        return "glass_rose"

    if style == 3:
        if val < 0.14:
            return "glass_warm"
        if val < 0.24:
            return "glass_cream"
        if val < 0.55:
            return "glass_dark"
        if val < 0.83:
            return "glass_blue"
        return "glass_teal"

    if floor == 0:
        if val < 0.15:
            return "glass_teal"
        if val < 0.44:
            return "glass_blue"
        if val < 0.75:
            return "glass_warm"
        return "glass_cream"

    if style == 1:
        if val < 0.23:
            return "glass_lilac"
        if val < 0.42:
            return "glass_violet"
        if val < 0.51:
            return "glass_rose"

    if band > 0.82 and val > 0.25:
        return "glass_cream" if val > 0.88 else "glass_warm"
    if val < 0.13:
        return "glass_warm"
    if val < 0.23:
        return "glass_teal"
    if val < 0.55:
        return "glass_blue"
    return "glass_dark"


# 主体暗色幕墙基底；连续弧形的结构楼板与屋檐。
arc_block(main_shell, 0.0, 0.85, 4.70, 0, "granite", back_y=BACK)
arc_block(main_shell, 0.85, 35.40, 0.0, 0, "recess", back_y=BACK)
arc_block(main_shell, 35.40, 38.95, 0.4, 0, "stone", back_y=BACK)

arc_block(main_trim, 0.72, 1.10, 4.92, -0.15, "champagne")
arc_block(main_trim, 1.10, 1.32, 3.86, -0.12, "stone")

# 主楼 8 个视觉楼层，每跨四片玻璃。
for i in range(NB):
    a0 = -A + 2.0 * A * i / NB
    a1 = -A + 2.0 * A * (i + 1) / NB
    left = bow(a0, 0.09, 0)
    right = bow(a1, 0.09, 0)

    style = 1 if i in (0, 1, 2, 14, 15) else 0
    for floor, (z0, z1) in enumerate(FLOORS):
        divisions = P["window_divisions"]
        for j in range(divisions):
            s0 = j / divisions
            s1 = (j + 1) / divisions
            w0 = interp(left, right, s0)
            w1 = interp(left, right, s1)
            key = window_material(i, floor, j, style)
            panel(
                main_glass, w0, w1,
                z0 + 0.09, z1 - 0.09,
                key, gap=0.105 if floor else 0.085,
                push=0.035
            )

    # 每两片玻璃之间设置通高金属窗梃。
    mid = interp(left, right, 0.5)
    t = (a0 + a1) * 0.5
    main_glass.box(
        (0.16, 0.20, 33.95),
        (mid[0] + 0.13 * sin(t),
         mid[1] - 0.13 * cos(t), 18.22),
        "frame", t
    )

# 开放式柱廊的水平腰线、石材过梁与嵌入灯槽。
for z0, z1, outer, inner, key in (
    (5.85, 6.15, 4.35, -0.15, "bronze"),
    (6.15, 6.68, 4.60, -0.15, "ivory"),
    (6.68, 6.94, 4.68, -0.15, "led_warm"),
    (19.55, 19.86, 3.25, -0.15, "bronze"),
    (19.86, 20.57, 3.78, -0.15, "ivory"),
    (20.57, 20.78, 3.95, -0.15, "led_white"),
    (20.78, 21.02, 3.35, -0.15, "champagne"),
    (35.15, 35.62, 4.48, -0.20, "bronze"),
    (35.62, 36.02, 4.80, -0.20, "led_warm"),
    (36.02, 37.08, 5.10, -0.20, "ivory"),
    (37.08, 37.40, 5.32, -0.20, "gold"),
    (37.40, 38.12, 4.60, -0.20, "dark_metal"),
    (38.12, 38.45, 5.45, -0.20, "led_white"),
    (38.45, 39.03, 5.80, -0.20, "champagne"),
):
    arc_block(main_trim, z0, z1, outer, inner, key)

# 弧形柱列：底座、柱身、发光石材嵌板、柱头。
for i in range(NB + 1):
    t = -A + 2.0 * A * i / NB
    d = P["column_offset"]
    w = P["column_width"] * (1.23 if i in (0, NB) else 1.0)
    dep = P["column_depth"]

    arc_box(main_piers, t, d, w + 0.85, dep + 0.85,
            0.77, 1.67, "stone")
    arc_box(main_piers, t, d, w + 0.47, dep + 0.42,
            1.67, 2.05, "champagne")
    arc_box(main_piers, t, d, w, dep,
            2.05, 35.75, "ivory")
    arc_box(main_piers, t, d + dep * 0.5 + 0.035,
            w * 0.65, 0.085, 2.20, 35.12, "lit_stone")
    arc_box(main_piers, t, d, w + 0.34, dep + 0.30,
            6.52, 7.02, "champagne")
    arc_box(main_piers, t, d, w + 0.28, dep + 0.24,
            20.05, 20.64, "stone")
    arc_box(main_piers, t, d, w + 0.45, dep + 0.38,
            34.48, 35.40, "champagne")
    arc_box(main_piers, t, d, w + 0.97, dep + 0.75,
            35.40, 36.05, "lit_stone")

    # 柱脚竖向洗墙灯。
    arc_box(main_piers, t, d + dep * 0.5 + 0.115,
            w * 0.47, 0.14, 1.90, 2.75, "led_warm")

# ============================================================
# 中部会议厅入口：扇形台阶、夹层玻璃挑檐、悬吊拉杆
# ============================================================

entry_half_angle = 2.10 * (2.0 * A / NB)

for i in range(4):
    arc_block(
        entrance,
        i * 0.215,
        (i + 1) * 0.215,
        13.50 - i * 0.98,
        3.85,
        "granite" if i < 3 else "stone",
        -entry_half_angle, entry_half_angle, 6,
    )

for z0, z1, out, inner, key in (
    (5.30, 5.49, 11.70, 2.25, "bronze"),
    (5.49, 5.75, 11.90, 2.25, "roof_glass"),
    (5.75, 5.91, 12.00, 2.25, "gold"),
    (5.91, 6.09, 12.06, 11.60, "led_warm"),
):
    arc_block(
        entrance, z0, z1, out, inner, key,
        -entry_half_angle, entry_half_angle, 8
    )

for i in range(5):
    t = -entry_half_angle + 2 * entry_half_angle * i / 4
    entrance.tube(
        bow(t, 4.46, 9.25),
        bow(t, 11.40, 5.96),
        0.115, "champagne", 8
    )
    arc_box(entrance, t, 7.44, 0.22, 9.0,
            5.24, 5.53, "bronze")

# 入口玻璃门框。
for i in range(-5, 6):
    t = i * 0.0138
    arc_box(entrance, t, 0.64, 0.15, 0.43,
            0.90, 5.45, "champagne")

# ============================================================
# 两翼与背立面
# ============================================================

LEFT_CORE = CX - P["arc_half_width"]
RIGHT_CORE = CX + P["arc_half_width"]
WING_X = P["wing_outer_x"]


def oriented_box(g, a, b, offset, depth, z0, z1, key,
                 extra_length=0.0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = sqrt(dx * dx + dy * dy)
    ux, uy = dx / length, dy / length
    g.box(
        (length + extra_length, depth, z1 - z0),
        ((a[0] + b[0]) * 0.5 + uy * offset,
         (a[1] + b[1]) * 0.5 - ux * offset,
         (z0 + z1) * 0.5),
        key, atan2(dy, dx)
    )


def straight_facade(g_glass, g_piers, a, b, bays, style,
                    seed, height=35.10, rear_mode=False):
    a = (a[0], a[1], 0.0)
    b = (b[0], b[1], 0.0)
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = sqrt(dx * dx + dy * dy)
    ux, uy = dx / length, dy / length
    angle = atan2(dy, dx)

    for i in range(bays):
        left = interp(a, b, i / bays)
        right = interp(a, b, (i + 1) / bays)
        for floor, (z0, z1) in enumerate(FLOORS):
            if z0 >= height:
                continue
            for j in range(3):
                u0 = j / 3.0
                u1 = (j + 1) / 3.0
                key = window_material(i + seed, floor, j, style)
                panel(
                    g_glass,
                    interp(left, right, u0),
                    interp(left, right, u1),
                    z0 + 0.08, min(z1 - 0.08, height),
                    key, gap=0.105, push=0.095
                )

    for i in range(bays + 1):
        point = interp(a, b, i / bays)
        x, y = point[0], point[1]
        w = 0.88 if rear_mode else 1.27
        d = 0.80 if rear_mode else 1.22
        if i == 0 or i == bays:
            w *= 1.35

        def pier_box(width, depth, outward, low, high, material):
            g_piers.box(
                (width, depth, high - low),
                (x + uy * outward, y - ux * outward,
                 (low + high) * 0.5),
                material, angle
            )

        stone_key = (
            "rose_stone" if style == 2 and i % 3 != 0
            else "stone" if rear_mode else "ivory"
        )
        pier_box(w, d, d * 0.42, 0.70, height, stone_key)
        pier_box(w + 0.40, d + 0.27, d * 0.43,
                 0.35, 1.38, "champagne")
        pier_box(w + 0.34, d + 0.25, d * 0.43,
                 height - 0.60, height + 0.15, "ivory")

        if not rear_mode:
            strip_key = "led_rose" if style == 2 else "lit_stone"
            pier_box(w * 0.43, 0.09, d * 0.93,
                     1.75, height - 0.72, strip_key)

    # 每层水平金属窗间梁。
    for z in (6.45, 20.17, 35.10):
        if z > height + 0.3:
            continue
        oriented_box(
            g_piers, a, b, 0.65, 1.48,
            z - 0.32, z + 0.29, "champagne",
            extra_length=0.7
        )
        oriented_box(
            g_piers, a, b, 1.38, 0.10,
            z + 0.10, z + 0.29,
            "led_rose" if style == 2 else "led_warm",
            extra_length=0.7
        )


for index, globe in enumerate(P["globes"]):
    west = index == 0
    x0 = -WING_X if west else RIGHT_CORE - 1.20
    x1 = LEFT_CORE + 1.20 if west else WING_X
    y0 = globe["wing_front"]
    y1 = BACK
    width = x1 - x0
    depth = y1 - y0
    mx = (x0 + x1) * 0.5
    my = (y0 + y1) * 0.5

    for z0, z1, expand, key in (
        (0.00, 0.80, 0.65, "granite"),
        (0.80, 34.65, 0.00, "recess"),
        (34.65, 35.07, 0.72, "ivory"),
        (35.07, 35.30, 1.05, "led_warm"),
        (35.30, 35.80, 1.35, "champagne"),
        (35.80, 36.07, 0.95, "roof"),
    ):
        wing_shell.box(
            (width + 2 * expand, depth + 2 * expand, z1 - z0),
            (mx, my, (z0 + z1) * 0.5), key
        )

    straight_facade(
        wing_glass, wing_piers,
        (x0, y0), (x1, y0), 4,
        1 if west else 2,
        index * 50 + 18, height=34.63
    )

    if west:
        outer_a = (x0, y1)
        outer_b = (x0, y0)
    else:
        outer_a = (x1, y0)
        outer_b = (x1, y1)

    straight_facade(
        wing_glass, wing_piers, outer_a, outer_b,
        6, 1 if west else 2,
        index * 50 + 36, height=34.63
    )

    # 翼楼屋顶压边与退台机房。
    for xx in (x0 + 0.55, x1 - 0.55):
        roof.box(
            (0.38, depth - 0.90, 0.74),
            (xx, my, 36.36), "roof_light"
        )
    roof.box(
        (width - 1.2, 0.40, 0.74),
        (mx, y1 - 0.55, 36.36), "roof_light"
    )
    roof.box(
        (width * 0.61, depth * 0.43, 1.32),
        (mx, my + 3.0, 36.65), "roof"
    )
    roof.box(
        (width * 0.64, depth * 0.46, 0.25),
        (mx, my + 3.0, 37.43), "roof_light"
    )

# 建筑背面，从右向左建模以使法线朝 +Y。
straight_facade(
    rear, rear,
    (WING_X, BACK), (-WING_X, BACK),
    23, 3, 307, height=34.60, rear_mode=True
)

for z0, z1, depth, key in (
    (0.00, 0.80, 1.70, "granite"),
    (35.00, 35.40, 1.75, "champagne"),
    (35.40, 35.62, 1.88, "led_warm"),
):
    rear.box(
        (2 * WING_X + 1.0, depth, z1 - z0),
        (0.0, BACK + depth * 0.5, (z0 + z1) * 0.5), key
    )

# 主楼背部上层檐带。
for z0, z1, key in (
    (35.62, 37.75, "stone"),
    (37.75, 38.12, "bronze"),
    (38.12, 38.42, "led_white"),
    (38.42, 39.15, "champagne"),
):
    rear.box(
        (2 * P["arc_half_width"] + 1.3, 1.16, z1 - z0),
        (CX, BACK + 0.47, (z0 + z1) * 0.5), key
    )

# ============================================================
# 平缓屋顶与弧形天窗
# ============================================================

arc_block(
    roof, 38.95, 39.25,
    5.66, 0, "roof",
    back_y=BACK + 0.78
)
arc_block(
    roof, 39.25, P["main_roof"],
    5.67, 4.85, "roof_light"
)
arc_block(
    roof, 39.28, 39.60,
    5.76, 5.66, "gold"
)

for xx in (LEFT_CORE - 1.95, RIGHT_CORE + 1.95):
    roof.box(
        (0.70, 47.3, 0.62),
        (xx, 18.85, 39.47), "roof_light"
    )

roof.box(
    (2 * P["arc_half_width"] + 4.1, 0.68, 0.62),
    (CX, BACK + 0.50, 39.47), "roof_light"
)

# 弧线形大会堂采光顶，沿径向作低矮筒拱。
SKY_ANGLE = A * 0.78
SKY_SEGMENTS = 14
SKY_PROFILE = (
    (-6.80, 39.28),
    (-7.25, 40.06),
    (-11.0, 40.85),
    (-16.2, 41.46),
    (-21.0, 41.68),
    (-25.8, 41.46),
    (-31.0, 40.85),
    (-34.8, 40.06),
    (-35.25, 39.28),
)

for i in range(SKY_SEGMENTS):
    t0 = -SKY_ANGLE + 2 * SKY_ANGLE * i / SKY_SEGMENTS
    t1 = -SKY_ANGLE + 2 * SKY_ANGLE * (i + 1) / SKY_SEGMENTS

    for j in range(len(SKY_PROFILE) - 1):
        d0, z0 = SKY_PROFILE[j]
        d1, z1 = SKY_PROFILE[j + 1]
        key = "roof_light" if j in (0, 7) else "roof_glass"
        roof_light.quad(
            bow(t0, d0, z0), bow(t1, d0, z0),
            bow(t1, d1, z1), bow(t0, d1, z1),
            key
        )

# 采光顶横肋采用贴合曲面的金属窄条。
for i in range(SKY_SEGMENTS + 1):
    t = -SKY_ANGLE + 2 * SKY_ANGLE * i / SKY_SEGMENTS
    dt = 0.00148
    for j in range(len(SKY_PROFILE) - 1):
        d0, z0 = SKY_PROFILE[j]
        d1, z1 = SKY_PROFILE[j + 1]
        roof_light.quad(
            bow(t - dt, d0, z0 + 0.075),
            bow(t + dt, d0, z0 + 0.075),
            bow(t + dt, d1, z1 + 0.075),
            bow(t - dt, d1, z1 + 0.075),
            "roof_light"
        )

for t, reverse in ((-SKY_ANGLE, True), (SKY_ANGLE, False)):
    points = [bow(t, d, z) for d, z in SKY_PROFILE]
    roof_light.face(
        tuple(reversed(points)) if reverse else tuple(points),
        "roof_light"
    )

# 后部低矮设备层。
for i in range(3):
    xx = CX + (i - 1) * 38.0
    roof.box(
        (31.5, 11.8, 1.14),
        (xx, 28.20, 39.81), "roof"
    )
    roof.box(
        (32.3, 12.4, 0.30),
        (xx, 28.20, 40.53), "roof_light"
    )
    for k in range(3):
        roof.box(
            (7.8, 7.0, 0.34),
            (xx + (k - 1) * 9.3, 28.2, 40.85),
            "frame"
        )

# ============================================================
# 双球地球仪：无外部贴图，参数化经纬度大陆轮廓
# ============================================================

CONTINENTS = (
    # 欧亚大陆
    (
        (-10, 36), (-9, 43), (-4, 48), (1, 50),
        (7, 54), (12, 57), (7, 61), (15, 69),
        (26, 71), (35, 66), (43, 67), (53, 71),
        (68, 73), (80, 73), (94, 77), (111, 74),
        (126, 73), (140, 71), (155, 73), (166, 69),
        (178, 69), (179, 61), (167, 58), (158, 59),
        (163, 51), (157, 50), (150, 59), (141, 55),
        (136, 47), (130, 42), (128, 37), (122, 39),
        (121, 32), (116, 25), (110, 21), (108, 14),
        (105, 10), (101, 13), (103, 5), (100, 2),
        (97, 8), (98, 17), (94, 19), (90, 23),
        (86, 21), (81, 15), (78, 7), (74, 11),
        (71, 19), (67, 24), (61, 25), (57, 27),
        (52, 26), (48, 30), (43, 30), (38, 35),
        (35, 38), (30, 40), (27, 41), (25, 37),
        (20, 38), (15, 41), (13, 44), (8, 43),
        (4, 42), (1, 39), (-5, 36),
    ),
    # 非洲
    (
        (-17, 15), (-16, 23), (-12, 29), (-6, 35),
        (3, 36), (11, 37), (13, 33), (22, 32),
        (28, 31), (33, 30), (36, 24), (41, 13),
        (51, 11), (48, 5), (43, -1), (41, -8),
        (39, -16), (34, -22), (32, -28), (28, -33),
        (19, -35), (14, -30), (11, -22), (12, -15),
        (8, -5), (9, 3), (5, 5), (0, 5),
        (-7, 4), (-13, 8),
    ),
    # 阿拉伯半岛
    (
        (34, 30), (45, 31), (49, 26), (55, 24),
        (58, 21), (51, 15), (44, 12), (40, 18),
    ),
    # 北美洲
    (
        (-168, 66), (-163, 71), (-150, 72), (-139, 69),
        (-130, 71), (-118, 73), (-106, 73), (-95, 70),
        (-87, 68), (-82, 63), (-78, 62), (-74, 69),
        (-65, 65), (-59, 56), (-55, 52), (-60, 48),
        (-67, 45), (-72, 42), (-76, 38), (-80, 32),
        (-80, 25), (-84, 27), (-88, 30), (-96, 28),
        (-96, 22), (-90, 20), (-86, 16), (-82, 10),
        (-78, 8), (-83, 7), (-90, 13), (-95, 16),
        (-104, 19), (-109, 24), (-115, 29), (-117, 34),
        (-123, 39), (-124, 46), (-129, 52), (-135, 57),
        (-145, 60), (-154, 58), (-160, 60), (-166, 61),
    ),
    # 南美洲
    (
        (-81, 8), (-75, 11), (-68, 12), (-60, 8),
        (-51, 4), (-48, 0), (-41, -2), (-35, -6),
        (-38, -13), (-40, -19), (-45, -24), (-52, -28),
        (-54, -34), (-61, -39), (-65, -46), (-67, -54),
        (-73, -55), (-76, -47), (-74, -39), (-71, -32),
        (-70, -23), (-75, -16), (-79, -9), (-81, -3),
    ),
    # 格陵兰岛
    (
        (-73, 75), (-63, 80), (-46, 83), (-24, 82),
        (-15, 77), (-22, 70), (-36, 64), (-44, 59),
        (-52, 64), (-55, 71),
    ),
    # 澳大利亚
    (
        (113, -22), (115, -15), (122, -14), (127, -14),
        (132, -11), (137, -14), (141, -17), (143, -11),
        (147, -16), (153, -25), (152, -31), (147, -37),
        (139, -38), (134, -34), (130, -32), (123, -34),
        (116, -34),
    ),
    # 东南亚群岛
    (
        (95, 6), (102, 2), (107, -5), (104, -7), (99, -3),
    ),
    (
        (108, 6), (116, 7), (120, 1), (116, -5),
        (110, -4), (108, 0),
    ),
    (
        (105, -5), (117, -7), (115, -10), (106, -9),
    ),
    (
        (130, -2), (139, -2), (150, -6), (148, -10),
        (140, -9), (134, -5),
    ),
    # 日本列岛
    (
        (130, 31), (134, 34), (139, 37), (141, 43),
        (145, 45), (144, 40), (141, 35), (136, 32),
    ),
    # 菲律宾
    (
        (119, 19), (123, 18), (126, 10), (125, 5),
        (120, 8), (121, 13),
    ),
    # 英伦三岛
    (
        (-8, 50), (-5, 58), (0, 59), (2, 53), (-2, 50),
    ),
    # 马达加斯加
    (
        (44, -13), (50, -12), (49, -21), (45, -26), (43, -21),
    ),
    # 新西兰
    (
        (166, -46), (171, -42), (174, -36), (179, -37),
        (177, -42), (170, -47),
    ),
)

LAND_SHAPES = []
for poly in CONTINENTS:
    LAND_SHAPES.append((
        min(v[0] for v in poly), max(v[0] for v in poly),
        min(v[1] for v in poly), max(v[1] for v in poly),
        poly
    ))


def inside_polygon(x, y, poly):
    inside = False
    x0, y0 = poly[-1]
    for x1, y1 in poly:
        if (y0 > y) != (y1 > y):
            ix = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if x < ix:
                inside = not inside
        x0, y0 = x1, y1
    return inside


def is_land(lon, lat):
    lon = (lon + 180.0) % 360.0 - 180.0
    for xmin, xmax, ymin, ymax, poly in LAND_SHAPES:
        if xmin <= lon <= xmax and ymin <= lat <= ymax:
            if inside_polygon(lon, lat, poly):
                return True
    return False


def globe_point(center, radius, lon, lat):
    cl = cos(lat)
    return (
        center[0] + radius * cl * sin(lon),
        center[1] - radius * cl * cos(lon),
        center[2] + radius * sin(lat),
    )


def globe_panel_material(lon, lat, longitude, globe_index):
    geo_lon = lon + longitude
    u = int((lon + 180.0) / 5.0)
    v = int((lat + 90.0) / 5.0)
    q = noise01(u, v, globe_index + 777)

    if is_land(geo_lon, lat):
        if lat > 57.0 or q > 0.88:
            return "land_light"
        if q < 0.15:
            return "land_dark"
        if q < 0.65:
            return "land_green"
        return "land_gold"

    if lat < -30.0:
        return "sea_jade" if q > 0.40 else "sea_deep"
    if lat > 59.0:
        return "sea_turquoise" if q > 0.4 else "sea_jade"
    if q < 0.10:
        return "sea_deep"
    if q < 0.38:
        return "sea_jade"
    if q < 0.69:
        return "sea_mint"
    if q < 0.91:
        return "sea_turquoise"
    return "sea_pale"


def build_globe_glass(g, center, radius, longitude, globe_index):
    vv, ff = UNIT_SPHERE
    base = len(g.verts)
    for x, y, z in vv:
        g.verts.append((
            center[0] + radius * x,
            center[1] + radius * y,
            center[2] + radius * z,
        ))

    for f in ff:
        vx = sum(vv[i][0] for i in f) / len(f)
        vy = sum(vv[i][1] for i in f) / len(f)
        vz = sum(vv[i][2] for i in f) / len(f)
        ln = sqrt(vx * vx + vy * vy + vz * vz)
        lon = degrees(atan2(vx, -vy))
        lat = degrees(asin(max(-1.0, min(1.0, vz / ln))))
        key = globe_panel_material(lon, lat, longitude, globe_index)
        g.indexed_face(tuple(base + i for i in f), key, smooth=True)


def latitude_band(g, center, radius, latitude, width, key, lift=0.12):
    lat = radians(latitude)
    delta = width / (2.0 * radius)
    rr = radius + lift
    n = P["sphere_segments"]
    base = len(g.verts)

    for i in range(n):
        lon = TAU * i / n
        g.verts.append(globe_point(center, rr, lon, lat - delta))
        g.verts.append(globe_point(center, rr, lon, lat + delta))

    for i in range(n):
        j = (i + 1) % n
        g.indexed_face(
            (base + 2 * i, base + 2 * j,
             base + 2 * j + 1, base + 2 * i + 1),
            key
        )


def longitude_band(g, center, radius, longitude, width, key):
    lon = radians(longitude)
    rr = radius + 0.105
    base = len(g.verts)
    latitudes = list(range(-50, 91, 5))

    for latitude in latitudes:
        lat = radians(latitude)
        half = min(
            radians(3.8),
            width / (2.0 * radius * max(0.09, abs(cos(lat))))
        )
        g.verts.append(globe_point(center, rr, lon - half, lat))
        g.verts.append(globe_point(center, rr, lon + half, lat))

    for i in range(len(latitudes) - 1):
        a = base + i * 2
        g.indexed_face((a, a + 1, a + 3, a + 2), key)


def build_globe_grid(g, center, radius):
    scale = radius / 25.0

    # 纵向经线：主肋每 30°，次肋每 10°。
    for lon in range(0, 360, P["grid_longitude_step"]):
        major = lon % 30 == 0
        longitude_band(
            g, center, radius, lon,
            (0.48 if major else 0.29) * scale,
            "globe_major" if major else "globe_rib"
        )

    # 横向纬线：赤道加宽，其余纵横交错。
    for lat in range(-40, 81, P["grid_latitude_step"]):
        major = lat % 30 == 0
        width = 0.72 if lat == 0 else 0.43 if major else 0.285
        latitude_band(
            g, center, radius, lat, width * scale,
            "globe_silver" if lat == 0
            else "globe_major" if major else "globe_rib",
            lift=0.155
        )

    # 赤道金属主圈上下的双道低亮度金色镶线。
    for latitude in (-1.42, 1.42):
        latitude_band(
            g, center, radius, latitude,
            0.145 * scale, "gold", lift=0.19
        )


# ============================================================
# 双球下方圆形门厅及多级承托基座
# ============================================================

def revolved_profile(g, x, y, profile, n):
    rings = []
    for radius, z, key in profile:
        start = len(g.verts)
        for i in range(n):
            angle = TAU * i / n
            g.verts.append((
                x + radius * sin(angle),
                y - radius * cos(angle),
                z
            ))
        rings.append(start)

    for k in range(len(profile) - 1):
        ring0, ring1 = rings[k], rings[k + 1]
        key = profile[k][2]
        for i in range(n):
            j = (i + 1) % n
            g.indexed_face(
                (ring0 + i, ring0 + j, ring1 + j, ring1 + i),
                key
            )

    g.indexed_face(
        tuple(rings[0] + i for i in reversed(range(n))),
        "granite"
    )
    g.indexed_face(
        tuple(rings[-1] + i for i in range(n)),
        profile[-1][2]
    )


def drum_glazing(g, x, y, radius, z0, z1, n, seed, upper=False):
    for i in range(n):
        t0 = TAU * i / n
        t1 = TAU * (i + 1) / n
        a = (x + radius * sin(t0), y - radius * cos(t0), 0.0)
        b = (x + radius * sin(t1), y - radius * cos(t1), 0.0)
        q = noise01(i, seed, 94 if upper else 93)
        if upper:
            key = (
                "glass_teal" if q < 0.45
                else "glass_blue" if q < 0.72
                else "glass_warm"
            )
        else:
            key = (
                "glass_cream" if q < 0.24
                else "glass_warm" if q < 0.56
                else "glass_dark" if q < 0.8
                else "glass_teal"
            )

        mid = interp(a, b, 0.5)
        panel(g, a, mid, z0, z1, key, gap=0.075, push=0.045)
        panel(
            g, mid, b, z0, z1,
            key if q < 0.78 else "glass_blue",
            gap=0.075, push=0.045
        )


def build_drum(g, details, center, radius, globe_index):
    x, y, cz = center
    r = radius
    n = P["drum_segments"]
    seat_z = cz - 0.703 * r
    seat_r = r * 0.714 + 0.47
    base_glass_r = r - 1.52
    upper_r = seat_r - 0.88

    profile = (
        (r + 1.00, 0.00, "granite"),
        (r + 1.00, 0.47, "stone"),
        (r + 0.82, 0.76, "champagne"),
        (r + 0.82, 0.96, "bronze"),
        (base_glass_r, 0.96, "recess"),
        (base_glass_r, 4.96, "bronze"),
        (r + 0.12, 4.96, "ivory"),
        (r + 0.46, 5.34, "gold"),
        (r + 0.46, 5.62, "led_warm"),
        (r + 0.46, 5.89, "champagne"),
        (r + 0.15, 6.18, "roof"),
        (seat_r + 1.75, 6.32, "bronze"),
        (seat_r + 0.30, 7.15, "gold"),
        (seat_r + 0.30, 7.40, "led_mint"),
        (upper_r, 7.55, "recess"),
        (upper_r, seat_z - 1.35, "bronze"),
        (seat_r - 0.15, seat_z - 1.15, "champagne"),
        (seat_r + 0.28, seat_z - 0.64, "gold"),
        (seat_r + 0.28, seat_z - 0.32, "led_mint"),
        (seat_r + 0.20, seat_z - 0.08, "globe_major"),
        (seat_r, seat_z + 0.32, "globe_major"),
    )
    revolved_profile(g, x, y, profile, n)

    drum_glazing(
        details, x, y, base_glass_r,
        1.10, 4.83, n, globe_index, False
    )
    drum_glazing(
        details, x, y, upper_r,
        7.62, seat_z - 1.43, n, globe_index, True
    )

    for i in range(n):
        angle = TAU * i / n
        sn, cs = sin(angle), cos(angle)

        low_key = "ivory" if i % 2 == 0 else "champagne"
        r0 = base_glass_r + 0.25
        details.box(
            (0.45 if i % 2 == 0 else 0.24, 0.60, 4.06),
            (x + r0 * sn, y - r0 * cs, 2.98),
            low_key, angle
        )

        r1 = upper_r + 0.17
        z0, z1 = 7.39, seat_z - 1.02
        details.box(
            (0.24, 0.44, z1 - z0),
            (x + r1 * sn, y - r1 * cs, (z0 + z1) * 0.5),
            "globe_silver" if i % 4 == 0 else "bronze", angle
        )


for idx, globe in enumerate(P["globes"]):
    label = globe["name"]
    center = globe["center"]
    radius = globe["radius"]

    globe_glass = group("%02d_%s_Geographic_Glass" % (12 + idx * 4, label))
    globe_grid = group("%02d_%s_Meridian_Lattice" % (13 + idx * 4, label))
    globe_drum = group("%02d_%s_Rotunda" % (14 + idx * 4, label))
    globe_details = group("%02d_%s_Rotunda_Details" % (15 + idx * 4, label))

    build_globe_glass(globe_glass, center, radius, globe["longitude"], idx)
    build_globe_grid(globe_grid, center, radius)
    build_drum(globe_drum, globe_details, center, radius, idx)

    x, y, z = center
    top = z + radius

    # 球顶小型金属汇交节点。
    globe_details.cylinder(
        radius * 0.089, top - 0.14, top + 0.15,
        x, y, "globe_major", 16
    )
    globe_details.cone(
        radius * 0.078, radius * 0.040,
        top + 0.15, top + 0.51,
        x, y, "champagne", 16
    )
    globe_details.cylinder(
        radius * 0.041, top + 0.50, top + 0.65,
        x, y, "led_mint", 12
    )

# ============================================================
# 创建最终网格，检查对象数、三角面预算和落地坐标。
# ============================================================

objects = []
for batch in groups:
    obj = batch.build()
    if obj is not None:
        objects.append(obj)

bpy.context.view_layer.update()

triangle_count = 0
for obj in objects:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

min_corner = Vector((1e9, 1e9, 1e9))
max_corner = Vector((-1e9, -1e9, -1e9))

for obj in objects:
    for corner in obj.bound_box:
        p = obj.matrix_world @ Vector(corner)
        for axis in range(3):
            min_corner[axis] = min(min_corner[axis], p[axis])
            max_corner[axis] = max(max_corner[axis], p[axis])

# 精确修正由局部檐口和几何离散化造成的包围盒微小偏移。
offset = Vector((
    -(min_corner.x + max_corner.x) * 0.5,
    -(min_corner.y + max_corner.y) * 0.5,
    -min_corner.z,
))

if offset.length > 1.0e-7:
    for obj in objects:
        for vertex in obj.data.vertices:
            vertex.co += offset
        obj.data.update()

bpy.context.view_layer.update()

print(
    "SICC asset: meshes=%d triangles=%d dimensions=(%.2f, %.2f, %.2f)" %
    (
        len(objects), triangle_count,
        max_corner.x - min_corner.x,
        max_corner.y - min_corner.y,
        max_corner.z - min_corner.z,
    )
)

assert len(objects) <= 40, "Mesh object limit exceeded"
assert 3000 <= triangle_count <= 40000, (
    "Triangle budget exceeded: %d" % triangle_count
)

# harness 的显式参数优先于命令行参数，因此先读取已有解析器的结果。
cli = _parse_args()

finalize(
    "shanghai_international_convention_center",
    out_dir=cli["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=cli["views"] or "front,threeq",
    samples=int(cli["samples"] or 48),
    ground=False
)