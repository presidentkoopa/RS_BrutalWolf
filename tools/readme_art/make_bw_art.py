#!/usr/bin/env python3
# make_bw_art.py: the README's art for RS Brutal Wolf VR, drawn here (nothing from Brutal Wolfenstein's pk3).
#   python3 tools/readme_art/make_bw_art.py            (from the repo root)
# Writes docs/img/:
#   title.gif          the title in the REMA lettering (arcade.py, the series' README kit)
#   h2_*.gif           the section headings
#   divider.png        the rule between sections
#   arsenal.png        the roster card: every gun and blade, a side view drawn from the pack's own meshes
#                      (pk3/models/rs_bw, by gunshots.py), framed by how it loads
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arcade as A
import gunshots as G

ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT, 'docs', 'img')
GOLD, PURPLE, TEAL, RED = (255, 196, 70), (190, 120, 255), (60, 200, 210), (235, 70, 60)
BG, PANEL, EDGE = (16, 14, 12), (30, 26, 22), (110, 80, 40)
# weapons.zs Tags, in slot order. Gold: the 23 that reload by hand (tools/rig/allguns.py on test27).
HAND = [('colt1911', 'Colt M1911'), ('waltherp38', 'Walther P38'), ('lugerp08', 'Luger P08'), ('revolver357', '.357 Revolver'),
        ('mp40', 'MP40'), ('thompsonm1a1', 'Thompson M1A1'), ('ppsh41', 'PPSh-41'), ('stg44', 'StG 44'), ('fg42', 'FG 42'),
        ('bar', 'BAR'), ('trenchgun', 'Trench Gun'), ('auto5', 'Browning Auto-5'), ('m30', 'M30 Drilling'), ('aa12', 'AA-12'),
        ('g43', 'Gewehr 43'), ('m1garand', 'M1 Garand'), ('kar98k', 'Karabiner 98k'), ('mg42', 'MG 42'),
        ('panzerfaust', 'Panzerfaust'), ('panzerschreck', 'Panzerschreck'), ('nebelwerfer', 'Nebelwerfer'),
        ('teslagewehr', 'Tesla Gewehr'), ('leichenfaust', 'Leichenfaust 1944')]
SPECIAL = [('lugerp08gold', 'Golden Luger'), ('mp40blue', 'Blue MP40')]
NORELOAD = [('gatling', 'Gatling Gun'), ('flammenwerfer', 'Flammenwerfer')]
BLADES = [('knife', 'Knife'), ('axe', 'Axe'), ('spearofdestiny', 'Spear of Destiny')]

def arsenal():
    TW, TH, COLS, GAP, M, LAB = 250, 120, 6, 12, 26, 22
    order = [(d, n, GOLD) for d, n in HAND] + [(d, n, PURPLE) for d, n in SPECIAL] + \
            [(d, n, TEAL) for d, n in NORELOAD] + [(d, n, RED) for d, n in BLADES]
    rows = (len(order) + COLS - 1) // COLS
    head = A.rema_text('THE ARSENAL', 'amber', cell=3)
    W = 2 * M + COLS * TW + (COLS - 1) * GAP; top = M + head.height + 16
    H = top + rows * (TH + LAB + GAP) + 58
    im = Image.new('RGBA', (W, H), BG + (255,)); A.frame_box(im, (0, 0, W - 1, H - 1), EDGE, w=3)
    im.alpha_composite(head, ((W - head.width) // 2, M))
    for k, (d, name, col) in enumerate(order):
        c, r = k % COLS, k // COLS; x, y = M + c * (TW + GAP), top + r * (TH + LAB + GAP)
        A.frame_box(im, (x - 3, y - 3, x + TW + 2, y + TH + 2), col, w=3, fill=PANEL)
        im.alpha_composite(G.shot(d, TW, TH), (x, y))
        A.small(im, (x + TW // 2, y + TH + 11), name, A.mix(col, (255, 255, 255), 0.35), cell=2, anchor='m', shadow=(0, 0, 0))
    ky = H - 44; x = M
    for col, txt in ((GOLD, '23 reload by hand'), (PURPLE, 'specials'), (TEAL, 'no reload'), (RED, 'blades')):
        A.frame_box(im, (x, ky, x + 14, ky + 14), col, w=3); x += 22
        x += A.small(im, (x, ky + 8), txt, (230, 220, 200), cell=2) + 26
    A.small(im, (W - M, ky + 8), "drawn from the pack's own meshes", (150, 140, 130), cell=2, anchor='r')
    im.convert('RGB').save(os.path.join(OUT, 'arsenal.png'), optimize=True)

HEADS = {'install': 'INSTALL', 'the-guns': 'THE GUNS', 'reloading': 'RELOADING', 'two-guns': 'TWO GUNS',
         'shooting': 'SHOOTING', 'hands-on': 'DOORS & BLADES', 'series': 'THE SERIES', 'options': 'OPTIONS',
         'under-the-hood': 'UNDER THE HOOD', 'not-yet': 'NOT YET', 'credits': 'CREDITS'}

def headings():
    for name, text in HEADS.items():
        A.save_gif(A.rema_frames(text, 'lime', cell=3), A.DURS, os.path.join(OUT, 'h2_%s.gif' % name))
    A.save_gif(A.rema_frames('BRUTAL WOLF VR', 'amber', cell=4, stretch=False), A.DURS, os.path.join(OUT, 'title.gif'))

def divider():
    W = 900; im = Image.new('RGBA', (W, 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in range(W):
        t = 1 - abs(x - W / 2) / (W / 2); d.line((x, 4, x, 5), fill=A.mix((40, 30, 20), (255, 170, 60), t) + (int(255 * t),))
    im.save(os.path.join(OUT, 'divider.png'), optimize=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); headings(); divider(); arsenal()
    for f in sorted(os.listdir(OUT)): print(f, Image.open(os.path.join(OUT, f)).size, os.path.getsize(os.path.join(OUT, f)))
