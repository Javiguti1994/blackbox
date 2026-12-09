"""Genera los recursos gráficos de BLACKBOX por procedimiento (sin fotos de terceros)."""
import numpy as np, os, colorsys
from scipy.ndimage import gaussian_filter as gf, zoom, map_coordinates
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'); os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(91226)

def blur(a, s, mode='reflect'):
    if a.ndim == 3: return np.stack([gf(a[..., c], s, mode=mode) for c in range(a.shape[2])], -1)
    return gf(a, s, mode=mode)
def norm(a): a = a - a.min(); return a / (a.max() + 1e-9)
def fbm(h, w, octaves=5, base=4, stretch=(1, 1), mode='reflect'):
    out = np.zeros((h, w))
    amp = 1
    for o in range(octaves):
        f = base * 2 ** o
        gh, gw = max(2, int(f / stretch[0])), max(2, int(f / stretch[1]))
        n = R.random((gh, gw))
        out += amp * zoom(n, (h / gh, w / gw), order=3, mode='grid-wrap' if mode == 'wrap' else 'reflect')[:h, :w]
        amp *= .5
    return norm(out)
def grid(h, w):
    y, x = np.mgrid[0:h, 0:w].astype(float); return y, x
def radial(h, w, cx, cy, s, sy=None):
    y, x = grid(h, w); sy = sy or s
    return np.exp(-(((x - cx) / s) ** 2 + ((y - cy) / sy) ** 2) / 2)
def col(*c): return np.array(c, float)
def tonemap(img, exp=1.0): return 1 - np.exp(-img * exp)
def grain(img, a=.035):
    n = R.normal(0, 1, img.shape[:2]); n = gf(n, .6)
    return img + a * n[..., None] / n.std()
def vignette(img, k=.55, p=2.2):
    h, w = img.shape[:2]; y, x = grid(h, w)
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / 1.414
    return img * (1 - k * d ** p)[..., None]
