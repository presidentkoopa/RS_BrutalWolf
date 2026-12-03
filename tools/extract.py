"""Extract reload parts from a parts-view .blend using a manifest entry.
python3 -I extract.py <weapon_name> <manifest.json> <out_dir>
Outputs: <out_dir>/<weapon>/<role>.glb (one per role, textured), parts.json (role pivots/bounds),
         <out_dir>/<weapon>_verify.png (exploded, colour-coded check render)
"""
import sys, json, os, re
sys.path.insert(0, "/home/claude/tools")
import bpy
from mathutils import Vector, Matrix

name, manp, outdir = sys.argv[-3], sys.argv[-2], sys.argv[-1]
man = json.load(open(manp))[name]
bpy.ops.wm.open_mainfile(filepath=f"/home/claude/work/parts/{name}.blend")
info = {p["name"]: p for p in json.load(open(f"/home/claude/work/parts/{name}.json"))["parts"]}
for o in bpy.data.objects:
    if o.animation_data:
        o.animation_data_clear()
parts = [o for o in bpy.data.objects if o.type == "MESH" and o.name in info]
for o in parts:  # mesh data is already in normalized space; saved object transforms are stale
    if o.data.users > 1:
        o.data = o.data.copy()
    o.parent = None
    o.matrix_basis = Matrix.Identity(4)
    o.delta_location = (0, 0, 0); o.delta_rotation_euler = (0, 0, 0); o.delta_scale = (1, 1, 1)
    o.constraints.clear()
    for m in list(o.modifiers):
        o.modifiers.remove(m)
bpy.context.view_layer.update()

def centre(o):
    d = info[o.name]
    return (Vector(d["min"]) + Vector(d["max"])) / 2

def match(o, sel):
    d = info[o.name]
    if "maxsize" in sel and max(d["max"][k] - d["min"][k] for k in range(3)) > sel["maxsize"]:
        return False
    if "minsize" in sel and max(d["max"][k] - d["min"][k] for k in range(3)) >= sel["minsize"]:
        return True
    if "ids" in sel and d["i"] in sel["ids"]:
        return True
    if "src" in sel and d["src"] and re.search(sel["src"], d["src"], re.I):
        return True
    if "box" in sel:
        c = centre(o); a, b = Vector(sel["box"][0]), Vector(sel["box"][1])
        if all(a[k] <= c[k] <= b[k] for k in range(3)):
            return True
    return False

roles = {}
assigned = set()
for role, sels in man["roles"].items():
    for o in parts:
        if o.name in assigned:
            continue
        if any(match(o, s) for s in sels):
            roles.setdefault(role, []).append(o)
            assigned.add(o.name)
for o in parts:
    if o.name not in assigned:
        roles.setdefault("body", []).append(o)
for o in roles.pop("drop", []):
    bpy.data.objects.remove(o)

# join each role into one object
role_obj = {}
for role, objs in roles.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = role
    role_obj[role] = ob

# orientation + scale
M = Matrix.Identity(4)
for ax, deg in zip("XYZ", man.get("rot", [0, 0, 0])):
    if deg:
        M = Matrix.Rotation(deg * 3.14159265 / 180, 4, ax) @ M
if man.get("flip"):
    M = Matrix.Rotation(3.14159265, 4, "Z") @ M
for ob in role_obj.values():
    ob.data.transform(M); ob.data.update()
ref = man.get("scale_ref")
if ref:
    o = role_obj[ref["role"]]
    xs = [v.co.x for v in o.data.vertices]
    s = ref["length"] / (max(xs) - min(xs))
    for ob in role_obj.values():
        ob.data.transform(Matrix.Scale(s, 4)); ob.data.update()
# recentre on body bounds: origin at body bbox centre (grip anchor comes later)
bv = [v.co for v in role_obj["body"].data.vertices]
bc = Vector([(min(v[k] for v in bv) + max(v[k] for v in bv)) / 2 for k in range(3)])
for ob in role_obj.values():
    ob.data.transform(Matrix.Translation(-bc)); ob.data.update()

os.makedirs(f"{outdir}/{name}", exist_ok=True)
meta = {}
for role, ob in role_obj.items():
    vs = [v.co for v in ob.data.vertices]
    mn = [min(v[k] for v in vs) for k in range(3)]; mx = [max(v[k] for v in vs) for k in range(3)]
    meta[role] = {"min": [round(x, 4) for x in mn], "max": [round(x, 4) for x in mx],
                  "tris": sum(len(p.vertices) - 2 for p in ob.data.polygons)}
    bpy.context.view_layer.update()
    if (ob.matrix_world - Matrix.Identity(4)).to_3x3().median_scale if False else any(abs(ob.matrix_world[i][j] - (1 if i == j else 0)) > 1e-6 for i in range(4) for j in range(4)):
        print("WARN non-identity", role, [round(x, 3) for x in ob.matrix_world.to_scale()], [round(x, 3) for x in ob.matrix_world.translation])
        ob.matrix_basis = Matrix.Identity(4); ob.delta_scale = (1, 1, 1); ob.delta_location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=f"{outdir}/{name}/{role}.glb", use_selection=True, export_format="GLB")
json.dump(meta, open(f"{outdir}/{name}/parts.json", "w"), indent=1)

# verification render: reload parts pulled out (explode) and colour-coded
COL = {"body": (0.45, 0.45, 0.47, 1)}
PAL = [(0.9, 0.2, 0.2, 1), (0.2, 0.55, 0.95, 1), (0.95, 0.8, 0.15, 1), (0.25, 0.85, 0.35, 1), (0.85, 0.35, 0.9, 1), (0.95, 0.55, 0.2, 1), (0.3, 0.9, 0.9, 1)]
L = max(meta["body"]["max"][0] - meta["body"]["min"][0], 0.1)
k = 0
for role, ob in role_obj.items():
    if role == "body":
        ob.color = COL["body"]; continue
    ob.color = PAL[k % len(PAL)]
    c = Vector([(meta[role]["min"][i] + meta[role]["max"][i]) / 2 for i in range(3)])
    d = Vector((0, 0, -1)) if c.z < 0 else Vector((0, 0, 1))
    ob.location = d * L * 0.12 * (1 + (k % 3) * 0.35)
    k += 1
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "OBJECT"; sc.display.shading.light = "STUDIO"; sc.display.shading.show_cavity = True
for o in list(bpy.data.objects):
    if o.type == "CAMERA":
        bpy.data.objects.remove(o)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = L * 1.5
cam.location = Vector((0, -L * 3, 0)); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = L * 20
sc.render.resolution_x, sc.render.resolution_y = 1200, 800
sc.render.filepath = f"{outdir}/{name}_verify.png"
bpy.ops.render.render(write_still=True)
print("EXTRACT", name, {r: m["tris"] for r, m in meta.items()})
