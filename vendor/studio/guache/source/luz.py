"""The light on the figure, slower than his pose: each vertex keeps the light the renders show on it, drawing by drawing, and takes a
soft average of it over about five drawings either side. Drawing 0 keeps the still's own light."""
import numpy as np, OpenEXR
from concurrent.futures import ThreadPoolExecutor
FIG = ('legs', 'coat', 'head', 'hair', 'handN', 'handF', 'maoN', 'maoF', 'foreN', 'foreF', 'bootN', 'bootF', 'loops', 'tail0', 'tail1', 'rhead')
import os
SIG = float(os.environ.get('SIG', 2.6)); R = int(np.ceil(SIG * 2.4))
def ch(p): return {k.split('.', 1)[1]: c.pixels.astype(np.float32) for q in OpenEXR.File(p, separate_channels=True).parts for k, c in q.channels.items()}
class Luz:
    def __init__(s, g, d, frames, H, W):
        import os; s.g, s.d = g, d; on = np.zeros(len(g.V0), bool)
        for k in FIG:
            for _, a, b, _ in g.parts[k]: on[a:b] = True
        s.TF = on[g.tri[:, 0]]; s.ids = np.flatnonzero(on); s.loc = np.full(len(on), -1); s.loc[s.ids] = np.arange(len(s.ids)); z = np.load(f'{d}/v{frames[0]:03d}.npz'); s.mv = z['moving']; s.now = None
        need = sorted({k for f in frames for k in range(max(f - R, 0), f + R + 1) if os.path.exists(f'{d}/l{k:03d}.exr') and os.path.exists(f'{d}/ok{k:03d}')})
        with ThreadPoolExecutor(4) as p: s.rec = dict(zip(need, p.map(s.read, need)))
    def verts(s, f):
        v = s.g.V0.copy(); q = np.load(f'{s.d}/v{f:03d}.npz')['v']; o = 0
        for a, b in s.mv: v[a:b] = q[o:o + b - a]; o += b - a
        return v
    def where(s, fid, P, V, m):
        t = s.g.tri[fid[m]]; a, b, c = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]; u, v, w = b - a, c - a, P[m] - a; uu, uv, vv, wu, wv = (np.einsum('ij,ij->i', p, q) for p, q in ((u, u), (u, v), (v, v), (w, u), (w, v))); D = np.maximum(uu * vv - uv * uv, 1e-18)
        x, y = np.clip((vv * wu - uv * wv) / D, 0, 1), np.clip((uu * wv - uv * wu) / D, 0, 1); return s.loc[t], np.stack([np.clip(1 - x - y, 0, 1), x, y], 1)
    def read(s, f):
        L, Q = ch(f'{s.d}/l{f:03d}.exr'), ch(f'{s.d}/d{f:03d}.exr'); fid = Q[[k for k in Q if k.startswith('fid')][0]].round().astype(np.int32) - 1; m = (fid >= 0) & s.TF[np.maximum(fid, 0)]; P = np.dstack([Q['Position.' + k] for k in 'XYZ']).astype(np.float64); t, b = s.where(fid, P, s.verts(f), m); n = len(s.ids); w = np.bincount(t.ravel(), b.ravel(), n)
        return np.stack([w] + [np.bincount(t.ravel(), (b * L['Combined.' + k][m][:, None]).ravel(), n) for k in 'RGB']).astype(np.float32), (t.astype(np.int32), b.astype(np.float32))
    def slow(s, f, fid, L):
        """Rewrites the light passes L of drawing f on the figure."""
        k = min(f / 3, 1.)
        if k <= 0: return
        A = 0
        for q, (r, _) in s.rec.items():
            if abs(q - f) <= R: g = np.exp(-.5 * ((q - f) / (SIG * k)) ** 2) * (1 if q > 0 else 1.); w = np.minimum(r[0], 1.) / np.maximum(r[0], 1e-6) * g; A = A + np.concatenate([(w * r[0])[None], w * r[1:]])
        m = (fid >= 0) & s.TF[np.maximum(fid, 0)]; t, b = s.rec[f][1]; w = (A[0][t] * b).sum(1); ok = w > 1e-3
        for i, c in enumerate('RGB'): v = L['Combined.' + c][m]; L['Combined.' + c][m] = np.where(ok, (A[i + 1][t] * b).sum(1) / np.maximum(w, 1e-3), v)