def save(img, name, q=70, size=None):
    im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8))
    if size: im = im.resize(size, Image.LANCZOS)
    p = f'{OUT}/{name}.webp'; im.save(p, 'WEBP', quality=q, method=6)
    print(name, im.size, os.path.getsize(p) // 1024, 'KB')
def add_disc(canvas, cx, cy, r, color, alpha, soft=1.5, rim=.35):
    h, w = canvas.shape[:2]
    x0, x1 = int(max(0, cx - r - 4)), int(min(w, cx + r + 4)); y0, y1 = int(max(0, cy - r - 4)), int(min(h, cy + r + 4))
    if x0 >= x1 or y0 >= y1: return
    y, x = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    m = np.clip((r - d) / soft, 0, 1)
    ring = np.exp(-((d - r * .9) / (r * .12 + 1)) ** 2) * rim
    canvas[y0:y1, x0:x1] += (m * (.75 + .25 * (d / r)) + ring * m)[..., None] * color * alpha

# ---------------------------------------------------------------- ÍTACA (cabecera)
def itaca():
    H, W = 900, 1200; hz = int(H * .6); y, x = grid(H, W)
    t = np.clip(y / hz, 0, 1)[..., None]
    sky = col(.02, .055, .07) * (1 - t) ** 1.4 + col(.12, .24, .27) * (1 - abs(t - .55) * 1.8).clip(0) + col(.86, .66, .44) * t ** 6
    sx, sy = W * .67, hz - 22
    cl = fbm(H, W, 6, 3, stretch=(1, 6)); cl = np.clip((cl - .5) * 3, 0, 1) * (np.clip(1 - y / hz, 0, 1) ** .6)
    lit = radial(H, W, sx, sy, 420, 260)[..., None]
    sky = sky * (1 - .55 * cl[..., None]) + cl[..., None] * (col(.9, .62, .42) * lit * .55 + col(.10, .16, .19) * .4)
    sun = radial(H, W, sx, sy, 16)[..., None] * col(1, .96, .86) * 2.4 + radial(H, W, sx, sy, 70)[..., None] * col(1, .78, .5) * .7 + radial(H, W, sx, sy, 260, 160)[..., None] * col(.9, .6, .35) * .35
    sky = sky + sun
    # isla
    xs = np.arange(W); ridge = fbm(1, W, 5, 6)[0]
    env = np.clip(np.sin(np.clip((xs - W * .05) / (W * .36), 0, 1) * np.pi), 0, 1) ** .8
    top = hz - (ridge * 70 + 18) * env
    isl = (y >= top[None, :]) & (y < hz)
    sky = np.where(isl[..., None], col(.06, .08, .09) * .9 + sky * .25, sky)
    # mar
    sd = np.clip((y - hz) / (H - hz), 0, 1)
    sea = col(.05, .13, .15) * (1 - sd[..., None]) ** 1.2 + col(.01, .03, .04) * sd[..., None]
    wav = fbm(H, W, 6, 4, stretch=(1, 14))
    rows = np.clip((y - hz) / (H - hz), 1e-3, 1)
    wv = map_coordinates(wav, [hz + (H - hz) * rows ** 1.8, x], order=1)
    gl = np.exp(-((x - sx) / (30 + 260 * rows)) ** 2) * np.clip((wv - .45) * 4, 0, 1) * (1 - rows * .5)
    sea = sea + gl[..., None] * col(1, .8, .55) * 1.2 + (wv[..., None] - .5) * .03
    img = np.where((y >= hz)[..., None], sea, sky)
    img += radial(H, W, W / 2, hz, 4000, 10)[..., None] * col(.9, .7, .5) * .25  # bruma
    img = blur(img, .6)
    img = tonemap(img, 1.25); img = vignette(img, .5); img = grain(img, .03)
    save(img, 'itaca_hero', 68, (1000, 750))

# ---------------------------------------------------------------- NÉMESIS (cabecera)
def nemesis():
    H, W = 900, 1200; y, x = grid(H, W); vx, vy = W * .5, H * .5
    far = col(.75, .62, 1.05)
    img = radial(H, W, vx, vy - 20, 60)[..., None] * far * 2 + radial(H, W, vx, vy, 240)[..., None] * col(.35, .25, .6)
    n = 9
    for k in range(n):
        s = .09 * 1.42 ** k; aw = W * .5 * s; ah = H * .62 * s
        bottom = vy + ah * .55; top = bottom - ah
        r = aw / 2; cy = top + r
        inside = ((abs(x - vx) <= r) & (y >= cy) & (y <= bottom)) | (((x - vx) ** 2 + (y - cy) ** 2) <= r ** 2)
        m = blur(inside.astype(float), .8 + k * .2)
        depth = k / (n - 1)
        fog = (1 - depth) ** 1.6
        wall = col(.025, .02, .045) * (1 + .6 * fbm(H // 4, W // 4, 4, 4).repeat(4, 0).repeat(4, 1)[..., None]) + far * .45 * fog
        r2 = r * .9; cy2 = cy + r * .1
        inner = ((abs(x - vx) <= r2) & (y >= cy2) & (y <= bottom)) | (((x - vx) ** 2 + (y - cy2) ** 2) <= r2 ** 2)
        mi = blur(inner.astype(float), .8 + k * .2)
        reveal = np.clip(m - mi, 0, 1)
        lightdir = np.clip((vx - x) / (r + 1) * .5 + .6, 0, 1)
        img = img * mi[..., None] + (reveal * (.35 + .65 * lightdir))[..., None] * (col(.30, .24, .55) * (.25 + .9 * fog)) + wall * (1 - m[..., None])
    floor = y > vy + 40
    ref = img[::-1][::1]
    img = img * np.where(floor, .8, 1)[..., None]
    ang = np.arctan2(y - vy, x - vx); rays = fbm(1, 720, 5, 12, mode='wrap')[0]
    rv = rays[((ang + np.pi) / (2 * np.pi) * 719).astype(int)]
    dist = np.sqrt((x - vx) ** 2 + (y - vy) ** 2)
    img += (np.clip(rv - .5, 0, 1) * np.exp(-dist / 380))[..., None] * col(.5, .4, .9) * .5
    haze = fbm(H, W, 5, 3); img += (haze * .05)[..., None] * col(.4, .35, .7)
    img = tonemap(img, 2.4); img = vignette(img, .55); img = grain(img, .035)
    save(img, 'nemesis_hero', 68, (1000, 750))

# ---------------------------------------------------------------- bokeh (punto de encuentro)
def bokeh(name, palette, bg_top, bg_bot, seed):
    global R; R = np.random.default_rng(seed)
    H, W = 600, 900; y, x = grid(H, W)
    t = (y / H)[..., None]
    img = col(*bg_top) * (1 - t) + col(*bg_bot) * t
    img += radial(H, W, W * .5, H * .62, 900, 90)[..., None] * col(*palette[0]) * .25
    for i in range(140):
        c = col(*palette[R.integers(len(palette))]); r = R.uniform(3, 10); cy = H * R.normal(.62, .05)
        add_disc(img, R.uniform(0, W), cy, r, c, R.uniform(.2, .7), 1, .2)
    img = blur(img, 1.2)
    for i in range(55):
        c = col(*palette[R.integers(len(palette))]); r = R.uniform(22, 70)
        add_disc(img, R.uniform(-40, W + 40), H * R.normal(.5, .18), r, c, R.uniform(.08, .32), 2, .45)
    img = blur(img, .8)
    img = tonemap(img, 1.6); img = vignette(img, .55); img = grain(img, .03)
    save(img, name, 66)

# ---------------------------------------------------------------- prisma
def prisma():
    global R; R = np.random.default_rng(7)
    H, W = 600, 900; y, x = grid(H, W)
    img = np.zeros((H, W, 3)) + col(.01, .01, .018)
    haze = .35 + .65 * fbm(H, W, 5, 3)
    beams = [(.18, .02, (.2, .75, 1)), (.38, -.12, (1, .3, .75)), (.55, .08, (1, .7, .3)), (.72, -.05, (.45, .35, 1)), (.88, .1, (.2, 1, .8)), (.5, .3, (1, 1, 1))]
    for bx, tilt, c in beams:
        cxl = W * bx + (y) * tilt
        width = 6 + y * .22
        cone = np.exp(-((x - cxl) / width) ** 2) * np.clip(y / 40, 0, 1)
        img += (cone * haze)[..., None] * col(*c) * .55
        img += radial(H, W, W * bx + H * .9 * tilt, H * .92, width.max() * .9, 18)[..., None] * col(*c) * .3
        img += radial(H, W, W * bx, 0, 10, 6)[..., None] * col(1, 1, 1) * 1.5
    img += blur(img, 25) * .6
    img = tonemap(img, 1.5); img = vignette(img, .6); img = grain(img, .03)
    save(img, 'prisma', 66)

# ---------------------------------------------------------------- refugio (vela)
def refugio():
    global R; R = np.random.default_rng(17)
    H, W = 600, 900; y, x = grid(H, W)
    img = np.zeros((H, W, 3)) + col(.03, .018, .012)
    for i in range(26):
        add_disc(img, R.uniform(0, W), R.uniform(0, H * .65), R.uniform(30, 90), col(1, .62, .3), R.uniform(.05, .22), 3, .5)
    img = blur(img, 2.5)
    cx, cy = W * .58, H * .6
    img += radial(H, W, cx, cy - 60, 200, 230)[..., None] * col(1, .55, .22) * .55
    body = (abs(x - cx) < 22) & (y > cy + 4) & (y < H * .9)
    shade = np.clip(1 - abs(x - cx) / 22, 0, 1) ** .5
    img = np.where(body[..., None], col(.85, .7, .52) * (.35 + .55 * shade)[..., None] * np.clip(1 - (y - cy) / 260, .2, 1)[..., None], img)
    fl = radial(H, W, cx, cy - 18, 6, 18)[..., None] * col(1, .9, .7) * 3 + radial(H, W, cx, cy - 10, 14, 30)[..., None] * col(1, .55, .2) * 1
    img += fl + radial(H, W, cx, cy - 20, 60)[..., None] * col(1, .6, .25) * .5
    tab = y > H * .88
    img = np.where(tab[..., None], img * .4 + col(.08, .04, .02), img)
    img += radial(H, W, cx, H * .88, 300, 8)[..., None] * col(1, .6, .3) * .25
    c2 = W * .3; img += blur(radial(H, W, c2, cy - 40, 9, 22)[..., None] * col(1, .7, .4) * 2.2 + radial(H, W, c2, cy - 30, 70)[..., None] * col(1, .55, .2) * .35, 6)
    img = tonemap(img, 1.4); img = vignette(img, .6); img = grain(img, .035)
    save(img, 'refugio', 66)

# ---------------------------------------------------------------- enigmas (dial)
def enigma():
    global R; R = np.random.default_rng(42)
    H, W = 600, 900; y, x = grid(H, W)
    cx, cy, rad = W * .64, H * .56, 330
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2); ang = np.arctan2(y - cy, x - cx)
    img = np.zeros((H, W, 3)) + col(.02, .02, .03)
    brushed = fbm(1, 1440, 6, 40, mode='wrap')[0][((ang + np.pi) / (2 * np.pi) * 1439).astype(int)]
    key = np.clip(np.cos(ang + 2.3) * .5 + .5, 0, 1) ** 2
    metal = (col(.16, .13, .1) * (.35 + .9 * key[..., None]) + (brushed[..., None] - .5) * .07) * (1 - (dist / rad) ** 6)[..., None]
    disc = dist < rad
    img = np.where(disc[..., None], metal, img)
    lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    except OSError: font = ImageFont.load_default(size=22)
    for i in range(100):
        a = i / 100 * 2 * np.pi - np.pi / 2 + .35; L = 26 if i % 10 == 0 else (16 if i % 5 == 0 else 9)
        r0 = rad - 14; d.line([cx + r0 * np.cos(a), cy + r0 * np.sin(a), cx + (r0 - L) * np.cos(a), cy + (r0 - L) * np.sin(a)], fill=255, width=3 if i % 10 == 0 else 2)
        if i % 10 == 0:
            tx, ty = cx + (r0 - 52) * np.cos(a), cy + (r0 - 52) * np.sin(a)
            d.text((tx, ty), str(i), font=font, fill=255, anchor='mm')
    d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], outline=200, width=3)
    d.polygon([(cx - 10, cy - rad - 26), (cx + 10, cy - rad - 26), (cx, cy - rad - 4)], fill=255)
    lm = np.array(lay) / 255.
    img = img * (1 - lm[..., None]) + lm[..., None] * col(.85, .7, .45) * (.35 + .75 * key[..., None])
    img += blur(lm, 1.5)[..., None] * col(1, .85, .55) * .12 * key[..., None]
    hub = dist < 120; img = np.where(hub[..., None], img * .8 + col(.06, .05, .04), img)
    img += radial(H, W, W * .2, H * .15, 260)[..., None] * col(1, .75, .45) * .18
    sharp = img; soft = blur(img, 5)
    fm = np.clip((np.sqrt((x - W * .48) ** 2 + (y - H * .3) ** 2) - 120) / 420, 0, 1)
    img = sharp * (1 - fm[..., None]) + soft * fm[..., None]
    img = tonemap(img, 1.6); img = vignette(img, .55); img = grain(img, .03)
    save(img, 'enigma', 66)

