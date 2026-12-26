"""The painter: takes one shot's light and index passes and paints it with real brush strokes.
python pintar.py <folder with the .exr> <out folder> <shot> <desktop|phone> [--rapido]"""
import sys, os, math, json
import numpy as np, cv2, OpenEXR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paleta import SHOT, CEU
from acentos import antes, depois, NOISE, fbm, hexa, traco

src, out, shot, size = sys.argv[1:5]
fast = '--rapido' in sys.argv
MATS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'formas.py')).read().split('MATS = [')[1].split(']')[0].replace("'", '').replace('\n', '').split(',')
MATS = [m.strip() for m in MATS]; IDX = {m: i for i, m in enumerate(MATS)}
rng = np.random.default_rng(7)

f = OpenEXR.File(os.path.join(src, f'{size}-{shot}.exr'), separate_channels=True)
C = {}
for p in f.parts:
    for k, c in p.channels.items(): C[k.split('.', 1)[1]] = c.pixels.astype(np.float32)
R, G, B, A = (C['Combined.' + k] for k in 'RGBA')
mat = C['Material Index.X']; obj = C['Object Index.X']; Z = C['Depth.Z']
N = np.dstack([C['Normal.' + k] for k in 'XYZ'])
H, W = R.shape; S = W / (2880 if size == 'desktop' else 2150)   # brush scale

