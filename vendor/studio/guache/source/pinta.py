"""The painter in motion, for the three sets. The still's own layers, every stroke pinned to a triangle (or to the painted sky) for the
whole shot; every noise read where the surface was in the approved still. It starts at the set's approved still and paints outwards.
python pinta.py <geo.npz> <dir with passes> <out dir> <1|2|3> <phone|desktop> <drawings in order: a-b | b-a | a,b> [--seca]   (--seca: his light as rendered, for comparison)"""
import sys, os, re, math, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/../../direction-guache/02-guache'; sys.path.insert(0, SRC); sys.path.insert(1, HERE)
from paleta import DIA, NOITE, SHOT, CEU
import acentos
from acentos import fbm, hexa
from roteiro import GAP, COVER, OV, VOO
from base import LREF, bank as put_bank, Geo
MATS = re.sub(r"['\n ]", '', open(SRC + '/formas.py').read().split('MATS = [')[1].split(']')[0]).split(','); IDX = {m: i for i, m in enumerate(MATS)}
isin = lambda mat, names: np.isin(mat, [IDX[m] for m in names])
lut_of = lambda P: np.array([[hexa(c) for c in P[m].split()] for m in MATS], np.float32)
#         w    L   step dry  alpha jit  seed tight
LAYERS = [(120, 300, 62, .25, .95, .020, 1, 1.), (62, 170, 34, .35, .95, .030, 2, .97), (30, 82, 17, .35, .95, .032, 3, .97), (15, 38, 9, .30, .95, .030, 4, 1.),
          (17, 60, 30, .95, .55, .02, 6, 1.), (34, 120, 70, 1.0, .5, .02, 7, 1.)]
NA = 96                                                   # stamp angles over half a turn (pintar.py has 24: these include them)
_st = {}


