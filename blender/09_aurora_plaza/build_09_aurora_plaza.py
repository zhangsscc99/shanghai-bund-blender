import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from harness import *
reset_scene()

import harness
import random
import numpy as np
from mathutils import Matrix, Vector, Euler
from math import pi, sin, cos, sqrt, atan2, radians

# ============================================================
# Aurora Plaza / 震旦国际大楼
# 1 Blender unit = 1 metre
# Front: -Y, building axis: +Z
# ============================================================

ASSET_ID = "aurora_plaza"

PARAMS = {
    "height": 185.0,
    "width": 56.0,
    "depth": 32.4,
    "corner_cut": 1.65,
    "floors": 38,
    "lobby_height": 9.0,
    "podium_height": 15.6,
    "office_floors": 33,
    "office_pitch": 4.4,
    "sky_lounge_height": 5.1,
    "crown_height": 11.8,
    "screen_width": 47.4,
    "screen_bays": 24,
    "side_bays": 16,
    "rear_bays": 28,
    "screen_resolution": 768,
    "screen_strength": 4.8,
    "ribbon_strands": 280,
    "random_seed": 91438,
    "plant_width": 38.0,
    "plant_depth": 20.2,
    "plant_height": 5.7,
    "parapet_height": 0.84,
    "logo_cn_size": 7.35,
    "logo_en_height": 5.15,
    "logo_stroke": 0.51,
}

COLORS = {
    "bronze": (0.225, 0.115, 0.034),
    "gold": (0.49, 0.269, 0.078),
    "light_gold": (0.69, 0.435, 0.163),
    "dark_gold": (0.115, 0.057, 0.019),
    "black_bronze": (0.036, 0.023, 0.016),
    "graphite": (0.034, 0.042, 0.059),
    "stone": (0.157, 0.141, 0.121),
    "black": (0.009, 0.012, 0.021),
    "blue_glass": (0.019, 0.043, 0.079),
    "warm_light": (1.0, 0.51, 0.139),
    "champagne_light": (1.0, 0.734, 0.37),
    "ice_light": (0.36, 0.69, 1.0),
    "red_light": (1.0, 0.0035, 0.007),
}

P = PARAMS
C = COLORS

W = P["width"]
D = P["depth"]
H = P["height"]
HW = W * 0.5
HD = D * 0.5
CUT = P["corner_cut"]

Z_LOBBY = P["lobby_height"]
Z_OFFICE = P["podium_height"]
Z_SCREEN_TOP = Z_OFFICE + P["office_floors"] * P["office_pitch"]
Z_CROWN = Z_SCREEN_TOP + P["sky_lounge_height"]
Z_ROOF = Z_CROWN + P["crown_height"]
Z_PLANT = Z_ROOF + P["plant_height"]

SCREEN_W = P["screen_width"]
SCREEN_H = Z_SCREEN_TOP - Z_OFFICE

rng = random.Random(P["random_seed"])

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'


# ============================================================
# Materials
# ============================================================

bronze = mat(
    "01 | Architectural bronze",
    C["bronze"], metallic=0.79, roughness=0.27
)

gold = mat(
    "02 | Champagne gold aluminium",
    C["gold"], metallic=0.77, roughness=0.24,
    emit=(0.24, 0.112, 0.021), emit_strength=0.12
)

gold_light = mat(
    "03 | Polished pale gold",
    C["light_gold"], metallic=0.73, roughness=0.22
)

dark_gold = mat(
    "04 | Shadow bronze",
    C["dark_gold"], metallic=0.78, roughness=0.34
)

black_bronze = mat(
    "05 | Dark anodized bronze",
    C["black_bronze"], metallic=0.66, roughness=0.32
)

graphite = mat(
    "06 | Equipment graphite",
    C["graphite"], metallic=0.58, roughness=0.39
)

stone = mat(
    "07 | Warm granite",
    C["stone"], metallic=0.15, roughness=0.46
)

stone_dark = mat(
    "08 | Polished black granite",
    (0.036, 0.033, 0.032), metallic=0.31, roughness=0.25
)

recess = mat(
    "09 | Deep facade recess",
    C["black"], metallic=0.25, roughness=0.46
)

screen_frame = mat(
    "10 | LED panel joints",
    (0.012, 0.019, 0.041), metallic=0.39, roughness=0.34
)

glass_blue = mat(
    "11 | Night blue glazing",
    C["blue_glass"], metallic=0.63, roughness=0.17,
    emit=(0.017, 0.045, 0.095), emit_strength=0.20
)

glass_lobby = mat(
    "12 | Atrium glazing",
    (0.083, 0.064, 0.037), metallic=0.48, roughness=0.17,
    emit=(0.82, 0.47, 0.205), emit_strength=0.32
)

glass_lobby_dark = mat(
    "13 | Entrance glazing",
    (0.028, 0.043, 0.052), metallic=0.57, roughness=0.19,
    emit=(0.16, 0.219, 0.25), emit_strength=0.19
)

gold_glasses = [
    mat(
        "14 | Gold mirror glass %02d" % i,
        color,
        metallic=0.72,
        roughness=0.18 + 0.017 * i,
        emit=(color[0], color[1] * 0.9, color[2] * 0.76),
        emit_strength=0.16
    )
    for i, color in enumerate([
        (0.306, 0.154, 0.038),
        (0.236, 0.113, 0.031),
        (0.169, 0.083, 0.025),
        (0.121, 0.069, 0.032),
        (0.095, 0.068, 0.042),
    ])
]

office_glasses = [
    mat(
        "15 | Occupied office %02d" % i,
        base, metallic=0.42, roughness=0.23,
        emit=light, emit_strength=strength
    )
    for i, (base, light, strength) in enumerate([
        ((0.23, 0.138, 0.05), (1.0, 0.605, 0.213), 0.41),
        ((0.23, 0.163, 0.08), (1.0, 0.752, 0.396), 0.66),
        ((0.15, 0.116, 0.08), (0.93, 0.784, 0.543), 0.33),
        ((0.075, 0.098, 0.13), (0.43, 0.669, 1.0), 0.30),
        ((0.19, 0.11, 0.04), (1.0, 0.476, 0.119), 0.21),
    ])
]

amber = mat(
    "16 | Amber architectural lighting",
    (0.49, 0.24, 0.056), metallic=0.21, roughness=0.29,
    emit=C["warm_light"], emit_strength=2.45
)

champagne = mat(
    "17 | Champagne linear lighting",
    (0.67, 0.467, 0.211), metallic=0.12, roughness=0.25,
    emit=C["champagne_light"], emit_strength=2.75
)

warm_dim = mat(
    "18 | Concealed warm lighting",
    (0.38, 0.193, 0.06), metallic=0.38, roughness=0.31,
    emit=(1.0, 0.47, 0.118), emit_strength=0.62
)

ice = mat(
    "19 | Cool white feature lighting",
    (0.29, 0.46, 0.67), metallic=0.20, roughness=0.24,
    emit=C["ice_light"], emit_strength=2.05
)

red = mat(
    "20 | AURORA vermilion signage",
    (0.58, 0.006, 0.012), metallic=0.12, roughness=0.25,
    emit=C["red_light"], emit_strength=5.8
)

red_edge = mat(
    "21 | Red enamel sign returns",
    (0.28, 0.004, 0.007), metallic=0.41, roughness=0.29,
    emit=(0.64, 0.002, 0.003), emit_strength=0.31
)

beacon = mat(
    "22 | Aviation obstruction lamp",
    (0.69, 0.009, 0.004), roughness=0.19,
    emit=(1.0, 0.012, 0.004), emit_strength=8.5
)

roof_mat = mat(
    "23 | Roof waterproofing",
    (0.063, 0.070, 0.076), metallic=0.08, roughness=0.78
)

vent_mat = mat(
    "24 | Ventilation equipment",
    (0.116, 0.13, 0.145), metallic=0.71, roughness=0.35
)

fan_mat = mat(
    "25 | Fan blades",
    (0.042, 0.051, 0.064), metallic=0.55, roughness=0.37
)


# ============================================================
# Batched primitive construction
# Reuse actual harness primitives as geometry templates.
# Each architectural subsystem becomes one multi-material mesh.
# ============================================================

_templates = {}


