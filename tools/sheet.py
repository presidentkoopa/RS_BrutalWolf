"""sheet.py <dumpdir> <out.png> [cols] : PPM frames -> labelled contact sheet; deletes the PPMs."""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
fs = sorted(glob.glob(os.path.join(d, '*.ppm')))
ims = []
for f in fs:
    im = Image.open(f).convert('RGB'); ImageDraw.Draw(im).text((4, 4), os.path.basename(f), fill=(255, 255, 0)); ims.append(im); os.remove(f)
w, h = ims[0].size
s = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)))
for i, im in enumerate(ims): s.paste(im, ((i % cols) * w, (i // cols) * h))
s.save(out); print(out, len(ims))
