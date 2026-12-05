"""darken_steel.py <gun dir> <texture.png> [factor]: PBR base-colour textures carry steel as a light grey that a PBR renderer
darkens with reflections. This engine draws the colour as it is, so blued steel comes out pale (the MP40 read as glass against
a grey floor). The unsaturated (grey) part of the texture is multiplied down; coloured parts (wood, bakelite) are left alone,
with a smooth hand-over between. Run once per texture: it is not idempotent (origin.txt records it)."""
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wtable import R
d, f = sys.argv[1], sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 0.62
log = open(R + d + '/origin.txt').read() if os.path.exists(R + d + '/origin.txt') else ''
if 'darken_steel.py: ' + f in log: sys.exit('already done: ' + f)
a = np.asarray(Image.open(R + d + '/' + f).convert('RGB')).astype(float)
sat = a.max(2) - a.min(2); w = np.clip((sat - 18) / 22.0, 0, 1)[:, :, None]          # 0 grey .. 1 coloured
out = a * (k + (1 - k) * w)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(R + d + '/' + f)
open(R + d + '/origin.txt', 'a').write('\ndarken_steel.py: %s x%.2f on its grey (steel) areas\n' % (f, k))
print(d, f, 'grey mean %.0f -> %.0f' % (a[sat < 18].mean(), out[sat < 18].mean()))