def primitive_template(kind, verts=12, ratio=0.5):
    key = (kind, verts, ratio)
    if key in _templates:
        return _templates[key]

    if kind == "box":
        obj = box("__template_box")
    elif kind == "cyl":
        obj = cyl("__template_cyl", r=1, height=1, verts=verts)
    elif kind == "cone":
        obj = cone(
            "__template_cone",
            r1=1, r2=ratio, height=1, verts=verts
        )
    elif kind == "sphere":
        obj = sphere(
            "__template_sphere",
            r=1, segments=verts, rings=max(4, verts // 2)
        )
    else:
        raise ValueError(kind)

    mesh = obj.data
    coordinates = [v.co.copy() for v in mesh.vertices]
    polygons = [tuple(p.vertices) for p in mesh.polygons]

    _templates[key] = (coordinates, polygons)

    bpy.data.objects.remove(obj, do_unlink=True)
    if mesh.users == 0:
        bpy.data.meshes.remove(mesh)

    return _templates[key]


UNIT_BOX = primitive_template("box")
UNIT_OCT = primitive_template("cyl", 8)


class Parts:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.indices = []
        self.materials = []
        self.material_index = {}
        self.smooth = []

    def slot(self, material):
        key = material.name
        if key not in self.material_index:
            self.material_index[key] = len(self.materials)
            self.materials.append(material)
        return self.material_index[key]

    def add(self, template, coordinates, material, smooth=False):
        start = len(self.vertices)
        self.vertices.extend(coordinates)
        index = self.slot(material)
        for face in template[1]:
            self.faces.append(tuple(start + v for v in face))
            self.indices.append(index)
            self.smooth.append(smooth)

    def primitive(self, template, size, loc, material, rotation=None,
                  smooth=False):
        c = Vector(loc)
        sx, sy, sz = size

        if rotation is None:
            coords = [
                (c.x + v.x * sx, c.y + v.y * sy, c.z + v.z * sz)
                for v in template[0]
            ]
        else:
            if isinstance(rotation, tuple):
                rotation = Euler(rotation, 'XYZ').to_matrix()
            coords = [
                tuple(c + rotation @ Vector((v.x * sx, v.y * sy, v.z * sz)))
                for v in template[0]
            ]

        self.add(template, coords, material, smooth)

    def box(self, size, loc, material, rot=None):
        self.primitive(UNIT_BOX, size, loc, material, rot)

    def cyl(self, radius, height, loc, material, verts=12, rot=None):
        self.primitive(
            primitive_template("cyl", verts),
            (radius, radius, height), loc, material, rot
        )

    def cone(self, r1, r2, height, loc, material, verts=12):
        self.primitive(
            primitive_template("cone", verts, r2 / r1),
            (r1, r1, height), loc, material
        )

    def sphere(self, radius, loc, material, verts=10, scale=(1, 1, 1)):
        self.primitive(
            primitive_template("sphere", verts),
            tuple(radius * s for s in scale),
            loc, material, smooth=True
        )

    def tube(self, p0, p1, radius, material, verts=8):
        a = Vector(p0)
        b = Vector(p1)
        d = b - a
        if d.length < 1e-6:
            return
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
        self.cyl(radius, d.length, (a + b) * 0.5, material, verts, rot)

    def octagon(self, width, depth, cut, z0, z1, material,
                center=(0.0, 0.0)):
        x = width * 0.5
        y = depth * 0.5
        cut = min(cut, x * 0.95, y * 0.95)

        perimeter = [
            (x, y - cut),
            (x - cut, y),
            (-x + cut, y),
            (-x, y - cut),
            (-x, -y + cut),
            (-x + cut, -y),
            (x - cut, -y),
            (x, -y + cut),
        ]

        coords = []
        for v in UNIT_OCT[0]:
            i = int(round(atan2(v.y, v.x) / (pi * 0.25))) % 8
            px, py = perimeter[i]
            coords.append((
                center[0] + px,
                center[1] + py,
                z1 if v.z > 0 else z0,
            ))

        self.add(UNIT_OCT, coords, material)

    def band(self, z, height, material, projection=0.0):
        self.octagon(
            W + 2 * projection,
            D + 2 * projection,
            CUT + (2 - sqrt(2)) * projection,
            z - height * 0.5,
            z + height * 0.5,
            material
        )

    def wall(self, side, u, radius, z, width, depth, height,
             material, tilt=0.0):
        a = side * pi * 0.5
        ca, sa = cos(a), sin(a)

        center = (
            ca * u + sa * radius,
            sa * u - ca * radius,
            z
        )

        if abs(tilt) < 1e-9:
            rot = Matrix.Rotation(a, 3, 'Z')
        else:
            rot = (
                Matrix.Rotation(a, 3, 'Z')
                @ Matrix.Rotation(-tilt, 3, 'Y')
            )

        self.box((width, depth, height), center, material, rot)

    def finish(self):
        if not self.faces:
            return None

        mesh = bpy.data.meshes.new(self.name + " Geometry")
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()

        for material in self.materials:
            mesh.materials.append(material)

        for polygon, index, smooth in zip(
            mesh.polygons, self.indices, self.smooth
        ):
            polygon.material_index = index
            polygon.use_smooth = smooth

        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)

        self.vertices.clear()
        self.faces.clear()
        self.indices.clear()
        self.smooth.clear()

        return obj


def wall_radius(side):
    return HD if side % 2 == 0 else HW


def wall_width(side):
    return (W if side % 2 == 0 else D) - 2 * CUT


def corner_strip(parts, sx, sy, z, height, width, depth, material,
                 offset=0.0):
    nx = sx / sqrt(2)
    ny = sy / sqrt(2)
    angle = atan2(nx, -ny)

    x = sx * (HW - CUT * 0.5) + nx * offset
    y = sy * (HD - CUT * 0.5) + ny * offset

    parts.box(
        (width, depth, height),
        (x, y, z),
        material,
        (0, 0, angle)
    )


# ============================================================
# Internal procedural image generation
# Images are generated in memory and packed into the blend.
# No external textures, fonts or files.
# ============================================================

def packed_image(name, rgb):
    h, w = rgb.shape[:2]

    img = bpy.data.images.new(
        name=name,
        width=w,
        height=h,
        alpha=False,
        float_buffer=False
    )

    img.colorspace_settings.name = 'sRGB'

    rgba = np.ones((h, w, 4), dtype=np.float32)
    linear = np.clip(rgb, 0.0, 1.0)

    rgba[:, :, :3] = np.where(
        linear <= 0.0031308,
        linear * 12.92,
        1.055 * np.power(linear, 1.0 / 2.4) - 0.055
    )

    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()

    return img


def emissive_image_material(name, image, strength,
                            base=(0.009, 0.016, 0.034),
                            metallic=0.22, roughness=0.29):
    material = mat(
        name,
        base,
        metallic=metallic,
        roughness=roughness,
        emit=(1, 1, 1),
        emit_strength=strength
    )

    nodes = material.node_tree.nodes
    links = material.node_tree.links

    bsdf = nodes.get("Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.name = "REPLACEABLE_MEDIA_IMAGE"
    tex.label = "Replace this packed image to change facade content"
    tex.image = image
    tex.interpolation = 'Linear'
    tex.extension = 'EXTEND'
    tex.location = (-440, 90)

    uv = nodes.new("ShaderNodeTexCoord")
    uv.location = (-700, 90)
    links.new(uv.outputs["UV"], tex.inputs["Vector"])
    links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])

    return material


def image_panel(name, side, u, radius, z, width, height, thickness,
                material, edge_material):
    a = side * pi * 0.5
    ca, sa = cos(a), sin(a)

    obj = box(
        name,
        size=(width, thickness, height),
        loc=(
            ca * u + sa * radius,
            sa * u - ca * radius,
            z
        ),
        material=material,
        rot=(0, 0, a)
    )

    mesh = obj.data
    mesh.materials.append(edge_material)

    uv = mesh.uv_layers.active
    if uv is None:
        uv = mesh.uv_layers.new(name="UVMap")

    uv.name = "UVMap"

    for poly in mesh.polygons:
        poly.material_index = 0 if poly.normal.y < -0.9 else 1
        for loop_index in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop_index].vertex_index].co
            uv.data[loop_index].uv = (
                co.x / width + 0.5,
                co.z / height + 0.5
            )

    mesh.update()
    return obj


def blur_axis(src, radius, axis):
    if radius <= 0:
        return src

    padding = [(0, 0), (0, 0)]
    padding[axis] = (radius, radius)

    padded = np.pad(src, padding, mode="edge")
    cumulative = np.cumsum(padded, axis=axis, dtype=np.float32)

    zeros_shape = list(cumulative.shape)
    zeros_shape[axis] = 1

    cumulative = np.concatenate([
        np.zeros(zeros_shape, dtype=np.float32),
        cumulative
    ], axis=axis)

    k = 2 * radius + 1
    if axis == 0:
        result = cumulative[k:, :] - cumulative[:-k, :]
    else:
        result = cumulative[:, k:] - cumulative[:, :-k]

    return result / float(k)