# ---------------------------------------------------------------- orion (cielo)
def orion():
    global R; R = np.random.default_rng(1)
    H, W = 600, 900; y, x = grid(H, W)
    t = (y / H)[..., None]
    img = col(.012, .015, .04) * (1 - t) + col(.08, .05, .1) * t + radial(H, W, W * .5, H * 1.05, 700, 260)[..., None] * col(.7, .4, .25) * .45
    img += (fbm(H, W, 6, 3) ** 3)[..., None] * col(.25, .18, .45) * .25
    st = np.zeros((H, W))
    n = 1400; xs, ys = R.uniform(0, W, n), R.uniform(0, H * .82, n); b = R.pareto(2.2, n) * .25 + .05
    st[ys.astype(int), xs.astype(int)] = b
    img += (blur(st, .7) * 6)[..., None] * col(.9, .92, 1)
    ox, oy, s = W * .52, H * .38, 1.0
    pts = [(-120, -150, 1.4, (1, .72, .5)), (110, -140, 1.0, (.8, .85, 1)), (-40, -10, .8, (.85, .9, 1)), (0, 2, .8, (.85, .9, 1)), (40, 14, .8, (.85, .9, 1)), (-110, 150, 1.0, (.8, .85, 1)), (130, 140, 1.4, (.75, .82, 1))]
    for dx, dy, bb, c in pts:
        img += radial(H, W, ox + dx, oy + dy, 2.2)[..., None] * col(*c) * 3 * bb + radial(H, W, ox + dx, oy + dy, 14)[..., None] * col(*c) * .25 * bb
    sky = np.linspace(0, 1, W); roof = H * .86 - (np.floor(fbm(1, 60, 3, 4)[0] * 5)).repeat(15)[:W] * 14
    bld = y > roof[None, :]
    img = np.where(bld[..., None], col(.015, .012, .02), img)
    for i in range(40):
        wx, wy = R.uniform(0, W), R.uniform(H * .9, H)
        if bld[int(min(wy, H - 1)), int(wx)]: add_disc(img, wx, wy, R.uniform(1.5, 3), col(1, .7, .35), .9, .8, 0)
    img = tonemap(img, 1.3); img = vignette(img, .5); img = grain(img, .03)
    save(img, 'orion', 66)

