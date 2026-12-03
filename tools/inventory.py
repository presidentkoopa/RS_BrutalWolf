"""Inventory a weapon's separable parts after normalization.
python3 -I inventory.py <model> <texdir> <length_m or 0> <out.json>
"""
import sys, json
sys.path.insert(0, "/home/claude/tools")
import bpy
import rs_io

src, texdir, length, out = sys.argv[-4], sys.argv[-3], float(sys.argv[-2]), sys.argv[-1]
rs_io.reset()
rs_io.import_any(src)
rs_io.strip_junk()
imgs, fixed = rs_io.relink_textures(texdir)
objs = rs_io.meshes()
mn, mx = rs_io.world_bounds(objs)
native_len = max(mx - mn)
s = rs_io.normalize(length if length > 0 else native_len)
rep = {"src": src, "native_len": round(native_len, 4), "scale": round(s, 5), "textures_relinked": fixed, "objects": []}
for o in rs_io.meshes():
    me = o.data
    vs = [v.co for v in me.vertices]
    omn = [round(min(v[i] for v in vs), 4) for i in range(3)]
    omx = [round(max(v[i] for v in vs), 4) for i in range(3)]
    entry = {"name": o.name, "verts": len(vs), "tris": sum(len(p.vertices) - 2 for p in me.polygons),
             "mats": [m.name for m in me.materials if m], "min": omn, "max": omx}
    parts = rs_io.loose_parts(o)
    entry["loose_parts"] = len(parts)
    if len(rs_io.meshes()) <= 3 and len(parts) > 1:
        lp = []
        for comp in sorted(parts, key=len, reverse=True)[:60]:
            pts = [me.vertices[i].co for i in comp]
            lp.append({"n": len(comp), "min": [round(min(p[i] for p in pts), 4) for i in range(3)],
                       "max": [round(max(p[i] for p in pts), 4) for i in range(3)]})
        entry["parts"] = lp
    rep["objects"].append(entry)
json.dump(rep, open(out, "w"), indent=1)
print("INV", out, "objs", len(rep["objects"]), "native_len", rep["native_len"], "relinked", fixed)
