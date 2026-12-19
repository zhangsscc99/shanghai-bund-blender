import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import random
from mathutils import Matrix
from harness import _parse_args

# ============================================================
# Shanghai IFC Tower B / 上海国金中心右塔
# 单位：m。局部坐标正面为 -Y，底面中心为原点。
# ============================================================

ASSET_ID = "shanghai_ifc_tower_b"

params = {
    "height": 256.0,
    "width": 56.0,
    "depth": 46.0,
    "yaw_deg": -11.0,

    "round_radius": 6.0,
    "round_segments": 4,
    "chamfer": 13.5,
    "chamfer_fillet": 4.5,
    "fillet_segments": 2,

    "front_bays": 18,
    "side_bays": 13,
    "diagonal_bays": 6,

    "lobby_height": 11.60,
    "floor_height": 4.72,
    "floor_count": 49,
    "media_start_floor": 10,

    "crown_fold": 5.8,
    "roof_recess": 7.0,

    "glass_offset": -0.085,
    "shell_offset": -0.19,
    "mullion_width": 0.135,
    "mullion_depth": 0.31,

    "media_offset": 0.185,
    "media_width": 0.574,
    "media_blade_width": 0.115,
    "media_strength": 1.58,
    "blade_strength": 2.65,

    "major_belts": (0, 2, 4, 6, 8, 10, 14, 18, 22,
                    26, 30, 34, 38, 42, 46, 49),
    "double_belts": (0, 10, 22, 38, 49),

    "seed": 621913,

    "colors": {
        "shell": (0.016, 0.028, 0.053),
        "spandrel": (0.030, 0.048, 0.076),
        "steel": (0.195, 0.208, 0.232),
        "silver": (0.46, 0.48, 0.50),
        "bronze": (0.42, 0.285, 0.155),
        "champagne": (0.62, 0.445, 0.245),
        "gold_light": (1.0, 0.57, 0.205),
        "ivory_light": (1.0, 0.83, 0.595),
        "white_light": (0.83, 0.91, 1.0),
        "crown_red": (0.55, 0.018, 0.035),
        "roof": (0.066, 0.077, 0.095),
        "stone": (0.115, 0.105, 0.096),
    },

    # 立面媒体灯光的线性 RGB 色标。
    "media_palette": (
        (-0.180, (0.012, 0.055, 0.275)),
        (-0.035, (0.020, 0.130, 0.565)),
        (0.035,  (0.035, 0.345, 0.920)),
        (0.095,  (0.345, 0.680, 0.960)),
        (0.135,  (0.690, 0.755, 0.865)),
        (0.175,  (0.140, 0.145, 0.425)),
        (0.218,  (0.185, 0.025, 0.205)),
        (0.272,  (0.710, 0.025, 0.085)),
        (0.324,  (0.980, 0.095, 0.105)),
        (0.372,  (0.900, 0.245, 0.285)),
        (0.418,  (0.605, 0.425, 0.565)),
        (0.465,  (0.220, 0.300, 0.545)),
        (0.525,  (0.045, 0.185, 0.650)),
        (0.578,  (0.055, 0.245, 0.760)),
        (0.630,  (0.330, 0.445, 0.700)),
        (0.675,  (0.745, 0.455, 0.510)),
        (0.723,  (0.940, 0.160, 0.125)),
        (0.770,  (0.985, 0.225, 0.095)),
        (0.824,  (0.975, 0.475, 0.215)),
        (0.885,  (1.000, 0.720, 0.405)),
        (0.943,  (0.965, 0.740, 0.560)),
        (0.985,  (0.885, 0.380, 0.310)),
        (1.045,  (0.580, 0.045, 0.100)),
        (1.180,  (0.235, 0.012, 0.036)),
    ),
}

P = params
C = P["colors"]
H = P["height"]
W = P["width"]
D = P["depth"]
HX = W * 0.5
HY = D * 0.5
LOBBY = P["lobby_height"]
FH = P["floor_height"]
NF = P["floor_count"]
MF = P["media_start_floor"]
CROWN_Z = LOBBY + NF * FH
DECK_Z = H - P["roof_recess"]
SEED = P["seed"]
TAU = math.pi * 2.0

rng = random.Random(SEED)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

# ============================================================
# 材质
# ============================================================

shell_mat = mat(
    "IFCB | Midnight structural glass",
    C["shell"], metallic=0.42, roughness=0.255
)

spandrel_mat = mat(
    "IFCB | Blue graphite spandrel",
    C["spandrel"], metallic=0.53, roughness=0.285
)

steel_mat = mat(
    "IFCB | Brushed titanium",
    C["steel"], metallic=0.78, roughness=0.285
)

silver_mat = mat(
    "IFCB | Satin silver edge",
    C["silver"], metallic=0.75, roughness=0.215
)

bronze_mat = mat(
    "IFCB | Aged champagne bronze",
    C["bronze"], metallic=0.77, roughness=0.305
)

champagne_mat = mat(
    "IFCB | Champagne anodized aluminium",
    C["champagne"], metallic=0.74, roughness=0.235
)

stone_mat = mat(
    "IFCB | Polished charcoal granite",
    C["stone"], metallic=0.20, roughness=0.265
)

roof_mat = mat(
    "IFCB | Graphite roof membrane",
    C["roof"], metallic=0.24, roughness=0.54
)

roof_screen_mat = mat(
    "IFCB | Mechanical screen",
    (0.105, 0.130, 0.155),
    metallic=0.65, roughness=0.37
)

gold_light = mat(
    "IFCB | Continuous amber architectural LED",
    (0.69, 0.39, 0.123),
    metallic=0.18, roughness=0.235,
    emit=C["gold_light"], emit_strength=3.65
)

