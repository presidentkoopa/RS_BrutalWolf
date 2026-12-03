"""Normalize a weapon, split single meshes into loose parts, render a numbered parts map.
python3 -I parts_view.py <model> <texdir> <length_m> <out_prefix>
Writes <out_prefix>.png (labelled side view), <out_prefix>.json (part index -> bbox), <out_prefix>.blend
"""
import sys, json
sys.path.insert(0, "/home/claude/tools")
import bpy, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import rs_io

src, texdir, length, outp = sys.argv[-4], sys.argv[-3], float(sys.argv[-2]), sys.argv[-1]
rs_io.reset()
rs_io.import_any(src)
rs_io.strip_junk()
rs_io.relink_textures(texdir)
objs = rs_io.meshes()
mn, mx = rs_io.world_bounds(objs)
rs_io.normalize(length if length > 0 else max(mx - mn))

# split every mesh into loose parts (separate objects), merging tiny bits into a "misc" bucket per source
parts = []
for o in list(rs_io.meshes()):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.mesh.separate(type="LOOSE")
    for p in bpy.context.selected_objects:
        p["src_obj"] = o.name.split(".")[0]
        parts.append(p)
bpy.context.view_layer.update()
info = []
for i, p in enumerate(sorted(parts, key=lambda p: -len(p.data.vertices))):
    p.name = f"P{i:03d}"
    vs = [p.matrix_world @ v.co for v in p.data.vertices]
    pmn = Vector([min(v[k] for v in vs) for k in range(3)])
    pmx = Vector([max(v[k] for v in vs) for k in range(3)])
    info.append({"i": i, "name": p.name, "src": p.get("src_obj"), "verts": len(vs),
                 "min": [round(x, 4) for x in pmn], "max": [round(x, 4) for x in pmx]})
    p.color = ((i * 0.618) % 1.0 * 0.8 + 0.2, (i * 0.371) % 1.0 * 0.8 + 0.2, (i * 0.137) % 1.0 * 0.8 + 0.2, 1)

sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "OBJECT"
sc.display.shading.light = "STUDIO"
sc.display.shading.show_cavity = True
amn, amx = rs_io.world_bounds(rs_io.meshes())
ctr, size = (amn + amx) / 2, amx - amn
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
W, H = 1800, 900
sc.render.resolution_x, sc.render.resolution_y = W, H
cam.data.ortho_scale = max(size.x, size.z * W / H) * 1.06
cam.location = ctr + Vector((0, -max(size) * 2, 0))
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = max(size) * 10
sc.render.filepath = outp + ".png"
bpy.ops.render.render(write_still=True)

labels = []
for d in info:
    if d["verts"] < 30 and len(info) > 40:
        continue
    c = (Vector(d["min"]) + Vector(d["max"])) / 2
    v = world_to_camera_view(sc, cam, c)
    labels.append((d["i"], v.x * W, (1 - v.y) * H))
json.dump({"parts": info, "labels": labels, "bounds": [list(amn), list(amx)]}, open(outp + ".json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=outp + ".blend")
print("PARTS", outp, len(info))
