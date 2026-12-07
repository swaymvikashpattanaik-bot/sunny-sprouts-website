"""Procedural 'loose parts' renderer for Sunny Sprouts.

Every image on the site is rendered from code here: top-down 'flat-lay' photographs of
natural materials (river stones, wood slices, wooden rings, painted wooden shapes, felt balls)
on linen, lit by soft daylight from the top left. No stock photos, nothing copyrighted.

Objects are height fields shaded with a simple physically-inspired model, supersampled 2x.
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

SS = 2                                   # supersampling factor
L = np.array([-0.52, -0.58, 0.63]); L /= np.linalg.norm(L)   # light from top-left
HV = L + np.array([0, 0, 1.0]); HV /= np.linalg.norm(HV)
SHADOW_DIR = np.array([0.62, 0.78])      # cast shadows fall to the bottom-right

def rng(seed): return np.random.default_rng(seed)

def fbm(h, w, seed, scales=(64, 24, 9, 3), weights=(1, .55, .3, .15)):
    """Smooth multi-octave value noise in [0,1]."""
    r = rng(seed); out = np.zeros((h, w))
    for s, wt in zip(scales, weights):
        gh, gw = max(2, int(h / s) + 2), max(2, int(w / s) + 2)
        g = r.random((gh, gw)).astype(np.float32)
        im = Image.fromarray(g).resize((w, h), Image.BICUBIC)
        out += wt * np.asarray(im)
    out -= out.min(); out /= max(out.max(), 1e-6)
    return out

def stretched_noise(h, w, seed, sx, sy):
    r = rng(seed)
    g = r.random((max(2, int(h / sy) + 2), max(2, int(w / sx) + 2))).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))

def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    c = (n - 1) / 2
    return (x - c) / (n / 2), (y - c) / (n / 2)     # -1..1

def rot(x, y, deg):
    a = np.radians(deg); ca, sa = np.cos(a), np.sin(a)
    return x * ca + y * sa, -x * sa + y * ca

def shade(hgt, alb, mask, spec=0.06, shin=18, amb=0.42, scale=1.0, normal_noise=None, rim=0.0):
    gy, gx = np.gradient(hgt * scale)
    nx, ny, nz = -gx, -gy, np.ones_like(hgt)
    if normal_noise is not None:
        nx = nx + normal_noise[0]; ny = ny + normal_noise[1]
    n = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / n, ny / n, nz / n
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sky = 0.5 + 0.5 * nz
    lum = amb * sky + (1 - amb) * diff
    s = np.clip(nx * HV[0] + ny * HV[1] + nz * HV[2], 0, 1) ** shin * spec
    col = alb * lum[..., None] * np.array([1.02, 1.0, 0.96]) + s[..., None] * np.array([1.0, 0.98, 0.93])
    if rim: col = col + rim * (1 - nz)[..., None] ** 2 * alb
    return np.clip(col, 0, 1)

# ------------------------------------------------------------------------------------------
# objects: each returns (rgb[n,n,3] 0..1, alpha[n,n], height_px) at supersampled size
# ------------------------------------------------------------------------------------------
STONE_COLS = {
    "grey": (0.60, 0.585, 0.56), "dark": (0.33, 0.335, 0.33), "sand": (0.77, 0.71, 0.62),
    "slate": (0.43, 0.48, 0.45), "terra": (0.69, 0.48, 0.38), "white": (0.86, 0.84, 0.80),
    "warm": (0.66, 0.58, 0.50),
}

def stone(size, seed, color="grey", elong=1.0, angle=0, flat=1.0):
    n = int(size * SS * 1.04); x, y = grid(n); x, y = rot(x, y, angle)
    r0 = rng(seed)
    th = np.arctan2(y, x)
    wob = 1 + 0.05 * np.sin(2 * th + r0.uniform(0, 6)) + 0.03 * np.sin(3 * th + r0.uniform(0, 6)) + 0.015 * np.sin(5 * th + r0.uniform(0, 6))
    a, b = 0.86, 0.86 / elong
    rr = np.sqrt((x / a) ** 2 + (y / b) ** 2) / wob
    inside = np.clip(1 - rr ** 2.2, 0, 1)
    hgt = (inside ** 0.55) * n * 0.24 * flat * (1 / elong) ** 0.3
    bump = fbm(n, n, seed + 7, scales=(n / 3, n / 8), weights=(1, .4)) - .5
    hgt = hgt + bump * n * 0.010 * inside
    alpha = np.clip((1 - rr) * n * 0.22, 0, 1)
    base = np.array(STONE_COLS[color]) * r0.uniform(0.94, 1.06)
    v = fbm(n, n, seed + 3, scales=(n / 2.5, n / 7, n / 20)) - .5
    alb = base[None, None, :] * (1 + 0.16 * v)[..., None]
    sp = r0.random((n, n))
    alb[sp > 0.988] *= 1.18; alb[sp < 0.010] *= 0.75
    speck = fbm(n, n, seed + 9, scales=(3, 1.5), weights=(1, .6)) - .5
    alb = alb * (1 + 0.09 * speck)[..., None]
    if r0.random() < 0.3:                                   # one quartz vein across the stone
        ang = r0.uniform(0, np.pi); off = r0.uniform(-.3, .3)
        wv = fbm(n, n, seed + 11, scales=(n / 3,), weights=(1,)) - .5
        dline = np.abs(x * np.cos(ang) + y * np.sin(ang) - off + 0.12 * wv)
        band = np.clip(1 - dline / 0.022, 0, 1) ** 1.5 * 0.75
        alb = alb * (1 - band[..., None]) + np.array([0.90, 0.88, 0.84]) * band[..., None]
    rgb = shade(hgt, np.clip(alb, 0, 1), alpha, spec=0.10, shin=16, amb=0.36)
    return rgb, alpha, float(hgt.max() / SS)

def wood_slice(size, seed, angle=0, tone=1.0):
    n = int(size * SS * 1.04); x, y = grid(n); x, y = rot(x, y, angle)
    r0 = rng(seed)
    th = np.arctan2(y, x)
    wob = 1 + 0.03 * np.sin(2 * th + r0.uniform(0, 6)) + 0.02 * np.sin(5 * th + r0.uniform(0, 6))
    rr = np.sqrt((x / 0.95) ** 2 + (y / 0.90) ** 2) / wob
    alpha = np.clip((1 - rr) * n * 0.25, 0, 1)
    top = np.clip((1 - rr) / 0.03, 0, 1)
    hgt = (0.5 + 0.5 * top) * n * 0.05 * (rr < 1)
    cx, cy = r0.uniform(-.12, .12), r0.uniform(-.12, .12)
    warp = fbm(n, n, seed + 5, scales=(n / 4, n / 10), weights=(1, .5)) - .5
    rc = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) + 0.035 * warp
    # growth rings: uneven spacing via a monotone remap of the radius
    k = np.linspace(0, 1.4, 400); jitter = np.cumsum(0.6 + r0.random(400)); jitter = jitter / jitter[-1] * 1.4
    rph = np.interp(rc, k, jitter) * r0.uniform(9, 12)
    frac = rph - np.floor(rph)
    late = np.clip((frac - 0.78) / 0.12, 0, 1) * np.clip((1 - frac) / 0.06, 0, 1)
    strength = 0.10 + 0.14 * fbm(n, n, seed + 12, scales=(n / 2,), weights=(1,))
    base = np.array([0.84, 0.70, 0.52]) * tone
    alb = base * (1 - strength * late)[..., None] * (1 - 0.05 * (1 - rc))[..., None]
    grainn = fbm(n, n, seed + 6, scales=(4, 2), weights=(1, .5)) - .5
    alb = alb * (1 + 0.08 * grainn)[..., None]
    sap = np.clip((rr - 0.80) / 0.06, 0, 1)                  # lighter sapwood
    alb = alb * (1 + 0.10 * sap)[..., None]
    bark = rr > 0.90 + 0.015 * (fbm(n, n, seed + 8, scales=(n / 30, 4)) - .5)
    bk = fbm(n, n, seed + 4, scales=(6, 2.5), weights=(1, .7))
    alb[bark] = (np.array([0.30, 0.21, 0.14]) * (0.7 + 0.6 * bk[bark])[:, None])
    hgt = hgt - bark * n * 0.004 * bk
    rgb = shade(hgt, np.clip(alb, 0, 1), alpha, spec=0.05, shin=12, amb=0.45)
    return rgb, alpha, float(n * 0.05 / SS)

def wood_ring(size, seed, angle=0, thick=0.22, tone=1.0, paint=None):
    n = int(size * SS * 1.04); x, y = grid(n); x, y = rot(x, y, angle)
    r0 = rng(seed)
    d = np.sqrt(x * x + y * y); Rc = 0.95 - thick; t = thick
    q = np.clip(t * t - (d - Rc) ** 2, 0, None)
    hgt = np.sqrt(q) * n * 0.5 * 0.85
    edge = t - np.abs(d - Rc)
    alpha = np.clip(edge * n * 0.5, 0, 1)
    warp = fbm(n, n, seed + 2, scales=(n / 3, n / 9), weights=(1, .4)) - .5
    gx = x * 9 + 1.6 * warp + 0.3 * y
    grain = 0.5 + 0.5 * np.sin(gx * 2 * np.pi * 1.3); grain = grain ** 4
    if paint is None:
        base = np.array([0.86, 0.73, 0.55]) * tone
        alb = base * (1 - 0.14 * grain)[..., None]
        sp, sh = 0.22, 40
    else:
        base = np.array(paint)
        alb = base * (1 - 0.05 * grain)[..., None]
        sp, sh = 0.16, 30
    alb = alb * (1 + 0.06 * (fbm(n, n, seed + 3, scales=(3, 1.5)) - .5))[..., None]
    rgb = shade(hgt, np.clip(alb, 0, 1), alpha, spec=sp, shin=sh, amb=0.42)
    return rgb, alpha, float(hgt.max() / SS)

def painted_shape(mask_fn, size, seed, color, angle=0, thick=0.07, bevel=0.06, grain_dir=0):
    """Flat wooden cut-out with a rounded edge, painted, grain showing through."""
    n = int(size * SS * 1.04); x, y = grid(n); x, y = rot(x, y, angle)
    m = mask_fn(x, y).astype(np.float64)
    dist = ndi.distance_transform_edt(m > 0.5) / n
    prof = np.clip(dist / bevel, 0, 1)
    hgt = np.sqrt(1 - (1 - prof) ** 2) * n * thick
    hgt = ndi.gaussian_filter(hgt, n * 0.003)
    alpha = np.clip(ndi.gaussian_filter(m, 0.7 * SS), 0, 1)
    gx, gy = rot(x, y, grain_dir)
    warp = fbm(n, n, seed + 2, scales=(n / 3, n / 9), weights=(1, .4)) - .5
    grain = (0.5 + 0.5 * np.sin((gy * 12 + 1.4 * warp) * 2 * np.pi)) ** 5
    base = np.array(color)
    alb = base * (1 - 0.07 * grain)[..., None]
    brush = stretched_noise(n, n, seed + 4, 18, 2.0) - .5
    alb = alb * (1 + 0.05 * brush)[..., None]
    # paint thinner on the rounded edge: a touch of wood shows
    wood = np.array([0.80, 0.66, 0.48])
    wear = np.clip((0.35 - prof) / 0.35, 0, 1) * 0.35
    alb = alb * (1 - wear[..., None]) + wood * wear[..., None]
    rgb = shade(hgt, np.clip(alb, 0, 1), alpha, spec=0.12, shin=26, amb=0.44)
    return rgb, alpha, float(hgt.max() / SS)

def felt_ball(size, seed, color):
    n = int(size * SS * 1.25); x, y = grid(n); x, y = x * 1.25, y * 1.25
    r0 = rng(seed)
    d = np.sqrt(x * x + y * y)
    fuzz = fbm(n, n, seed + 1, scales=(5, 2, 1), weights=(1, .7, .5)) - .5
    edge = 1 - d + 0.035 * fuzz
    hgt = np.sqrt(np.clip(1 - d * d, 0, 1)) * n * 0.4
    alpha = np.clip(edge * n * 0.08, 0, 1)
    halo = np.clip(1 - (d - 1) / 0.06, 0, 1) * (d > 1) * (r0.random((n, n)) ** 6) * 0.8
    alpha = np.maximum(alpha, halo * (fuzz + .5))
    fib = np.stack([fbm(n, n, seed + 4, scales=(3, 1.2), weights=(1, .8)) - .5, fbm(n, n, seed + 5, scales=(3, 1.2), weights=(1, .8)) - .5])
    base = np.array(color)
    alb = base * (1 + 0.16 * (fbm(n, n, seed + 6, scales=(2.2, 1)) - .5))[..., None]
    rgb = shade(hgt, np.clip(alb, 0, 1), alpha, spec=0.0, amb=0.5, normal_noise=fib * 1.6, rim=0.22)
    return rgb, alpha, float(n * 0.4 / SS * 0.8)

def leaf_mask(w=0.42):
    def f(x, y):
        # pointed leaf along y axis, tip at top
        t = (1 - y) / 2                          # 0 at bottom, 1 at top
        half = w * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.85 * (1 - 0.25 * t)
        return (np.abs(x) < half) & (y > -0.96) & (y < 0.96)
    return f

def halfdisc_mask(x, y): return (x * x + (y - 0.5) ** 2 * 1.0 < 0.88 ** 2) & (y < 0.5)

def block_mask(ar=0.5):
    def f(x, y): return (np.abs(x) < 0.9) & (np.abs(y) < 0.9 * ar)
    return f

def arch_mask(x, y):
    d = np.sqrt(x * x + (y - .45) ** 2)
    return (d < .9) & (d > .5) & (y < .45)

# ------------------------------------------------------------------------------------------
# sprites with baked shadows
# ------------------------------------------------------------------------------------------
def sprite(obj):
    """obj -> RGBA PIL image (final resolution) with soft contact + cast shadow."""
    rgb, a, h = obj
    n = a.shape[0]; pad = int(n * 0.16 + h * SS * 2.4)
    N = n + 2 * pad
    A = np.zeros((N, N)); A[pad:pad + n, pad:pad + n] = a
    C = np.zeros((N, N, 3)); C[pad:pad + n, pad:pad + n] = rgb
    off = h * SS * 1.5
    sh1 = ndi.shift(A, (off * .35 * SHADOW_DIR[1], off * .35 * SHADOW_DIR[0]), order=1)
    sh1 = ndi.gaussian_filter(sh1, max(1, h * SS * 0.25)) * 0.55
    sh2 = ndi.shift(A, (off * SHADOW_DIR[1], off * SHADOW_DIR[0]), order=1)
    sh2 = ndi.gaussian_filter(sh2, max(2, h * SS * 1.1 + n * 0.02)) * 0.42
    sh = np.clip(sh1 + sh2 - sh1 * sh2, 0, 1) * (1 - A)
    outA = A + sh * (1 - A)
    shadow_col = np.array([0.20, 0.17, 0.13])
    premul = C * A[..., None] + shadow_col * (sh * (1 - A))[..., None]
    col = premul / np.maximum(outA[..., None], 1e-6)
    rgba = np.dstack([np.clip(col, 0, 1), np.clip(outA, 0, 1)])
    im = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")
    im = im.resize((N // SS, N // SS), Image.LANCZOS)
    return im, pad / SS

# ------------------------------------------------------------------------------------------
# backgrounds
# ------------------------------------------------------------------------------------------
def linen(w, h, seed, base=(0.925, 0.90, 0.85)):
    r = rng(seed)
    hx = (stretched_noise(h, w, seed + 1, 40, 1.15) - .5) * 0.7
    vy = stretched_noise(h, w, seed + 2, 1.15, 40) - .5
    slub = stretched_noise(h, w, seed + 3, 160, 2.5) - .5
    low = fbm(h, w, seed + 4, scales=(w / 2, w / 6), weights=(1, .5)) - .5
    yy, xx = np.mgrid[0:h, 0:w]
    weave = 0.5 + 0.25 * np.sin(xx * np.pi / 1.6) * np.sin(yy * np.pi / 1.6)
    v = 1 + 0.035 * hx + 0.035 * vy + 0.04 * slub + 0.05 * low + 0.012 * (weave - .5)
    # soft daylight falloff: warm top-left, cooler bottom-right
    g = ((xx / w) * 0.6 + (yy / h) * 0.4)
    light = 1.045 - 0.11 * g
    img = np.array(base)[None, None, :] * (v * light)[..., None]
    img = img * (np.array([1.0, 1.0, 1.0]) + np.array([0.01, 0.0, -0.02]) * (1 - g)[..., None])
    return np.clip(img, 0, 1)

def to_img(arr): return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")

def place(canvas, spr, cx, cy):
    im, pad = spr
    x = int(round(cx - im.width / 2)); y = int(round(cy - im.height / 2))
    canvas.alpha_composite(im, (x, y))