# ---------------------------------------------------------------- texturas
def leather(name, base):
    global R; R = np.random.default_rng(sum(map(ord, name)))
    H, W = 880, 640; y, x = grid(H, W)
    n = R.random((H, W))
    h = -np.abs(gf(n, 2.1) - .5) * 3 + gf(R.random((H, W)), 7) * 2 + fbm(H, W, 4, 3) * 1.2
    gy, gx = np.gradient(h * 6)
    shade = np.clip(.55 + (-gx * .7 - gy * .7) * 1.4, 0, 1)
    mott = fbm(H, W, 5, 2)
    img = col(*base) * (.62 + .62 * shade[..., None]) * (.85 + .3 * mott[..., None])
    sheen = radial(H, W, W * .25, H * .12, 380, 300)[..., None]
    img += sheen * col(.9, .85, .7) * .06
    img = vignette(img, .55, 3)
    save(img, name, 74)

def paper():
    global R; R = np.random.default_rng(3)
    S = 640
    base = col(.915, .895, .845)
    m = fbm(S, S, 5, 2, mode='wrap')
    img = base * (1 + (m[..., None] - .5) * .05)
    fl = Image.new('L', (S, S), 128); d = ImageDraw.Draw(fl)
    for i in range(900):
        x0, y0 = R.uniform(0, S, 2); a = R.uniform(0, np.pi); L = R.uniform(4, 22)
        d.line([x0, y0, x0 + L * np.cos(a), y0 + L * np.sin(a)], fill=int(R.choice([110, 150])), width=1)
    fa = (np.array(fl) / 255. - .5); fa = gf(fa, .7, mode='wrap')
    img = img + fa[..., None] * .07 + gf(R.normal(0, 1, (S, S)), .8, mode='wrap')[..., None] * .008
    img = np.concatenate([np.concatenate([img, img[:, ::-1]], 1), np.concatenate([img[::-1], img[::-1, ::-1]], 1)], 0)
    save(img, 'paper', 74, (640, 640))