def stamp(L, w, seed, dry, a):
    k = (L, w, seed, dry, a % NA)
    if k not in _st:
        r_ = np.random.default_rng(seed); n = int(math.hypot(L, w)) + 4; n += n % 2
        v, u = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
        b0 = cv2.resize(r_.random((1, max(4, int(w * .55)))).astype(np.float32), (n, 1), interpolation=cv2.INTER_CUBIC)[0]
        al = cv2.resize(r_.random((max(4, int(w * .5)), 5)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
        t = math.pi * k[4] / NA; x = u * math.cos(t) + v * math.sin(t); y = -u * math.sin(t) + v * math.cos(t)
        iy = np.clip((y / w + .5) * (n - 1), 0, n - 1).astype(int); ix = np.clip((x / L + .5) * (n - 1), 0, n - 1).astype(int)
        b = b0[iy]; e = al[iy, ix]; endw = L * .5 * (1 - .28 * b)
        a_ = np.clip((w * .5 - np.abs(y) + (b - .5) * w * .12) / (w * .07 + .8), 0, 1) * np.clip((endw - np.abs(x)) / (L * .05 + .8), 0, 1)
        _st[k] = (a_ * np.clip((e * .6 + b * .4 + (1 - dry) - (x / L + .5) * dry * .55 - .22) * 4.5, 0, 1)).astype(np.float32)
    s = _st[k]; return s if a < NA else s[::-1, ::-1]


# ------------------------------------------------------------------ hand-placed paint that moves
_tr, _lay = acentos.traco, acentos.lay
def loaded(H, W, pts, seed, dry, bristles, upto):
    """acentos.traco, laid down as far as `upto` (0..1) of its length."""
    if upto <= 0: return np.zeros((H, W), np.float32)
    if upto >= 1: return _tr(H, W, pts, seed, dry, bristles)
    P, L = acentos.curve(pts, 200); a = _tr(H, W, pts, seed, dry, bristles); n = max(int(upto * 200), 2); m = np.zeros((H, W), np.uint8)
    for i in range(n - 1): cv2.line(m, tuple(int(v * 16) for v in P[i, :2]), tuple(int(v * 16) for v in P[i + 1, :2]), 255, max(3, int(P[i, 2] * 1.5)), cv2.LINE_AA, 4)
    return a * (m / 255.)
def accents(img, F, W, H, S, act):
    sky = F['region'] < 60; q = F['stars']; a = [np.zeros((H, W), np.uint8) for _ in range(3)]
    for x, y, rad, k, ang, c in q:
        y = y + float(F['sky']) * H
        if -9 < y < H + 9: cv2.ellipse(a[int(c)], (int(x * 16), int(y * 16)), (int(rad * 16), int(rad * k * 16)), ang, 0, 360, 255, -1, cv2.LINE_AA, 4)
    for m, col in zip(a, ('#FFE9A8', '#F9C48A', '#CFE8C4')): img = _lay(img, m.astype(np.float32) / 255 * sky, col, .95)
    v = F['voo']; pts = [(float(np.clip(x, -4, 5)) * W, float(np.clip(y, -4, 5)) * H, max(w, .6) * S) for x, y, w in v]; w0 = max(p[2] for p in VOO['phone' if H > W else 'desktop'][act]) * S
    fd = float(F['fade']); pts = [(x, y, w * (.30 + .70 * fd)) for x, y, w in pts]; st = loaded(H, W, pts, 12 if act == 2 else 13, .55 + .75 * (1 - fd), int(max(5, w0 / 2.2)), float(F['reveal']))
    if fd > .02: img = _lay(img, st * F['open'], '#FFE7A6', .92)
    if act == 3:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c = dict(S=S, xx=xx, yy=yy, W=W, H=H)
        for i, (x, y, r) in enumerate(acentos.ESBOCOS['phone' if H > W else 'desktop']):
            p = float(F['pencil'][i])
            if p <= 0: continue
            n = [0, 0]; N = 24 + (70 + i) % 2
            def t_(H_, W_, pts, seed=0, dry=.5, bristles=None): n[0] += 1; return loaded(H_, W_, pts, seed, dry, bristles, min(max(p * (N + 3) - (n[0] - 1), 0), 1))
            def l_(im, a_, col, k=1.): n[1] += 1; return _lay(im, a_, col, k * (min(p * 2, 1) if n[1] == 1 else float(np.clip(p * 3 - 2, 0, 1)) if n[1] == 2 else 1))
            acentos.traco, acentos.lay = t_, l_; img = acentos.lapis(img, c, x, y + float(F['sky']), r, 70 + i); acentos.traco, acentos.lay = _tr, _lay
    return img


# ------------------------------------------------------------------ the brushwork of one drawing (a worker)
def paint(tmp, dst):
    cv2.setNumThreads(1); F = dict(np.load(tmp)); os.remove(tmp); H, W = F['sub'].shape; S = float(F['S']); act = int(F['act'])
    flat, region, sub, detail = F['flat'], F['region'], F['sub'], F['detail']; canvas = flat * .35 + hexa(('#F2A07C', '#2B6A63', '#123A3C')[act - 1]) * .65
    def run(i):
        w, L, step, dry, alpha, jit, seed, tight = LAYERS[i]; q = F[f'p{i}']; col = F[f'c{i}']; ids = F[f'i{i}']
        for (y, x, a, k, al, t), c_, (rg, sb) in zip(q, col, ids):
            y, x = int(y), int(x); m = stamp(L * S, w * S, seed * 31 + int(k), dry, int(a)); n = m.shape[0]; y0, x0 = y - n // 2, x - n // 2
            ya, xa, yb, xb = max(y0, 0), max(x0, 0), min(y0 + n, H), min(x0 + n, W)
            if ya >= yb or xa >= xb: continue
            g = sub[ya:yb, xa:xb] == sb if t else region[ya:yb, xa:xb] == rg
            m = (m[ya - y0:yb - y0, xa - x0:xb - x0] * (alpha * al) * g)[..., None]; c = canvas[ya:yb, xa:xb]; c += (c_ - c) * m
    for i in range(4): run(i)
    m = np.clip(cv2.GaussianBlur((detail > .30).astype(np.float32), (0, 0), 4 * S) * .62 * (.75 + .5 * F['n15']), 0, .8)[..., None]
    canvas = canvas * (1 - m) + flat * m
    canvas = canvas.astype(np.float32); run(4); run(5)
    l = F['line'][..., None] * .9; canvas = canvas * (1 - l) + hexa('#0D2227') * l
    k_ = F['spin'][..., None]; canvas = canvas * (1 - k_) + hexa('#FBF0CC') * k_
    if act > 1: canvas = accents(canvas, F, W, H, S, act)
    lum = canvas.mean(2, keepdims=True); tooth = (fbm(H, W, 3.2 * S + .6, 19) * .6 + fbm(H, W, 1.6 * S + .5, 20) * .4)[..., None]
    fibre = cv2.GaussianBlur(np.random.default_rng(21).normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=5 * S + .3, sigmaY=.6)[..., None]
    pool = fbm(H, W, 240 * S, 22)[..., None] * .5 + fbm(H, W, 45 * S, 23)[..., None] * .5
    canvas = canvas * (1 + tooth * (.040 + .05 * (1 - lum)) + fibre * .03 + pool * .030)
    img = np.clip(canvas, 0, 1)[..., ::-1] * 255; fw, fh = (860, 1862) if H > W else (1920, 1200)
    if W > fw: img = cv2.resize(img, (fw, fh), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, img.round().astype(np.uint8)); return dst


# ------------------------------------------------------------------ what each drawing shows, and where its strokes are
def star_list(sky, H, W, S, act):
    """The still's own stars (same draws, same skips), the ones its shapes hid, and those of the dark between the two sets: x, y on the painted sky."""
    r = np.random.default_rng(5 if act == 2 else 6); q = np.random.default_rng(66); o = []; ymax = .20 if act == 2 else 1.
    for i in range(230 if act == 2 else 520):
        x, y = r.random() * W, r.random() ** (1.0 if ymax >= 1 else 1.3) * ymax * H; k = r.random(); rad = (1.3 + 2.4 * k ** 5 * 1.6) * S * 1.2; on = sky[int(min(y, H - 1)), int(min(x, W - 1))]
        g = r if on else q; o.append((x, y, rad, g.uniform(.7, 1), g.uniform(0, 180), i % 3)) if on or act == 3 else None
    g = np.random.default_rng(77)
    for i in range(640): k = g.random(); o.append((g.random() * W, (1 + g.random() * (GAP - 1) - (GAP if act == 2 else 0)) * H, (1.3 + 2.4 * k ** 5 * 1.6) * S * 1.2, g.uniform(.7, 1), g.uniform(0, 180), i % 3))
    return np.array(o)
def exr_size(p):
    import OpenEXR; h = OpenEXR.File(p, header_only=True).header()['dataWindow']; return int(h[1][1] - h[0][1] + 1), int(h[1][0] - h[0][0] + 1)
def main():
    import OpenEXR
    gp_, d, out, act, size, fr = sys.argv[1:7]; act = int(act); screen = False; os.makedirs(out, exist_ok=True); shot = ('montanha', 'subida', 'espaco')[act - 1]; LUT = lut_of(SHOT[shot]); BANK = (lut_of(DIA)[IDX['nuvem']], lut_of(NOITE)[IDX['nuvem']])
    if ',' in fr or '-' not in fr: frames = [int(k) for k in fr.split(',')]
    else: a, b = map(int, fr.split('-')); frames = list(range(a, b + 1)) if a <= b else list(range(a, b - 1, -1))
    geo = Geo(gp_); H, W = exr_size(f'{d}/d{frames[0]:03d}.exr'); S = W / (2150 if size == 'phone' else 2880); lens0 = geo.info['lens']; FPX0 = H * lens0 / 24; C0 = geo.cam0
    V0 = geo.V0.copy(); TRI = geo.tri; TMAT = geo.mat; TOBJ = geo.obj; onbank = np.zeros(len(V0), bool); ondrone = np.zeros(len(V0), bool); slow = np.zeros(len(V0), bool)
    for _, a, b, _ in geo.parts.get('bank', []): V0[a:b] = put_bank(V0[a:b], 0., lens0, size, C0); onbank[a:b] = True
    for k in ('drone', 'blade0', 'blade1', 'blade2', 'blade3'):
        for _, a, b, _ in geo.parts[k]: ondrone[a:b] = True
    MV = np.load(f'{d}/v{frames[0]:03d}.npz')['moving']; TBANK, TDRONE = onbank[TRI[:, 0]], ondrone[TRI[:, 0]]
    movv = np.zeros(len(V0), bool)
    for a, b in MV: movv[a:b] = True
    TMOV = movv[TRI[:, 0]]
    def project(P, C, F_=None):
        F_ = F_ or FPX0; q = (P - C[:3, 3]) @ C[:3, :3]; z = np.maximum(-q[..., 2], 1e-3); return np.clip(W / 2 + F_ * q[..., 0] / z - .5, -4 * W, 5 * W), np.clip(H / 2 - F_ * q[..., 1] / z - .5, -4 * H, 5 * H), z
    e = V0[TRI]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; vw = e.mean(1) - C0[:3, 3]
    FACE0 = np.abs((fn * vw).sum(1)) / np.linalg.norm(vw, axis=1); del e, fn, vw   # how squarely a triangle faced the approved still
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); fields = {}
    lat = np.random.default_rng(99).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    def n3(P, cell, seed):
        o = 0; a = 1.; tt = 0.
        for k in range(3):
            q = P / (cell / 2 ** k) + seed * 7.31; i = np.floor(q).astype(int); f = (q - i).astype(np.float32); f = f * f * (3 - 2 * f); v = 0
            for c in range(8):
                b = (c & 1, c >> 1 & 1, c >> 2 & 1); w = np.prod([f[:, j] if b[j] else 1 - f[:, j] for j in range(3)], axis=0); v = v + w * lat[tuple((i[:, j] + b[j]) & 31 for j in range(3))]
            o = o + v * a; tt += a; a *= .5
        return o / tt * 1.9
    def ch(p): return {k.split('.', 1)[1]: c.pixels.astype(np.float32) for q in OpenEXR.File(p, separate_channels=True).parts for k, c in q.channels.items()}

    from luz import Luz; luz = Luz(geo, d, frames, H, W) if act == 1 and '--seca' not in sys.argv else None; stars = None
    layers = [None] * 6; pool = ProcessPoolExecutor(5); jobs = []; prev = None
    for nf, f in enumerate(frames):
        t0 = time.time(); first = nf == 0 or screen; L, Q = ch(f'{d}/l{f:03d}.exr'), ch(f'{d}/d{f:03d}.exr'); z = np.load(f'{d}/v{f:03d}.npz'); CM = z['cam']; FPX = H * float(z['lens']) / 24; SKY = float(z['sky']) if act > 1 else 0.
        Vt = V0.copy(); o = 0
        for a, b in MV: Vt[a:b] = z['v'][o:o + b - a]; o += b - a
        fid = Q[[k for k in Q if k.startswith('fid')][0]].round().astype(np.int32) - 1; sk = fid < 0; Pm = np.dstack([Q['Position.' + k] for k in 'XYZ']).astype(np.float32)
        mv = np.zeros((H, W), bool); mv[~sk] = TMOV[fid[~sk]]
        # where each pixel's surface was in the approved still
        def attach(tri, P):
            a, b, c = (Vt[TRI[tri, k]] for k in range(3)); u, v, w = b - a, c - a, P - a; uu, uv, vv, wu, wv = (np.einsum('ij,ij->i', p, q) for p, q in ((u, u), (u, v), (v, v), (w, u), (w, v)))
            D = np.maximum(uu * vv - uv * uv, 1e-18); return np.stack([(vv * wu - uv * wv) / D, (uu * wv - uv * wu) / D], 1)
        at = lambda V, tri, b: V[TRI[tri, 0]] + b[:, :1] * (V[TRI[tri, 1]] - V[TRI[tri, 0]]) + b[:, 1:] * (V[TRI[tri, 2]] - V[TRI[tri, 0]])
        W0 = Pm.copy()
        if mv.any(): W0[mv] = at(V0, fid[mv], np.clip(attach(fid[mv], Pm[mv].astype(np.float64)), -.5, 1.5))
        ray = np.stack([(xx[sk] + .5 - W / 2) / FPX, -(yy[sk] + .5 - H / 2) / FPX, -np.ones(sk.sum())], 1) @ CM[:3, :3].T; W0[sk] = CM[:3, 3] + ray * 90   # the sky is a painted cloth 90 m away
        if luz: luz.slow(f, fid, L)
        if act > 1: W0[sk] = 0
        ux, uy, _ = project(W0.astype(np.float64), C0); ux, uy = ux.astype(np.float32), uy.astype(np.float32)
        if act > 1: ux[sk] = xx[sk]; uy[sk] = yy[sk] - SKY * H
        if screen: ux, uy = xx.copy(), yy.copy()
        # a moving thing takes its own edge wobble a few pixels past its outline
        ox, oy = ux, uy
        if mv.any() and not screen:
            dist, lab = cv2.distanceTransformWithLabels((~mv).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(mv); o = np.zeros((lab.max() + 1, 2), int); o[lab[ys, xs]] = np.stack([ys, xs], 1)
            r = (dist > 0) & (dist < 9); c = o[lab[r]]; ox, oy = ux.copy(), uy.copy(); ox[r] = ux[c[:, 0], c[:, 1]] + xx[r] - c[:, 1]; oy[r] = uy[c[:, 0], c[:, 1]] + yy[r] - c[:, 0]
        def fld(scale, seed):
            if (scale, seed) not in fields: fields[(scale, seed)] = fbm(H, W, scale * S, seed)
            return fields[(scale, seed)]
        rs = lambda a, x, y: cv2.remap(a, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        m0 = np.zeros((H, W), np.int32); m0[~sk] = TMAT[fid[~sk]]
        dx = rs(fld(90, 1), ox, oy) * 5.5 * S + rs(fld(16, 2), ox, oy) * 2.4 * S; dy = rs(fld(90, 3), ox, oy) * 5.5 * S + rs(fld(16, 4), ox, oy) * 2.4 * S
        hero = isin(m0, ('pele', 'tinta', 'lente', 'latao', 'maca', 'branco', 'polpa', 'fio', 'janela', 'andaime', 'concreto', 'papel', 'anel')); soft = 1 - .55 * cv2.GaussianBlur(hero.astype(np.float32), (0, 0), 9 * S)
        dx *= soft; dy *= soft; mx, my = xx + dx, yy + dy; ix, iy = np.clip(mx.round(), 0, W - 1).astype(np.int32), np.clip(my.round(), 0, H - 1).astype(np.int32)
        lin = lambda a: cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fid = fid[iy, ix]; sky = fid < 0; mat = m0[iy, ix]; obj = np.zeros((H, W), np.int32); obj[~sky] = TOBJ[fid[~sky]]; Pw = Pm[iy, ix]; bk = np.zeros((H, W), bool); bk[~sky] = TBANK[fid[~sky]]; dr_ = np.zeros((H, W), bool); dr_[~sky] = TDRONE[fid[~sky]]
        if act == 1 and float(z['t']) > .5:                         # the coat hangs open over the waistcoat, as in the still; the gap widens to the hem
            q = W0[iy, ix]; zz = q[..., 2]; cx = np.interp(zz, [.55, .84, 1.06, 1.19], [.05, .055, 0, -.05]); gap = np.interp(zz, [.50, .70, .95, 1.10, 1.17], [.062, .048, .026, .020, .034]) * (1 + .25 * np.sin(zz * 23)) * float(np.clip((float(z['t']) - .6) / .5, 0, 1))
            mat[(mat == IDX['casaco']) & (np.abs(q[..., 1]) < gap) & (q[..., 0] < cx - .05) & (zz > .45) & (zz < 1.2)] = IDX['calca']
        Z = np.where(sky, 1e5, -((Pw - CM[:3, 3].astype(np.float32)) @ CM[:3, 2].astype(np.float32))).astype(np.float32)
        R, Gc, B = (lin(L['Combined.' + k]) for k in 'RGB'); N = np.dstack([lin(Q['Normal.' + k]) for k in 'XYZ'])
        nx, ny = (ux[iy, ix] - (ix - xx)).astype(np.float32), (uy[iy, ix] - (iy - yy)).astype(np.float32)
        # surfaces that were edge-on in the still get the same kind of noise from space instead of a smear
        g = np.ones((H, W), np.float32); mw = np.zeros((H, W), bool); mw[~sky] = TMOV[fid[~sky]]
        if not screen: g[mw] = np.clip((FACE0[fid[mw]] - .12) / .28, 0, 1)
        g = cv2.GaussianBlur(g, (0, 0), 1.5); poor = mw & (g < .98); Wp = W0[iy, ix][poor].astype(np.float64); gp = g[poor]
        def noise(scale, seed):
            a = rs(fld(scale, seed), nx, ny)
            if len(Wp): a[poor] = a[poor] * gp + n3(Wp, scale * S / FPX0 * (7.4 if act == 1 else 22.), seed) * (1 - gp)
            return a
        # 2. tones, 3. sky: pintar.py
        rag = noise(26, 5) * .075 + noise(7, 6) * .05; plain = isin(mat, ('pico', 'pico2', 'neve', 'longe', 'longe2', 'nuvem', 'nuvem2'))
        rag = np.where(plain, rag * .35 + noise(150, 24) * .05, rag).astype(np.float32); r = cv2.bilateralFilter(R, 7, .12, 5 * S + 1) + rag; gg = cv2.GaussianBlur(Gc, (0, 0), 3 * S + .1) + rag * .6
        tone = np.ones((H, W), np.int32); tone[gg < .40] = 0; tone[r > .17] = 2; tone[r > .40] = 3; tone[r > .90] = 4
        big = isin(mat, ('pico', 'pico2', 'neve', 'longe', 'longe2')); tone[big & (tone == 4) & (r < .97)] = 3; q = N @ CM[:3, :3].astype(np.float32); q[..., 2] *= float(z['lens']) / LREF[size]; q /= np.linalg.norm(q, axis=2)[..., None] + 1e-6; cl = bk | (isin(mat, ('nuvem', 'nuvem2')) if act == 2 else False)      # cloud: cream crowns, bellies that melt
        q = np.where(bk, q[..., 1] * .8 - q[..., 0] * .45, N[..., 2] * .8 - N[..., 0] * .45) + rag * 1.3; tone = np.where(cl, 1 + (q > -.20) + (q > .30).astype(int) + (q > .66), tone).astype(np.int32); big |= cl; tone[(B + rag > .30) & (tone <= 1) & ~sky & ~big] = 2
        if act == 3: tone[(r > .17) & (r < .30) & ~sky] = 2
        u = f - (COVER[size] + (OV - 1) / 2) if act == 1 else f - (OV - 1) / 2; u = np.clip((u + 3) / 7, 0, 1); BL = BANK[0] * (1 - u) + BANK[1] * u; flat = LUT[mat, tone]; flat[bk] = BL[tone[bk]]
        wob = noise(420, 8) * .035 + noise(90, 9) * .012; yn = ny / H + wob + ((nx / W - .5) * (.145 if size == 'desktop' else .032) if act == 2 else 0); band = np.zeros((H, W), np.int32); skyc = np.zeros((H, W, 3), np.float32)
        for i, (y0, c) in enumerate([[], [], [(-9, '#0B2A2E'), (1.15 - GAP, '#071D22')], []][act] + CEU[shot] + [[], [], [], [(1.15, '#071D22')]][act]): m = yn >= y0 if i else np.ones((H, W), bool); skyc[m] = hexa(c); band[m] = i
        flat[sky] = skyc[sky]; region = np.where(sky, band + 1, obj * 64 + mat * 7 + 100)
        if act == 1:
            cx, cy, rs_ = (.17, .47, .085) if size == 'phone' else (.115, .50, .042)
            for rr, col, rid, w in ((rs_ * 2, '#FBE08F', 41, .10), (rs_, '#FFF6CF', 42, .03)):
                m = sky & (np.hypot(nx - cx * W, ny - cy * H) + noise(60, rid) * rr * W * w < rr * W); flat[m] = hexa(col); region[m] = rid
        if act == 2:                                                # air between here and the horizon
            far = isin(mat, ('nuvem', 'nuvem2', 'mar')) & ~bk; mid = isin(mat, ('pico2', 'neve', 'longe', 'longe2')) & (Z > 45); k = np.clip((np.log(np.maximum(Z, 1)) - math.log(38)) / (math.log(330) - math.log(38)) + noise(70, 44) * .05, 0, 1); k = np.round(k * 5) / 5
            kk = (k * (.88 * far + .45 * mid))[..., None]; flat = (flat * (1 - kk) + hexa('#FBBB80') * kk).astype(np.float32); region = region + (np.where(far, k * 5, 0)).astype(np.int32) * 7919
        if act == 3:                                                # the river of thin paint
            t = (ny / H - .5) + (nx / W - .5) * (.62 if size == 'desktop' else .55) * (1 if size == 'desktop' else -1) + noise(520, 45) * .16 + noise(70, 46) * .025
            for w, col, i in ((.26, '#0B2C31', 51), (.165, '#0F3A3D', 52), (.085, '#17494A', 53), (.016, '#2A2238', 54)): m = sky & (np.abs(t + .02 * i - 1.04) < w); flat[m] = hexa(col); region[m] = i
        sub = region * 8 + np.where(sky, 0, tone)
        a = np.arctan2(-N[..., 2], N[..., 0]); ang = np.where(big, a + .35 * noise(120, 11), a + math.pi / 2); ang = np.where(isin(mat, ('chao', 'nuvem', 'nuvem2', 'mar') if act == 2 else ('chao',) if act == 1 else ('chao', 'nuvem', 'nuvem2')) | bk, noise(100, 12) * .6, ang); ang = np.where(sky, noise(500, 13) * .8 + noise(120, 14) * .25 + (-.12 if act < 3 else .6 * np.sin(nx / W * 5) + .5), ang)
        detail = cv2.GaussianBlur((cv2.morphologyEx(sub.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0).astype(np.float32), (0, 0), 9 * S)
        lit = (tone >= 3) & ~sky & ~big & ~isin(mat, ('nuvem', 'nuvem2', 'tela', 'janela', 'branco')); mt = big & (tone >= 3); hi = LUT[mat, np.minimum(tone + 1, 4)]; hi[bk] = BL[np.minimum(tone[bk] + 1, 4)]
        lo_ = S < .5
        def cond(i, y, x, on):                             # where a layer paints; a stroke already there holds on a little longer
            h = np.where(on, .05, 0.); D = detail[y, x]
            return (D < .16 + h, D < .36 + h, (D > .06 - h * .8) | lo_, D > .20 - h, lit[y, x], mt[y, x])[i]
        # ---- the strokes
        F = dict(flat=flat, region=region, sub=sub, detail=detail, S=S, act=act); total = born = 0; keyobj = np.where(sky, 0, obj); nobj = int(TOBJ.max()) + 1
        for i, (w, Ln, step, dry, alpha, jit, seed, tight) in enumerate(LAYERS):
            fl = hi if i >= 4 else flat
            def make(q, r_, ja=None, pick=None, tt=None, key=None, coin=None):
                n = len(q); y, x = q[:, 0], q[:, 1]; tr = fid[y, x]; s = dict(tri=tr, off=np.zeros((n, 2)), ja=ja if ja is not None else r_.normal(0, 1, (n, 5)), pick=pick if pick is not None else r_.integers(0, 9, n), tt=tt if tt is not None else r_.random(n) < tight, key=key if key is not None else r_.random(n), coin=coin if coin is not None else r_.random(n) < .5)
                s['a0'] = np.round((ang[y, x] + s['ja'][:, 0] * .16) / math.pi * 24) % 24 * math.pi / 24; b = np.zeros((n, 2)); db = np.zeros((n, 2)); k = tr >= 0; P = Pw[y, x].astype(np.float64)
                if k.any():
                    b[k] = attach(tr[k], P[k]); u = Vt[TRI[tr[k], 1]] - Vt[TRI[tr[k], 0]]; v = Vt[TRI[tr[k], 2]] - Vt[TRI[tr[k], 0]]; nn = np.cross(u, v); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-15
                    dr = np.stack([np.cos(s['a0'][k]), -np.sin(s['a0'][k]), np.zeros(k.sum())], 1) @ CM[:3, :3].T; vd = P[k] - CM[:3, 3]; vd /= np.linalg.norm(vd, axis=1)[:, None]      # the stroke's direction, laid on the surface along the line of sight
                    den = np.einsum('ij,ij->i', vd, nn); den = np.where(np.abs(den) < .08, np.where(den < 0, -.08, .08), den); dr -= vd * (np.einsum('ij,ij->i', dr, nn) / den)[:, None]; db[k] = attach(tr[k], Vt[TRI[tr[k], 0]] + dr * .002)
                s['b'] = b; s['db'] = db; s['w'] = W0[iy[y, x], ix[y, x]].astype(np.float64) if act == 1 else np.stack([x, y - SKY * H, 0 * x], 1).astype(np.float64); s['al'] = np.zeros(n); s['col'] = fl[y, x].astype(np.float64); s['rg'] = region[y, x]; s['sb'] = sub[y, x]; s['seen'] = np.ones(n, bool); s['da'] = np.zeros(n)
                s['ob'] = keyobj[y, x]; py, px, _, da = place(s); s['off'] = np.stack([y - py, x - px], 1); s['da'] = -da; return s
            def place(s):
                n = len(s['tri']); k = s['tri'] >= 0; P = np.empty((n, 3)); P2 = np.empty((n, 3))
                if k.any(): P[k] = at(Vt, s['tri'][k], s['b'][k]); P2[k] = P[k] + s['db'][k][:, :1] * (Vt[TRI[s['tri'][k], 1]] - Vt[TRI[s['tri'][k], 0]]) + s['db'][k][:, 1:] * (Vt[TRI[s['tri'][k], 2]] - Vt[TRI[s['tri'][k], 0]])
                P[~k] = s['w'][~k]; P2[~k] = s['w'][~k]; sx, sy, zz = project(P, CM, FPX); tx, ty, _ = project(P2, CM, FPX)
                if act > 1: sx[~k] = P[~k, 0]; sy[~k] = P[~k, 1] + SKY * H; tx[~k], ty[~k] = sx[~k], sy[~k]
                da = np.where(k, np.arctan2(ty - sy, tx - sx) - s['a0'], 0); px, py = sx, sy
                for _ in range(2): jy, jx = np.clip(py.round(), 0, H - 1).astype(int), np.clip(px.round(), 0, W - 1).astype(int); px, py = sx - dx[jy, jx], sy - dy[jy, jx]
                s['P'] = P; s['z'] = zz; return py + s['off'][:, 0], px + s['off'][:, 1], zz, da + s['da']
            if first:
                r_ = np.random.default_rng(seed); ys, xs = np.mgrid[0:H:step * S, 0:W:step * S]; q = np.stack([ys.ravel(), xs.ravel()], 1) + r_.uniform(-.6, .6, (ys.size, 2)) * step * S
                q = q[(q[:, 0] >= 0) & (q[:, 0] < H) & (q[:, 1] >= 0) & (q[:, 1] < W)].astype(int); r_.shuffle(q); coin = np.random.default_rng(7).random((H, W))[q[:, 0], q[:, 1]] < .5
                ok = cond(i, q[:, 0], q[:, 1], np.zeros(len(q), bool)) & (coin | (i != 4)); n = ok.sum(); ja = r_.normal(0, 1, (n, 5)); pick = r_.integers(0, 9, n); tt = r_.random(n) < tight; r2 = np.random.default_rng(1000 + seed); m = len(q)
                J = r2.normal(0, 1, (m, 5)); J[ok] = ja; K_ = r2.integers(0, 9, m); K_[ok] = pick; T_ = r2.random(m) < tight; T_[ok] = tt; O = r2.random(m); O[ok] = np.arange(n) / max(n, 1); s = make(q, r2, J, K_, T_, O, coin); s['al'][ok] = 1; py, px, _, da = place(s); layers[i] = s; vis = np.ones(m, bool); y, x = q[:, 0], q[:, 1]; keep = vis
            else:
                s = layers[i]; r2 = np.random.default_rng([seed, f, 5]); py, px, zz, da = place(s); y, x = py.round().astype(int), px.round().astype(int); ins = (y >= 0) & (y < H) & (x >= 0) & (x < W); yc, xc = np.clip(y, 0, H - 1), np.clip(x, 0, W - 1)
                k = s['tri'] >= 0; same = keyobj[yc, xc] == s['ob']; near = np.linalg.norm(Pw[yc, xc] - s['P'], axis=1) < 9 * zz / FPX + .012; vis = ins & same & (near | ~k)
                cov = (ins & ~same & (Z[yc, xc] < zz)) | (~ins & (np.abs(y - H / 2) < H / 2 + Ln * S) & (np.abs(x - W / 2) < W / 2 + Ln * S))
                if k.any():
                    t = TRI[s['tri'][k]]; nn = np.cross(Vt[t[:, 1]] - Vt[t[:, 0]], Vt[t[:, 2]] - Vt[t[:, 0]]); vd = s['P'][k] - CM[:3, 3]; fc = np.einsum('ij,ij->i', nn, vd); n0 = np.cross(V0[t[:, 1]] - V0[t[:, 0]], V0[t[:, 2]] - V0[t[:, 0]]); s.setdefault('sg', np.zeros(len(k)))
                    sg = np.sign(fc); q_ = np.zeros(len(k)); q_[k] = sg; new = s['sg'] == 0; s['sg'] = np.where(new, q_, s['sg']); cov &= (q_ == s['sg']) | ~k                     # turned away: not merely behind something
                on = s['al'] > 0; want = np.where(vis, cond(i, yc, xc, on) & (s['coin'] | (i != 4)), cov & on)
                s['al'] = np.clip(s['al'] + np.clip(want - s['al'], -.5, .5), 0, 1); c_ = fl[yc, xc]; s['col'] = np.where(vis[:, None], s['col'] + (c_ - s['col']) * np.where(on, .65, 1.)[:, None], s['col'])
                s['rg'] = np.where(vis, region[yc, xc], s['rg']); s['sb'] = np.where(vis, sub[yc, xc], s['sb'])
                # keep the screen evenly covered: new strokes where a surface shows up, fewer where it draws together
                C = max(int(round(3 * step * S)), 4); gw = W // C + 1; cell = (yy // C * gw + xx // C).astype(np.int64) * nobj + keyobj; nc = (H // C + 1) * gw * nobj; area = np.bincount(cell.ravel(), minlength=nc); cnt = np.bincount(cell[yc[vis], xc[vis]], minlength=nc); full = cnt * (step * S) ** 2 / np.maximum(area, 1)
                kill = np.zeros(len(y), bool); rr = full[cell[yc, xc]]; kill[vis] = ((rr > 2.2) & (area[cell[yc, xc]] > 4 * (step * S) ** 2) & (r2.random(len(y)) < 1 - 1.5 / np.maximum(rr, 1)))[vis]; keep = ~kill & (vis | cov | (s['al'] > 0) | (np.abs(y - H / 2) < H)); s['al'][kill] = 0
                ys, xs = np.mgrid[0:H:step * S, 0:W:step * S]; q = np.stack([ys.ravel(), xs.ravel()], 1) + r2.uniform(-.6, .6, (ys.size, 2)) * step * S; q = q[(q[:, 0] >= 0) & (q[:, 0] < H) & (q[:, 1] >= 0) & (q[:, 1] < W)].astype(int); lack = 1 - full[cell[q[:, 0], q[:, 1]]]
                q = q[(lack > .4) & (r2.random(len(q)) < lack)]
                if len(q):
                    nw = make(q, r2); nw['al'] = (cond(i, q[:, 0], q[:, 1], np.zeros(len(q), bool)) & (nw['coin'] | (i != 4))).astype(float); nw['sg'] = np.zeros(len(q)); s.setdefault('sg', np.zeros(len(y))); born += len(q); place(nw)
                    y, x, da = np.r_[y, q[:, 0]], np.r_[x, q[:, 1]], np.r_[da, np.zeros(len(q))]; keep = np.r_[keep, np.ones(len(q), bool)]; s = {k: np.concatenate([s[k], nw[k]]) for k in s}; layers[i] = s
            dr = s['al'] > 0; o = np.flatnonzero(dr)[np.argsort(s['key'][dr], kind='stable')]; an = np.round((s['a0'] + da)[o] / math.pi * NA).astype(int) % (2 * NA)
            col = s['col'][o] * (1 + s['ja'][o, 1:2] * jit) + s['ja'][o, 2:5] * jit * .35
            F[f'p{i}'] = np.stack([y[o], x[o], an, s['pick'][o], s['al'][o], s['tt'][o]], 1).astype(np.float32); F[f'c{i}'] = col.astype(np.float32); F[f'i{i}'] = np.stack([s['rg'][o], s['sb'][o]], 1); total += len(o)
            if not first: layers[i] = {k: v[keep] for k, v in s.items()}
        # 6. ink
        fig = ~sky & ~big & ~isin(mat, ('nuvem', 'nuvem2', 'chao', 'grama', 'longe', 'longe2', 'fio') + (('mar',) if act == 2 else ())); zl = np.log(np.clip(Z, .01, 1e4)).astype(np.float32); ed = np.zeros((H, W), np.float32); om = obj * 64 + mat
        for ax in (0, 1): ed = np.maximum(ed, ((np.roll(om, 1, ax) != om) & (fig | np.roll(fig, 1, ax)) & (np.abs(np.roll(zl, 1, ax) - zl) > .004)).astype(np.float32))
        ed[:2] = 0; ed[:, :2] = 0; wl = (2.4 if act == 1 else 1.7) * S; line = cv2.GaussianBlur(ed, (0, 0), wl) * wl * 2.5; press = np.clip(cv2.GaussianBlur((tone <= 1).astype(np.float32), (0, 0), 8 * S) * 1.25 - .22 + .55 * noise(60, 17), 0, 1)
        F['spin'] = np.zeros((H, W), np.float32)
        SP = float(z['spin'])
        if SP > 0:
            for i, D_ in enumerate(z['disc']):
                px, py, _ = project(D_, CM, FPX); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.stack([px, py], 1).round().astype(np.int32)], 255, cv2.LINE_AA); cx, cy = px.mean(), py.mean(); A_ = np.stack([px - cx, py - cy], 1); J_ = np.linalg.pinv(np.stack([A_[0], A_[10]], 1))
                yb, xb = np.nonzero(m); uv = np.stack([xb - cx, yb - cy], 1) @ J_.T; rr = np.hypot(uv[:, 0], uv[:, 1]); th = np.arctan2(uv[:, 1], uv[:, 0]) + i + f * 2.4
                br = np.sin(rr * 46 + i) * .5 + .5; w_ = (.30 + .34 * (np.cos(th * 2) * .5 + .5) ** 2) * np.clip(br * 1.3 + .25, 0, 1) * np.clip(rr * 5, 0, 1); F['spin'][yb, xb] = np.maximum(F['spin'][yb, xb], w_ * m[yb, xb] / 255 * SP * (~bk[yb, xb]))
            line = line * ~cv2.dilate((np.isin(mat, [IDX['helice']]) | (F['spin'] > 0) & isin(mat, ('madeira2',))).astype(np.uint8), np.ones((9, 9))).astype(bool)
        F['line'] = np.clip((line * press - .32) * 3.2, 0, 1) * (.86 + .14 * np.sign(noise(5, 18))); F['n15'] = noise(12, 15)
        if act > 1:
            if stars is None: stars = star_list(sky, H, W, S, act)
            F.update(stars=stars, sky=SKY, voo=z['voo'], reveal=float(z['reveal']), fade=float(z['fade']) if act == 2 else 1., open=(~dr_ & ~bk) if act == 2 else sky, pencil=z['pencil'] if act == 3 else np.zeros(2))
        if '--uv' in sys.argv: q = (430, 931); k = 1290 / W; np.savez(f'{out}/uv{f:03d}.npz', ux=cv2.resize(ux, q, interpolation=cv2.INTER_NEAREST) * k, uy=cv2.resize(uy, q, interpolation=cv2.INTER_NEAREST) * k, mv=cv2.resize(mv.astype(np.uint8), q, interpolation=cv2.INTER_NEAREST) > 0)
        tmp = f'{out}/tmp{f:03d}.npz'; np.savez(tmp, **F); jobs.append(pool.submit(paint, tmp, f'{out}/{f:03d}.png')); print(f'{f} strokes {total} new {born} {time.time() - t0:.1f}s', flush=True)
        while sum(not j.done() for j in jobs) > 6: time.sleep(.1)
    for j in jobs: j.result()
    pool.shutdown()


if __name__ == '__main__': main()
