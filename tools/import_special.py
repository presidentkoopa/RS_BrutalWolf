"""import_special.py: the Nebelwerfer and the Leichenfaust from the owner's two Sketchfab models (CC-BY 4.0):
  tools/src_models/launcher_x_vjprojects.glb   "Launcher-X" by Vijaysarathi (vjprojects2020)   -> models/rs_bw/nebelwerfer
  tools/src_models/energy_gun_prototype_c0r3.glb "energy gun prototype (project c0r3)"          -> models/rs_bw/leichenfaust
One body each (they have no moving parts in Brutal Wolfenstein: each shot is followed by an automatic reload).
Gun frame: the gun hand at the origin (Launcher-X: its pistol grip; the energy gun: the front of its thumb-hole stock).
OBJ: x forward, y up, z right, metres. Run with python3 -I."""
import sys, os, io, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbload import load
from PIL import Image
R = HERE + '/../pk3/models/rs_bw/'
def build(src, out, frame, length, origin, credit, darken=1.0, parts=None, copies=None):
    j, ms, imgs = load(HERE + '/src_models/' + src)
    keep = []
    for m in ms:
        sz = m['P'].max(0) - m['P'].min(0)
        if sz[0] > 1.0 and sz[1] < 0.01 and sz[2] < 0.01: continue	# Launcher-X's aiming line
        keep.append(m)
    for m in keep: m['G'] = frame(m['P'])
    allG = np.concatenate([m['G'] for m in keep]); k = length / (allG[:, 0].max() - allG[:, 0].min())
    os.makedirs(R + out, exist_ok=True)
    for f in os.listdir(R + out): os.remove(R + out + '/' + f)
    texnames = {}
    for mi, mt in enumerate(j.get('materials', [])):
        pb = mt.get('pbrMetallicRoughness', {}); name = '%s_m%d.png' % (out, mi)
        if 'baseColorTexture' in pb:
            im = Image.open(io.BytesIO(imgs[j['textures'][pb['baseColorTexture']['index']]['source']])).convert('RGB')
            if max(im.size) > 1024: im = im.resize((1024, 1024))
        else:
            c = pb.get('baseColorFactor', [0.6, 0.6, 0.6, 1]); im = Image.new('RGB', (4, 4), tuple(int(255 * x) for x in c[:3]))
        if darken != 1.0: im = Image.fromarray((np.asarray(im).astype(float) * darken).clip(0, 255).astype(np.uint8))
        im.save(R + out + '/' + name); texnames[mi] = name
    def write(name, mlist):
        L = ['# %s' % credit, 'mtllib %s.mtl' % name]; nv = 0
        for m in mlist:
            G = m['G'] * k - np.array(origin)
            for g in G: L.append('v %.5f %.5f %.5f' % (g[0], g[2], -g[1]))
            UV = m['UV'] if m['UV'] is not None else np.zeros((len(G), 2))
            for t in UV: L.append('vt %.5f %.5f' % (t[0], 1 - t[1]))
            L.append('usemtl %s' % texnames.get(m['mat'], list(texnames.values())[0]))
            for f in m['F']:
                a, b, c = f + 1 + nv
                L.append('f %d/%d %d/%d %d/%d' % (a, a, b, b, c, c))
            nv += len(G)
        open(R + out + '/' + name + '.obj', 'w').write('\n'.join(L) + '\n')
    claimed = set()
    for name, pick in (parts or {}).items():
        sel = [i for i, m in enumerate(keep) if pick(i, m, k, origin)]
        claimed |= set(sel); write(name, [keep[i] for i in sel]); print(' ', name, len(sel), 'pieces')
    for name, pick in (copies or {}).items():		# a copy, not taken from the body (the loose round the hand holds)
        sel = [i for i, m in enumerate(keep) if pick(i, m, k, origin)]; write(name, [keep[i] for i in sel])
    write('body', [m for i, m in enumerate(keep) if i not in claimed])
    open(R + out + '/origin.txt', 'w').write('%s\ntools/import_special.py: %.2f m long, gun hand at the origin\n' % (credit, length))
    allO = np.concatenate([m['G'] for m in keep]) * k - np.array(origin)
    print(out, 'F %.3f..%.3f L %.3f..%.3f U %.3f..%.3f' % (allO[:, 0].min(), allO[:, 0].max(), allO[:, 1].min(), allO[:, 1].max(), allO[:, 2].min(), allO[:, 2].max()))
# Launcher-X: z is up, y left, x toward the muzzle. Six rockets (pieces 0-4, 12) sit in the six tubes' mouths: they are the
# loaded rockets (shown while any is loaded); one of them is also the rocket the off hand holds.
ROCKETS = (0, 1, 2, 3, 4, 12)
build('launcher_x_vjprojects.glb', 'nebelwerfer', lambda P: np.c_[P[:, 0], P[:, 1], P[:, 2]], 1.15, (-0.53, 0.034, -0.03),
      '"Launcher-X" by Vijaysarathi (vjprojects2020), Sketchfab, CC-BY 4.0: Brutal Wolfenstein\'s portable Nebelwerfer',
      parts={'rockets': lambda i, m, k, o: i in ROCKETS}, copies={'round': lambda i, m, k, o: i == 2})
build('energy_gun_prototype_c0r3.glb', 'leichenfaust', lambda P: np.c_[-P[:, 2], -P[:, 0], P[:, 1]], 0.95, (-0.17, 0, -0.01),
      '"energy gun prototype (project c0r3)" by AbyssIktyjjjrthbhvrtggfgvb, Sketchfab, CC-BY 4.0: the Leichenfaust', darken=0.55)
