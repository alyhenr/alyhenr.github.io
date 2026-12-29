"""Small maths shared by the poses: rigid moves, smooth keys, two-bone limbs, and the bank of cloud every set shares."""
import math, json, os
for _k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(_k, '1')      # many small products: threads only spin
import numpy as np
from scipy.spatial.transform import Rotation as Ro
n_ = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)
A = lambda *v: np.array(v, float)
UP = A(0, 0, 1)
D = math.radians
def m4(R=np.eye(3), t=(0, 0, 0)): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; return m
def Rz(a): c, s = math.cos(a), math.sin(a); return A([c, -s, 0], [s, c, 0], [0, 0, 1])
def Ry(a): c, s = math.cos(a), math.sin(a); return A([c, 0, s], [0, 1, 0], [-s, 0, c])
def Rx(a): c, s = math.cos(a), math.sin(a); return A([1, 0, 0], [0, c, -s], [0, s, c])
def Eu(e): return Rz(e[2]) @ Ry(e[1]) @ Rx(e[0])                      # Blender's Euler XYZ
def about(p, R, to=None): p = A(*p); return m4(np.eye(3), p if to is None else to) @ m4(R) @ m4(np.eye(3), -p)
ap = lambda M, v: np.asarray(v) @ M[:3, :3].T + M[:3, 3]
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def ax(v, a): return Ro.from_rotvec(n_(v) * a).as_matrix()
def slerp(R0, R1, u): d = Ro.from_matrix(R0.T @ R1).as_rotvec(); return R0 @ Ro.from_rotvec(d * float(u)).as_matrix()
def between(a, b):
    a, b = n_(a), n_(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-9 else ax(c, math.atan2(s, float(a @ b)))
def K(t, keys):
    """Smooth through keys with no overshoot (monotone cubic); held outside them."""
    x = A(*[k[0] for k in keys]); y = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in keys]); t = min(max(t, x[0]), x[-1])
    if len(x) == 1: r = y[0]; return float(r[0]) if len(r) == 1 else r
    h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y)
    if len(x) > 2:
        a, b = d[:-1], d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = a * b > 0
        m[1:-1] = np.where(ok, (w1 + w2) / np.where(ok, w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1), 1), 0)
    i = min(max(int(np.searchsorted(x, t, 'right')) - 1, 0), len(x) - 2); H = x[i + 1] - x[i]; u = (t - x[i]) / H
    r = y[i] * (1 + 2 * u) * (1 - u) ** 2 + H * m[i] * u * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + H * m[i + 1] * u * u * (u - 1)
    return float(r[0]) if len(r) == 1 else r
def fr(o, d, nrm): x = n_(d); z = nrm - x * np.dot(nrm, x); z = n_(z); return m4(np.stack([x, np.cross(z, x), z], 1), o)
def ik(a, c, L1, L2, pole, s0, smax=1.3):
    v = c - a; d = np.linalg.norm(v); s = min(max(s0, d / ((L1 + L2) * .997)), smax); l1, l2 = L1 * s, L2 * s; d = min(d, (l1 + l2) * .9999)
    x = n_(v); p = n_(pole - x * np.dot(pole, x)); q = (l1 * l1 - l2 * l2 + d * d) / (2 * d); return a + x * q + p * math.sqrt(max(l1 * l1 - q * q, 0)), s
def bones(rest, a, b, c, s):
    a0, b0, c0 = rest; n0 = np.cross(c0 - a0, b0 - a0); n1 = np.cross(c - a, b - a); S = np.diag([s, 1, 1, 1.])
    return fr(a, b - a, n1) @ S @ np.linalg.inv(fr(a0, b0 - a0, n0)), fr(b, c - b, n1) @ S @ np.linalg.inv(fr(b0, c0 - b0, n0))
def segd(v, P):
    d = np.full(len(v), 9.)
    for p, q in zip(P, P[1:]):
        p, q = A(*p), A(*q); u = np.clip(((v - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1); d = np.minimum(d, np.linalg.norm(v - p - u[:, None] * (q - p), axis=1))
    return d
def mix(v, Ms, W): return sum(ap(M, v) * np.asarray(w)[:, None] for M, w in zip(Ms, W))
def spline(P, n=6):
    P = np.asarray(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-2]])
class Geo:
    def __init__(s, path):
        z = np.load(path); s.z = z; s.V0 = z['v'].astype(float); s.tri = z['tri']; s.mat = z['mat']; s.obj = z['obj']; s.cam0 = z['cam']; s.info = json.loads(str(z['info'])); s.parts = {}
        for i, d in enumerate(s.info['objects']): s.parts.setdefault(d['part'], []).append((i, d['v0'], d['v1'], d['mat']))
LREF = {'phone': 35., 'desktop': 50.}
def bank(v, off, lens, size, CM, near=1.):
    """The bank of cloud, off metres above the middle of the frame. Its depth follows the lens, so both sets see the same picture."""
    k = lens / LREF[size]; q = v.copy(); q[:, 1] += off; q[:, 2] *= k; return ap(CM, q * near)
