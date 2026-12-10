"""Imágenes de las fases visibles de BLACKBOX (generadas por procedimiento, sin fotos de terceros)."""
import numpy as np, colorsys
from PIL import Image, ImageDraw
import gen
from gen import blur, fbm, grid, radial, col, tonemap, grain, vignette, save, add_disc, norm
from scipy.ndimage import gaussian_filter as gf, map_coordinates

def rng(seed):
    gen.R = np.random.default_rng(seed); return gen.R

# ---------------------------------------------------------------- ÍTACA · Fase 01 · Odisea
def odisea():
    R = rng(301); H, W = 600, 900; y, x = grid(H, W); hz = int(H * .58)
    t = np.clip(y / hz, 0, 1)[..., None]
    sky = col(.015, .03, .045) * (1 - t) + col(.08, .15, .18) * t
    cl = fbm(H, W, 6, 3, stretch=(1, 3))
    sky = sky * (.55 + .7 * cl[..., None])
    # rayo de luz entre las nubes
    bx = W * .68
    beam = np.exp(-((x - bx - (y - hz) * -.28) / (30 + (hz - y).clip(0) * .25)) ** 2) * (y < hz)
    sky += (beam * (.4 + .6 * cl))[..., None] * col(.95, .85, .65) * .55
    sky += radial(H, W, bx, 0, 120, 60)[..., None] * col(1, .9, .7) * .5
    # mar embravecido
    sd = np.clip((y - hz) / (H - hz), 0, 1)
    wav = fbm(H, W, 6, 5, stretch=(1, 5))
    rows = np.clip((y - hz) / (H - hz), 1e-3, 1)
    wv = map_coordinates(wav, [hz + (H - hz) * rows ** 1.6, x], order=1)
    crest = np.clip((wv - .62) * 5, 0, 1)
    sea = col(.02, .07, .08) * (1 - sd[..., None] * .6) + (wv[..., None] - .5) * col(.08, .16, .17) * .9
    sea += crest[..., None] * col(.55, .65, .62) * (.25 + .5 * rows[..., None])
    sea += (np.exp(-((x - bx + 40) / (40 + 180 * rows)) ** 2) * np.clip((wv - .5) * 3, 0, 1))[..., None] * col(1, .88, .6) * .6
    # ola alzándose a la izquierda
    swell = (y > hz - 120 * np.exp(-((x - W * .18) / 170) ** 2) * (1 - fbm(1, W, 4, 8)[0] * .4)) & (y < hz + 5)
    img = np.where((y >= hz)[..., None], sea, sky)
    img = np.where(swell[..., None], col(.03, .08, .09) + (wav[..., None] - .5) * .06, img)
    # barco con vela
    lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay)
    sx, sy = W * .52, hz + 6
    d.polygon([(sx - 46, sy - 6), (sx + 50, sy - 6), (sx + 36, sy + 8), (sx - 34, sy + 8)], fill=255)
    d.line([(sx + 2, sy - 6), (sx + 2, sy - 92)], fill=255, width=3)
    d.polygon([(sx - 2, sy - 88), (sx - 40, sy - 20), (sx - 2, sy - 16)], fill=255)
    d.polygon([(sx + 6, sy - 80), (sx + 40, sy - 24), (sx + 6, sy - 20)], fill=230)
    for i in range(7): d.line([(sx - 30 + i * 10, sy + 2), (sx - 40 + i * 10, sy + 16)], fill=200, width=1)
    m = blur(np.array(lay) / 255., .7)[..., None]
    img = img * (1 - m) + col(.01, .015, .02) * m
    img += blur(m[..., 0], 8)[..., None] * col(.9, .7, .45) * .05
    spray = np.clip(fbm(H, W, 5, 12) - .7, 0, 1) * 3 * (np.abs(y - hz) < 30)
    img += spray[..., None] * col(.6, .7, .7) * .3
    img = tonemap(img, 1.6); img = vignette(img, .6); img = grain(img, .035)
    save(img, 'odisea', 66)