def desk():
    global R; R = np.random.default_rng(5)
    H, W = 1500, 900; y, x = grid(H, W)
    tex = gf(R.normal(0, 1, (H, W)), .9) * .5 + fbm(H, W, 5, 3) * 1.0
    img = col(.04, .043, .047) * (.85 + .25 * tex[..., None])
    lamp = radial(H, W, W * .5, H * .44, 380, 520)[..., None]
    img = img * (1 + 4.2 * lamp * col(1, .86, .68)) + lamp * col(.09, .07, .05) * .6
    img += radial(H, W, W * .05, H * .95, 500)[..., None] * col(.02, .07, .08) * .6
    img = vignette(img, .5); img = grain(img, .02)
    save(img, 'desk', 64, (720, 1200))

if __name__ == '__main__':
    import sys
    todo = sys.argv[1:] or ['itaca', 'nemesis', 'bok', 'prisma', 'refugio', 'enigma', 'orion', 'tex']
    if 'itaca' in todo: itaca()
    if 'nemesis' in todo: nemesis()
    if 'bok' in todo:
        bokeh('encuentro_a', [(1, .72, .38), (.35, .62, .75), (1, .85, .6), (.25, .45, .6)], (.02, .04, .06), (.03, .05, .07), 11)
        bokeh('encuentro_b', [(.75, .5, 1), (1, .62, .35), (.55, .4, .95), (1, .45, .55)], (.03, .02, .06), (.04, .03, .06), 12)
    if 'prisma' in todo: prisma()
    if 'refugio' in todo: refugio()
    if 'enigma' in todo: enigma()
    if 'orion' in todo: orion()
    if 'tex' in todo:
        leather('leather_a', (.075, .17, .19)); leather('leather_b', (.15, .1, .22)); paper(); desk()
