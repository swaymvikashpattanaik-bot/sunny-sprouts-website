#!/usr/bin/env python3
"""Render every site image into ../assets/img/art/.   Run:  python3 _art/scenes.py

Each scene is a top-down 'flat-lay' arrangement of loose parts, and each arrangement is a
visual metaphor for the page it sits on. Needs numpy, scipy and Pillow (not needed to build the site).
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img", "art")
os.makedirs(OUT, exist_ok=True)

SAGE, IVORY, SUN, TERRA, FOREST = (0.64, 0.72, 0.60), (0.95, 0.93, 0.87), (0.92, 0.76, 0.39), (0.78, 0.53, 0.43), (0.17, 0.32, 0.27)
BEECH = (0.86, 0.74, 0.57)
SEED = [100]
def s():
    SEED[0] += 17; return SEED[0]

def save(img, name, q=80, widths=None):
    img = img.convert("RGB")
    img.save(os.path.join(OUT, name + ".webp"), "WEBP", quality=q, method=6)
    for w in widths or []:
        h = round(img.height * w / img.width)
        img.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, f"{name}-{w}.webp"), "WEBP", quality=q, method=6)
    print("  ", name, img.size)

def canvas(w, h, seed=1, base=(0.925, 0.90, 0.85)):
    return to_img(linen(w, h, seed, base)).convert("RGBA")

def put(c, obj, x, y): place(c, sprite(obj), x, y)

def stones_on_circle(c, cx, cy, R, n, gap_deg=None, sizes=(70, 95), cols=("grey", "sand", "warm", "slate", "dark", "white"), start=0):
    r = rng(s()); angs = []
    span = 360 - (gap_deg or 0)
    for i in range(n):
        a = math.radians(start + (gap_deg or 0) / 2 + span * (i + .5) / n)
        angs.append(a)
        sz = r.uniform(*sizes)
        put(c, stone(sz, s(), cols[i % len(cols)], r.uniform(1.0, 1.35), r.uniform(0, 180)),
            cx + R * math.cos(a) + r.uniform(-4, 4), cy + R * math.sin(a) + r.uniform(-4, 4))

def scatter_rand(c, items, box, seed, avoid=None):
    r = rng(seed); x0, y0, x1, y1 = box
    for obj in items:
        for _ in range(60):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if avoid is None or not avoid(x, y): break
        put(c, obj, x, y)

# ------------------------------------------------------------------------------------------
def sunrise_assembly():
    """Home: the Sunrise Seal built from wooden loose parts. Exported as separate sprites."""
    W, H = 1600, 960
    c = canvas(W, H, 3)
    # static scatter around the edges (baked into the background)
    put(c, wood_slice(330, s(), 20), 120, 150)
    put(c, stone(120, s(), "dark", 1.2, 30), 300, 90)
    put(c, felt_ball(78, s(), TERRA), 330, 230)
    put(c, wood_ring(190, s(), 10), 170, 760)
    put(c, felt_ball(70, s(), SAGE), 330, 860)
    put(c, stone(90, s(), "sand", 1.3, -20), 70, 520)
    put(c, stone(140, s(), "grey", 1.15, 70), 1470, 160)
    put(c, felt_ball(80, s(), SUN), 1310, 90)
    put(c, wood_ring(160, s(), 40, paint=SAGE), 1480, 760)
    put(c, stone(100, s(), "terra", 1.1, 10), 1300, 880)
    put(c, felt_ball(66, s(), FOREST), 1560, 470)
    save(c, "sunrise-bg", q=78, widths=[800])

    P = (800, 700)               # horizon centre
    parts = []
    def sp(name, obj, cx, cy, z):
        im, pad = sprite(obj)
        im.save(os.path.join(OUT, f"sunrise-{name}.webp"), "WEBP", quality=82, method=6)
        parts.append({"src": f"/assets/img/art/sunrise-{name}.webp", "x": cx / W * 100, "y": cy / H * 100,
                      "w": im.width / W * 100, "z": z})
    L = 380
    cols = [SAGE, BEECH, FOREST, BEECH, SAGE]
    for i, a in enumerate([-72, -36, 0, 36, 72]):
        ra = math.radians(a)
        cx, cy = P[0] + (L * 0.47 + 14) * math.sin(ra), P[1] - (L * 0.47 + 14) * math.cos(ra)
        obj = painted_shape(leaf_mask(0.40), L, s(), cols[i], angle=a, thick=0.05, grain_dir=a)
        sp(f"leaf{i+1}", obj, cx, cy, 2)
    D = 470
    sp("sun", painted_shape(halfdisc_mask, D, s(), SUN, thick=0.045, bevel=0.035, grain_dir=90), P[0], P[1] - D * 0.25 + 2, 3)
    # horizon: a line of small pebbles
    r = rng(s()); xs = np.linspace(P[0] - 470, P[0] + 470, 13)
    for i, x in enumerate(xs):
        sz = r.uniform(44, 58) if abs(x - P[0]) > 60 else 50
        sp(f"peb{i+1}", stone(sz, s(), ["grey", "slate", "warm", "dark", "sand"][i % 5], r.uniform(1.1, 1.5), r.uniform(-15, 15) + 90),
           x, P[1] + 40 + r.uniform(-3, 3), 1)
    json.dump({"w": W, "h": H, "parts": parts}, open(os.path.join(OUT, "sunrise.json"), "w"), indent=1)
    # also a flattened still for social sharing / no-JS
    for p in parts:
        pass

def pillar_social():
    W, H = 900, 640; c = canvas(W, H, 11)
    stones_on_circle(c, 430, 330, 190, 9, gap_deg=50, start=-25)
    put(c, felt_ball(84, s(), TERRA), 690, 300)
    put(c, felt_ball(76, s(), SAGE), 400, 300); put(c, felt_ball(74, s(), SUN), 470, 380)
    save(c, "pillar-social")

def pillar_emotional():
    W, H = 900, 640; c = canvas(W, H, 12)
    put(c, wood_slice(470, s(), 15), 450, 320)
    put(c, stone(230, s(), "slate", 1.25, 25), 420, 300)
    put(c, felt_ball(88, s(), TERRA), 560, 410)
    save(c, "pillar-emotional")

def pillar_communication():
    W, H = 900, 640; c = canvas(W, H, 13)
    cx, cy = 450, 320
    put(c, wood_ring(560, s(), 0, thick=0.07), cx, cy)
    put(c, wood_ring(380, s(), 30, thick=0.10, paint=SAGE), cx, cy)
    put(c, wood_ring(220, s(), 60, thick=0.16), cx, cy)
    put(c, felt_ball(86, s(), SUN), cx, cy)
    put(c, stone(70, s(), "dark", 1.2, 20), 90, 560); put(c, stone(56, s(), "sand", 1.3, 80), 820, 90)
    save(c, "pillar-communication")

def pillar_independence():
    W, H = 900, 640; c = canvas(W, H, 14)
    r = rng(s())
    pts = [(120, 540, 50), (215, 480, 62), (315, 425, 76), (420, 365, 92), (535, 300, 110), (660, 225, 130)]
    for i, (x, y, sz) in enumerate(pts):
        put(c, stone(sz, s(), ["sand", "warm", "grey", "slate", "warm", "grey"][i], r.uniform(1.05, 1.3), r.uniform(0, 180)), x, y)
    put(c, felt_ball(90, s(), SUN), 790, 150)
    save(c, "pillar-independence")

def pillar_play():
    W, H = 900, 640; c = canvas(W, H, 15)
    put(c, wood_slice(240, s(), 40), 200, 190)
    put(c, felt_ball(80, s(), TERRA), 200, 190)
    put(c, wood_ring(200, s(), 20, paint=SUN), 660, 160)
    put(c, painted_shape(leaf_mask(0.40), 230, s(), SAGE, angle=-40, thick=0.05), 470, 360)
    put(c, wood_ring(150, s(), 0), 720, 450)
    put(c, felt_ball(72, s(), FOREST), 720, 450)
    put(c, felt_ball(70, s(), SAGE), 330, 520)
    put(c, felt_ball(66, s(), SUN), 560, 560)
    put(c, stone(90, s(), "terra", 1.2, 30), 130, 470)
    put(c, stone(70, s(), "grey", 1.3, 80), 470, 120)
    put(c, painted_shape(halfdisc_mask, 160, s(), TERRA, angle=25, thick=0.05, bevel=0.04), 850, 600)
    save(c, "pillar-play")

def lp_social():
    W, H = 1000, 1150; c = canvas(W, H, 21)
    put(c, wood_slice(280, s(), 10), 870, 120); put(c, stone(80, s(), "dark", 1.2, 10), 120, 1060)
    stones_on_circle(c, 470, 560, 270, 12, gap_deg=40, sizes=(80, 104), start=-20)
    put(c, felt_ball(92, s(), SAGE), 420, 520); put(c, felt_ball(88, s(), SUN), 520, 610)
    put(c, felt_ball(84, s(), FOREST), 400, 660)
    put(c, felt_ball(96, s(), TERRA), 830, 470)
    put(c, wood_ring(170, s(), 30), 160, 170)
    save(c, "lp-social", widths=[600])

def lp_emotional():
    W, H = 1000, 1150; c = canvas(W, H, 22)
    cx, cy = 500, 570
    r = rng(s())
    for R, n, sz in [(300, 26, (34, 44)), (395, 34, (30, 40))]:
        for i in range(n):
            a = 2 * math.pi * i / n + r.uniform(-.03, .03)
            put(c, stone(r.uniform(*sz), s(), ["white", "sand", "grey", "warm"][i % 4], r.uniform(1.1, 1.5), math.degrees(a)),
                cx + R * math.cos(a), cy + R * math.sin(a))
    put(c, stone(300, s(), "slate", 1.18, 20), cx - 30, cy - 20)
    put(c, felt_ball(100, s(), TERRA), cx + 120, cy + 100)
    save(c, "lp-emotional", widths=[600])

def lp_attachment():
    W, H = 1000, 1150; c = canvas(W, H, 23)
    bx, by = 500, 820
    put(c, wood_ring(380, s(), 15, thick=0.13), bx, by)
    put(c, felt_ball(96, s(), SUN), bx + 8, by - 4)
    # a loop that leaves the secure base, explores, and comes back (circle of security)
    r = rng(s()); ox, oy = bx + 10, by - 215
    pts = [(ox + 250 * math.sin(2 * math.pi * t), oy - 520 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 26)]
    for i, (x, y) in enumerate(pts[2:-2]):
        put(c, stone(r.uniform(34, 46), s(), ["grey", "sand", "warm", "white"][i % 4], r.uniform(1.1, 1.5), r.uniform(0, 180)), x, y)
    put(c, felt_ball(70, s(), SAGE), ox, oy - 520)
    put(c, wood_slice(240, s(), 50), 860, 1030); put(c, stone(100, s(), "dark", 1.2, 70), 120, 120)
    save(c, "lp-attachment", widths=[600])

def article_coreg():
    W, H = 1400, 800; c = canvas(W, H, 31)
    put(c, wood_slice(560, s(), 30), 700, 410)
    put(c, stone(260, s(), "grey", 1.2, 15), 650, 380)
    put(c, stone(120, s(), "terra", 1.15, 60), 800, 500)
    put(c, felt_ball(76, s(), SAGE), 230, 220); put(c, wood_ring(170, s(), 10), 1180, 610)
    save(c, "article-coregulation", widths=[700])

def story_path():
    W, H = 1600, 640; c = canvas(W, H, 41)
    put(c, wood_slice(340, s(), 10), 230, 320)
    put(c, painted_shape(leaf_mask(0.40), 210, s(), SAGE, angle=-20, thick=0.05), 230, 300)
    put(c, wood_slice(340, s(), 70, tone=0.95), 1370, 320)
    put(c, felt_ball(90, s(), SUN), 1340, 300); put(c, felt_ball(80, s(), TERRA), 1410, 370)
    r = rng(s())
    for i, x in enumerate(np.linspace(440, 1160, 14)):
        y = 320 - 90 * math.sin((x - 440) / 720 * math.pi) + r.uniform(-6, 6)
        put(c, stone(r.uniform(44, 60), s(), ["grey", "sand", "warm", "slate"][i % 4], r.uniform(1.1, 1.4), r.uniform(0, 180)), x, y)
    save(c, "about-path", widths=[800])

def consult_stages():
    W, H = 1600, 560; c = canvas(W, H, 51)
    xs = [190, 495, 800, 1105, 1410]
    for i, x in enumerate(xs):
        y = 300 - 30 * math.sin(i / 4 * math.pi)
        put(c, wood_slice(250, s(), i * 40), x, y)
    put(c, stone(80, s(), "grey", 1.2, 20), xs[0], 290)
    put(c, stone(70, s(), "sand", 1.2, 50), xs[1] - 30, 280); put(c, stone(64, s(), "slate", 1.2, 10), xs[1] + 35, 300)
    put(c, wood_ring(140, s(), 0), xs[2], 270)
    put(c, wood_ring(140, s(), 30, paint=SAGE), xs[3], 278); put(c, felt_ball(60, s(), TERRA), xs[3], 278)
    put(c, painted_shape(halfdisc_mask, 170, s(), SUN, thick=0.05, bevel=0.04), xs[4], 320)
    save(c, "consultancy-stages", widths=[800])

def philosophy_three():
    W, H = 900, 560
    c = canvas(W, H, 61)
    pos = [(380, 240), (480, 250), (430, 330), (530, 320), (340, 330)]
    for (x, y), col in zip(pos, [TERRA, SAGE, SUN, FOREST, SAGE]):
        put(c, felt_ball(92, s(), col), x, y)
    save(c, "philosophy-belonging")
    c = canvas(W, H, 62)
    put(c, wood_slice(330, s(), 0), 450, 280); put(c, stone(150, s(), "slate", 1.15, 20), 440, 270)
    save(c, "philosophy-being")
    c = canvas(W, H, 63)
    for i, (x, sz) in enumerate([(200, 120), (380, 180), (600, 250)]):
        put(c, painted_shape(leaf_mask(0.40), sz, s(), SAGE if i != 1 else BEECH, angle=-12, thick=0.05), x, 300 - i * 10)
    save(c, "philosophy-becoming")

def dapple():
    """Soft shadow of leaves, used as an animated multiply overlay (RGBA)."""
    W, H = 1400, 1000; r = rng(7)
    m = np.zeros((H, W), np.float32)
    im = Image.new("L", (W, H), 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for b in range(7):                              # branches
        x, y = r.uniform(-100, W), r.uniform(-100, H * .7)
        ang = r.uniform(0.2, 1.2)
        for k in range(26):
            x += math.cos(ang) * 38; y += math.sin(ang) * 38; ang += r.uniform(-.25, .25)
            for side in (-1, 1):
                if r.random() < .8:
                    lx = x + side * r.uniform(20, 60); ly = y + r.uniform(-30, 30)
                    rw, rh = r.uniform(18, 34), r.uniform(42, 70)
                    leaf = Image.new("L", (int(rh * 2.4), int(rh * 2.4)), 0)
                    ImageDraw.Draw(leaf).ellipse([leaf.width / 2 - rw, leaf.height / 2 - rh, leaf.width / 2 + rw, leaf.height / 2 + rh], fill=255)
                    leaf = leaf.rotate(r.uniform(0, 180))
                    im.paste(255, (int(lx - leaf.width / 2), int(ly - leaf.height / 2)), leaf)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
    a = np.clip(a * 1.1, 0, 1) * 0.55
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 52, 62, 44
    rgba[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, "dapple.webp"), "WEBP", quality=70, method=6)
    print("   dapple")

if __name__ == "__main__":
    only = sys.argv[1:]
    for fn in [sunrise_assembly, pillar_social, pillar_emotional, pillar_communication, pillar_independence, pillar_play,
               lp_social, lp_emotional, lp_attachment, article_coreg, story_path, consult_stages, philosophy_three, dapple]:
        if not only or fn.__name__ in only:
            fn()
