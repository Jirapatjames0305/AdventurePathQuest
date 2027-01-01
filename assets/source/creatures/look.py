"""look.py -- FILE.glb OUT.png size view... ; a view is Clip:frame:yaw:pitch:size[:z]"""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=a[0])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); ad = arm.animation_data
sc.render.engine = "BLENDER_EEVEE"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; next(m for m in w.node_tree.nodes if m.type == "BACKGROUND").inputs[0].default_value = (.36, .38, .42, 1); sc.view_settings.view_transform = "Standard"
for rot, e in (((50, 0, 60), 2.6), ((60, 0, -120), .7), ((35, 0, -20), .8)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = .1; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(q) for q in rot]; sc.collection.objects.link(o)
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 480, 420; files = []
for i, item in enumerate(a[2:]):
    clip, f, yaw, pitch, size, *z = item.split(":")
    for t in ad.nla_tracks: t.mute = True
    ad.action = None
    for p in arm.pose.bones: p.matrix_basis.identity()
    if clip != "Rest": t = next(t for t in ad.nla_tracks if t.name.startswith(clip)); ad.action = t.strips[0].action; ad.action_slot = ad.action.slots[0]
    sc.frame_set(int(f)); y, p = math.radians(float(yaw)), math.radians(float(pitch)); way = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    co.location = Vector((0, 0, float(z[0]) if z else .6)) + way * 8; co.rotation_euler = way.to_track_quat("Z", "Y").to_euler(); cam.ortho_scale = float(size); sc.render.filepath = "%s_%02d.png" % (a[1][:-4], i); bpy.ops.render.render(write_still=True)