gold_soft = mat(
    "IFCB | Recessed champagne light",
    (0.51, 0.338, 0.155),
    metallic=0.30, roughness=0.285,
    emit=(1.0, 0.625, 0.275), emit_strength=1.18
)

ivory_light = mat(
    "IFCB | Warm pearl outline",
    (0.74, 0.65, 0.465),
    metallic=0.19, roughness=0.245,
    emit=C["ivory_light"], emit_strength=4.15
)

white_light = mat(
    "IFCB | Cool white silhouette",
    (0.59, 0.69, 0.825),
    metallic=0.21, roughness=0.235,
    emit=C["white_light"], emit_strength=3.25
)

red_light = mat(
    "IFCB | Ruby crown perimeter",
    (0.32, 0.013, 0.025),
    metallic=0.23, roughness=0.265,
    emit=(1.0, 0.015, 0.031), emit_strength=2.85
)

crown_glass = mat(
    "IFCB | Bordeaux crown glazing",
    (0.105, 0.019, 0.035),
    metallic=0.46, roughness=0.205,
    emit=(0.30, 0.007, 0.020), emit_strength=0.48
)

entry_glass = mat(
    "IFCB | Entrance smoked glass",
    (0.036, 0.083, 0.105),
    metallic=0.38, roughness=0.155,
    emit=(0.055, 0.135, 0.175), emit_strength=0.39
)

lobby_glass = [
    mat(
        "IFCB | Lobby glazing %02d" % i,
        base, metallic=0.32, roughness=0.205,
        emit=emission, emit_strength=strength
    )
    for i, (base, emission, strength) in enumerate((
        ((0.060, 0.095, 0.120), (0.155, 0.230, 0.265), 0.42),
        ((0.100, 0.110, 0.100), (0.410, 0.295, 0.170), 0.68),
        ((0.155, 0.125, 0.073), (0.860, 0.480, 0.165), 0.87),
        ((0.190, 0.148, 0.100), (1.000, 0.655, 0.315), 1.15),
        ((0.055, 0.071, 0.085), (0.155, 0.137, 0.104), 0.60),
    ))
]

glass_specs = (
    ((0.018, 0.043, 0.080), (0.028, 0.065, 0.125), 0.19),
    ((0.026, 0.067, 0.109), (0.045, 0.112, 0.180), 0.24),
    ((0.042, 0.078, 0.117), (0.082, 0.143, 0.200), 0.29),
    ((0.031, 0.053, 0.082), (0.048, 0.073, 0.109), 0.23),
    ((0.052, 0.063, 0.073), (0.115, 0.130, 0.155), 0.32),
    ((0.066, 0.077, 0.075), (0.195, 0.200, 0.166), 0.39),
    ((0.078, 0.072, 0.063), (0.370, 0.255, 0.125), 0.57),
    ((0.105, 0.087, 0.062), (0.680, 0.405, 0.160), 0.72),
    ((0.147, 0.120, 0.081), (0.915, 0.595, 0.285), 0.95),
    ((0.165, 0.143, 0.100), (1.000, 0.775, 0.425), 1.28),
    ((0.100, 0.132, 0.154), (0.385, 0.570, 0.750), 0.68),
    ((0.138, 0.147, 0.151), (0.680, 0.750, 0.840), 0.77),
)

office_glass = []
for i, (base, emission, strength) in enumerate(glass_specs):
    office_glass.append(mat(
        "IFCB | Office glass %02d" % i,
        base,
        metallic=0.50 if i < 6 else 0.31,
        roughness=0.185 if i < 6 else 0.245,
        emit=emission,
        emit_strength=strength
    ))