# ---------------------------------------------------------------- ÍTACA · Fase 02 · Madrid, calles de noche
def madrid():
    R = rng(302); H, W = 600, 900; y, x = grid(H, W)
    vx, vy = W * .5, H * .5
    t = (y / H)[..., None]
    img = col(.03, .035, .06) * (1 - t) + col(.10, .07, .08) * t
    img += radial(H, W, vx, vy - 30, 300, 120)[..., None] * col(.35, .22, .18) * .5
    def facade(side):
        lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay)
        xn = vx + side * 40
        xf = W * (.5 + side * .62)
        d.polygon([(xn, vy - 70), (xf, -60), (xf, H * .82), (xn, vy + 12)], fill=255)
        return gf(np.array(lay) / 255., 1)
    win = Image.new('RGB', (W, H)); dw = ImageDraw.Draw(win)
    for side in (-1, 1):
        for k in range(26):
            u = (k + .5) / 26
            uu = u ** 1.9
            xe = vx + side * (40 + (W * .62 - 40) * uu)
            top = vy - 70 + (-60 - (vy - 70)) * uu; bot = vy + 12 + (H * .82 - vy - 12) * uu
            ww = 3 + 34 * uu
            for r in range(5):
                if R.random() < .42:
                    yy = top + (bot - top) * (.1 + r * .16)
                    hh = (bot - top) * .07
                    c = (int(255 * R.uniform(.75, 1)), int(178 * R.uniform(.75, 1)), int(96 * R.uniform(.6, 1)))
                    dw.rectangle([xe - ww * .3, yy, xe + ww * .3, yy + hh], fill=c)
    fl = facade(-1); fr = facade(1)
    fac = np.maximum(fl, fr)[..., None]
    wall = col(.06, .045, .045) * (.7 + .6 * fbm(H, W, 5, 6)[..., None])
    img = img * (1 - fac) + wall * fac
    wa = np.array(win) / 255.
    img += wa * fac * .95 + blur(wa * fac, 6) * .6
    for k in range(9):
        uu = ((k + .5) / 9) ** 1.8
        for side in (-1, 1):
            lx = vx + side * (30 + (W * .44) * uu); ly = vy - 18 - 200 * uu
            add_disc(img, lx, ly, 2 + 9 * uu, col(1, .78, .45), 1, 2, .2)
    img = img + blur(img, 14) * .55
    street = y > vy + 12
    refl = np.roll(img[::-1], int(2 * (vy + 12) - H), 0)
    ripple = fbm(H, W, 5, 6, stretch=(1, 8))
    img = np.where(street[..., None], col(.02, .02, .025) + blur(refl, 4) * (.25 + .4 * ripple[..., None]), img)
    img = tonemap(img, 1.5); img = vignette(img, .6); img = grain(img, .035)
    save(img, 'madrid', 66)

# ---------------------------------------------------------------- NÉMESIS · Fase 01 · Inferno (grabado)
def inferno():
    R = rng(303); H, W = 640, 900; y, x = grid(H, W)
    # escena en luminancia: abismo en espiral descendente, acantilados, luz lejana
    cx, cy = W * .5, H * .62
    ang = np.arctan2(y - cy, (x - cx) * .55); r = np.sqrt(((x - cx) * .55) ** 2 + (y - cy) ** 2)
    rings = .5 + .5 * np.sin(r / 16 - ang * 2.0)
    L = .55 + .35 * fbm(H, W, 5, 3) - .25 * np.exp(-r / 90)
    L = L * (.45 + .55 * rings) * np.clip(r / 260, .25, 1)
    L += radial(H, W, W * .5, H * .05, 160, 260) * .7 + np.exp(-((x - W * .5 - (y * .12)) / (40 + y * .12)) ** 2) * .35 * (y < cy)
    cliff = (x < W * .2 + 90 * fbm(H, 1, 4, 6)[:, :1] * 1) | (x > W * .8 - 90 * fbm(H, 1, 4, 6)[:, :1])
    L = np.where(cliff, L * (.35 + .4 * fbm(H, W, 6, 8)), L)
    # figuras: siluetas pequeñas en la cornisa
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    for i in range(2):
        fx = W * (.45 + i * .035); fy = H * .4 + R.uniform(-6, 6)
        d.ellipse([fx - 2.5, fy - 14, fx + 2.5, fy - 9], fill=255); d.polygon([(fx - 3.5, fy - 9), (fx + 3.5, fy - 9), (fx + 5, fy + 9), (fx - 5, fy + 9)], fill=255)
    figs = gf(np.array(lay) / 255., .8)
    L = L * (1 - figs * .9)
    L = gf(np.clip(L, 0, 1.2), 1.5)
    # sombreado en líneas (grabado): tramas cruzadas según la oscuridad
    def hatch(theta, period, phase=0):
        u = x * np.cos(theta) + y * np.sin(theta) + 6 * fbm(H, W, 3, 6)
        return (np.sin(u / period * 2 * np.pi + phase) * .5 + .5)
    ink = np.zeros((H, W))
    dark = 1 - np.clip(L, 0, 1)
    for i, (th, per, thr) in enumerate([(.35, 4.2, .25), (-.6, 4.6, .45), (1.3, 3.8, .62), (.0, 3.2, .8)]):
        hh = hatch(th, per, i)
        ink = np.maximum(ink, ((hh < (dark - thr) * 1.6) & (dark > thr)).astype(float))
    ink = gf(ink, .45)
    paper = col(.86, .82, .74) * (1 + (fbm(H, W, 4, 3)[..., None] - .5) * .08)
    img = paper * (1 - ink[..., None] * .92) + col(.08, .06, .05) * ink[..., None] * .92
    img = img * (.55 + .45 * np.clip(L, 0, 1)[..., None] ** .5)
    img *= col(1, .93, .84)
    img = vignette(img, .75, 1.8); img = grain(img, .03)
    save(img, 'inferno', 70)

