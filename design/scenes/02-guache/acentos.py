"""Hand-placed paint: noise, the long bristle stroke, and what each shot gets on top of the model
(sun, stars, the flight stroke, the pencilled planets)."""
import math, numpy as np, cv2
NOISE = {}


def hexa(c):
    c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def fbm(H, W, scale, seed, oct=3):
    """Smooth noise about -1..1, features `scale` px wide."""
    o = np.zeros((H, W), np.float32); r = np.random.default_rng(seed); a = 1; s = max(scale, 1); t = 0
    for _ in range(oct):
        g = r.uniform(-1, 1, (int(H / s) + 4, int(W / s) + 4)).astype(np.float32)
        big = cv2.resize(g, (int(g.shape[1] * s), int(g.shape[0] * s)), interpolation=cv2.INTER_CUBIC)
        o += big[int(s):int(s) + H, int(s):int(s) + W] * a; t += a; a *= .5; s = max(s / 2, 1)
    return o / t * 1.5


def curve(pts, n=400):
    """Catmull-Rom through rows of numbers, evenly sampled."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [p[-2][None]])
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(o[:, :2], axis=0).T))]
    q = np.linspace(0, L[-1], n); return np.stack([np.interp(q, L, o[:, k]) for k in range(o.shape[1])], 1), L[-1]


def traco(H, W, pts, seed=0, dry=.5, bristles=None):
    """One long loaded stroke: pts are (x px, y px, width px). Returns its coverage 0..1."""
    P, L = curve(pts, max(60, int(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) / 5)))
    r = np.random.default_rng(seed); n = len(P); d = np.gradient(P[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
    nor = np.stack([-d[:, 1], d[:, 0]], 1); wmax = P[:, 2].max(); k = bristles or int(max(5, wmax / 2.2))
    a = np.zeros((H, W), np.uint8); tone = r.random(k)
    for i in range(k):
        v = (i + .5) / k - .5
        load = cv2.resize(r.random((1, max(4, int(L / 90)))).astype(np.float32), (n, 1), interpolation=cv2.INTER_CUBIC)[0]
        s = np.linspace(0, 1, n)
        on = load * .55 + tone[i] * .45 > dry * (.25 + .75 * s ** 1.4) * (1 + .5 * abs(v) * 2) - .02
        e0, e1 = r.uniform(0, .025), 1 - r.uniform(0, .07)
        on &= (s > e0) & (s < e1)
        q = P[:, :2] + nor * (v * P[:, 2])[:, None]
        th = np.maximum(P[:, 2] / k * 1.7, 1)
        for j in np.flatnonzero(on[:-1] & on[1:]):
            cv2.line(a, tuple(int(c * 16) for c in q[j]), tuple(int(c * 16) for c in q[j + 1]), 255, max(1, int(round(th[j]))), cv2.LINE_AA, 4)
    return a.astype(np.float32) / 255


def lay(img, a, col, k=1.0):
    a = (a * k)[..., None]; return img * (1 - a) + hexa(col) * a


def antes(shot, size, flat, region, sky, c):
    """Shapes that belong to the sky and go under the brush."""
    S, W, H, xx, yy = c['S'], c['W'], c['H'], c['xx'], c['yy']; desk = size == 'desktop'
    def disc(cx, cy, r, col, rid, w=.03):
        nonlocal flat, region
        d = np.hypot(xx - cx * W, yy - cy * H) + fbm(H, W, 60 * S, rid) * r * W * w
        m = sky & (d < r * W); flat[m] = hexa(col); region[m] = rid
    if shot == 'montanha':
        cx, cy, r = (.115, .50, .042) if desk else (.17, .47, .085)
        disc(cx, cy, r * 2.0, '#FBE08F', 41, .10); disc(cx, cy, r, '#FFF6CF', 42)
    if shot == 'subida':                       # air between here and the horizon: far cloud melts into the last light
        far = np.isin(c['mat'], [c['IDX'][m] for m in ('nuvem', 'nuvem2', 'mar')]); mid = np.isin(c['mat'], [c['IDX'][m] for m in ('pico2', 'neve', 'longe', 'longe2')]) & (c['Z'] > 45)
        k = np.clip((np.log(np.maximum(c['Z'], 1)) - math.log(38)) / (math.log(330) - math.log(38)) + fbm(H, W, 70 * S, 44) * .05, 0, 1); k = np.round(k * 5) / 5
        kk = (k * (.88 * far + .45 * mid))[..., None]; flat = flat * (1 - kk) + hexa('#FBBB80') * kk
        region = region + (np.where(far, k * 5, 0)).astype(np.int32) * 7919
    if shot == 'espaco':                       # a river of thin paint behind the worlds
        t = (yy / H - .5) + (xx / W - .5) * (.62 if desk else .55) * (1 if desk else -1) + fbm(H, W, 520 * S, 45) * .16 + fbm(H, W, 70 * S, 46) * .025
        for w, col, i in ((.26, '#0B2C31', 51), (.165, '#0F3A3D', 52), (.085, '#17494A', 53), (.016, '#2A2238', 54)):
            m = sky & (np.abs(t + .02 * i - 1.04) < w); flat[m] = hexa(col); region[m] = i
    return flat, region


def stars(img, sky, H, W, S, n, seed, ymax=1.0, cols=('#FFE9A8', '#F9C48A', '#CFE8C4')):
    r = np.random.default_rng(seed); a = [np.zeros((H, W), np.uint8) for _ in cols]
    for i in range(n):
        x, y = r.random() * W, r.random() ** (1.0 if ymax >= 1 else 1.3) * ymax * H; k = r.random()
        rad = (1.3 + 2.4 * k ** 5 * 1.6) * S * 1.2
        if not sky[int(min(y, H - 1)), int(min(x, W - 1))]: continue
        cv2.ellipse(a[i % 3], (int(x * 16), int(y * 16)), (int(rad * 16), int(rad * r.uniform(.7, 1) * 16)), r.uniform(0, 180), 0, 360, 255, -1, cv2.LINE_AA, 4)
    for m, col in zip(a, cols): img = lay(img, m.astype(np.float32) / 255 * sky, col, .95)
    return img


ESBOCOS = {'desktop': [(.665, .835, .046), (.325, .875, .030)], 'phone': [(.20, .795, .085), (.16, .285, .062)]}   # x, y of the frame, r of its width


def lapis(img, c, cx, cy, r, seed):
    """A planet still in pencil: loose turns of the outline, a tilted equator, hatching, one test patch of paint."""
    W, H, S = c['W'], c['H'], c['S']; q = np.random.default_rng(seed); X, Y, Rr = cx * W, cy * H, r * W; a = np.zeros((H, W), np.float32)
    d = np.hypot(c['xx'] - X, c['yy'] - Y); inside = d < Rr
    img = lay(img, inside.astype(np.float32), '#0E3135', .85)
    dab = inside & (c['xx'] - X + (c['yy'] - Y) * .5 + fbm(H, W, 40 * S, seed) * Rr * .25 < -Rr * .38)
    img = lay(img, dab * (fbm(H, W, 6 * S, seed + 1) > -.62), ('#C99A2B', '#8E3C41')[seed % 2], .9)
    def ring(rx, ry, rot, a0, a1, w):
        t = np.linspace(a0, a1, 26); k = 1 + q.normal(0, .012, 26)
        px = rx * np.cos(t) * k; py = ry * np.sin(t) * k
        return np.stack([X + px * math.cos(rot) - py * math.sin(rot), Y + px * math.sin(rot) + py * math.cos(rot), np.full(26, w * S)], 1).tolist()
    for i in range(3):
        s0 = q.uniform(0, 6.28); a = np.maximum(a, traco(H, W, ring(Rr * q.uniform(.98, 1.04), Rr * q.uniform(.98, 1.04), 0, s0, s0 + 5.9, 5.5), seed + i, .25, 2))
    for k in (.30, .62): a = np.maximum(a, traco(H, W, ring(Rr, Rr * k, -.35, .1, 3.05, 3.6), seed + 9, .35, 2) * .8)
    if seed % 2: a = np.maximum(a, traco(H, W, ring(Rr * 1.55, Rr * .36, -.35, -.55, 3.7, 4.2), seed + 5, .3, 2))
    for i in range(15):                        # hatching on the shaded side
        u = -.1 + i * .075; h = math.sqrt(max(1 - u * u, .02)) * Rr * .92
        a = np.maximum(a, traco(H, W, [(X + u * Rr, Y + h, 3 * S), (X + u * Rr + h * .22, Y + h * q.uniform(.25, .5), 2.4 * S), (X + u * Rr + h * .34, Y + h * q.uniform(-.1, .2), 2 * S)], seed + 30 + i, .3, 2) * (d < Rr) * .75)
    for ang in (0, math.pi / 2):               # construction cross
        ex, ey = math.cos(ang) * Rr * 1.28, math.sin(ang) * Rr * 1.28
        a = np.maximum(a, traco(H, W, [(X - ex, Y - ey, 2.4 * S), (X, Y, 2.4 * S), (X + ex, Y + ey, 2.4 * S)], seed + 60, .45, 2) * .5)
    return lay(img, np.clip(a, 0, 1), '#EBDDB4', .92)


def voo(img, c, pts, mask, seed, col='#FFE7A6'):
    """The flight, one loaded stroke that runs dry."""
    W, H, S = c['W'], c['H'], c['S']
    a = traco(H, W, [(x * W, y * H, w * S) for x, y, w in pts], seed, .55)
    return lay(img, a * mask, col, .92)


def depois(shot, size, img, c):
    S, W, H = c['S'], c['W'], c['H']; desk = size == 'desktop'
    if shot == 'subida':
        img = stars(img, c['sky'], H, W, S, 230, 5, .20)
        p = [(.665, .625, 5), (.61, .665, 12), (.50, .66, 24), (.435, .59, 36), (.455, .46, 46), (.53, .375, 52), (.60, .34, 40)] if desk else [(.44, .685, 5), (.34, .70, 12), (.20, .67, 24), (.13, .60, 34), (.20, .50, 42), (.36, .435, 46), (.52, .41, 36)]
        img = voo(img, c, p, c['Z'] > 5, 12)
    if shot == 'espaco':
        img = stars(img, c['sky'], H, W, S, 520, 6)
        p = [(-.02, .30, 8), (.08, .235, 16), (.18, .215, 24), (.27, .235, 28), (.325, .245, 20)] if desk else [(.60, .655, 6), (.74, .635, 14), (.87, .60, 22), (.93, .55, 24), (.875, .505, 14)]
        img = voo(img, c, p, c['sky'], 13)
        for i, (x, y, r) in enumerate(ESBOCOS[size]): img = lapis(img, c, x, y, r, 70 + i)
    return img
