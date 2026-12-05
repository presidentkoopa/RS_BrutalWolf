"""check_holds.py <out.png> [dir...]: every held part in its off-hand hold (side / top / behind). Needs the hand mesh in pk3/models/rs_hands."""
import sys, os, numpy as np
from PIL import Image
import handview as H
from wtable import W, R, PK3, HOLD
HM = PK3 + 'models/rs_hands/fbx_oh_hold_R.md3'
if not os.path.exists(HM): HM = os.environ.get('RSQ_HOLD_MD3', HM)
ds = sys.argv[2:] or [d for d in W if d in HOLD]
tiles = []
for d in ds:
    part = W[d][2].get('B') or W[d][2].get('E')
    hv, hf = H.md3_flu(HM, ord(HOLD[d]) - 65); mv, mf = H.obj_flu(R + d + '/' + part + '_h.obj')
    box = 16 if (mv.max(0) - mv.min(0)).max() < 30 else 36
    p = '/tmp/_hold_%s.png' % d; H.sheet([(hv, hf, (225, 160, 120)), (mv, mf, (150, 150, 165))], p, '%s: %s in hold %s' % (d, part, HOLD[d]), box=box, px=224 / box / 2, centre=(0, 3, 0)); tiles.append(Image.open(p))
cols = 2; w, h = tiles[0].size; rows = (len(tiles) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), (0, 0, 0))
for i, t in enumerate(tiles): S.paste(t, ((i % cols) * w, (i // cols) * h))
S.save(sys.argv[1]); print(sys.argv[1], S.size)
