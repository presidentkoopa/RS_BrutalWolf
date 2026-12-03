"""Export one weapon's role .glb files to QuestZDoom-ready OBJ + PNG textures.
python3 -I export_qzd.py <weapon> <kit_dir> <pk3_models_dir> <max_tex>
Writes <pk3_models_dir>/<weapon_lower>/<role>.obj and texture PNGs; prints a JSON summary line.
OBJ axes: Blender default export (forward -Z, up Y) == GZDoom's OBJ convention (x fwd, y up, z right).
"""
import sys, os, json, re, glob
import bpy

weapon, kit, outroot, maxtex, texdir = sys.argv[-5], sys.argv[-4], sys.argv[-3], int(sys.argv[-2]), sys.argv[-1]
COLOR_RE = re.compile(r"base|albedo|diff|colou?r|_c\b|_a\b|_d\b|_c\.|_a\.|_d\.", re.I)
SKIP_RE = re.compile(r"norm|_n\b|_n\.|rough|metal|_m\b|_m\.|_r\b|_r\.|ao\b|_ao|occl|spec|height|disp|emis|opac|alpha|gloss|mask|id\b", re.I)
tex_cands = []
for root, _, files in os.walk(texdir):
    for f in files:
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".tga")) and not SKIP_RE.search(f):
            tex_cands.append(os.path.join(root, f))
col_cands = [p for p in tex_cands if COLOR_RE.search(os.path.basename(p))] or tex_cands

OVERRIDES = json.load(open("/home/claude/work/texmap.json")).get(weapon, {})

def toks(sname):
    sname = re.sub(r"\.\d{3}$", "", sname)
    parts = re.split(r"[^A-Za-z0-9]+|(?<=[a-z])(?=[A-Z])", sname)
    return [t.lower() for t in parts if t and t.lower() not in ("mat", "material", "gun", "t", "tga", "png", "jpg", "jpeg", "low", "lp")]

def fallback_image(mat):
    if not col_cands:
        return None
    mname = mat.name if mat else ""
    for pat, fn in OVERRIDES.items():
        if re.search(pat, mname):
            hit = [os.path.join(r, f) for r, _, fs in os.walk(texdir) for f in fs if f == fn]
            if hit:
                return bpy.data.images.load(hit[0], check_existing=True)
    core = toks(mname)
    def score(p):
        ft = toks(os.path.splitext(os.path.basename(p))[0])
        exact = sum(1 for t in core if t in ft)
        partial = sum(1 for t in core for u in ft if len(t) >= 3 and (u.startswith(t) or t.startswith(u)))
        allin = 1 if core and all(t in ft for t in core) else 0
        return (-allin, -exact, -partial, len(ft), -os.path.getsize(p))
    best = sorted(col_cands, key=score)[0]
    return bpy.data.images.load(best, check_existing=True)
wl = weapon.lower()
out = os.path.join(outroot, wl)
os.makedirs(out, exist_ok=True)
summary = {"weapon": weapon, "parts": {}}
saved = {}

def safe(n):
    return re.sub(r"[^a-z0-9_]", "_", n.lower())[:40]

def base_color_image(mat):
    if not mat or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            inp = n.inputs["Base Color"]
            if inp.is_linked:
                src = inp.links[0].from_node
                # walk through simple mix/multiply nodes to the first image
                stack = [src]
                while stack:
                    s = stack.pop()
                    if s.type == "TEX_IMAGE" and s.image:
                        return s.image
                    for i in s.inputs:
                        if i.is_linked:
                            stack.append(i.links[0].from_node)
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and not re.search(r"norm|_n\b|rough|metal|ao|occl|spec|height|disp", n.image.name, re.I):
            return n.image
    return None

def flat_color(mat):
    if mat and mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                return tuple(n.inputs["Base Color"].default_value)
    return tuple(mat.diffuse_color) if mat else (0.5, 0.5, 0.5, 1)

for glb in sorted(glob.glob(os.path.join(kit, weapon, "*.glb"))):
    role = os.path.splitext(os.path.basename(glb))[0]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    objs = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in objs:
        for slot in o.material_slots:
            m = slot.material
            if m is None:
                continue
            img = base_color_image(m)
            if img is not None and not img.has_data:
                img = None
            if img is not None and len(col_cands) > 1 and not COLOR_RE.search(img.name):
                img = None
            if img is None:
                img = fallback_image(m)
            if img is not None:
                key = img.name
                if key not in saved:
                    fn = f"{wl}_{safe(os.path.splitext(img.name)[0])}.png"
                    im2 = img.copy()
                    w, h = im2.size
                    if max(w, h) > maxtex:
                        sc = maxtex / max(w, h)
                        im2.scale(max(1, int(w * sc)), max(1, int(h * sc)))
                    im2.filepath_raw = os.path.join(out, fn)
                    im2.file_format = "PNG"
                    im2.save()
                    saved[key] = fn
                tgt = saved[key]
                if tgt in bpy.data.materials and bpy.data.materials[tgt] is not m:
                    slot.material = bpy.data.materials[tgt]
                else:
                    m.name = tgt
            else:
                c = flat_color(m)
                fn = f"{wl}_flat_{int(c[0]*255):02x}{int(c[1]*255):02x}{int(c[2]*255):02x}.png"
                if fn not in saved.values():
                    im = bpy.data.images.new(fn, 8, 8)
                    im.pixels = [c[0], c[1], c[2], 1.0] * 64
                    im.filepath_raw = os.path.join(out, fn)
                    im.file_format = "PNG"
                    im.save()
                    saved["flat:" + fn] = fn
                if fn in bpy.data.materials and bpy.data.materials[fn] is not m:
                    slot.material = bpy.data.materials[fn]
                else:
                    m.name = fn
    bpy.ops.object.select_all(action="SELECT")
    path = os.path.join(out, f"{role}.obj")
    bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True, forward_axis="NEGATIVE_Z", up_axis="Y",
                          export_materials=True, export_triangulated_mesh=True, export_normals=True, export_uv=True,
                          apply_modifiers=True, path_mode="STRIP")
    # GZDoom resolves usemtl names as texture lumps relative to the model: keep names = png filenames
    mats = []
    with open(path) as f:
        mats = sorted(set(l.split(None, 1)[1].strip() for l in f if l.startswith("usemtl")))
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    summary["parts"][role] = {"obj": f"{role}.obj", "tris": tris, "materials": mats}
mtl = glob.glob(os.path.join(out, "*.mtl"))
for m in mtl:
    os.remove(m)  # GZDoom ignores .mtl; textures are referenced by usemtl name
print("SUMMARY " + json.dumps(summary))