# ---- 1. the drawing wobbles: every buffer is pushed by the same slow noise, so edges look cut by hand
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dx = fbm(H, W, 90 * S, 1) * 5.5 * S + fbm(H, W, 16 * S, 2) * 2.4 * S
dy = fbm(H, W, 90 * S, 3) * 5.5 * S + fbm(H, W, 16 * S, 4) * 2.4 * S
hero = np.isin(mat.round().astype(int), [IDX[m] for m in ('pele', 'tinta', 'lente', 'latao', 'maca', 'branco', 'polpa', 'fio', 'janela', 'andaime', 'concreto', 'papel', 'anel')])
soft = 1 - .55 * cv2.GaussianBlur(hero.astype(np.float32), (0, 0), 9 * S)
mx, my = xx + dx * soft, yy + dy * soft
near = lambda a: cv2.remap(a, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
lin = lambda a: cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
mat = near(mat).round().astype(np.int32); obj = near(obj).round().astype(np.int32); Z = near(Z)
R, G, B, N = lin(R), lin(G), lin(B), lin(N)
sky = (mat == 0) | (obj == 0) | (near(A) < .5); mat[sky] = 0; obj[sky] = 0; Z = np.where(sky, 1e5, Z).astype(np.float32)

# ---- 2. light becomes four flat tones per material, with a ragged edge between them
rag = fbm(H, W, 26 * S, 5) * .075 + fbm(H, W, 7 * S, 6) * .05
plain = np.isin(mat, [IDX[m] for m in ('pico', 'pico2', 'neve', 'longe', 'longe2', 'nuvem', 'nuvem2')])
rag = np.where(plain, rag * .35 + fbm(H, W, 150 * S, 24) * .05, rag).astype(np.float32)
r = cv2.bilateralFilter(R, 7, .12, 5 * S + 1) + rag
g = cv2.GaussianBlur(G, (0, 0), 3 * S + .1) + rag * .6
tone = np.ones((H, W), np.int32)
tone[g < .40] = 0
tone[r > .17] = 2; tone[r > .40] = 3; tone[r > .90] = 4
big = np.isin(mat, [IDX[m] for m in ('pico', 'pico2', 'neve', 'longe', 'longe2')])
tone[big & (tone == 4) & (r < .97)] = 3
if shot == 'subida':                                    # cloud: cream crowns, bellies that melt into the deck
    cl = np.isin(mat, [IDX['nuvem'], IDX['nuvem2']]); q = N[..., 2] * .8 - N[..., 0] * .45 + rag * 1.3
    tone = np.where(cl, 1 + (q > -.20) + (q > .30).astype(int) + (q > .66), tone).astype(np.int32); big |= cl
rim = (B + rag > .30) & (tone <= 1) & ~sky
tone[rim & ~big] = 2
if shot == 'espaco':                                    # the night side keeps a green edge
    tone[(r > .17) & (r < .30) & ~sky] = 2
P = SHOT[shot]
lut = np.zeros((len(MATS), 5, 3), np.float32)
for i, m in enumerate(MATS): lut[i] = [hexa(c) for c in P[m].split()]
flat = lut[mat, tone]

# ---- 3. the sky: flat bands with a waving, dry edge
bands = CEU[shot]
wob = fbm(H, W, 420 * S, 8) * .035 + fbm(H, W, 90 * S, 9) * .012
yn = yy / H + wob
if shot == 'subida': yn = yn + (xx / W - .5) * (.145 if size == 'desktop' else .032)
skyc = np.zeros((H, W, 3), np.float32); band = np.zeros((H, W), np.int32)
for i, (y0, c) in enumerate(bands):
    m = yn >= y0 if i else np.ones((H, W), bool)
    skyc[m] = hexa(c); band[m] = i
flat[sky] = skyc[sky]
region = np.where(sky, band + 1, obj * 64 + mat * 7 + 100)
flat, region = antes(shot, size, flat, region, sky, dict(S=S, xx=xx, yy=yy, W=W, H=H, tone=tone, mat=mat, IDX=IDX, Z=Z))
sub = region * 8 + np.where(sky, 0, tone)

if fast:
    cv2.imwrite(os.path.join(out, f'{size}-{shot}-chapado.png'), (np.clip(flat[..., ::-1], 0, 1) * 255).astype(np.uint8)); sys.exit()

# ---- 4. brushes: bristle stamps at 24 angles
def stamp(L, w, seed, dry):
    r_ = np.random.default_rng(seed); n = int(math.hypot(L, w)) + 4; n += n % 2
    v, u = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    outs = []
    br = cv2.resize(r_.random((1, max(4, int(w * .55)))).astype(np.float32), (n, 1), interpolation=cv2.INTER_CUBIC)[0]
    along = cv2.resize(r_.random((max(4, int(w * .5)), 5)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    for a in range(24):
        t = math.pi * a / 24; x = u * math.cos(t) + v * math.sin(t); y = -u * math.sin(t) + v * math.cos(t)
        iy = np.clip((y / w + .5) * (n - 1), 0, n - 1).astype(int); ix = np.clip((x / L + .5) * (n - 1), 0, n - 1).astype(int)
        b = br[iy]; e = along[iy, ix]
        endw = L * .5 * (1 - .28 * b)
        a_ = np.clip((w * .5 - np.abs(y) + (b - .5) * w * .12) / (w * .07 + .8), 0, 1) * np.clip((endw - np.abs(x)) / (L * .05 + .8), 0, 1)
        gap = np.clip((e * .6 + b * .4 + (1 - dry) - (x / L + .5) * dry * .55 - .22) * 4.5, 0, 1)
        outs.append((a_ * gap).astype(np.float32))
    return outs

def field():
    n2 = np.dstack([N[..., 0], -N[..., 2]])
    a = np.arctan2(n2[..., 1], n2[..., 0]) + math.pi / 2                      # along the form
    down = np.arctan2(n2[..., 1], n2[..., 0])
    a = np.where(big, down + .35 * fbm(H, W, 120 * S, 11), a)
    a = np.where(np.isin(mat, [IDX['chao'], IDX['nuvem'], IDX['nuvem2'], IDX['mar'] if shot == 'subida' else -1]), fbm(H, W, 100 * S, 12) * .6, a)
    s_ = fbm(H, W, 500 * S, 13) * .8 + fbm(H, W, 120 * S, 14) * .25 + (-.12 if shot != 'espaco' else .6 * np.sin(xx / W * 5) + .5)
    return np.where(sky, s_, a)
ang = field()

canvas = flat.copy()
ground_ = hexa({'montanha': '#F2A07C', 'subida': '#2B6A63', 'espaco': '#123A3C'}[shot])
canvas = canvas * .35 + ground_ * .65                    # the coloured ground that peeks through
detail = cv2.GaussianBlur((cv2.morphologyEx(sub.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0).astype(np.float32), (0, 0), 9 * S)

def layer(w, L, step, dry, alpha, where, jit, seed, tight):
    r_ = np.random.default_rng(seed)
    st = [stamp(L * S, w * S, seed * 31 + k, dry) for k in range(9)]
    ys, xs = np.mgrid[0:H:step * S, 0:W:step * S]
    q = np.stack([ys.ravel(), xs.ravel()], 1) + r_.uniform(-.6, .6, (ys.size, 2)) * step * S
    q = q[(q[:, 0] >= 0) & (q[:, 0] < H) & (q[:, 1] >= 0) & (q[:, 1] < W)].astype(int); r_.shuffle(q)
    if where is not None: q = q[where[q[:, 0], q[:, 1]]]
    ja = r_.normal(0, 1, (len(q), 5)); pick = r_.integers(0, 9, len(q)); tt = r_.random(len(q)) < tight
    for (y, x), j, k, t in zip(q, ja, pick, tt):
        a = int(round((ang[y, x] + j[0] * .16) / math.pi * 24)) % 24
        m = st[k][a]; n = m.shape[0]; y0, x0 = y - n // 2, x - n // 2
        ya, xa, yb, xb = max(y0, 0), max(x0, 0), min(y0 + n, H), min(x0 + n, W)
        m = m[ya - y0:yb - y0, xa - x0:xb - x0]
        ids = sub if t else region
        m = (m * alpha * (ids[ya:yb, xa:xb] == ids[y, x]))[..., None]
        col = flat[y, x] * (1 + j[1] * jit) + j[2:5] * jit * .35
        c = canvas[ya:yb, xa:xb]; c += (col - c) * m

quiet = detail < .16
layer(120, 300, 62, .25, .95, quiet, .020, 1, 1.)
layer(62, 170, 34, .35, .95, detail < .36, .030, 2, .97)
layer(30, 82, 17, .35, .95, None if S < .5 else (detail > .06), .032, 3, .97)
layer(15, 38, 9, .30, .95, detail > .20, .030, 4, 1.)
fino = detail > .30
m = np.clip((cv2.GaussianBlur(fino.astype(np.float32), (0, 0), 4 * S)) * .62 * (.75 + .5 * fbm(H, W, 12 * S, 15)), 0, .8)[..., None]
canvas = canvas * (1 - m) + flat * m                     # small things stay legible

# ---- 5. dry highlights dragged over the lit side of what matters
lit = (tone >= 3) & ~sky & ~big & ~np.isin(mat, [IDX[k] for k in ('nuvem', 'nuvem2', 'tela', 'janela', 'branco')])
hi = lut[mat, np.minimum(tone + 1, 4)]
keep = flat.copy(); flat[lit] = hi[lit]
layer(17, 60, 30, .95, .55, lit & (rng.random((H, W)) < .5), .02, 6, 1.)
flat[:] = keep
mt = big & (tone >= 3); flat[mt] = hi[mt]
layer(34, 120, 70, 1.0, .5, mt, .02, 7, 1.); flat[:] = keep

# ---- 6. a few ink lines: only on the cast, only where the form turns away from the light
fig = ~sky & ~big & ~np.isin(mat, [IDX[k] for k in ('nuvem', 'nuvem2', 'chao', 'grama', 'longe', 'longe2', 'fio', 'mar' if shot == 'subida' else 'fio')])
zlog = np.log(np.clip(Z, .01, 1e4)).astype(np.float32)
ed = np.zeros((H, W), np.float32)
for ax, sh in ((0, 1), (1, 1)):
    o2 = np.roll(obj * 64 + mat, sh, ax); z2 = np.roll(zlog, sh, ax)
    ed = np.maximum(ed, ((o2 != obj * 64 + mat) & (fig | np.roll(fig, sh, ax)) & ((np.abs(z2 - zlog) > .004))).astype(np.float32))
ed[:2] = 0; ed[:, :2] = 0
wl = (2.4 if shot == 'montanha' else 1.7) * S
line = cv2.GaussianBlur(ed, (0, 0), wl) * wl * 2.5
sh = cv2.GaussianBlur((tone <= 1).astype(np.float32), (0, 0), 8 * S)
press = np.clip(sh * 1.25 - .22 + .55 * fbm(H, W, 60 * S, 17), 0, 1)
line = np.clip((line * press - .32) * 3.2, 0, 1) * (.86 + .14 * np.sign(fbm(H, W, 5 * S, 18)))
ink = hexa('#0D2227')
canvas = canvas * (1 - line[..., None] * .9) + ink * line[..., None] * .9

canvas = depois(shot, size, canvas, dict(S=S, xx=xx, yy=yy, W=W, H=H, sky=sky, mat=mat, IDX=IDX, tone=tone, flat=flat, Z=Z))

# ---- 7. paper: tooth, granulation in the darks, the faint pool where the wash dried
lum = canvas.mean(2, keepdims=True)
tooth = (fbm(H, W, 3.2 * S + .6, 19) * .6 + fbm(H, W, 1.6 * S + .5, 20) * .4)[..., None]
fibre = cv2.GaussianBlur(np.random.default_rng(21).normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=5 * S + .3, sigmaY=.6)[..., None]
pool = fbm(H, W, 240 * S, 22)[..., None] * .5 + fbm(H, W, 45 * S, 23)[..., None] * .5
canvas = canvas * (1 + tooth * (.040 + .05 * (1 - lum)) + fibre * .03 + pool * .030)
os.makedirs(out, exist_ok=True)
fw, fh = (1920, 1200) if size == 'desktop' else (860, 1862)
img = (np.clip(canvas, 0, 1)[..., ::-1] * 255)
if W > fw: img = cv2.resize(img, (fw, fh), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(out, f'{size}-{shot}.png'), img.round().astype(np.uint8))
