"""Shared weapon import helpers for the RS BrutalWolf VR pipeline (Blender bpy module)."""
import bpy, bmesh, os, re
from mathutils import Vector, Matrix

IMG_EXT = (".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".dds")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_any(src):
    ext = src.lower().rsplit(".", 1)[-1]
    before = set(bpy.data.objects)
    if ext == "blend":
        with bpy.data.libraries.load(src, link=False) as (df, dt):
            dt.objects = list(df.objects)
        for o in dt.objects:
            if o is not None and o.type in ("MESH", "EMPTY", "ARMATURE"):
                bpy.context.scene.collection.objects.link(o)
    elif ext == "obj":
        bpy.ops.wm.obj_import(filepath=src)
    elif ext in ("glb", "gltf"):
        bpy.ops.import_scene.gltf(filepath=src)
    elif ext == "fbx":
        bpy.ops.import_scene.fbx(filepath=src)
    elif ext == "dae":
        import trimesh
        out = src[:-4] + "_conv.glb"
        if not os.path.exists(out):
            trimesh.load(src, force="scene").export(out)
        bpy.ops.import_scene.gltf(filepath=out)
    for o in list(bpy.data.objects):
        if o in before:
            continue
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
            continue
        if o.animation_data:
            o.animation_data_clear()
    bpy.context.view_layer.update()


def relink_textures(texdir):
    imgs = []
    for root, _, files in os.walk(texdir):
        for f in files:
            if f.lower().endswith(IMG_EXT):
                imgs.append(os.path.join(root, f))

    def norm(n):
        return re.sub(r"[^a-z0-9]", "", os.path.splitext(n)[0].lower())

    bybase = {os.path.basename(p).lower(): p for p in imgs}
    bystem = {}
    for p in sorted(imgs, key=lambda p: (p.lower().endswith(".dds"), len(p))):
        bystem.setdefault(norm(os.path.basename(p)), p)
    fixed = 0
    for img in bpy.data.images:
        fp = bpy.path.abspath(img.filepath) if img.filepath else ""
        if img.packed_file or (fp and os.path.exists(fp)):
            continue
        b = os.path.basename((img.filepath or img.name).replace("\\", "/")).lower()
        cand = bybase.get(b) or bystem.get(norm(b))
        if not cand:
            nb = norm(b)
            close = [k for k in bystem if nb and (k.startswith(nb) or nb.startswith(k))]
            cand = bystem[min(close, key=len)] if close else None
        if cand:
            img.filepath = cand
            img.reload()
            fixed += 1
    return imgs, fixed


def strip_junk(name_re=r"floor|plane|ground|backdrop|trunk|stump|arms?\b|hands?\b|camera|^icosphere|skydome"):
    for o in list(bpy.data.objects):
        if o.type == "MESH" and re.search(name_re, o.name, re.I):
            bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        me = o.data
        bad = {i for i, m in enumerate(me.materials) if m and re.search(r"floor|ground|backdrop", m.name, re.I)}
        if bad:
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bad], context="FACES")
            bm.to_mesh(me); bm.free()


def meshes():
    return [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 0]


def world_bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


def apply_all_transforms():
    """Bake every object's world transform into its mesh data and clear parents."""
    for o in meshes():
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(mw)
    for o in list(bpy.data.objects):
        if o.type in ("EMPTY", "ARMATURE"):
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()


def normalize(length_m, flip_x=False, flip_z=False, axes=None):
    """Orient: longest axis -> X (barrel forward), thinnest -> Y (side), remaining -> Z (up).
    Scale so overall length equals length_m. Center at bounds centre."""
    apply_all_transforms()
    objs = meshes()
    mn, mx = world_bounds(objs)
    size = mx - mn
    order = axes or sorted(range(3), key=lambda i: -size[i])  # long, mid, thin
    long_, mid, thin = order[0], order[1], order[2]
    rows = [[0.0] * 3 for _ in range(3)]
    rows[0][long_] = -1.0 if flip_x else 1.0
    rows[2][mid] = -1.0 if flip_z else 1.0
    rows[1][thin] = 1.0
    R = Matrix(rows)
    if R.determinant() < 0:
        rows[1][thin] = -1.0
        R = Matrix(rows)
    ctr = (mn + mx) / 2
    s = length_m / size[long_]
    M = Matrix.Scale(s, 4) @ R.to_4x4() @ Matrix.Translation(-ctr)
    for o in objs:
        o.data.transform(M)
        o.data.update()
    bpy.context.view_layer.update()
    return s


def loose_parts(o):
    """Return list of (vertex index set) for each connected component."""
    me = o.data
    par = list(range(len(me.vertices)))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for e in me.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1])
        if a != b:
            par[a] = b
    g = {}
    for i in range(len(me.vertices)):
        g.setdefault(f(i), set()).add(i)
    return list(g.values())