def blur(src, radius, passes=1):
    out = src
    for _ in range(passes):
        out = blur_axis(out, radius, 0)
        out = blur_axis(out, radius, 1)
    return np.maximum(out, 0.0)


def bezier_path(control, samples):
    points = np.asarray(control, dtype=np.float32)
    segments = (len(points) - 1) // 3
    result = []

    for i in range(segments):
        p0, p1, p2, p3 = points[i * 3:i * 3 + 4]

        t = np.linspace(
            0, 1, samples, endpoint=False, dtype=np.float32
        )[:, None]

        s = 1.0 - t

        curve = (
            s ** 3 * p0
            + 3.0 * s ** 2 * t * p1
            + 3.0 * s * t ** 2 * p2
            + t ** 3 * p3
        )

        result.append(curve)

    return np.concatenate(result, axis=0)


def silk_ribbon(width, height, edge_a, edge_b, count, intensity, seed):
    random_gen = np.random.default_rng(seed)
    samples = int(width * 2.7)

    a = bezier_path(edge_a, samples)
    b = bezier_path(edge_b, samples)

    field = np.zeros((height, width), dtype=np.float32)
    t = np.linspace(0, 1, len(a), dtype=np.float32)

    modulation = (
        0.87
        + 0.11 * np.sin(t * 15.3)
        + 0.08 * np.sin(t * 39.5 + 0.9)
    )

    for i in range(count):
        f = (i + 0.5) / count
        f += random_gen.uniform(-0.32, 0.32) / count
        edge_bias = 0.5 - 0.5 * math.cos(pi * f)

        curve = a + (b - a) * edge_bias

        movement = (
            math.sin(f * pi) * 0.0035
            * np.sin(23.0 * t + f * 11.0)
        )

        x = (curve[:, 0] + movement) * (width - 1)
        y = (curve[:, 1] + movement * 0.30) * (height - 1)

        dx = np.gradient(x)
        dy = np.gradient(y)
        speed = np.sqrt(dx * dx + dy * dy)

        ix = np.floor(x).astype(np.int32)
        iy = np.floor(y).astype(np.int32)

        valid = (
            (ix >= 0) & (ix < width - 1)
            & (iy >= 0) & (iy < height - 1)
        )

        ix = ix[valid]
        iy = iy[valid]

        if len(ix) == 0:
            continue

        fx = x[valid] - ix
        fy = y[valid] - iy

        line_strength = (
            0.65
            + 0.42 * math.sin(f * 24.0 + 0.7) ** 2
            + 0.35 * random_gen.random()
        )

        if i % 27 == 0:
            line_strength *= 2.3

        weight = (
            speed[valid]
            * modulation[valid]
            * intensity
            * line_strength
            * width / count
        )

        np.add.at(field, (iy, ix), weight * (1 - fx) * (1 - fy))
        np.add.at(field, (iy, ix + 1), weight * fx * (1 - fy))
        np.add.at(field, (iy + 1, ix), weight * (1 - fx) * fy)
        np.add.at(field, (iy + 1, ix + 1), weight * fx * fy)

    return field


def add_star(rgb, x, y, radius, color, strength, flare=False):
    h, w = rgb.shape[:2]
    extent = max(3, int(radius * (8.0 if flare else 4.0)))

    x0 = max(0, int(x) - extent)
    x1 = min(w, int(x) + extent + 1)
    y0 = max(0, int(y) - extent)
    y1 = min(h, int(y) + extent + 1)

    if x1 <= x0 or y1 <= y0:
        return

    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx = (xx - x) / radius
    dy = (yy - y) / radius
    d2 = dx * dx + dy * dy

    shape = np.exp(-1.7 * d2) + 0.12 * np.exp(-0.145 * d2)

    if flare:
        shape += (
            0.28 * np.exp(-np.abs(dx) * 0.6 - np.abs(dy) * 6.0)
            + 0.28 * np.exp(-np.abs(dy) * 0.6 - np.abs(dx) * 6.0)
        )

    rgb[y0:y1, x0:x1] += (
        shape[:, :, None]
        * np.asarray(color, dtype=np.float32)
        * strength
    )