# ---------------------------------------------------------------- NÉMESIS · Fase 02 · Pista de hielo
def glacial():
    R = rng(304); H, W = 600, 900; y, x = grid(H, W); fy = int(H * .56)
    img = col(.015, .02, .05) + np.zeros((H, W, 3))
    img += radial(H, W, W * .5, fy - 80, 420, 200)[..., None] * col(.12, .14, .28) * .7
    # fachada monumental con columnas
    lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay)
    top, base = fy - 230, fy - 18
    d.rectangle([W * .14, top - 26, W * .86, top], fill=150)
    d.polygon([(W * .14, top - 26), (W * .5, top - 96), (W * .86, top - 26)], fill=120)
    fac0 = np.array(lay) / 255.
    for i in range(9):
        cx_ = W * (.18 + i * .08)
        sh = np.clip(1 - np.abs(x - cx_) / 11, 0, 1) ** .6 * ((y > top) & (y < base))
        fac0 = np.maximum(fac0, sh * (.55 + .45 * np.clip((cx_ - x) / 11 + .6, 0, 1)))
    fac = gf(fac0, 2.2)
    warm = radial(H, W, W * .5, base, 520, 160)
    img += fac[..., None] * (col(1, .8, .5) * (.3 + .7 * warm[..., None]))
    img += radial(H, W, W * .5, base + 10, 500, 60)[..., None] * col(1, .7, .4) * .25
    # guirnaldas de luces
    for g in range(4):
        x0, x1 = W * (-.05 + g * .27), W * (.27 + g * .27); yy0 = top + 40 + g % 2 * 20
        for i in range(26):
            tt = i / 25; px = x0 + (x1 - x0) * tt; py = yy0 + 70 * np.sin(np.pi * tt)
            add_disc(img, px, py, 2.2, col(1, .85, .55), .95, 1, 0)
    img = img + blur(img, 9) * .7
    # pista: reflejo, marcas de patines
    ice = y > fy
    refl = np.roll(img[::-1], int(2 * fy - H), 0)
    marks = Image.new('L', (W, H)); dm = ImageDraw.Draw(marks)
    for i in range(70):
        cx_, cy_ = R.uniform(-100, W + 100), R.uniform(fy + 10, H + 200); rr = R.uniform(80, 400)
        a0 = R.uniform(180, 300); dm.arc([cx_ - rr, cy_ - rr * .35, cx_ + rr, cy_ + rr * .35], a0, a0 + R.uniform(20, 70), fill=int(R.uniform(60, 160)), width=1)
    mk = gf(np.array(marks) / 255., .6)
    icecol = col(.55, .68, .82) * (.18 + .25 * ((y - fy) / (H - fy)).clip(0, 1))[..., None]
    img = np.where(ice[..., None], icecol + blur(refl, 2.5) * .55 + mk[..., None] * col(.8, .9, 1) * .35, img)
    img += radial(H, W, W * .5, fy, 900, 8)[..., None] * col(.8, .9, 1) * .2
    # nieve
    for i in range(260):
        add_disc(img, R.uniform(0, W), R.uniform(0, H), R.uniform(.8, 3.5), col(.95, .97, 1), R.uniform(.25, .8), 1.2, 0)
    for i in range(16):
        add_disc(img, R.uniform(0, W), R.uniform(0, H * .8), R.uniform(10, 26), col(.9, .95, 1), R.uniform(.05, .12), 3, .3)
    img = tonemap(img, 1.45); img = vignette(img, .55); img = grain(img, .03)
    save(img, 'glacial', 66)

