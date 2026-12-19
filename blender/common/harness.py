"""Shared Blender harness for Bund asset build scripts.

Contract for build scripts:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
    from harness import *
    reset_scene()
    ... build geometry using mat()/box()/cyl()/sphere()/tube() helpers ...
    finalize("<asset_id>", globals())   # parses --out / --views / --samples after '--'
"""
import bpy
import sys
import os
import math
from mathutils import Vector


def _argv_tail():
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return []


def _parse_args():
    tail = _argv_tail()
    opts = {"out": None, "views": "front,threeq", "samples": "48", "no_ground": False}
    i = 0
    while i < len(tail):
        a = tail[i]
        if a == "--out" and i + 1 < len(tail):
            opts["out"] = tail[i + 1]; i += 2
        elif a == "--views" and i + 1 < len(tail):
            opts["views"] = tail[i + 1]; i += 2
        elif a == "--samples" and i + 1 < len(tail):
            opts["samples"] = tail[i + 1]; i += 2
        elif a == "--no-ground":
            opts["no_ground"] = True; i += 1
        else:
            i += 1
    return opts


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # remove default leftovers if any
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


_MATS = {}


def mat(name, color=(0.8, 0.8, 0.8), metallic=0.0, roughness=0.5,
        emit=None, emit_strength=0.0, alpha=1.0):
    """Create (or reuse) a principled material. color/emit are 0-1 RGB tuples."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.blend_method = 'BLEND'
    _MATS[name] = m
    return m


def _link(obj, m, parent=None):
    if m is not None:
        obj.data.materials.append(m)
    if parent is not None:
        obj.parent = parent


def box(name, size=(1, 1, 1), loc=(0, 0, 0), material=None, rot=(0, 0, 0), parent=None):
    """Axis-aligned (or rotated) box. size=(sx,sy,sz), loc is the center."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _link(o, material, parent)
    return o


def cyl(name, r=1.0, height=1.0, loc=(0, 0, 0), material=None, verts=32,
        rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    """Cylinder (or cone if r2 given via radius2 kw). loc is the center."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=height,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _link(o, material, parent)
    return o


def cone(name, r1=1.0, r2=0.0, height=1.0, loc=(0, 0, 0), material=None,
         verts=32, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2,
                                    depth=height, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    _link(o, material, parent)
    return o


def sphere(name, r=1.0, loc=(0, 0, 0), material=None, segments=32, rings=16,
           scale=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings,
                                         radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material is not None:
        o.data.materials.append(material)
        bpy.ops.object.shade_smooth()
    _link(o, None, parent)
    return o


def tube(name, p0, p1, r=0.2, material=None, verts=12, parent=None):
    """Straight tube between two points (cylinder aligned along p0->p1)."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    mid = (p0 + p1) / 2
    if L < 1e-6:
        return None
    o = cyl(name, r=r, height=L, loc=(mid.x, mid.y, mid.z), material=material, verts=verts)
    # align +Z to d
    z = Vector((0, 0, 1))
    q = z.rotation_difference(d.normalized())
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = q
    if parent is not None:
        o.parent = parent
    return o


def join(objs, name):
    """Join a list of mesh objects into one."""
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def _asset_bounds(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
    return mn, mx


def _look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def finalize(asset_id, out_dir=None, views="front,threeq", samples=48, ground=True):
    """Set up lights/cameras, render views, save .blend and export .glb."""
    opts = _parse_args()
    out_dir = out_dir or opts["out"] or os.path.join(os.getcwd(), "out")
    views = [v.strip() for v in (views or opts["views"]).split(",") if v.strip()]
    samples = int(samples or opts["samples"])
    os.makedirs(out_dir, exist_ok=True)

    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if not meshes:
        raise RuntimeError("no mesh objects to finalize")
    mn, mx = _asset_bounds(meshes)
    size = mx - mn
    center = (mn + mx) / 2
    max_dim = max(size.x, size.y, size.z)

    # ---- ground ----
    ground_obj = None
    if ground and not opts["no_ground"]:
        gsize = max_dim * 8
        gm = mat("__ground", color=(0.045, 0.05, 0.058), roughness=0.85)
        bpy.ops.mesh.primitive_plane_add(size=gsize, location=(center.x, center.y, 0))
        ground_obj = bpy.context.active_object
        ground_obj.name = "__ground"
        ground_obj.data.materials.append(gm)

    # ---- world ----
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.015, 0.022, 0.045, 1.0)
    bg.inputs[1].default_value = 1.0

    # ---- lights ----
    def add_sun(name, energy, color, rot):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(4)
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = rot
        bpy.context.collection.objects.link(lo)
        return lo

    # key from front-left-top, cool rim from back-right
    add_sun("Key", 3.2, (1.0, 0.93, 0.82), (math.radians(52), 0, math.radians(-35)))
    add_sun("Rim", 1.4, (0.55, 0.72, 1.0), (math.radians(65), 0, math.radians(145)))
    add_sun("Fill", 0.8, (0.8, 0.85, 1.0), (math.radians(20), 0, math.radians(15)))

    # ---- camera ----
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam_data.lens = 60
    cam_data.sensor_fit = 'VERTICAL'
    cam_data.sensor_height = 32
    fov_v = 2 * math.atan(cam_data.sensor_height / (2 * cam_data.lens))  # sensor 32mm vertical
    fov_h = 2 * math.atan((cam_data.sensor_height * 760 / 1140) / (2 * cam_data.lens))

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 760
    scene.render.resolution_y = 1140
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'Medium High Contrast'
    # GPU if available, otherwise CPU silently
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = 'GPU'
    except Exception as e:
        print("GPU setup skipped:", e)
        scene.cycles.device = 'CPU'

    DIRS = {
        "front": Vector((0, -1, 0)),
        "threeq": Vector((0.72, -1, 0.28)),
        "threeq_l": Vector((-0.72, -1, 0.28)),
        "top": Vector((0, -0.001, 1)),
        "back": Vector((0, 1, 0)),
    }
    radius = 0.5 * Vector((size.x, size.y, size.z)).length
    out_paths = []
    for v in views:
        d = DIRS.get(v, Vector((0, -1, 0))).normalized()
        # fit both vertical and horizontal extents with 12% margin
        dist_v = (radius * 1.15) / math.sin(fov_v / 2)
        dist_h = (radius * 1.15) / math.sin(fov_h / 2)
        dist = max(dist_v, dist_h)
        cam.location = center + d * dist
        _look_at(cam, center)
        fp = os.path.join(out_dir, f"{asset_id}_{v}.png")
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        out_paths.append(fp)
        print("rendered:", fp)

    # ---- stats ----
    tris = 0
    for o in meshes:
        me = o.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)

    # ---- save .blend ----
    blend_path = os.path.join(out_dir, f"{asset_id}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("saved:", blend_path)

    # ---- export .glb (asset meshes only) ----
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    glb_path = os.path.join(out_dir, f"{asset_id}.glb")
    try:
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB',
                                  use_selection=True, export_apply=True)
        print("exported:", glb_path)
    except Exception as e:
        print("GLB export failed:", e)

    print(f"DONE {asset_id} objects={len(meshes)} tris={tris} "
          f"size=({size.x:.2f},{size.y:.2f},{size.z:.2f})")
    return out_paths
