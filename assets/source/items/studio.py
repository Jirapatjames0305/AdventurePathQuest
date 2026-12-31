"""The studio every item icon is photographed in: materials, light, camera,
outline and halo are the same for all, so that the icons look like one set.

A drawing file builds a model from objects in the XZ plane (Z up, seen from
-Y) and calls shoot(). Run one with
  Blender -b --factory-startup --python assets/source/items/<file>.py -- [names] [--out folder]
"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(ROOT, "assets", "icons", "items")
if "--out" in ARGS:
    at = ARGS.index("--out")
    OUT = ARGS[at + 1]
    del ARGS[at:at + 2]
SIZE = 384
INK = (0.012, 0.016, 0.04)
_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def mat(name, color, rough=0.5, metal=0.0, glow=0.0, coat=0.0, see=0.0):
    """glow: emission strength; coat: clear lacquer; see: 0..1 glass."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = see
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    _mats[name] = m
    return m


def shoot(name, tilt=0.0, view=(0, -1, 0.05), halo=None, halo_strength=0.55):
    """Photographs all meshes of the scene as <OUT>/<name>.png.

    tilt: degrees to lean the whole thing to the right (weapons: 42).
    view: from where. halo: colour of a soft light round the item, or None.
    """
    scene = bpy.context.scene
    top = bpy.data.objects.new("Top", None)
    scene.collection.objects.link(top)
    things = [o for o in scene.objects if o.parent is None and o is not top]
    for o in things:
        o.parent = top
    top.rotation_euler.y = math.radians(tilt)
    bpy.context.view_layer.update()
    turn = Vector(view).normalized().to_track_quat("Z", "Y")
    graph = bpy.context.evaluated_depsgraph_get()
    flat = []
    for o in scene.objects:
        if o.type in ("MESH", "CURVE"):
            whole = o.evaluated_get(graph)
            me = whole.to_mesh()
            flat += [turn.inverted() @ (whole.matrix_world @ v.co) for v in me.vertices]
            whole.to_mesh_clear()
    low = Vector([min(p[i] for p in flat) for i in range(3)])
    high = Vector([max(p[i] for p in flat) for i in range(3)])
    side = max(high.x - low.x, high.y - low.y)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = side * 1.16
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = turn
    cam.location = turn @ ((low + high) / 2) + Vector(view).normalized() * side * 4
    cam.data.clip_end = side * 20
    scene.collection.objects.link(cam)
    scene.camera = cam
    # Warm key from the upper left, cool fill, two bright rims from behind.
    for energy, rot, color, soft in ((3.4, (.8, -.45, -.5), (1, .93, .8), .15), (1.1, (1.25, 0, 1.0), (.62, .75, 1), .6),
            (4.5, (-1.0, 0, .6), (.75, .88, 1), .1), (3.0, (-1.1, 0, -.9), (1, .8, .95), .1)):
        light = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
        light.data.energy, light.data.color, light.rotation_euler, light.data.angle = energy, color, rot, soft
        scene.collection.objects.link(light)
    # A sky bright above and dark below, for metal and glass to mirror.
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    back = next(n for n in tree.nodes if n.type == "BACKGROUND")
    coord, split, ramp = (tree.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
    tree.links.new(coord.outputs["Generated"], split.inputs[0])
    tree.links.new(split.outputs[2], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], back.inputs[0])
    marks = ramp.color_ramp.elements
    marks[0].position, marks[0].color = 0.0, (.10, .11, .2, 1)
    marks[1].position, marks[1].color = 1.0, (.85, .92, 1, 1)
    for at, color in ((.40, (.16, .18, .3, 1)), (.49, (.95, .9, .84, 1)), (.62, (.4, .5, .7, 1))):
        marks.new(at).color = color
    back.inputs[1].default_value = .75
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = SIZE * 2
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    _finish(path, halo, halo_strength)
    print("SHOT", path)


def _blur(a, r):
    x = np.arange(-int(r * 2.5), int(r * 2.5) + 1)
    k = np.exp(-x * x / (2.0 * r * r))
    k /= k.sum()
    for axis in (0, 1):
        a = np.apply_along_axis(lambda line: np.convolve(line, k, "same"), axis, a)
    return a


def _finish(path, halo, strength):
    """Dark outline, halo, then half the size."""
    img = bpy.data.images.load(path)
    n = SIZE * 2
    px = np.array(img.pixels[:], dtype=np.float64).reshape(n, n, 4)
    a = px[..., 3]
    edge = np.clip(_blur(a, 3.0) * 4.5, 0, 1)
    rgb = px[..., :3] * a[..., None] + np.array(INK) ** (1 / 2.2) * (edge * (1 - a))[..., None]
    alpha = a + edge * (1 - a)
    if halo:
        glow = np.clip(_blur(a, 26.0) * 1.5, 0, 1) * strength
        # No halo may be cut off by the border of the picture.
        ramp = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 60.0, 0, 1)
        glow *= ramp[:, None] * ramp[None, :]
        rgb = rgb + np.array(halo) * (glow * (1 - alpha))[..., None]
        alpha = alpha + glow * (1 - alpha)
    small = lambda c: c.reshape(SIZE, 2, SIZE, 2, -1).mean(axis=(1, 3))
    rgb, alpha = small(rgb), small(alpha[..., None])
    out = bpy.data.images.new("out", SIZE, SIZE, alpha=True)
    out.pixels = np.concatenate([rgb / np.maximum(alpha, 1e-4), alpha], axis=2).ravel().tolist()
    out.filepath_raw = path
    out.file_format = "PNG"
    out.save()