# ---------------------------------------------------------------- NÉMESIS · Fase 03 · Underground
def underground():
    R = rng(305); H, W = 600, 900; y, x = grid(H, W)
    # muro de ladrillo
    bh, bw = 22, 62
    row = (y // bh).astype(int); off = (row % 2) * (bw / 2)
    mortar = ((y % bh) < 2.2) | (((x + off) % bw) < 2.2)
    brick = col(.28, .14, .1) * (.7 + .5 * fbm(H, W, 5, 4)[..., None]) * (.85 + .3 * R.random((H // bh + 2, W // bw + 3))[row.clip(0, H // bh + 1), ((x + off) // bw).astype(int).clip(0, W // bw + 2)][..., None])
    img = np.where(mortar[..., None], col(.1, .09, .08), brick)
    # pintura en aerosol: trazos curvos de color, sin letras
    paint = np.zeros((H, W, 3)); alpha = np.zeros((H, W))
    for i in range(11):
        h_ = R.choice([.95, .55, .12, .78, .45, .02]); c = col(*colorsys.hsv_to_rgb(h_, .75, .95))
        lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay)
        p0 = np.array([R.uniform(0, W), R.uniform(H * .1, H * .75)]); ctrl = [p0 + R.uniform(-220, 220, 2) for _ in range(3)]
        pts = []
        for tt in np.linspace(0, 1, 60):
            q = (1 - tt) ** 3 * p0 + 3 * (1 - tt) ** 2 * tt * ctrl[0] + 3 * (1 - tt) * tt ** 2 * ctrl[1] + tt ** 3 * ctrl[2]
            pts.append(tuple(q))
        d.line(pts, fill=255, width=int(R.uniform(6, 20)), joint='curve')
        if R.random() < .6:
            px, py = pts[2]
            for k in range(4): d.line([(px + R.uniform(-20, 20), py), (px + R.uniform(-20, 20), py + R.uniform(30, 110))], fill=220, width=3)
        al = np.array(lay) / 255.; a = np.clip(gf(al, 1.6) * .85 + gf(al, 12) * .45, 0, 1) * R.uniform(.6, .9)
        paint = paint * (1 - a[..., None]) + c * a[..., None]; alpha = np.maximum(alpha, a)
    sp = np.clip(R.random((H, W)) - .985, 0, 1) * 60 * (blur(alpha, 12) > .05)
    img = img * (1 - alpha[..., None] * .9) + paint * .9 + sp[..., None] * .2
    img *= (1 - mortar[..., None] * .35)
    # bombilla y charco de luz
    lx, ly = W * .7, H * .08
    light = radial(H, W, lx, ly + 120, 320, 300)
    img = img * (.06 + 1.15 * light[..., None]) + radial(H, W, lx, ly, 8)[..., None] * col(1, .9, .7) * 3 + radial(H, W, lx, ly, 60)[..., None] * col(1, .7, .4) * .4
    lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay); d.line([(lx, 0), (lx, ly - 6)], fill=255, width=2)
    img = img * (1 - gf(np.array(lay) / 255., .6)[..., None] * .8)
    fl = y > H * .86
    img = np.where(fl[..., None], img * .35 + col(.02, .02, .02), img)
    img = tonemap(img, 1.5); img = vignette(img, .6); img = grain(img, .04)
    save(img, 'underground', 66)

if __name__ == '__main__':
    import sys
    todo = sys.argv[1:] or ['odisea', 'madrid', 'inferno', 'glacial', 'underground']
    for t in todo: globals()[t]()