def build_aurora_image():
    w = P["screen_resolution"]
    h = round(w * SCREEN_H / SCREEN_W)
    rand = np.random.default_rng(P["random_seed"] + 100)

    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]

    rgb = np.zeros((h, w, 3), dtype=np.float32)

    gradient_stops = np.array([
        (0.000, 0.049, 0.006, 0.146),
        (0.095, 0.085, 0.009, 0.238),
        (0.230, 0.035, 0.014, 0.259),
        (0.385, 0.009, 0.026, 0.233),
        (0.520, 0.003, 0.043, 0.236),
        (0.680, 0.003, 0.024, 0.148),
        (0.850, 0.008, 0.018, 0.134),
        (1.000, 0.006, 0.009, 0.060),
    ], dtype=np.float32)

    for channel in range(3):
        rgb[:, :, channel] = np.interp(
            y[:, 0],
            gradient_stops[:, 0],
            gradient_stops[:, channel + 1]
        )[:, None]

    clouds = [
        (0.16, 0.12, 0.34, 0.115, (0.119, 0.003, 0.126)),
        (0.89, 0.25, 0.31, 0.195, (0.049, 0.003, 0.156)),
        (0.73, 0.46, 0.32, 0.125, (0.000, 0.052, 0.132)),
        (0.16, 0.59, 0.32, 0.165, (0.002, 0.068, 0.137)),
        (0.85, 0.81, 0.37, 0.120, (0.016, 0.031, 0.121)),
        (0.33, 0.95, 0.31, 0.132, (0.022, 0.009, 0.067)),
    ]

    for cx, cy, sx, sy, color in clouds:
        cloud = np.exp(
            -((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2
        )
        rgb += cloud[:, :, None] * np.asarray(color, dtype=np.float32)

    edge_a = [
        (-0.34, 0.045),
        (0.31, 0.143), (1.26, 0.303), (0.748, 0.448),
        (0.442, 0.536), (-0.084, 0.567), (0.118, 0.682),
        (0.323, 0.801), (1.114, 0.761), (1.24, 1.045),
    ]

    edge_b = [
        (-0.16, -0.105),
        (-0.065, 0.198), (0.688, 0.218), (0.590, 0.356),
        (0.485, 0.516), (0.160, 0.575), (0.673, 0.691),
        (1.093, 0.787), (0.746, 0.939), (0.475, 1.058),
    ]

    main = silk_ribbon(
        w, h, edge_a, edge_b,
        P["ribbon_strands"], 0.096, 813
    )

    edge_c = [
        (1.36, 0.032),
        (0.63, 0.127), (0.063, 0.193), (0.183, 0.333),
        (0.290, 0.438), (1.157, 0.464), (1.20, 0.631),
    ]

    edge_d = [
        (1.06, -0.13),
        (0.69, 0.134), (0.471, 0.215), (0.382, 0.328),
        (0.272, 0.473), (0.908, 0.552), (1.14, 0.770),
    ]

    secondary = silk_ribbon(
        w, h, edge_c, edge_d,
        138, 0.039, 907
    )

    edge_e = [
        (-0.22, 0.517),
        (0.084, 0.702), (0.904, 0.782), (1.25, 0.865),
    ]

    edge_f = [
        (-0.21, 0.635),
        (0.291, 0.665), (0.673, 0.885), (1.36, 0.965),
    ]

    accent = silk_ribbon(
        w, h, edge_e, edge_f,
        104, 0.017, 429
    )

    main_soft = blur(main, 2, 2)
    main_glow = blur(main, 17, 2)
    main_haze = blur(main, 43, 2)

    second_soft = blur(secondary, 2, 2)
    second_glow = blur(secondary, 15, 2)
    accent_soft = blur(accent, 2, 2)

    cyan_mix = np.clip((y - 0.16) * 2.55, 0, 1)
    cyan_mix = cyan_mix * cyan_mix * (3.0 - 2.0 * cyan_mix)

    main_energy = (
        0.23 * main
        + 0.72 * main_soft
        + 0.29 * main_glow
        + 0.15 * main_haze
    )

    secondary_energy = (
        0.18 * secondary
        + 0.59 * second_soft
        + 0.25 * second_glow
    )

    accent_energy = 0.17 * accent + 0.65 * accent_soft

    rgb[:, :, 0] += main_energy * (0.315 - 0.285 * cyan_mix)
    rgb[:, :, 1] += main_energy * (0.135 + 0.525 * cyan_mix)
    rgb[:, :, 2] += main_energy * (0.88 + 0.12 * cyan_mix)

    rgb[:, :, 0] += secondary_energy * (0.54 - 0.43 * cyan_mix)
    rgb[:, :, 1] += secondary_energy * (0.055 + 0.24 * cyan_mix)
    rgb[:, :, 2] += secondary_energy * 0.86

    rgb[:, :, 0] += accent_energy * 0.17
    rgb[:, :, 1] += accent_energy * 0.59
    rgb[:, :, 2] += accent_energy * 0.94

    highlight = np.maximum(main_soft - 0.38, 0.0)
    highlight = highlight ** 1.13 * 0.72

    rgb[:, :, 0] += highlight * 0.85
    rgb[:, :, 1] += highlight * 0.97
    rgb[:, :, 2] += highlight

    ribbon_sparkle = main + secondary * 0.6 + accent * 0.45
    highlight_pixels = np.argwhere(ribbon_sparkle > 0.6)

    if len(highlight_pixels):
        indices = rand.integers(
            0, len(highlight_pixels), size=420
        )

        for i in indices:
            py, px = highlight_pixels[i]
            add_star(
                rgb, px, py,
                rand.uniform(0.6, 1.8),
                (0.66, 0.87, 1.0),
                rand.uniform(0.05, 0.51)
            )

    for _ in range(580):
        px = rand.uniform(0, w)
        py = rand.uniform(0, h)
        r = rand.uniform(0.37, 1.32)
        brightness = rand.uniform(0.018, 0.23)

        add_star(
            rgb, px, py, r,
            (0.58, 0.76, 1.0),
            brightness
        )

    star_positions = [
        (0.166, 0.916, 2.5),
        (0.705, 0.854, 2.1),
        (0.368, 0.754, 2.9),
        (0.869, 0.695, 1.8),
        (0.228, 0.613, 2.3),
        (0.583, 0.546, 3.8),
        (0.796, 0.454, 2.7),
        (0.328, 0.368, 1.7),
        (0.282, 0.239, 2.0),
        (0.728, 0.184, 2.6),
        (0.133, 0.102, 1.6),
    ]

    for sx, sy, radius in star_positions:
        add_star(
            rgb, sx * w, sy * h,
            radius, (0.73, 0.91, 1.0),
            1.85, flare=True
        )

    # Fine pixel structure, glazing reflections and LED scan lines.
    xpix = np.arange(w, dtype=np.float32)[None, :]
    ypix = np.arange(h, dtype=np.float32)[:, None]

    scan = (
        0.955
        + 0.045 * np.cos(ypix * (2.0 * pi / 4.0))
    )

    pixel_grid = (
        0.978
        + 0.022 * np.cos(xpix * (2.0 * pi / 4.0))
    )

    vertical_reflection = (
        0.981
        + 0.012 * np.sin(x * 37.5 + 0.84)
        + 0.007 * np.sin(x * 102.0)
    )

    multiplier = scan * pixel_grid * vertical_reflection

    noise = rand.normal(0, 0.006, (h, w)).astype(np.float32)
    multiplier = np.clip(multiplier + noise, 0.82, 1.06)

    rgb *= multiplier[:, :, None]

    # Preserve saturated blues while keeping the strongest crests white.
    rgb = 1.0 - np.exp(-rgb * 0.79)

    return packed_image("Aurora | Blue silk media artwork", rgb)


media_image = build_aurora_image()

media_material = emissive_image_material(
    "26 | MEDIA LED - replaceable Aurora image",
    media_image,
    P["screen_strength"],
    base=(0.009, 0.014, 0.032),
    metallic=0.31,
    roughness=0.23
)


# ============================================================
# Main tower massing and curtain-wall structural bands
# ============================================================

core = Parts("01 Tower | Chamfered structural volume")

core.octagon(
    W - 1.22, D - 1.22, CUT - 0.19,
    0.0, Z_LOBBY,
    recess
)

core.octagon(
    W - 0.27, D - 0.27, CUT - 0.08,
    Z_LOBBY, Z_CROWN,
    black_bronze
)

core.octagon(
    W - 0.08, D - 0.08, CUT,
    Z_CROWN, Z_ROOF,
    dark_gold
)

core.band(0.24, 0.48, stone_dark, 0.08)
core.band(0.53, 0.13, gold, 0.12)

core.band(Z_LOBBY - 0.34, 0.78, bronze, 0.17)
core.band(Z_LOBBY + 0.17, 0.23, gold_light, 0.22)

core.band(Z_OFFICE - 0.47, 0.74, dark_gold, 0.20)
core.band(Z_OFFICE - 0.065, 0.14, gold_light, 0.25)

core.band(Z_SCREEN_TOP + 0.13, 0.36, dark_gold, 0.18)
core.band(Z_SCREEN_TOP + 0.42, 0.18, gold, 0.23)

core.band(Z_CROWN - 0.29, 0.46, bronze, 0.14)
core.band(Z_CROWN + 0.025, 0.18, gold_light, 0.20)

core.band(Z_ROOF - 0.52, 0.74, bronze, 0.18)
core.band(Z_ROOF - 0.08, 0.20, gold_light, 0.29)

core.finish()


# ============================================================
# Gold reflective glass, side windows and rear facade
# ============================================================

curtain = Parts("02 Tower | Gold mirror curtain wall")
mullions = Parts("03 Tower | Bronze mullions and spandrels")
corner_frames = Parts("04 Tower | Chamfered gold corner piers")
office_lighting = Parts("05 Tower | Occupied office lighting")

pitch = P["office_pitch"]
office_height = Z_SCREEN_TOP - Z_OFFICE
office_center = (Z_SCREEN_TOP + Z_OFFICE) * 0.5

for floor in range(P["office_floors"]):
    z0 = Z_OFFICE + floor * pitch

    mullions.band(
        z0 + 0.18,
        0.38,
        dark_gold,
        0.035
    )

    if floor in (0, 10, 21, 32):
        mullions.band(
            z0 + 0.415,
            0.11,
            gold,
            0.065
        )

for side in (1, 2, 3):
    radius = wall_radius(side)
    span = wall_width(side)
    bay_count = P["rear_bays"] if side == 2 else P["side_bays"]
    bay_width = span / bay_count
    groups = bay_count // 2

    for floor in range(P["office_floors"]):
        z0 = Z_OFFICE + pitch * floor
        panel_h = pitch - 0.49

        occupancy_probability = (
            0.26 + 0.11 * math.sin(floor * 0.77 + side)
        )

        if floor in (9, 10, 21, 32):
            occupancy_probability *= 0.32

        for j in range(groups):
            u = -span * 0.5 + (2 * j + 1) * bay_width

            dark_index = int(
                2.25
                + 1.44 * math.sin(j * 1.41 + floor * 0.105 + side)
                + rng.uniform(-0.76, 0.76)
            )
            dark_index = min(4, max(0, dark_index))

            if rng.random() < occupancy_probability:
                glass = rng.choices(
                    office_glasses,
                    weights=(28, 12, 24, 12, 24),
                    k=1
                )[0]
                is_lit = True
            else:
                glass = gold_glasses[dark_index]
                is_lit = False

            curtain.wall(
                side, u, radius - 0.034,
                z0 + 0.42 + panel_h * 0.5,
                2.0 * bay_width - 0.043,
                0.118,
                panel_h,
                glass
            )

            if is_lit and rng.random() < 0.53:
                light_width = bay_width * rng.uniform(0.68, 1.62)

                office_lighting.wall(
                    side,
                    u + rng.uniform(-0.16, 0.16),
                    radius + 0.036,
                    z0 + pitch - 0.48,
                    light_width,
                    0.026,
                    0.085,
                    warm_dim if glass != office_glasses[3] else ice
                )

        mullions.wall(
            side, 0, radius + 0.054,
            z0 + 0.345,
            span + 0.02,
            0.116,
            0.093,
            bronze
        )

    for j in range(bay_count + 1):
        u = -span * 0.5 + j * bay_width

        if j in (0, bay_count):
            width = 0.245
            material = gold
        elif j % 4 == 0:
            width = 0.138
            material = bronze
        else:
            width = 0.074
            material = dark_gold

        mullions.wall(
            side, u, radius + 0.083,
            office_center,
            width,
            0.155,
            office_height,
            material
        )

    for j in (1, bay_count - 1):
        u = -span * 0.5 + j * bay_width

        mullions.wall(
            side, u, radius + 0.151,
            office_center,
            0.075, 0.091, office_height,
            gold
        )

    for floor in (0, 10, 21, 32):
        z0 = Z_OFFICE + floor * pitch

        office_lighting.wall(
            side, 0, radius + 0.138,
            z0 + 0.46,
            span - 0.12,
            0.066,
            0.079,
            warm_dim
        )

front_span = wall_width(0)
border_width = (front_span - SCREEN_W) * 0.5

for sx in (-1, 1):
    center_u = sx * (SCREEN_W * 0.5 + border_width * 0.5)

    for floor in range(P["office_floors"]):
        z0 = Z_OFFICE + floor * pitch

        glass = gold_glasses[
            min(4, max(0, int(
                1.7 + 1.4 * sin(floor * 0.36 + sx)
            )))
        ]

        curtain.wall(
            0, center_u, HD - 0.005,
            z0 + pitch * 0.5 + 0.145,
            border_width - 0.04,
            0.135,
            pitch - 0.37,
            glass
        )

        mullions.wall(
            0, center_u, HD + 0.075,
            z0 + 0.31,
            border_width,
            0.12,
            0.12,
            bronze
        )

    for fraction, width, projection, material in [
        (0.00, 0.31, 0.145, bronze),
        (0.18, 0.085, 0.175, gold),
        (0.55, 0.115, 0.143, dark_gold),
        (0.92, 0.19, 0.155, gold),
    ]:
        u = sx * (SCREEN_W * 0.5 + border_width * fraction)
        mullions.wall(
            0, u, HD + projection,
            office_center, width, 0.18, office_height,
            material
        )

    office_lighting.wall(
        0, sx * (SCREEN_W * 0.5 + 0.264), HD + 0.273,
        office_center, 0.069, 0.054, office_height - 0.26,
        warm_dim
    )

for sx in (-1, 1):
    for sy in (-1, 1):
        corner_strip(
            corner_frames,
            sx, sy,
            office_center, office_height,
            CUT * sqrt(2) - 0.025,
            0.245, gold_glasses[1], 0.018
        )

        angle = atan2(sx, -sy)
        tangent = Vector((cos(angle), sin(angle), 0))
        normal = Vector((sx / sqrt(2), sy / sqrt(2), 0))

        corner_center = Vector((
            sx * (HW - CUT * 0.5),
            sy * (HD - CUT * 0.5),
            office_center
        ))

        for t, width, material in [
            (-0.93, 0.21, gold),
            (-0.47, 0.075, dark_gold),
            (0.0, 0.15, gold_light),
            (0.47, 0.075, dark_gold),
            (0.93, 0.21, gold),
        ]:
            location = corner_center + tangent * t + normal * 0.179

            corner_frames.box(
                (width, 0.205, office_height),
                location,
                material,
                (0, 0, angle)
            )

        if sy < 0:
            corner_strip(
                office_lighting,
                sx, sy,
                office_center, office_height - 0.4,
                0.065, 0.041,
                warm_dim, 0.301
            )

curtain.finish()
mullions.finish()
corner_frames.finish()
office_lighting.finish()


# ============================================================
# Main media elevation
# ============================================================

media_obj = image_panel(
    "06 MEDIA | Main programmable LED facade",
    side=0,
    u=0,
    radius=HD + 0.145,
    z=office_center,
    width=SCREEN_W,
    height=SCREEN_H - 0.12,
    thickness=0.135,
    material=media_material,
    edge_material=screen_frame
)

media_obj["asset_component"] = "Replaceable media facade"
media_obj["physical_width_m"] = SCREEN_W
media_obj["physical_height_m"] = SCREEN_H - 0.12
media_obj["content"] = "Procedural blue-white aurora silk"

led_grid = Parts("07 MEDIA | Modular LED panel seams")

for i in range(P["screen_bays"] + 1):
    u = -SCREEN_W * 0.5 + SCREEN_W * i / P["screen_bays"]

    if i in (0, P["screen_bays"]):
        width = 0.125
        material = bronze
    elif i % 6 == 0:
        width = 0.061
        material = screen_frame
    else:
        width = 0.032
        material = screen_frame

    led_grid.wall(
        0, u, HD + 0.225,
        office_center,
        width, 0.035,
        SCREEN_H - 0.13,
        material
    )

for floor in range(P["office_floors"] + 1):
    z = Z_OFFICE + floor * pitch

    line_h = 0.105 if floor % 11 == 0 else 0.068

    led_grid.wall(
        0, 0, HD + 0.229,
        z,
        SCREEN_W,
        0.041,
        line_h,
        screen_frame
    )

for z in (Z_OFFICE + 0.07, Z_SCREEN_TOP - 0.045):
    led_grid.wall(
        0, 0, HD + 0.257,
        z, SCREEN_W + 0.45,
        0.064, 0.108, gold
    )

led_grid.finish()


# ============================================================
# Ground level, two-storey lobby and entrance canopy
# ============================================================

base = Parts("08 Base | Granite plinth and entrance framing")
atrium = Parts("09 Base | Bronze glazed lobby")
entry = Parts("10 Base | Entrance canopy and doors")
base_lights = Parts("11 Base | Lobby architectural lighting")

for side in range(4):
    radius = wall_radius(side)
    span = wall_width(side)
    bay_count = 14 if side % 2 == 0 else 8
    bw = span / bay_count

    for j in range(bay_count):
        u = -span * 0.5 + (j + 0.5) * bw

        is_entrance = side == 0 and abs(u) < 8.0
        glazing = glass_lobby_dark if is_entrance else glass_lobby

        if side in (1, 2, 3) and (j + side) % 4 == 0:
            glazing = glass_blue

        atrium.wall(
            side, u, radius - 0.32,
            4.49,
            bw - 0.09, 0.145, 7.78,
            glazing
        )

        if not is_entrance:
            atrium.wall(
                side, u, radius - 0.202,
                3.29,
                0.075, 0.16, 5.39,
                bronze
            )

    for j in range(bay_count + 1):
        u = -span * 0.5 + j * bw

        if j % 2 == 0:
            base.wall(
                side, u, radius - 0.012,
                4.43,
                0.58, 0.70, 8.05,
                stone
            )

            base.wall(
                side, u, radius + 0.351,
                4.53,
                0.29, 0.063, 7.64,
                gold
            )

            base.wall(
                side, u, radius + 0.032,
                0.82,
                0.78, 0.82, 0.61,
                stone_dark
            )

            base.wall(
                side, u, radius + 0.022,
                8.15,
                0.78, 0.79, 0.45,
                gold
            )

            if j not in (0, bay_count):
                base_lights.wall(
                    side, u, radius + 0.403,
                    4.69,
                    0.074, 0.045, 6.6,
                    warm_dim
                )
        else:
            atrium.wall(
                side, u, radius - 0.186,
                4.48,
                0.126, 0.245, 7.78,
                bronze
            )

    for z, thick in [(3.89, 0.16), (6.91, 0.12), (8.04, 0.22)]:
        atrium.wall(
            side, 0, radius - 0.157,
            z, span, 0.149, thick,
            bronze
        )

    base_lights.wall(
        side, 0, radius + 0.203,
        8.55, span,
        0.113, 0.14,
        champagne
    )

    upper_bays = 14 if side % 2 == 0 else 8
    upper_bw = span / upper_bays

    for j in range(upper_bays):
        u = -span * 0.5 + (j + 0.5) * upper_bw

        glazing = (
            office_glasses[2]
            if (j + 2 * side) % 5 in (0, 1)
            else gold_glasses[(j + side) % 4]
        )

        atrium.wall(
            side, u, radius - 0.008,
            12.08,
            upper_bw - 0.075, 0.136, 5.49,
            glazing
        )

    for j in range(upper_bays * 2 + 1):
        u = -span * 0.5 + j * upper_bw * 0.5
        atrium.wall(
            side, u, radius + 0.109,
            12.08,
            0.103 if j % 2 == 0 else 0.066,
            0.135, 5.57,
            gold if j % 4 == 0 else bronze
        )

    for z, height, material in [
        (9.51, 0.17, gold),
        (10.08, 0.10, bronze),
        (13.84, 0.13, bronze),
        (14.76, 0.19, gold),
    ]:
        atrium.wall(
            side, 0, radius + 0.108,
            z, span, 0.155, height,
            material
        )

    base_lights.wall(
        side, 0, radius + 0.238,
        15.025,
        span, 0.075, 0.118,
        amber
    )

for sx in (-1, 1):
    for sy in (-1, 1):
        corner_strip(
            base, sx, sy,
            4.55, 8.19,
            CUT * sqrt(2), 0.44,
            stone, 0.052
        )

        corner_strip(
            base, sx, sy,
            4.66, 7.44,
            0.49, 0.19,
            gold, 0.30
        )

        corner_strip(
            atrium, sx, sy,
            12.06, 5.56,
            CUT * sqrt(2), 0.23,
            gold_glasses[1], 0.037
        )

        corner_strip(
            base_lights, sx, sy,
            12.04, 5.32,
            0.095, 0.075,
            warm_dim, 0.197
        )

# Recessed entrance portals.
for x in (-5.58, -1.86, 1.86, 5.58):
    entry.box(
        (3.38, 0.175, 3.88),
        (x, -HD - 0.079, 2.48),
        glass_lobby_dark
    )

    for offset in (-1.66, 0.0, 1.66):
        entry.box(
            (0.106, 0.18, 3.94),
            (x + offset, -HD - 0.195, 2.49),
            gold
        )

    for offset in (-0.21, 0.21):
        entry.cyl(
            0.036, 1.08,
            (x + offset, -HD - 0.321, 2.27),
            gold_light,
            verts=8
        )

    entry.box(
        (3.46, 0.21, 0.175),
        (x, -HD - 0.179, 4.46),
        gold_light
    )

    base_lights.box(
        (3.20, 0.083, 0.102),
        (x, -HD - 0.296, 4.51),
        amber
    )

# Cantilever canopy, intentionally part of the building.
entry.box(
    (18.4, 4.02, 0.43),
    (0, -HD - 1.59, 5.05),
    bronze
)

entry.box(
    (18.72, 4.14, 0.14),
    (0, -HD - 1.59, 5.31),
    gold_light
)

entry.box(
    (17.92, 3.77, 0.115),
    (0, -HD - 1.54, 4.778),
    stone_dark
)

for i in range(13):
    x = -8.53 + i * (17.06 / 12)

    entry.box(
        (0.098, 3.76, 0.122),
        (x, -HD - 1.55, 4.695),
        gold
    )

for x in (-8.65, -4.32, 0.0, 4.32, 8.65):
    entry.tube(
        (x, -HD - 0.07, 7.68),
        (x, -HD - 3.30, 5.36),
        0.058,
        gold_light,
        verts=8
    )

base_lights.box(
    (18.42, 0.085, 0.135),
    (0, -HD - 3.641, 5.04),
    champagne
)

for x in (-7.55, -5.05, -2.53, 0, 2.53, 5.05, 7.55):
    base_lights.box(
        (0.18, 3.21, 0.052),
        (x, -HD - 1.61, 4.683),
        champagne
    )

for sx in (-1, 1):
    entry.box(
        (0.145, 3.72, 0.16),
        (sx * 9.16, -HD - 1.61, 4.99),
        gold_light
    )

base.finish()
atrium.finish()
entry.finish()
base_lights.finish()


# ============================================================
# Upper observation band and illuminated crown
# ============================================================

sky = Parts("12 Crown | Sky lounge glazing")
crown = Parts("13 Crown | Bronze sign enclosure")
crown_lights = Parts("14 Crown | Gold roofline lighting")

sky_h = Z_CROWN - Z_SCREEN_TOP - 1.04
sky_z = (Z_CROWN + Z_SCREEN_TOP) * 0.5

for side in range(4):
    radius = wall_radius(side)
    span = wall_width(side)
    count = 14 if side % 2 == 0 else 8
    bw = span / count

    for j in range(count):
        u = -span * 0.5 + (j + 0.5) * bw

        material = [
            gold_glasses[3],
            office_glasses[4],
            glass_blue,
            gold_glasses[1],
            office_glasses[2],
        ][(j * 3 + side) % 5]

        sky.wall(
            side, u, radius - 0.003,
            sky_z, bw - 0.061,
            0.147, sky_h,
            material
        )

    for j in range(count * 2 + 1):
        u = -span * 0.5 + j * bw * 0.5

        sky.wall(
            side, u, radius + 0.112,
            sky_z, 0.095,
            0.143, sky_h + 0.16,
            gold if j % 4 == 0 else dark_gold
        )

    for dz in (-1.79, 1.61):
        sky.wall(
            side, 0,
            radius + 0.136,
            sky_z + dz,
            span, 0.16, 0.158,
            bronze
        )

    crown_lights.wall(
        side, 0, radius + 0.228,
        Z_SCREEN_TOP + 0.543,
        span, 0.076, 0.112,
        champagne
    )

    crown_lights.wall(
        side, 0, radius + 0.238,
        Z_CROWN - 0.563,
        span, 0.083, 0.118,
        amber
    )

    center_z = (Z_CROWN + Z_ROOF) * 0.5

    crown.wall(
        side, 0, radius + 0.016,
        center_z,
        span, 0.139, P["crown_height"] - 0.72,
        black_bronze
    )

    # Subtle horizontal metal cladding courses.
    for j in range(1, 9):
        z = Z_CROWN + 0.36 + j * (P["crown_height"] - 0.89) / 9

        crown.wall(
            side, 0, radius + 0.093,
            z, span,
            0.054, 0.036,
            dark_gold
        )

    for sx in (-1, 1):
        for inset, width, material in [
            (0.13, 0.32, gold),
            (0.58, 0.18, bronze),
            (0.89, 0.075, gold_light),
        ]:
            crown.wall(
                side,
                sx * (span * 0.5 - inset),
                radius + 0.152,
                center_z,
                width, 0.224,
                P["crown_height"] - 0.68,
                material
            )

    crown_lights.wall(
        side, 0, radius + 0.236,
        Z_ROOF - 0.941,
        span, 0.096, 0.127,
        warm_dim
    )

    crown_lights.wall(
        side, 0, radius + 0.294,
        Z_ROOF - 0.174,
        span, 0.079, 0.099,
        champagne
    )

for sx in (-1, 1):
    for sy in (-1, 1):
        corner_strip(
            sky, sx, sy,
            sky_z, sky_h,
            CUT * sqrt(2), 0.25,
            gold_glasses[0], 0.052
        )

        corner_strip(
            crown, sx, sy,
            (Z_CROWN + Z_ROOF) * 0.5,
            P["crown_height"] - 0.38,
            CUT * sqrt(2), 0.26,
            bronze, 0.075
        )

        corner_strip(
            crown, sx, sy,
            (Z_CROWN + Z_ROOF) * 0.5,
            P["crown_height"] - 0.52,
            0.76, 0.17,
            gold, 0.26
        )

        corner_strip(
            crown_lights, sx, sy,
            (Z_CROWN + Z_ROOF) * 0.5,
            P["crown_height"] - 1.39,
            0.115, 0.087,
            amber, 0.383
        )

sky.finish()
crown.finish()
crown_lights.finish()


# ============================================================
# Custom vector lettering
# Coordinates are normalized glyph strokes, with +v downward.
# Both Chinese and Latin signage use physical extruded geometry.
# ============================================================

def make_glyphs():
    letters = {}

    letters["震"] = [
        [(0.135, 0.045), (0.865, 0.045)],
        [(0.065, 0.175), (0.935, 0.175)],
        [(0.065, 0.175), (0.065, 0.325)],
        [(0.935, 0.175), (0.935, 0.325)],
        [(0.500, 0.045), (0.500, 0.446)],
        [(0.186, 0.277), (0.363, 0.302)],
        [(0.186, 0.396), (0.363, 0.417)],
        [(0.636, 0.302), (0.813, 0.277)],
        [(0.636, 0.417), (0.813, 0.396)],
        [(0.157, 0.526), (0.913, 0.526)],
        [(0.157, 0.526), (0.157, 0.755), (0.064, 0.949)],
        [(0.283, 0.632), (0.851, 0.632)],
        [(0.162, 0.741), (0.942, 0.741)],
        [(0.357, 0.749), (0.357, 0.950), (0.546, 0.892)],
        [(0.559, 0.747), (0.708, 0.871), (0.951, 0.955)],
        [(0.882, 0.786), (0.735, 0.859)],
    ]

    letters["旦"] = [
        [(0.162, 0.065), (0.838, 0.065)],
        [(0.162, 0.065), (0.162, 0.753)],
        [(0.838, 0.065), (0.838, 0.753)],
        [(0.162, 0.407), (0.838, 0.407)],
        [(0.162, 0.753), (0.838, 0.753)],
        [(0.045, 0.936), (0.955, 0.936)],
    ]

    letters["A"] = [
        [(0.045, 0.962), (0.473, 0.048), (0.536, 0.048),
         (0.955, 0.962)],
        [(0.217, 0.612), (0.786, 0.612)],
    ]

    letters["U"] = [
        [(0.086, 0.054), (0.086, 0.663), (0.123, 0.795),
         (0.248, 0.909), (0.387, 0.959), (0.613, 0.959),
         (0.752, 0.909), (0.877, 0.795), (0.914, 0.663),
         (0.914, 0.054)],
    ]

    letters["R"] = [
        [(0.098, 0.962), (0.098, 0.051), (0.603, 0.051),
         (0.751, 0.081), (0.867, 0.171), (0.901, 0.280),
         (0.873, 0.391), (0.763, 0.496), (0.601, 0.540),
         (0.098, 0.540)],
        [(0.535, 0.543), (0.938, 0.962)],
    ]

    circle = []
    for i in range(17):
        a = 2 * pi * i / 16
        circle.append((
            0.5 + 0.432 * cos(a),
            0.503 + 0.457 * sin(a)
        ))
    letters["O"] = [circle]

    return letters


GLYPHS = make_glyphs()


def glyph_segments(character, cx, cz, gw, gh, thickness):
    result = []
    for path in GLYPHS[character]:
        for i in range(len(path) - 1):
            ax, ay = path[i]
            bx, by = path[i + 1]

            a = (
                cx + (ax - 0.5) * gw,
                cz + (0.5 - ay) * gh
            )

            b = (
                cx + (bx - 0.5) * gw,
                cz + (0.5 - by) * gh
            )

            result.append((a, b, thickness))

    return result


def sign_layout(full=True):
    segments = []

    if full:
        cn = P["logo_cn_size"]
        cn_gap = 0.76
        en_h = P["logo_en_height"]
        en_w = 3.74
        en_gap = 0.79
        group_gap = 1.95

        chinese_w = cn * 2 + cn_gap
        latin_w = en_w * 6 + en_gap * 5
        total = chinese_w + group_gap + latin_w

        left = -total * 0.5

        for i, character in enumerate("震旦"):
            segments.extend(glyph_segments(
                character,
                left + cn * 0.5 + i * (cn + cn_gap),
                0.0,
                cn, cn,
                P["logo_stroke"] if i == 0 else 0.68
            ))

        latin_left = left + chinese_w + group_gap

        for i, character in enumerate("AURORA"):
            segments.extend(glyph_segments(
                character,
                latin_left + en_w * 0.5 + i * (en_w + en_gap),
                -0.10,
                en_w, en_h,
                0.595
            ))

        return segments, total + 2.15, 9.75

    cn = 7.62
    gap = 1.13

    for i, character in enumerate("震旦"):
        segments.extend(glyph_segments(
            character,
            (i - 0.5) * (cn + gap),
            0.0,
            cn, cn,
            0.535 if i == 0 else 0.71
        ))

    return segments, 21.0, 9.75


def sign_glow_image(name, segments, width, height):
    iw = 1024 if width > 30 else 512
    ih = int(round(iw * height / width))

    xs = np.linspace(
        -width * 0.5, width * 0.5, iw, dtype=np.float32
    )[None, :]

    ys = np.linspace(
        -height * 0.5, height * 0.5, ih, dtype=np.float32
    )[:, None]

    distance = np.full((ih, iw), 1e6, dtype=np.float32)

    for a, b, thickness in segments:
        ax, az = a
        bx, bz = b
        dx = bx - ax
        dz = bz - az

        interpolation = (
            (xs - ax) * dx + (ys - az) * dz
        ) / (dx * dx + dz * dz + 1e-9)

        interpolation = np.clip(interpolation, 0.0, 1.0)

        d = np.sqrt(
            (xs - (ax + interpolation * dx)) ** 2
            + (ys - (az + interpolation * dz)) ** 2
        ) - thickness * 0.5

        distance = np.minimum(distance, d)

    distance = np.maximum(distance, 0.0)

    halo = (
        0.49 * np.exp(-distance / 0.245)
        + 0.105 * np.exp(-distance / 0.89)
        + 0.024 * np.exp(-distance / 2.3)
    )

    # Fade to the surrounding bronze sign plate.
    edge_fade = np.clip(
        (width * 0.5 - np.abs(xs)) / 0.78, 0, 1
    ) * np.clip(
        (height * 0.5 - np.abs(ys)) / 0.71, 0, 1
    )

    halo *= edge_fade

    rgb = np.zeros((ih, iw, 3), dtype=np.float32)
    rgb[:, :, 0] = halo + 0.004
    rgb[:, :, 1] = halo * 0.007 + 0.0014
    rgb[:, :, 2] = halo * 0.009 + 0.0012

    return packed_image(name, rgb)


full_segments, full_sign_w, full_sign_h = sign_layout(True)
side_segments, side_sign_w, side_sign_h = sign_layout(False)

full_glow = sign_glow_image(
    "Aurora | Front sign red halo",
    full_segments, full_sign_w, full_sign_h
)

side_glow = sign_glow_image(
    "Aurora | Side sign red halo",
    side_segments, side_sign_w, side_sign_h
)

full_glow_material = emissive_image_material(
    "27 | Front sign illuminated bronze",
    full_glow, 1.48,
    base=C["black_bronze"],
    metallic=0.63, roughness=0.32
)

side_glow_material = emissive_image_material(
    "28 | Side sign illuminated bronze",
    side_glow, 1.48,
    base=C["black_bronze"],
    metallic=0.63, roughness=0.32
)

signs = Parts("15 Brand | Raised red 震旦 AURORA lettering")
sign_returns = Parts("16 Brand | Enamel letter returns")

logo_z = (Z_CROWN + Z_ROOF) * 0.5 - 0.14

for side in range(4):
    radius = wall_radius(side)

    if side % 2 == 0:
        segments = full_segments
        sign_w = full_sign_w
        sign_h = full_sign_h
        halo_material = full_glow_material
    else:
        segments = side_segments
        sign_w = side_sign_w
        sign_h = side_sign_h
        halo_material = side_glow_material

    image_panel(
        "17 Brand | Illuminated backing %d" % side,
        side=side,
        u=0.0,
        radius=radius + 0.149,
        z=logo_z,
        width=sign_w,
        height=sign_h,
        thickness=0.055,
        material=halo_material,
        edge_material=black_bronze
    )

    for a, b, thickness in segments:
        dx = b[0] - a[0]
        dz = b[1] - a[1]
        length = sqrt(dx * dx + dz * dz)

        if length < 1e-6:
            continue

        angle = atan2(dz, dx)
        u = (a[0] + b[0]) * 0.5
        z = logo_z + (a[1] + b[1]) * 0.5

        sign_returns.wall(
            side, u, radius + 0.275,
            z,
            length + thickness * 0.57,
            0.24,
            thickness + 0.052,
            red_edge,
            tilt=angle
        )

        signs.wall(
            side, u, radius + 0.419,
            z,
            length + thickness * 0.47,
            0.085,
            thickness,
            red,
            tilt=angle
        )

signs.finish()
sign_returns.finish()


# ============================================================
# Roof parapet, mechanical penthouse, ventilation equipment
# ============================================================

roof = Parts("18 Roof | Stepped equipment penthouse")
louvers = Parts("19 Roof | Mechanical louvers")
mechanical = Parts("20 Roof | Mechanical units and fans")
roof_details = Parts("21 Roof | Rails pipes and lightning protection")
roof_lights = Parts("22 Roof | Red aviation beacons")

roof.octagon(
    W - 0.14, D - 0.14, CUT,
    Z_ROOF - 0.08, Z_ROOF + 0.10,
    roof_mat
)

parapet_z = Z_ROOF + P["parapet_height"] * 0.5

for side in range(4):
    radius = wall_radius(side)
    span = wall_width(side)

    roof.wall(
        side, 0, radius - 0.115,
        parapet_z, span,
        0.35, P["parapet_height"],
        bronze
    )

    roof.wall(
        side, 0, radius - 0.104,
        Z_ROOF + P["parapet_height"],
        span + 0.05, 0.42, 0.125,
        gold
    )

for sx in (-1, 1):
    for sy in (-1, 1):
        corner_strip(
            roof, sx, sy,
            parapet_z,
            P["parapet_height"],
            CUT * sqrt(2), 0.37,
            bronze, -0.07
        )

plant_w = P["plant_width"]
plant_d = P["plant_depth"]
plant_h = P["plant_height"]

roof.octagon(
    plant_w + 0.78, plant_d + 0.78, 1.12,
    Z_ROOF + 0.10, Z_ROOF + 0.62,
    dark_gold
)

roof.octagon(
    plant_w, plant_d, 0.95,
    Z_ROOF + 0.52, Z_PLANT,
    graphite
)

roof.octagon(
    plant_w + 0.43, plant_d + 0.43, 1.03,
    Z_PLANT - 0.16, Z_PLANT + 0.089,
    gold
)

roof.octagon(
    plant_w - 0.13, plant_d - 0.13, 0.86,
    Z_PLANT + 0.089, Z_PLANT + 0.161,
    roof_mat
)

for side in range(4):
    radius = (plant_d if side % 2 == 0 else plant_w) * 0.5
    span = (plant_w if side % 2 == 0 else plant_d) - 2.04
    bays = 6 if side % 2 == 0 else 3
    bw = span / bays

    for i in range(bays):
        u = -span * 0.5 + (i + 0.5) * bw

        louvers.wall(
            side, u, radius + 0.025,
            Z_ROOF + 3.11,
            bw - 0.28, 0.14, 4.19,
            recess
        )

    for i in range(bays + 1):
        u = -span * 0.5 + i * bw

        louvers.wall(
            side, u, radius + 0.122,
            Z_ROOF + 3.06,
            0.22, 0.25, 4.80,
            bronze
        )

    for i in range(11):
        z = Z_ROOF + 1.15 + i * 0.37

        louvers.wall(
            side, 0, radius + 0.142,
            z,
            span, 0.255, 0.128,
            vent_mat if i % 3 else dark_gold
        )

    louvers.wall(
        side, 0, radius + 0.21,
        Z_ROOF + 0.85,
        span, 0.17, 0.13,
        warm_dim
    )

# Low rooftop chiller housings and fan assemblies.
for x in (-11.8, -4.00, 4.00, 11.8):
    for y in (-4.52, 4.52):
        base_z = Z_PLANT + 0.17

        mechanical.box(
            (5.68, 5.12, 0.22),
            (x, y, base_z + 0.11),
            graphite
        )

        mechanical.box(
            (5.25, 4.80, 0.67),
            (x, y, base_z + 0.485),
            vent_mat
        )

        mechanical.cyl(
            1.79, 0.18,
            (x, y, base_z + 0.89),
            graphite,
            verts=16
        )

        mechanical.cyl(
            1.52, 0.065,
            (x, y, base_z + 1.003),
            recess,
            verts=16
        )

        for i in range(5):
            a = pi * 2.0 * i / 5

            mechanical.box(
                (1.19, 0.244, 0.055),
                (
                    x + cos(a) * 0.78,
                    y + sin(a) * 0.78,
                    base_z + 1.061
                ),
                fan_mat,
                (0, 0, a + 0.24)
            )

        mechanical.cyl(
            0.294, 0.157,
            (x, y, base_z + 1.102),
            vent_mat,
            verts=10
        )

        for offset in (-1.20, 1.20):
            mechanical.box(
                (4.95, 0.079, 0.061),
                (x, y + offset, base_z + 1.146),
                graphite
            )

# Supply ducts on the lower flat roof.
for sx in (-1, 1):
    x = sx * 22.35

    for y in (-7.6, 0.0, 7.6):
        mechanical.box(
            (3.18, 4.16, 1.116),
            (x, y, Z_ROOF + 0.706),
            vent_mat
        )

        mechanical.box(
            (3.27, 4.26, 0.14),
            (x, y, Z_ROOF + 1.314),
            graphite
        )

        for offset in (-0.92, 0, 0.92):
            mechanical.box(
                (3.30, 0.125, 0.123),
                (x, y + offset, Z_ROOF + 1.45),
                dark_gold
            )

    roof_details.tube(
        (x, -10.6, Z_ROOF + 1.73),
        (x, 10.6, Z_ROOF + 1.73),
        0.139,
        graphite,
        verts=8
    )

    for y in (-10.6, 10.6):
        roof_details.tube(
            (x, y, Z_ROOF + 1.73),
            (sx * 18.65, y, Z_ROOF + 1.73),
            0.139,
            graphite,
            verts=8
        )

# Penthouse perimeter maintenance railing.
rail_z = Z_PLANT + 0.18

for side in range(4):
    radius = (plant_d if side % 2 == 0 else plant_w) * 0.5 - 0.52
    span = (plant_w if side % 2 == 0 else plant_d) - 2.76
    rail_count = 9 if side % 2 == 0 else 5

    for z in (rail_z + 0.53, rail_z + 1.01):
        roof_details.wall(
            side, 0, radius,
            z, span, 0.054, 0.066,
            vent_mat
        )

    for j in range(rail_count + 1):
        u = -span * 0.5 + j * span / rail_count

        roof_details.wall(
            side, u, radius,
            rail_z + 0.51,
            0.063, 0.063, 1.05,
            vent_mat
        )

# Roof edge warning lights.
for sx in (-1, 1):
    for sy in (-1, 1):
        x = sx * (HW - 2.01)
        y = sy * (HD - 1.74)

        roof_details.cyl(
            0.103, 1.04,
            (x, y, Z_ROOF + 1.021),
            graphite,
            verts=8
        )

        roof_details.cyl(
            0.189, 0.125,
            (x, y, Z_ROOF + 1.576),
            vent_mat,
            verts=8
        )

        roof_lights.sphere(
            0.171,
            (x, y, Z_ROOF + 1.752),
            beacon,
            verts=8,
            scale=(1, 1, 1.22)
        )

# Lightning protection rods, exact maximum elevation = 185 m.
for sx in (-1, 1):
    for sy in (-1, 1):
        x = sx * (plant_w * 0.5 - 1.34)
        y = sy * (plant_d * 0.5 - 1.31)
        z0 = Z_PLANT + 0.17
        pole_top = H if sy < 0 else H - 0.24

        roof_details.cyl(
            0.17, 0.26,
            (x, y, z0 + 0.13),
            graphite,
            verts=8
        )

        roof_details.cone(
            0.075, 0.024,
            pole_top - z0 - 0.26,
            (x, y, (pole_top + z0 + 0.26) * 0.5),
            gold_light,
            verts=8
        )

roof.finish()
louvers.finish()
mechanical.finish()
roof_details.finish()
roof_lights.finish()


# ============================================================
# Asset metadata and mesh budget validation
# ============================================================

bpy.context.view_layer.update()

asset_meshes = [
    o for o in bpy.data.objects
    if o.type == 'MESH'
]

triangle_count = 0

for obj in asset_meshes:
    obj.data.calc_loop_triangles()
    triangle_count += len(obj.data.loop_triangles)

    obj["asset_id"] = ASSET_ID
    obj["building"] = "Aurora Plaza"
    obj["building_cn"] = "震旦国际大楼"

scene["asset_id"] = ASSET_ID
scene["asset_name"] = "Aurora Plaza / 震旦国际大楼"
scene["height_m"] = H
scene["office_floor_count"] = P["office_floors"]
scene["estimated_total_floor_count"] = P["floors"]
scene["media_material"] = media_material.name
scene["asset_mesh_count"] = len(asset_meshes)
scene["asset_triangle_count"] = triangle_count

print(
    "AURORA ASSET:",
    "objects =", len(asset_meshes),
    "triangles =", triangle_count,
    "height =", H,
    "media =", round(SCREEN_W, 2), "x", round(SCREEN_H, 2)
)

if len(asset_meshes) > 40:
    raise RuntimeError(
        "Mesh object budget exceeded: %d" % len(asset_meshes)
    )

if not 3000 <= triangle_count <= 40000:
    raise RuntimeError(
        "Triangle budget violation: %d" % triangle_count
    )

# The supplied harness prioritizes explicit arguments over CLI options.
# Read its existing parser so --out, --views and --samples remain effective.
opts = harness._parse_args()

finalize(
    "aurora_plaza",
    out_dir=opts["out"] or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "renders"
    ),
    views=opts["views"] or "front,threeq",
    samples=int(opts["samples"] or 48)
)