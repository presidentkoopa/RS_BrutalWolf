"""Render exported QZD OBJ parts (assembled) with their PNG textures, read the way GZDoom reads them:
usemtl name == texture file in the same folder.
python3 -I verify_export.py <weapon_dir> <out.png>
"""
import sys, os, glob
import bpy
from mathutils import Vector

wdir, out = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for obj in sorted(glob.glob(os.path.join(wdir, "*.obj"))):
    bpy.ops.wm.obj_import(filepath=obj, forward_axis="NEGATIVE_Z", up_axis="Y")
for o in bpy.data.objects:
    for slot in o.material_slots:
        m = slot.material
        if m is None:
            continue
        name = m.name.split(".png")[0] + ".png"
        p = os.path.join(wdir, name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type == "TEX_IMAGE":
                nt.nodes.remove(n)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf and os.path.exists(p):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(p)
            nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.6
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
ctr, size = (mn + mx) / 2, mx - mn
sc = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(size.x, size.z * 1.6) * 1.08
cam.location = ctr + Vector((0, -max(size) * 3, 0)); cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = max(size) * 20
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 800, 500
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.09, 0.09, 0.1, 1)
for loc, e in (((1, -1, 1.5), 4.0), ((-1.5, -0.5, 0.5), 2.0)):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = e; sc.collection.objects.link(l)
    l.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("VERIFY", out)
