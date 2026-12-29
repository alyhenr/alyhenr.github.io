"""The coat as cloth: the still's own coat, thinned to a shell of about 4,000 points, hung on the skeleton and stepped at 240 Hz.
Where he bends, the sleeves and the back keep their length and fold; when he stands, the skirt falls and its spare width gathers in folds."""
from base import *
from figura import Figura, LEG, ARM
HEM = .50
class Pano:
    def __init__(s, fig, hz=240, seed=3):
        s.f = fig; g = fig.g; s.X0 = g.z['cv'].astype(float); T = g.z['ct']; s.T = T; s.hz = hz; s.t = .5; s.W = Figura.coat_weights(s.X0)
        s.k0 = s.fall(s.X0, s.W, 0); s.k1 = s.fall(s.X0, s.W, 1)
        E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); opp = {}
        for a, b, c in T:
            for i, j, k in ((a, b, c), (b, c, a), (c, a, b)): opp.setdefault((min(i, j), max(i, j)), []).append(k)
        Bd = np.array([v for v in opp.values() if len(v) == 2]); s.E = np.concatenate([E, Bd]); s.nE = len(E); ln = lambda X: np.linalg.norm(X[s.E[:, 0]] - X[s.E[:, 1]], axis=1); s.L0, s.L1 = ln(s.X0), ln(s.k1)
        col = np.full(len(s.E), -1); used = [set() for _ in s.X0]
        for i, (a, b) in enumerate(s.E):
            c = 0
            while c in used[a] or c in used[b]: c += 1
            col[i] = c; used[a].add(c); used[b].add(c)
        s.C = [np.flatnonzero(col == c) for c in range(col.max() + 1)]; low = s.low(s.X0, s.W)
        arm = s.W[6:].sum(0); el = np.maximum(*[np.exp(-(np.linalg.norm(s.X0 - ARM[k][1], axis=1) / .13) ** 2) for k in 'NF'])
        s.slack = .012 + .035 * arm * (.4 + el) + .02 * ss(s.X0[:, 2], 1.15, .9) + .15 * low + .10 * s.W[3:6].sum(0)
        m = s.E.mean(1).astype(int); s.ex = (.02 + .05 * arm + .10 * low)[s.E].mean(1); s.stiff = np.where(np.arange(len(s.E)) < s.nE, .9, .10 + .10 * (1 - low[s.E].mean(1)))
        s.x = s.X0.copy(); s.v = s.x * 0; s.bind(); s.log = {.5: s.x.copy()}
    @staticmethod
    def low(v, W): return ss(v[:, 2], .84, .60) * np.clip((W[0] + W[1] + W[3] + W[4] + W[5]) * 1.4 - .3, 0, 1)
    @classmethod
    def fall(c, v, W, k):
        """The coat's own shape, sitting (k 0) or standing (k 1): under the waist a bell with a hem, folded in soft flutes."""
        q = np.clip((W[0] + W[1] + W[2]) * 1.6 - .3, 0, 1); d = ss(v[:, 2], .88, .52); x, y = v[:, 0] - .055, v[:, 1]; th = np.arctan2(y, x); R = np.hypot(x, y) + 1e-6; wall = .19 - .02 * np.abs(np.cos(th)); rho = np.clip(R / wall, 0, 1.15)
        fl = 1 + d * (.085 * np.cos(9 * th + 1.1) + .045 * np.cos(5 * th + .4)); foot = ss(v[:, 2], .60, .50); edge = .62                     # the blob's round foot unrolls into a hem; what was under it goes up inside
        rr = np.where(rho > edge, rho + (np.maximum(rho, 1) - rho) * foot, .93 - .10 * (edge - rho)); rr = rho + (rr - rho) * np.maximum(foot, .8 * d * (rho < 1)); R1 = wall * (1 + .16 * d + .32 * d * d) * fl * rr
        z1 = v[:, 2] - .06 * ss(v[:, 2], .86, .5) - foot * np.where(rho > edge, np.clip(1 - rho, 0, 1) * .22, (1 - edge) * .22 - (edge - rho) * .34)
        f = np.stack([.055 + R1 * np.cos(th), R1 * np.sin(th), z1], 1); r = v + (f - v) * (q * ss(v[:, 2], .90, .72) * k)[:, None]
        t = W[3:6].sum(0) * ss(v[:, 2], .74, .60) * k; o = A(.10, 0, .72); return r + (o + (v - o) * A(.72, 1.75, .58) - v) * t[:, None]                     # the tails hang shorter and wider than they sat
    def skirt(s, t): p = s.f.p; return float(ss(t, .84, 1.3)) * (1 - .8 * float(ss(K(t, p['lean']), 30, 62)))
    def target(s, t):
        B = s.f.frames(t); k = s.skirt(t); return mix(s.X0 + (s.k1 - s.X0) * k, s.f.coat_bones(B), s.W), B, k
    def step(s, t):
        """One tick, to time t."""
        h = 1 / s.hz; tg, B, k = s.target(t); x0 = s.x.copy(); on = float(ss(t, .5, .75)); s.v[:, 2] -= 9.8 * h * on; s.v *= math.exp(-3.2 * h); wind = A(.9, .1, .1) * (1 + .5 * math.sin(t * 7)); s.v += wind * h * on; x = s.x + s.v * h
        e = s.E; ln = np.linalg.norm(tg[e[:, 0]] - tg[e[:, 1]], axis=1); L = np.maximum(ln, s.L0 + (s.L1 - s.L0) * k) * (1 + s.ex * on)
        for _ in range(2):
            for c in s.C:
                a, b = e[c, 0], e[c, 1]; d = x[a] - x[b]; l = np.linalg.norm(d, axis=1) + 1e-9; q = d * ((l - L[c]) / l * .5 * s.stiff[c])[:, None]; x[a] -= q; x[b] += q
        d = x - tg; l = np.linalg.norm(d, axis=1) + 1e-9; mx = s.slack * on + 1e-9; x = tg + d * np.minimum(1, mx / l)[:, None]; x += (tg - x) * (.006 + .05 * (s.slack < .03))[:, None]
        up = float(ss(t, .86, 1.2))
        for k_ in 'NF':                                    # his thighs and shins push it out
            hp, kn, an = B['kn' + k_]
            for p, q, r in ((hp, kn, .124), (kn, an, .104)):
                u = np.clip((x - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); o = p + u[:, None] * (q - p); d = x - o; l = np.linalg.norm(d, axis=1) + 1e-9; m = (l < r) & (s.W[6:].sum(0) < .3) & (up > .02); x[m] += (d / l[:, None] * (r - l)[:, None])[m] * up
        s.v = (x - x0) * s.hz; s.v *= np.minimum(1, 4 / (np.linalg.norm(s.v, axis=1) + 1e-9))[:, None]; s.x = x; s.t = t
    def to(s, t):
        s.f.fast = True
        while s.t < t - 1e-6: s.step(min(s.t + 1 / s.hz, t))
        s.f.fast = False
        s.log[round(t, 4)] = s.x.copy()
    # ---- the fine coat rides on the shell
    def bind(s):
        from scipy.spatial import cKDTree
        g = s.f.g; b = [q for q in g.parts['coat'] if q[2] - q[1] > 5000][0]; s.rng = b[1:3]; v = s.f.V0[b[1]:b[2]]; nb = [set() for _ in s.X0]
        for a, c, d in s.T: nb[a] |= {c, d}; nb[c] |= {a, d}; nb[d] |= {a, c}
        s.nb = [np.array(sorted(q)) for q in nb]; m = max(map(len, s.nb)); s.NB = np.array([np.r_[q, np.full(m - len(q), i)] for i, q in enumerate(s.nb)]); tri = s.T[g.z['cbind']]; K_ = 10; idx = np.zeros((len(v), K_), int); w = np.zeros((len(v), K_))
        two = [np.array(sorted(set(q) | set().union(*[nb[j] for j in q]))) for q in s.nb]
        for i, (p, t) in enumerate(zip(v, tri)):
            c = np.unique(np.concatenate([two[j] for j in t])); d = np.linalg.norm(s.X0[c] - p, axis=1); o = np.argsort(d)[:K_]; q = np.maximum(1 - d[o] / (d[o][-1] * 1.02), 0) ** 2; idx[i, :len(o)] = c[o]; w[i, :len(o)] = q / q.sum()
        s.idx, s.w, s.v0 = idx, w, v; s.sew = []
        kd = cKDTree(v)
        for _, a, b_, _ in g.parts['coat']:
            if b_ - a < 5000: q = s.f.V0[a:b_]; s.sew.append((a, b_, kd.query(q.mean(0), 24)[1]))
    def fine(s, t):
        x = s.log[round(t, 4)] if t > .5 else s.X0; e0 = s.X0[s.NB] - s.X0[:, None]; e1 = x[s.NB] - x[:, None]; U, _, Vt = np.linalg.svd(np.einsum('nki,nkj->nij', e0, e1)); d = np.linalg.det(np.einsum('nji,nkj->nik', Vt, U)); Z = np.eye(3)[None].repeat(len(x), 0); Z[:, 2, 2] = np.sign(d); R = np.einsum('nji,njk,nlk->nil', Vt, Z, U)
        q = np.einsum('nkij,nkj->nki', R[s.idx], s.v0[:, None] - s.X0[s.idx]) + x[s.idx]; f = np.einsum('nk,nki->ni', s.w, q); out = {s.rng: f}
        for a, b, near in s.sew:
            p0, p1 = s.v0[near], f[near]; c0, c1 = p0.mean(0), p1.mean(0); U, _, Vt = np.linalg.svd((p0 - c0).T @ (p1 - c1)); R_ = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T; out[(a, b)] = (s.f.V0[a:b] - c0) @ R_.T + c1
        return out