# 使用显式顶点色：无需贴图，颜色沿每个媒体模块平滑插值。
def make_media_material(name, strength, metallic, roughness):
    m = mat(
        name,
        (1.0, 1.0, 1.0),
        metallic=metallic,
        roughness=roughness,
        emit=(1.0, 1.0, 1.0),
        emit_strength=strength
    )
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    rgb = nt.nodes.new("ShaderNodeVertexColor")
    rgb.name = "Architectural LED RGB"
    rgb.label = "Facade LED linear RGB"
    rgb.layer_name = "LED_RGB"
    rgb.location = (-490, 185)
    nt.links.new(rgb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(rgb.outputs["Color"], bsdf.inputs["Emission Color"])
    return m

media_mat = make_media_material(
    "IFCB | Media glass RGB",
    P["media_strength"], 0.21, 0.245
)

blade_mat = make_media_material(
    "IFCB | Vertical RGB light blades",
    P["blade_strength"], 0.14, 0.205
)

crown_media_mat = make_media_material(
    "IFCB | Graduated crown lantern",
    1.42, 0.24, 0.245
)

# ============================================================
# 几何批处理
# ============================================================

class Acc:
    def __init__(self, name, vertex_colors=False):
        self.name = name
        self.verts = []
        self.faces = []
        self.mats = []
        self.mat_lookup = {}
        self.face_mats = []
        self.vertex_colors = vertex_colors
        self.rgb = []

    def material_index(self, material):
        key = material.name
        if key not in self.mat_lookup:
            self.mat_lookup[key] = len(self.mats)
            self.mats.append(material)
        return self.mat_lookup[key]

    def face(self, points, material, colors=None):
        start = len(self.verts)
        self.verts.extend(tuple(p) for p in points)
        self.faces.append(tuple(range(start, start + len(points))))
        self.face_mats.append(self.material_index(material))

        if self.vertex_colors:
            if colors is None:
                colors = [(1.0, 1.0, 1.0)] * len(points)
            for c in colors:
                self.rgb.extend((c[0], c[1], c[2], 1.0))

    def solid(self, points, polygons, material):
        start = len(self.verts)
        self.verts.extend(tuple(p) for p in points)
        mi = self.material_index(material)

        for poly in polygons:
            self.faces.append(tuple(start + i for i in poly))
            self.face_mats.append(mi)

        if self.vertex_colors:
            self.rgb.extend([1.0, 1.0, 1.0, 1.0] * len(points))

    def build(self):
        if not self.faces:
            return None

        me = bpy.data.meshes.new(self.name + " Geometry")
        me.from_pydata(self.verts, [], self.faces)
        me.update()

        for material in self.mats:
            me.materials.append(material)

        me.polygons.foreach_set("material_index", self.face_mats)

        if self.vertex_colors:
            attr = me.color_attributes.new(
                name="LED_RGB",
                type='FLOAT_COLOR',
                domain='POINT'
            )
            attr.data.foreach_set("color", self.rgb)
            me.color_attributes.active_color_index = 0

        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(ob)
        return ob


# 由 harness.box 建立标准立方体拓扑，批量复用变换后的顶点。
unit_box = box("IFCB | Temporary unit box", (1, 1, 1), (0, 0, 0))
unit_mesh = unit_box.data
BOX_VERTS = [tuple(v.co) for v in unit_mesh.vertices]
BOX_FACES = [tuple(f.vertices) for f in unit_mesh.polygons]
bpy.data.objects.remove(unit_box, do_unlink=True)
bpy.data.meshes.remove(unit_mesh)


def oriented_box(acc, center, tangent, outward, width, depth, height, material):
    cx, cy, cz = center
    tx, ty = tangent
    nx, ny = outward

    points = []
    for x, y, z in BOX_VERTS:
        points.append((
            cx + tx * x * width - nx * y * depth,
            cy + ty * x * width - ny * y * depth,
            cz + z * height
        ))
    acc.solid(points, BOX_FACES, material)


def local_box(acc, center, size, material):
    oriented_box(
        acc, center, (1.0, 0.0), (0.0, -1.0),
        size[0], size[1], size[2], material
    )


def clamp(a, lo=0.0, hi=1.0):
    return max(lo, min(hi, a))


def blend(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def scale_rgb(c, s):
    return tuple(max(0.0, min(1.0, v * s)) for v in c)


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


# ============================================================
# 塔身平面：一组宽切角、一组小圆角，中心对称。
# ============================================================

outline = []
span_counts = []
span_types = []

rr = P["round_radius"]
cut = P["chamfer"]
fr = P["chamfer_fillet"]
fs = P["fillet_segments"]
rs = P["round_segments"]


def add_profile_node(x, y, count, kind, sign):
    outline.append(Vector((x * sign, y * sign)))
    span_counts.append(count)
    span_types.append(kind)


for sign in (1.0, -1.0):
    add_profile_node(
        -HX + rr, -HY,
        P["front_bays"], "main", sign
    )

    cx1 = HX - cut
    cy1 = -HY + fr

    for j in range(fs):
        angle = math.radians(-90.0 + 45.0 * j / fs)
        add_profile_node(
            cx1 + fr * math.cos(angle),
            cy1 + fr * math.sin(angle),
            1, "fillet_front", sign
        )

    a = math.radians(-45.0)
    add_profile_node(
        cx1 + fr * math.cos(a),
        cy1 + fr * math.sin(a),
        P["diagonal_bays"], "diagonal", sign
    )

    cx2 = HX - fr
    cy2 = -HY + cut

    for j in range(fs):
        angle = math.radians(-45.0 + 45.0 * j / fs)
        add_profile_node(
            cx2 + fr * math.cos(angle),
            cy2 + fr * math.sin(angle),
            1, "fillet_side", sign
        )

    add_profile_node(
        HX, -HY + cut,
        P["side_bays"], "side", sign
    )

    cx3 = HX - rr
    cy3 = HY - rr

    for j in range(rs):
        angle = math.radians(90.0 * j / rs)
        add_profile_node(
            cx3 + rr * math.cos(angle),
            cy3 + rr * math.sin(angle),
            1, "round", sign
        )

NS = len(outline)
NB = sum(span_counts)

edge_tangents = []
edge_normals = []
corner_miters = []

for i in range(NS):
    t = (outline[(i + 1) % NS] - outline[i]).normalized()
    edge_tangents.append(t)
    edge_normals.append(Vector((t.y, -t.x)))

for i in range(NS):
    a = edge_normals[(i - 1) % NS]
    b = edge_normals[i]
    bisector = (a + b).normalized()
    corner_miters.append(bisector / max(0.15, bisector.dot(b)))


def prof_point(index, offset=0.0):
    index %= NS
    return outline[index] + corner_miters[index] * offset


def span_point(index, t, offset=0.0):
    a = prof_point(index, offset)
    b = prof_point(index + 1, offset)
    return a.lerp(b, t)


def v3(p, z):
    return (p.x, p.y, z)


def roof_height_xy(p):
    # 西南侧偏低，东南切角及东立面形成高位平顶折面。
    t = clamp((p.x - 0.32 * p.y + 16.0) / 37.0)
    return H - P["crown_fold"] * (1.0 - t)


roof_heights = [roof_height_xy(p) for p in outline]


def span_roof(i, t):
    return (
        roof_heights[i] * (1.0 - t) +
        roof_heights[(i + 1) % NS] * t
    )


bays = []
accent_bays = []
k = 0

for i in range(NS):
    count = span_counts[i]
    kind = span_types[i]

    for j in range(count):
        t0 = j / count
        t1 = (j + 1) / count

        is_accent = (
            j == 0 and kind in ("main", "diagonal", "side")
        )

        if kind == "fillet_front" and j == 0:
            if span_types[(i - 1) % NS] == "main":
                is_accent = True

        if kind == "fillet_side" and j == 0:
            if span_types[(i - 1) % NS] == "diagonal":
                is_accent = True

        if kind == "round":
            prev = span_types[(i - 1) % NS]
            if prev == "side":
                is_accent = True

        bay = {
            "index": k,
            "span": i,
            "t0": t0,
            "t1": t1,
            "kind": kind,
            "accent": is_accent,
            "column_gain": rng.uniform(0.79, 1.12),
            "column_bias": rng.randrange(5)
        }

        bays.append(bay)

        if is_accent:
            accent_bays.append(bay)

        k += 1


def bay_point(bay, f, offset=0.0):
    t = bay["t0"] + f * (bay["t1"] - bay["t0"])
    return span_point(bay["span"], t, offset)


def bay_roof(bay, f):
    t = bay["t0"] + f * (bay["t1"] - bay["t0"])
    return span_roof(bay["span"], t)


def bay_frame(bay):
    i = bay["span"]
    t = bay["t0"]

    if abs(t) < 1e-8:
        n = corner_miters[i].normalized()
        direction = Vector((-n.y, n.x))
    else:
        n = edge_normals[i]
        direction = edge_tangents[i]

    return direction, n


def bay_panel(acc, bay, left, right, offset,
              bottom, top, material, colors=None):
    p0 = bay_point(bay, left, offset)
    p1 = bay_point(bay, right, offset)

    if isinstance(bottom, (tuple, list)):
        z0, z1 = bottom
    else:
        z0 = z1 = bottom

    if isinstance(top, (tuple, list)):
        z3, z2 = top
    else:
        z3 = z2 = top

    acc.face((
        v3(p0, z0),
        v3(p1, z1),
        v3(p1, z2),
        v3(p0, z3)
    ), material, colors)


def swept_ring(acc, d0, z0, d1, z1, material, roof_relative=False):
    for i in range(NS):
        j = (i + 1) % NS
        p0 = prof_point(i, d0)
        p1 = prof_point(j, d0)
        p2 = prof_point(j, d1)
        p3 = prof_point(i, d1)

        h0 = roof_heights[i] if roof_relative else 0.0
        h1 = roof_heights[j] if roof_relative else 0.0

        acc.face((
            v3(p0, h0 + z0),
            v3(p1, h1 + z0),
            v3(p2, h1 + z1),
            v3(p3, h0 + z1)
        ), material)


def ring_profile(acc, profile, roof_relative=False):
    for a, b in zip(profile[:-1], profile[1:]):
        swept_ring(
            acc,
            a[0], a[1],
            b[0], b[1],
            b[2],
            roof_relative
        )


def horizontal_cap(acc, offset, z, material, upward=True):
    pts = [v3(prof_point(i, offset), z) for i in range(NS)]
    if not upward:
        pts.reverse()
    acc.face(pts, material)


def vertical_post(acc, bay, z0, z1, offset, width, depth, material):
    direction, normal = bay_frame(bay)
    p = bay_point(bay, 0.0, 0.0) + normal * offset

    oriented_box(
        acc,
        (p.x, p.y, (z0 + z1) * 0.5),
        direction, normal,
        width, depth, z1 - z0, material
    )


def luminous_post_face(acc, bay, z0, z1, offset, width, material):
    tangent, normal = bay_frame(bay)
    center = bay_point(bay, 0.0) + normal * offset
    a = center - tangent * (width * 0.5)
    b = center + tangent * (width * 0.5)

    acc.face((
        v3(a, z0),
        v3(b, z0),
        v3(b, z1),
        v3(a, z1)
    ), material)


# ============================================================
# 主体结构、双层大堂、基座收边
# ============================================================

structure = Acc("IFCB 01 | Faceted structural envelope")
lobby = Acc("IFCB 02 | Double-height banking lobby")
windows = Acc("IFCB 03 | Individual office glazing")
mullions = Acc("IFCB 04 | Vertical curtain-wall frames")
belts = Acc("IFCB 05 | Horizontal champagne floor ribbons")
outlines = Acc("IFCB 06 | Luminous corner pilasters")
media = Acc("IFCB 07 | Panoramic media facade", vertex_colors=True)
blades = Acc("IFCB 08 | Fine linear media fins", vertex_colors=True)
crown = Acc("IFCB 09 | Folded crown and parapet")
crown_rgb = Acc("IFCB 10 | Crown gradient lantern", vertex_colors=True)
roof_details = Acc("IFCB 11 | Recessed rooftop equipment")
entry_details = Acc("IFCB 12 | Entrance metalwork")

horizontal_cap(structure, -0.26, 0.0, stone_mat, upward=False)

ring_profile(structure, (
    (-0.26, 0.0, stone_mat),
    (-0.26, 0.47, stone_mat),
    (-0.33, 0.61, champagne_mat),
    (-1.08, 0.61, bronze_mat),
    (-1.08, LOBBY - 0.64, shell_mat),
    (-0.48, LOBBY - 0.64, bronze_mat),
    (P["shell_offset"], LOBBY - 0.22, spandrel_mat),
    (P["shell_offset"], CROWN_Z, shell_mat),
    (P["shell_offset"], DECK_Z, crown_glass)
))

horizontal_cap(structure, P["shell_offset"], DECK_Z, roof_mat)

for bay in bays:
    idx = bay["index"]
    lower_choice = rng.choices(
        [0, 1, 2, 3, 4], weights=[18, 22, 26, 18, 16], k=1
    )[0]
    upper_choice = rng.choices(
        [0, 1, 2, 3, 4], weights=[24, 23, 18, 9, 26], k=1
    )[0]

    bay_panel(
        lobby, bay, 0.045, 0.955, -0.985,
        0.69, 5.51, lobby_glass[lower_choice]
    )
    bay_panel(
        lobby, bay, 0.045, 0.955, -0.985,
        5.72, LOBBY - 0.87, lobby_glass[upper_choice]
    )

    vertical_post(
        lobby, bay, 0.54, LOBBY - 0.58,
        -0.87, 0.155, 0.35,
        champagne_mat if idx % 3 == 0 else bronze_mat
    )

    if idx % 5 == 0 or bay["accent"]:
        vertical_post(
            lobby, bay, 0.04, LOBBY - 0.42,
            -0.395, 0.47, 0.71, stone_mat
        )
        luminous_post_face(
            lobby, bay, 0.75, LOBBY - 0.92,
            -0.031, 0.080, gold_soft
        )

for z, h, d, material in (
    (0.63, 0.10, -0.47, bronze_mat),
    (5.49, 0.25, -0.76, bronze_mat),
    (5.72, 0.065, -0.745, gold_soft),
    (LOBBY - 0.89, 0.20, -0.68, champagne_mat),
):
    swept_ring(lobby, d, z, d, z + h, material)


# ============================================================
# 玻璃幕墙：逐层逐跨的独立玻璃分区及随机室内灯光
# ============================================================

for bay in bays:
    idx = bay["index"]

    vertical_post(
        mullions, bay,
        LOBBY - 0.17, CROWN_Z + 0.18,
        0.012,
        P["mullion_width"],
        P["mullion_depth"],
        silver_mat if idx % 3 == 0 else steel_mat
    )

for floor in range(NF):
    z = LOBBY + floor * FH
    is_media = floor >= MF
    level_rng = random.Random(SEED + 1009 * floor)
    block_light = None
    block_length = 0
    prior_span = None

    for bay in bays:
        idx = bay["index"]

        if bay["span"] != prior_span:
            block_length = 0
            prior_span = bay["span"]

        if block_length <= 0:
            light_probability = 0.115 if is_media else 0.355

            if floor in (1, 4, 7, 9, 21, 37, 47):
                light_probability += 0.125

            if level_rng.random() < light_probability:
                block_light = level_rng.choices(
                    [6, 7, 8, 9, 10, 11],
                    weights=[21, 27, 24, 9, 13, 6],
                    k=1
                )[0]
                block_length = level_rng.randint(1, 4)
            else:
                block_light = None
                block_length = level_rng.randint(1, 5)

        if block_light is None:
            gl_idx = (
                bay["column_bias"] +
                level_rng.choice((0, 0, 0, 1, 1, 2))
            ) % 6
        else:
            gl_idx = block_light
            if level_rng.random() < 0.16:
                gl_idx = max(5, gl_idx - 1)

        block_length -= 1

        if bay["kind"] in ("diagonal", "fillet_front", "fillet_side"):
            if gl_idx < 6:
                gl_idx = min(5, gl_idx + 1)

        bay_panel(
            windows, bay,
            0.042, 0.958, P["glass_offset"],
            z + 0.485, z + FH - 0.395,
            office_glass[gl_idx]
        )


# ============================================================
# 水平楼层节奏、设备层双灯带
# ============================================================

major_levels = set(P["major_belts"])
double_levels = set(P["double_belts"])

for floor in range(NF + 1):
    z = LOBBY + floor * FH

    swept_ring(
        belts, 0.007, z - 0.315,
        0.007, z + 0.325,
        spandrel_mat
    )

    if floor in major_levels:
        is_special = floor in double_levels
        projet = 0.435 if is_special else 0.345
        hh = 0.355 if is_special else 0.24

        if floor == NF:
            led_mat = ivory_light
        elif floor < MF:
            led_mat = gold_light
        elif floor in (MF, 22, 38):
            led_mat = ivory_light
        else:
            led_mat = gold_soft

        ring_profile(belts, (
            (-0.015, z - hh, bronze_mat),
            (projet, z - hh, bronze_mat),
            (projet, z - 0.055, champagne_mat),
            (projet + 0.008, z + hh * 0.67, led_mat),
            (-0.012, z + hh, champagne_mat),
        ))

        if is_special:
            swept_ring(
                belts,
                projet - 0.025, z - hh - 0.245,
                projet - 0.025, z - hh - 0.112,
                gold_light
            )
            swept_ring(
                belts,
                projet - 0.035, z + hh + 0.075,
                projet - 0.035, z + hh + 0.175,
                bronze_mat
            )
    else:
        trim_mat = (
            gold_soft if floor < MF else
            champagne_mat if floor % 2 == 0 else steel_mat
        )
        swept_ring(
            belts,
            0.155, z - 0.071,
            0.155, z + 0.083,
            trim_mat
        )


# ============================================================
# 环绕建筑的非重复波形媒体立面
# ============================================================

def palette_color(t):
    stops = P["media_palette"]

    if t <= stops[0][0]:
        return stops[0][1]
    if t >= stops[-1][0]:
        return stops[-1][1]

    for a, b in zip(stops[:-1], stops[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            f = f * f * (3.0 - 2.0 * f)
            return blend(a[1], b[1], f)

    return stops[-1][1]


def facade_color(u, h, gain=1.0, blade=False):
    phi = TAU * u

    envelope = 0.68 + 0.32 * math.sin(math.pi * clamp(h))
    wave = (
        0.101 * math.sin(phi - 1.18 + 0.72 * math.sin(7.0 * h - 0.38)) +
        0.024 * math.sin(2.0 * phi + 7.6 * h + 0.32) +
        0.010 * math.sin(3.0 * phi - 9.0 * h)
    )

    v = h + wave * envelope
    rgb = palette_color(v)

    # 斜向柔光掠过彩色媒体层，保留局部高亮白色笔触。
    sweep_a = 0.365 + 0.105 * math.sin(phi - 0.55)
    sweep_b = 0.705 + 0.072 * math.sin(phi + 1.35)
    sweep_c = 0.105 + 0.055 * math.sin(phi - 0.80)

    glint = (
        0.315 * math.exp(-((h - sweep_a) / 0.037) ** 2) +
        0.240 * math.exp(-((h - sweep_b) / 0.044) ** 2) +
        0.205 * math.exp(-((h - sweep_c) / 0.026) ** 2)
    )

    rgb = blend(rgb, (1.0, 0.865, 0.735), clamp(glint))

    # 大幅面内部的软阴影与不同朝向的亮度差。
    soft = (
        0.895 +
        0.085 * math.cos(3.0 * phi + 4.3 * h) +
        0.045 * math.sin(4.0 * phi - 7.0 * h)
    )

    edge_fade = (
        0.69 +
        0.31 * smoothstep(0.0, 0.025, h) *
        (1.0 - smoothstep(0.975, 1.015, h))
    )

    if blade:
        whiten = (
            0.115 +
            0.070 * (0.5 + 0.5 * math.sin(phi * 7.0 + h * 4.0))
        )
        rgb = blend(rgb, (0.87, 0.90, 1.0), whiten)
        soft *= 1.045

    return scale_rgb(rgb, gain * soft * edge_fade)


def led_quad_colors(bay, f0, f1, z0, z1, gain, blade=False):
    start_z = LOBBY + MF * FH
    media_height = CROWN_Z - start_z

    u0 = (bay["index"] + f0) / NB
    u1 = (bay["index"] + f1) / NB
    h0 = (z0 - start_z) / media_height
    h1 = (z1 - start_z) / media_height

    return (
        facade_color(u0, h0, gain, blade),
        facade_color(u1, h0, gain, blade),
        facade_color(u1, h1, gain, blade),
        facade_color(u0, h1, gain, blade)
    )


orientation_gain = {
    "main": 1.00,
    "side": 0.845,
    "diagonal": 1.075,
    "fillet_front": 1.015,
    "fillet_side": 0.970,
    "round": 0.960
}

for bay in bays:
    idx = bay["index"]
    gain = bay["column_gain"] * orientation_gain[bay["kind"]]

    if idx % 9 == 4:
        gain *= 0.77

    main_left = 0.110
    main_right = main_left + P["media_width"]
    blade_left = 0.775
    blade_right = blade_left + P["media_blade_width"]

    if bay["kind"] in ("fillet_front", "fillet_side", "round"):
        main_left = 0.125
        main_right = 0.710
        blade_left = 0.786
        blade_right = 0.890

    for floor in range(MF, NF):
        z = LOBBY + floor * FH

        bottom_gap = 0.155 if floor in major_levels else 0.092
        top_gap = 0.155 if floor + 1 in major_levels else 0.092

        if floor in double_levels:
            bottom_gap = 0.405
        if floor + 1 in double_levels:
            top_gap = 0.485

        z0 = z + bottom_gap
        z1 = z + FH - top_gap

        local_gain = gain * (
            0.965 + 0.035 * math.sin(0.915 * floor + idx * 0.435)
        )

        colors = led_quad_colors(
            bay, main_left, main_right,
            z0, z1, local_gain, False
        )

        bay_panel(
            media, bay,
            main_left, main_right,
            P["media_offset"],
            z0, z1, media_mat, colors
        )

        blade_gain = (
            0.865 + 0.115 * math.cos(idx * 1.715)
        ) * orientation_gain[bay["kind"]]

        blade_colors = led_quad_colors(
            bay, blade_left, blade_right,
            z0, z1, blade_gain, True
        )

        bay_panel(
            blades, bay,
            blade_left, blade_right,
            P["media_offset"] + 0.045,
            z0, z1, blade_mat, blade_colors
        )


# ============================================================
# 白色竖向轮廓与切角加强肋
# ============================================================

for ai, bay in enumerate(accent_bays):
    z_top = bay_roof(bay, 0.0) - 0.46
    wide = bay["kind"] in ("main", "side", "diagonal")

    width = 0.48 if wide else 0.345
    depth = 0.40 if wide else 0.34
    offset = 0.255

    vertical_post(
        outlines, bay,
        LOBBY - 0.35, z_top,
        offset, width, depth,
        champagne_mat if wide else silver_mat
    )

    luminous_post_face(
        outlines, bay,
        LOBBY + 0.22, CROWN_Z - 0.10,
        offset + depth * 0.5 + 0.012,
        0.212 if wide else 0.137,
        white_light if wide else ivory_light
    )

    luminous_post_face(
        outlines, bay,
        CROWN_Z, z_top,
        offset + depth * 0.5 + 0.014,
        0.195 if wide else 0.120,
        ivory_light
    )


# ============================================================
# 屋冠：斜折外檐、暖白竖鳍、红宝石色内发光层
# ============================================================

for bay in bays:
    idx = bay["index"]

    left = 0.047
    right = 0.953

    h_left = bay_roof(bay, left)
    h_right = bay_roof(bay, right)

    base_z = CROWN_Z + 0.20
    top_left = h_left - 0.78
    top_right = h_right - 0.78

    bay_panel(
        crown, bay, 0.0, 1.0,
        -0.065,
        CROWN_Z - 0.14,
        (bay_roof(bay, 0.0) - 0.28,
         bay_roof(bay, 1.0) - 0.28),
        crown_glass
    )

    accent = 0.80 + 0.17 * math.cos(idx * 1.526)
    if bay["kind"] == "diagonal":
        accent *= 1.10

    phi0 = TAU * (idx + left) / NB
    phi1 = TAU * (idx + right) / NB

    def crown_color(phi, t):
        low = (0.835, 0.355, 0.205)
        mid = (0.590, 0.080, 0.085)
        upper = (0.285, 0.010, 0.035)

        if t <= 0.47:
            col = blend(low, mid, smoothstep(0.0, 0.47, t))
        else:
            col = blend(mid, upper, smoothstep(0.47, 1.0, t))

        variation = 0.885 + 0.115 * math.cos(phi * 3.0 - t)
        return scale_rgb(col, accent * variation)

    for a, b in ((0.0, 0.44), (0.44, 1.0)):
        za0 = base_z + (top_left - base_z) * a
        za1 = base_z + (top_right - base_z) * a
        zb0 = base_z + (top_left - base_z) * b
        zb1 = base_z + (top_right - base_z) * b

        cols = (
            crown_color(phi0, a),
            crown_color(phi1, a),
            crown_color(phi1, b),
            crown_color(phi0, b)
        )

        bay_panel(
            crown_rgb, bay,
            left, right, 0.055,
            (za0, za1), (zb0, zb1),
            crown_media_mat, cols
        )

    vertical_post(
        crown, bay,
        CROWN_Z + 0.02,
        bay_roof(bay, 0.0) - 0.415,
        0.148, 0.205, 0.285,
        champagne_mat if idx % 3 else silver_mat
    )

    if idx % 2 == 0:
        luminous_post_face(
            crown, bay,
            CROWN_Z + 0.35,
            bay_roof(bay, 0.0) - 0.73,
            0.300, 0.089,
            gold_soft if idx % 4 else ivory_light
        )


ring_profile(crown, (
    (-0.12, -0.855, bronze_mat),
    (0.325, -0.855, bronze_mat),
    (0.355, -0.660, champagne_mat),
    (0.355, -0.445, ivory_light),
    (0.295, -0.315, bronze_mat),
    (0.295, -0.135, red_light),
    (0.205, 0.0, champagne_mat),
    (-0.635, 0.0, roof_screen_mat),
    (-0.635, -0.420, roof_screen_mat),
), roof_relative=True)

# 折面女儿墙内侧与水平屋面相接。
for i in range(NS):
    j = (i + 1) % NS
    p0 = prof_point(i, -0.635)
    p1 = prof_point(j, -0.635)

    crown.face((
        v3(p1, DECK_Z - 0.08),
        v3(p0, DECK_Z - 0.08),
        v3(p0, roof_heights[i] - 0.40),
        v3(p1, roof_heights[j] - 0.40)
    ), roof_screen_mat)

# 屋冠底部锚固层及低位二道灯带。
for dz, h, d, material in (
    (0.46, 0.16, 0.255, champagne_mat),
    (0.78, 0.105, 0.265, gold_light),
    (1.20, 0.115, 0.235, bronze_mat),
):
    swept_ring(
        crown, d, CROWN_Z + dz,
        d, CROWN_Z + dz + h, material
    )


# ============================================================
# 仅属于本塔的内退式屋顶机电设施
# ============================================================

mechanical_units = (
    (-6.2, 0.0, 17.0, 20.5, 2.35),
    (7.8, 0.8, 8.8, 17.8, 1.82),
)

for ux, uy, sx, sy, sz in mechanical_units:
    local_box(
        roof_details,
        (ux, uy, DECK_Z + sz * 0.5),
        (sx, sy, sz),
        roof_screen_mat
    )

    local_box(
        roof_details,
        (ux, uy, DECK_Z + sz + 0.105),
        (sx + 0.32, sy + 0.32, 0.21),
        steel_mat
    )

    for side in (-1.0, 1.0):
        for j in range(4):
            local_box(
                roof_details,
                (ux, uy + side * (sy * 0.5 + 0.055),
                 DECK_Z + 0.35 + j * 0.385),
                (sx - 0.42, 0.155, 0.095),
                bronze_mat
            )

    for j in range(5):
        y = uy - sy * 0.36 + j * sy * 0.18
        local_box(
            roof_details,
            (ux, y, DECK_Z + sz + 0.265),
            (sx * 0.83, 0.245, 0.115),
            roof_screen_mat
        )

for x, y in ((-13.0, -13.8), (13.0, 13.2)):
    local_box(
        roof_details,
        (x, y, DECK_Z + 0.56),
        (5.3, 3.15, 1.12),
        roof_screen_mat
    )
    local_box(
        roof_details,
        (x, y, DECK_Z + 1.205),
        (5.55, 3.35, 0.17),
        steel_mat
    )


# ============================================================
# 入口：悬挑雨棚、吊杆、门框、圆形旋转门
# ============================================================

front_left = -HX + rr
front_right = HX - cut
entry_x = (front_left + front_right) * 0.5
wall_y = -HY + 1.08

canopy_width = 17.8
canopy_depth = 4.30
canopy_z = 5.90
canopy_y = wall_y - 1.77

local_box(
    entry_details,
    (entry_x, canopy_y, canopy_z),
    (canopy_width, canopy_depth, 0.315),
    bronze_mat
)

local_box(
    entry_details,
    (entry_x, canopy_y, canopy_z + 0.205),
    (canopy_width - 0.29, canopy_depth - 0.19, 0.105),
    entry_glass
)

local_box(
    entry_details,
    (entry_x, canopy_y - canopy_depth * 0.5 - 0.012, canopy_z - 0.045),
    (canopy_width - 0.08, 0.085, 0.145),
    ivory_light
)

for side in (-1.0, 1.0):
    local_box(
        entry_details,
        (entry_x + side * (canopy_width * 0.5 - 0.05),
         canopy_y, canopy_z - 0.045),
        (0.105, canopy_depth, 0.145),
        gold_light
    )

for j in range(9):
    x = entry_x - canopy_width * 0.46 + j * canopy_width * 0.115
    local_box(
        entry_details,
        (x, canopy_y, canopy_z - 0.205),
        (0.090, canopy_depth - 0.26, 0.125),
        champagne_mat
    )

for j in range(5):
    x = entry_x + (j - 2) * 3.65
    local_box(
        entry_details,
        (x, wall_y - 0.455, 2.85),
        (0.23, 0.32, 5.70),
        champagne_mat
    )

for side in (-1.0, 1.0):
    x = entry_x + side * 6.9

    local_box(
        entry_details,
        (x, wall_y - 0.32, 2.44),
        (2.47, 0.20, 4.68),
        entry_glass
    )

    for z in (0.24, 4.72):
        local_box(
            entry_details,
            (x, wall_y - 0.46, z),
            (2.62, 0.135, 0.145),
            champagne_mat
        )

    local_box(
        entry_details,
        (x, wall_y - 0.53, 1.64),
        (0.09, 0.13, 1.31),
        silver_mat
    )

entry_parts = []

for dx in (-7.25, -3.6, 3.6, 7.25):
    entry_parts.append(tube(
        "IFCB | Canopy suspension",
        (entry_x + dx, wall_y - 0.40, 8.78),
        (entry_x + dx, canopy_y - 1.72, canopy_z + 0.20),
        r=0.057, material=silver_mat, verts=8
    ))

for dx in (-3.25, 3.25):
    x = entry_x + dx
    y = wall_y - 0.57
    radius = 1.57
    door_h = 4.12

    entry_parts.append(cyl(
        "IFCB | Revolving glass door",
        r=radius, height=door_h,
        loc=(x, y, 0.11 + door_h * 0.5),
        material=entry_glass, verts=20
    ))

    for z, h, material in (
        (0.115, 0.17, bronze_mat),
        (4.245, 0.235, champagne_mat),
        (4.405, 0.085, gold_light)
    ):
        entry_parts.append(cyl(
            "IFCB | Revolving door ring",
            r=radius + 0.077, height=h,
            loc=(x, y, z),
            material=material, verts=20
        ))

    for j in range(5):
        a = math.radians(180.0 + j * 45.0)
        px = x + (radius + 0.014) * math.cos(a)
        py = y + (radius + 0.014) * math.sin(a)

        entry_parts.append(tube(
            "IFCB | Door frame",
            (px, py, 0.16), (px, py, 4.21),
            r=0.047, material=champagne_mat, verts=6
        ))

entry_obj = join(entry_parts, "IFCB 13 | Revolving doors and suspension rods")


# ============================================================
# 建立批处理网格
# ============================================================

asset_objects = []

for accumulator in (
    structure, lobby, windows, mullions,
    belts, outlines, media, blades,
    crown, crown_rgb, roof_details, entry_details
):
    obj = accumulator.build()
    if obj is not None:
        asset_objects.append(obj)

if entry_obj is not None:
    asset_objects.append(entry_obj)


# ============================================================
# 统一朝向并应用变换，保持资产原点与地面关系
# ============================================================

bpy.context.view_layer.update()

yaw = Matrix.Rotation(math.radians(P["yaw_deg"]), 4, 'Z')

for obj in asset_objects:
    original_world = obj.matrix_world.copy()
    obj.data.transform(yaw @ original_world)
    obj.matrix_world = Matrix.Identity(4)
    obj.data.update()

    obj["asset_id"] = ASSET_ID
    obj["building"] = "Shanghai IFC Tower B"
    obj["units"] = "metres"

bpy.context.view_layer.update()

# 导出前检查独立资产的几何预算。
triangle_count = 0
z_min = float("inf")
z_max = float("-inf")

for obj in asset_objects:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

    for vertex in obj.data.vertices:
        z_min = min(z_min, vertex.co.z)
        z_max = max(z_max, vertex.co.z)

assert len(asset_objects) <= 40, (
    "Mesh object budget exceeded: %d" % len(asset_objects)
)
assert 3000 <= triangle_count <= 40000, (
    "Triangle budget exceeded: %d" % triangle_count
)
assert abs(z_min) < 0.001, "Building base is not at Z=0"
assert abs(z_max - H) < 0.01, "Unexpected building height"

print(
    "IFC B geometry: meshes=%d triangles=%d bays=%d "
    "office_levels=%d height=%.2f m" %
    (len(asset_objects), triangle_count, NB, NF, z_max - z_min)
)

# harness 的显式参数优先于命令行参数，因此先读取已有解析函数。
_cli = _parse_args()

if _cli["out"] is not None or _cli["views"] != "front,threeq" or _cli["samples"] != "48":
    finalize(
        "shanghai_ifc_tower_b",
        out_dir=_cli["out"] or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "renders"
        ),
        views=_cli["views"],
        samples=int(_cli["samples"])
    )
else:
    finalize("shanghai_ifc_tower_b", out_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders"), views="front,threeq", samples=48)