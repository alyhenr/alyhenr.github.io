"""Blender side: builds the approved scene once, then bends that same geometry through the shot (nothing is remeshed),
and writes per drawing: the light (EXR), a point-sampled data pass (triangle id, position, normal) and the moved vertices.
args: <src> <out> <pct> <spp> <light 0|1> <frames a,b,c | a-b>"""
import sys, os, math, random, json, time
import numpy as np
SRC, OUT, PCT, SPP, LIGHT, FR = sys.argv[sys.argv.index('--') + 1:][:6]
PCT, SPP, LIGHT = int(PCT), int(SPP), int(LIGHT)
frames = [int(k) for k in FR.split(',')] if ',' in FR or '-' not in FR else list(range(int(FR.split('-')[0]), int(FR.split('-')[1]) + 1))
os.makedirs(OUT, exist_ok=True); sys.path.insert(0, SRC)
sys.argv = ['x', '--', OUT, 'montanha', 'phone', str(PCT), str(SPP)]
ns = {'__file__': os.path.join(SRC, 'cenas.py'), '__name__': 'cenas'}
exec(compile(open(ns['__file__']).read().split("{'montanha': montanha")[0], 'cenas.py', 'exec'), ns)
import bpy, bmesh, gente
from formas import *
from mathutils import Vector as V
FPS = 12


def tag(obs, part):
    for o in (obs if isinstance(obs, (list, set, tuple)) else [obs]):
        if 'part' not in o: o['part'] = part
    return obs


def inventor():
    """gente.inventor(), part by part so each can be moved. One change, in what the still hides: the far arm is as long as the near one."""
    G = gente; before = set(bpy.data.objects)
    tag(G.fuse([tube([(.05, -.10, .62, .12), (-.22, -.15, .69, .105), (-.47, -.17, .70, .088), (-.49, -.175, .45, .08), (-.49, -.18, .24, .075)], 'calca', n=8),
          tube([(.05, .10, .62, .12), (-.22, .14, .69, .105), (-.45, .15, .72, .088), (-.60, .15, .48, .08), (-.68, .15, .26, .075)], 'calca', n=8)], 'calca', .014, 4), 'legs')
    for a, b, k in (((-.49, -.18, .17), (-.76, -.24, .085), 'bootN'), ((-.69, .15, .19), (-.96, .17, .13), 'bootF')):
        q = set(bpy.data.objects); G.boot(a, b); tag(new_since(q), k)
    tag(G.fuse([tube([(.05, -.05, .64, .175), (.055, -.06, .84, .175), (.0, -.09, 1.06, .155), (-.05, -.10, 1.19, .115)], 'casaco'),
          tube([(.05, .05, .64, .175), (.055, .06, .84, .175), (.0, .09, 1.06, .155), (-.05, .10, 1.19, .115)], 'casaco'),
          tube([(.10, -.06, .72, .15), (.24, -.09, .56, .11), (.31, -.10, .30, .10), (.36, -.1, .20, .05)], 'casaco'),
          tube([(.10, .06, .72, .15), (.24, .09, .58, .11), (.33, .08, .38, .10), (.39, .08, .28, .04)], 'casaco'),
          tube([(-.02, -.20, 1.15, .092), (-.13, -.30, .99, .09), (-.27, -.35, .90, .082), (-.36, -.33, .985, .074)], 'casaco', n=8),
          tube([(-.03, .20, 1.15, .092), (-.03, .36, 1.0, .09), (-.03, .43, .90, .082), (-.115, .33, .89, .074)], 'casaco', n=8)], 'casaco', .013, 5), 'coat')
    q = set(bpy.data.objects)
    tube([(-.345, -.34, .955, .078), (-.385, -.325, 1.015, .080)], 'camisa'); tube([(-.375, -.33, 1.0, .046), (-.455, -.27, 1.13, .038)], 'pele'); tag(new_since(q), 'foreN')
    q = set(bpy.data.objects)
    box((.045, -.235, .80), (.15, .02, .13), 'casaco', (.05, 0, 0), .008)
    tube([(-.035, -.246, .862, .006), (.125, -.246, .862, .006)], 'tinta')
    for x in (.0, .05): tube([(x, -.25, .85, .013), (x - .005, -.262, .96, .013)], 'metal' if x else 'madeira')
    for z_ in (.74, .86, .98): ball((-.155 + (z_ - .74) * -.12, -.0, z_), .016, 'latao')
    tag(new_since(q), 'coat')
    hr = gente.hair; gente.hair = lambda *a, **k: tag(hr(*a, **k), 'hair')
    tag(G.head((-.17, -.02, 1.47)), 'head'); gente.hair = hr
    q = set(bpy.data.objects); G.scarf((-.09, 0, 1.275))
    for o in new_since(q):
        far = max((o.matrix_world @ v.co).x for v in o.data.vertices)
        tag(o, ('tail0' if far > .68 else 'tail1') if far > .15 else 'loops')
    a = V((-.475, -.20, 1.325)); q = set(bpy.data.objects); G.apple(a, .078, bite=(.95, -.55, .25)); tag(new_since(q), 'apple')
    tag(G.hand((-.455, -.27, 1.13), (-.485, -.25, 1.225),
         [((-.565, -.235, 1.265), (-.56, -.20, 1.355)), ((-.55, -.275, 1.27), (-.53, -.275, 1.36)),
          ((-.51, -.295, 1.265), (-.485, -.288, 1.345)), ((-.56, -.19, 1.25), (-.55, -.15, 1.33))],
         ((-.43, -.235, 1.24), (-.40, -.185, 1.30))), 'handN')
    R = (0, .05, 0); q = set(bpy.data.objects)
    box((-.32, -.02, .825), (.30, .44, .030), 'metal', R, .008); box((-.30, .0, .842), (.18, .34, .006), 'tinta', R)
    box((-.545, -.02, .965), (.024, .44, .31), 'lata', (0, -.42, 0), .010); box((-.531, -.02, .969), (.012, .39, .26), 'tela', (0, -.42, 0))
    lathe([(0, .013), (.052, .013), (.05, 0)], 'cachecol', (-.555, -.06, .96), (0, -math.pi / 2 - .42, 0), 20)
    box((-.568, .10, 1.0), (.006, .10, .06), 'casaco', (.3, -.42, 0)); tag(new_since(q), 'laptop')
    tag(G.hand((-.20, .235, .895), (-.25, .16, .885), [((-.32, .14, .89), (-.35, .13, .862)), ((-.32, .11, .89), (-.35, .09, .862)), ((-.30, .08, .885), (-.33, .055, .862))],
         ((-.27, .08, .87), (-.25, .05, .862))), 'handF')
    q = set(bpy.data.objects); tube([(-.10, .355, .868, .066), (-.135, .31, .868, .066)], 'camisa'); tube([(-.125, .32, .893, .046), (-.20, .235, .895, .038)], 'pele'); tag(new_since(q), 'foreF')
    return new_since(before)


# ---- the robot's neck and head, the drone's blades: found as they are built
state = {'neck': None}
sp0, tb0, rh0 = gente.spline, gente.tube, gente.robot_head
def spline_(pts, n=6): state['neck'] = 0; return sp0(pts, n)
def tube_(*a, **k):
    o = tb0(*a, **k)
    if state['neck'] is not None: tag(o, 'neck' if state['neck'] == 0 else 'ring%d' % (state['neck'] - 1)); state['neck'] += 1
    return o
def head_(): state['neck'] = None; return tag(rh0(), 'rhead')
def robot(**k):
    gente.spline, gente.tube, gente.robot_head = spline_, tube_, head_
    r = gente_robot(**k); gente.spline, gente.tube, gente.robot_head = sp0, tb0, rh0; return tag(r, 'robot')
def drone_():
    o = gente_drone()
    for x in o:
        c = sum((x.matrix_world @ v.co for v in x.data.vertices), V()) / len(x.data.vertices); m = x.data.materials[0].name
        i = min(range(4), key=lambda i: (c.x - .47 * math.cos(math.pi / 4 + i * math.pi / 2)) ** 2 + (c.y - .47 * math.sin(math.pi / 4 + i * math.pi / 2)) ** 2)
        tag(x, 'blade%d' % i if m in ('madeira2', 'helice') else 'drone')
    return o
gente_robot, gente_drone = gente.robot, gente.drone
ns['inventor'], ns['robot'], ns['drone'] = inventor, robot, drone_
ns['montanha']()

# ---- one flat list of triangles for the whole shot
obs = [o for o in bpy.data.objects if o.type == 'MESH']; OB = []; VV = []; T = []; TM = []; TO = []; nv = nt = 0
for i, o in enumerate(obs):
    o.pass_index = i + 1; me = o.data; me.transform(o.matrix_world); o.matrix_world.identity()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    n = len(me.vertices); f = len(me.polygons); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    t = np.empty(f * 3, np.int32); me.polygons.foreach_get('vertices', t); mi = np.empty(f, np.int32); me.polygons.foreach_get('material_index', mi)
    lut = np.array([IDX[m.name] for m in me.materials])
    at_ = me.attributes.new('fid', 'FLOAT', 'FACE'); at_.data.foreach_set('value', np.arange(nt + 1, nt + f + 1, dtype=np.float32))
    OB.append(dict(part=o.get('part', ''), v0=nv, v1=nv + n)); VV.append(v); T.append(t.reshape(-1, 3) + nv); TM.append(lut[np.minimum(mi, len(lut) - 1)]); TO.append(np.full(f, i + 1)); nv += n; nt += f
V0 = np.concatenate(VV).astype(np.float64)
parts = {}
for o, d in zip(obs, OB): parts.setdefault(d['part'], []).append((o, d['v0'], d['v1']))
print('# vertices', nv, 'triangles', nt, {k: sum(b - a for _, a, b in v) for k, v in parts.items()})

# ---- small maths
n_ = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)
A = lambda *v: np.array(v, float)
def m4(R=np.eye(3), t=(0, 0, 0)): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; return m
def Rz(a): c, s = math.cos(a), math.sin(a); return A([c, -s, 0], [s, c, 0], [0, 0, 1])
def Ry(a): c, s = math.cos(a), math.sin(a); return A([c, 0, s], [0, 1, 0], [-s, 0, c])
def Rx(a): c, s = math.cos(a), math.sin(a); return A([1, 0, 0], [0, c, -s], [0, s, c])
def about(p, R, to=None): p = A(*p); return m4(np.eye(3), p if to is None else to) @ m4(R) @ m4(np.eye(3), -p)
ap = lambda M, v: v @ M[:3, :3].T + M[:3, 3]
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
D = math.radians
def K(t, keys):
    """Smooth through keys with no overshoot (monotone cubic); held outside them."""
    x = A(*[k[0] for k in keys]); y = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in keys]); t = min(max(t, x[0]), x[-1])
    h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; ok = a * b > 0
        m[i] = np.where(ok, (w1 + w2) / np.where(ok, w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1), 1), 0)
    i = min(max(int(np.searchsorted(x, t, 'right')) - 1, 0), len(x) - 2); H = x[i + 1] - x[i]; u = (t - x[i]) / H
    r = y[i] * (1 + 2 * u) * (1 - u) ** 2 + H * m[i] * u * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + H * m[i + 1] * u * u * (u - 1)
    return float(r[0]) if len(r) == 1 else r
def quat(R): from mathutils import Matrix; return Matrix(R.tolist()).to_quaternion()
def slerp(R0, R1, u): return np.array(quat(R0).slerp(quat(R1), float(u)).to_matrix())
def fr(o, d, nrm): x = n_(d); z = nrm - x * np.dot(nrm, x); z = n_(z); return m4(np.stack([x, np.cross(z, x), z], 1), o)
def ik(a, c, L1, L2, pole, s0, smax=1.4):
    v = c - a; d = np.linalg.norm(v); s = min(max(s0, d / ((L1 + L2) * .997)), smax); l1, l2 = L1 * s, L2 * s; d = min(d, (l1 + l2) * .9999)
    x = n_(v); p = n_(pole - x * np.dot(pole, x)); q = (l1 * l1 - l2 * l2 + d * d) / (2 * d); return a + x * q + p * math.sqrt(max(l1 * l1 - q * q, 0)), s
def bones(rest, a, b, c, s):
    """The two transforms that take a rest limb (a0, b0, c0) to (a, b, c), stretched by s along itself."""
    a0, b0, c0 = rest; n0 = np.cross(c0 - a0, b0 - a0); n1 = np.cross(c - a, b - a); S = np.diag([s, 1, 1, 1.])
    return fr(a, b - a, n1) @ S @ np.linalg.inv(fr(a0, b0 - a0, n0)), fr(b, c - b, n1) @ S @ np.linalg.inv(fr(b0, c0 - b0, n0))
def segd(v, P):
    d = np.full(len(v), 9.)
    for p, q in zip(P, P[1:]):
        p, q = A(*p), A(*q); u = np.clip(((v - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1); d = np.minimum(d, np.linalg.norm(v - p - u[:, None] * (q - p), axis=1))
    return d
def mix(v, Ms, W): return sum(ap(M, v) * w[:, None] for M, w in zip(Ms, W))

# ---- the rest skeleton (the approved, sitting pose)
PEL = A(.05, 0, .66)
LEG = {'N': (A(.05, -.10, .62), A(-.47, -.17, .70), A(-.49, -.18, .17)), 'F': (A(.05, .10, .62), A(-.45, .15, .72), A(-.69, .15, .19))}
ARM = {'N': (A(-.02, -.20, 1.15), A(-.27, -.35, .90), A(-.455, -.27, 1.13)), 'F': (A(-.03, .20, 1.15), A(-.03, .43, .90), A(-.20, .235, .895))}
HAND = {'N': dict(p=A(-.485, -.25, 1.225), f=n_(A(-.03, .02, .095)), n=A(.3, 1, 0), base=[A(-.565, -.235, 1.265), A(-.55, -.275, 1.27), A(-.51, -.295, 1.265), A(-.56, -.19, 1.25), A(-.43, -.235, 1.24)], tip=[A(-.56, -.20, 1.355), A(-.53, -.275, 1.36), A(-.485, -.288, 1.345), A(-.55, -.15, 1.33), A(-.40, -.185, 1.30)]),
        'F': dict(p=A(-.25, .16, .885), f=n_(A(-.6, -.6, -.05)), n=A(0, 0, -1), base=[A(-.32, .14, .89), A(-.32, .11, .89), A(-.30, .08, .885), A(-.27, .08, .87)], tip=[A(-.35, .13, .862), A(-.35, .09, .862), A(-.33, .055, .862), A(-.25, .05, .862)])}
def hf(f, n): f = n_(f); n = n_(n - f * np.dot(n, f)); return np.stack([f, n, np.cross(f, n)], 1)
TAIL = [A(.10, 0, .72), A(.24, 0, .565), A(.32, 0, .34), A(.375, 0, .22)]
TA0 = [math.atan2(b[0] - a[0], a[2] - b[2]) for a, b in zip(TAIL, TAIL[1:])]

# ---- the performance: seconds, metres, degrees
YAW = 48; HOP = 1.
pelvis = [(.5, PEL), (.74, (.03, 0, .67)), (.98, (-.24, -.02, .84)), (1.2, (-.42, -.14, 1.0)), (1.45, (-.45, -.44, 1.02)), (1.75, (-.34, -.98, 1.0)), (2.0, (-.28, -1.16, .82)), (2.2, (-.25, -1.17, .64)), (2.36, (-.25, -1.17, .64)), (2.62, (-.29, -1.23, 1.03)), (2.88, (-.30, -1.24, 1.01)), (3.17, (-.34, -1.29, 1.08)), (3.45, (-.34, -1.29, 1.07)), (3.9, (-.33, -1.27, 1.04))]
yaw = [(.95, 0), (1.25, 16), (1.55, 40), (1.8, YAW)]
lean = [(.5, 0), (.76, 30), (.98, 30), (1.3, 8), (1.6, 10), (1.9, 34), (2.2, 66), (2.36, 66), (2.7, 12), (2.88, 10), (3.17, -7), (3.5, -12), (5, -14)]
look = [(.5, 0), (.76, 6), (1.2, 2), (1.6, -14), (2.0, -30), (2.3, -36), (2.7, -8), (2.9, 4), (3.17, 40), (3.6, 50), (5, 44)]
footN = [(1.2, (*LEG['N'][2], 0)), (1.4, (-.36, -.78, .34, 24)), (1.6, (-.13, -1.30, .17, 44))]
footF = [(1.48, (*LEG['F'][2], 0)), (1.68, (-.60, -.50, .36, 26)), (1.9, (-.43, -1.06, .17, 52))]
toeN, toeF = [(1.1, 0), (1.25, -28), (1.4, -14), (1.55, 14), (1.65, 0)], [(1.2, 0), (1.48, -34), (1.68, -16), (1.84, 14), (1.94, 0)]
legs_ = [(.6, 1), (1.2, .90), (2.2, .90), (2.6, .845), (3.15, .835), (5, .835)]
C0 = A(-.60, -1.7, .22)
dronek = [(2.28, C0), (2.45, (-.60, -1.68, .55)), (2.7, (-.62, -1.60, 1.26)), (2.86, (-.63, -1.61, 1.22)), (3.0, (-.72, -1.71, 1.74)), (3.15, (-.60, -1.57, 2.28)), (3.22, (-.58, -1.55, 2.36)), (3.4, (-.58, -1.54, 2.58)), (3.8, (-.62, -1.5, 3.20)), (4.4, (-.70, -1.45, 4.25)), (5.0, (-.78, -1.4, 5.85))]
rheadk = [(.5, (.50, -.10, 1.10, -.30, -.30, -.52)), (.80, (.24, -.04, 1.16, -.12, -.34, -.36)), (1.3, (.20, -.07, 1.20, -.05, -.45, -.72)), (1.7, (.28, -.12, 1.17, .05, -.25, -.92)), (2.3, (.36, -.16, 1.06, .10, .10, -.95)), (2.75, (.31, -.12, 1.15, .02, -.15, -.95)), (3.2, (.25, -.09, 1.24, -.05, -.60, -.95)), (3.8, (.22, -.07, 1.27, -.12, -.88, -.90)), (5, (.20, -.06, 1.28, -.16, -1.0, -.85))]
lap = [(.5, (0, 0, 0)), (.68, (.0, .16, .03)), (.86, (.14, .52, .12)), (1.02, (.38, .50, .0)), (1.24, (.42, .06, -.285))]
fwd = lambda y: A(-math.cos(y), -math.sin(y), 0)
left = lambda y: A(math.sin(y), -math.cos(y), 0)
UP = A(0, 0, 1)

def body(t):
    y, l = D(K(t, yaw)), D(K(t, lean)); T0 = about(PEL, Rz(y) @ Ry(-l * .45), K(t, pelvis))
    T1 = T0 @ about((.055, 0, .85), Ry(-l * .27)); T2 = T1 @ about((.02, 0, 1.03), Ry(-l * .28)); return y, T0, T1, T2
def handpose(side, t, y, T1, T2):
    """Palm centre, palm frame, how open the fingers are."""
    h = HAND[side]; sg = 1 if side == 'N' else -1; F, L = fwd(y), left(y); R0 = hf(h['f'], h['n'])
    sh = ap(T2, ARM[side][0]); c = K(t, dronek)
    gr = K(t, [(2.3, 0), (2.7, 1), (2.95, 1), (3.15, 2)])                  # fingers down, then ahead, then up
    f = n_((1 - ss(gr)) * (F * .45 - UP) + ss(gr) * (1 - ss(gr - 1)) * (F + UP * .25) + ss(gr - 1) * (UP + F * .25))
    hold = lambda: (c + L * sg * .172 - UP * .02 - F * .01, hf(f, -L * sg), .5)
    free = lambda a, b, u, ff=A(0, 0, -1.): (sh + F * a + L * sg * b + UP * u, hf(ff + F * .35, -L * sg), .25)
    up = lambda: ((lambda e: L * sg * .05 * math.sin((t - 3.4) * 8.5) * float(ss(t, 3.5, 3.9)) + UP * .04 * math.sin((t - 3.4) * 8.5 + sg) * float(ss(t, 3.5, 3.9)) + sh + F * (.20 + .02 * e) + L * sg * (.10 + .16 * e) + UP * (.66 - .10 * e))(K(t, [(3.22, 0), (3.5, .6), (4.4, 1), (5, 1.15)])), hf(UP + L * sg * .25, -L * sg * .5 + F * .85), 1.)
    if side == 'N':
        pk = ap(T1, A(.045, -.246, .862)); pocket = lambda: (pk + L * .10 + UP * .03 + F * .02, hf(-UP * 1. - F * .15, -L), 0.)
        seq = [(-1, .5, lambda: (h['p'], R0, 0.)), (.80, .98, pocket), (1.22, 1.32, lambda: free(.10, .16, -.62)), (1.6, 1.62, lambda: free(.26, .14, -.55)), (2.18, 3.21, hold), (3.34, 9, up)]
    else:
        M = m4(np.eye(3), K(t, lap)); seq = [(-1, 1.22, lambda: (ap(M, h['p']), R0, 0.)), (1.55, 1.6, lambda: free(.16, .14, -.6)), (2.18, 3.21, hold), (3.34, 9, up)]
    for i, (a, b, g) in enumerate(seq):
        if t <= b or i == len(seq) - 1:
            if t >= a: return g()
            u = float(ss(t, seq[i - 1][1], a)); (p0, r0, o0), (p1, r1, o1) = seq[i - 1][2](), g(); return p0 + (p1 - p0) * u, slerp(r0, r1, u), o0 + (o1 - o0) * u
# the coat's tails lag behind the hips: one damped spring, stepped from the start of the shot
SW = [0.]; sv = 0.
for k in range(1, 5 * 240 + 1):
    t = k / 240; y = D(K(t, yaw)); vel = float(np.dot(K(t, pelvis) - K(t - 1 / 60, pelvis), fwd(y)) * 60) if t > .02 else 0; vz = float((K(t, pelvis) - K(t - 1 / 60, pelvis))[2] * 60) if t > .02 else 0
    a = 70 * (np.clip(vel * .30 - vz * .18, -.35, .6) - SW[-1]) - 9 * sv; sv += a / 240; SW.append(SW[-1] + sv / 240)
swing = lambda t: SW[min(int(round(max(t, 0) * 240)), len(SW) - 1)]

X = np.array(ns['at']((-1.36, -.02, .02), -.06, 1.06)); Xi = np.linalg.inv(X)
def neckpath(hd, aim, aim0):
    e = np.array(Euler(aim).to_matrix()) @ np.array(Euler(aim0).to_matrix()).T @ A(-.10, 0, -.02)
    return np.array(sp0([(.0, 0, .73), (.02, 0, min(.90, hd[2] - .2)), (.14, 0, min(1.04, hd[2] - .10)), tuple(A(*hd) + e)], 6))
aim0 = tuple(rheadk[0][1][3:]); P0 = neckpath(rheadk[0][1][:3], aim0, aim0)
tang = lambda P, i: n_(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
def r2(a, b): from mathutils import Vector; return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())

W = {}
def weights():
    for o, a, b in parts['coat'] :
        v = V0[a:b]; s = A(1, 1, 1); W1 = []
        t_ = np.minimum(segd(v, [(.05, -.05, .55), (.055, -.06, .84), (0, -.09, 1.06), (-.05, -.10, 1.19)]), segd(v, [(.05, .05, .55), (.055, .06, .84), (0, .09, 1.06), (-.05, .10, 1.19)])) / .165
        tl = np.minimum(segd(v, [(.18, -.08, .63), (.24, -.09, .56), (.31, -.1, .30), (.36, -.1, .15)]), segd(v, [(.18, .08, .64), (.24, .09, .58), (.33, .08, .38), (.39, .08, .22)])) / .11
        ar = [segd(v, [ARM[k][0], *( [(-.13, -.30, .99)] if k == 'N' else [(-.03, .36, 1.0)]), ARM[k][1], ARM[k][2]]) / .088 for k in 'NF']
        q = np.stack([np.maximum(x, .25) ** -7. for x in (t_, tl, *ar)]); q /= q.sum(0)
        z = v[:, 2]; w1, w2 = ss(z, .74, .95), ss(z, .93, 1.13)
        out = [q[0] * (1 - w1), q[0] * w1 * (1 - w2), q[0] * w1 * w2]
        j = [ss((v - TAIL[i]) @ n_(n_(TAIL[i] - TAIL[i - 1]) + n_(TAIL[i + 1] - TAIL[i])), -.06, .06) for i in (1, 2)]
        out += [q[1] * (1 - j[0]), q[1] * j[0] * (1 - j[1]), q[1] * j[0] * j[1]]
        for k, x in zip('NF', q[2:]):
            s0, e0, w0 = ARM[k]; u = ss((v - e0) @ n_(n_(e0 - s0) + n_(w0 - e0)), -.06, .06); r = ss((v - s0) @ n_(e0 - s0), -.08, .08); out += [x * (1 - r), x * r * (1 - u), x * r * u]
        W[a] = out
    for o, a, b in parts['legs']:
        v = V0[a:b]; out = [np.zeros(b - a)]
        for k, sg in (('N', -1), ('F', 1)):
            h0, k0, a0 = LEG[k]; sd = ss(v[:, 1] * sg, -.02, .02); r = ss((v - h0) @ n_(k0 - h0), -.06, .10); u = ss((v - k0) @ n_(n_(k0 - h0) + n_(a0 - k0)), -.08, .08)
            out[0] = out[0] + sd * (1 - r); out += [sd * r * (1 - u), sd * r * u]
        W[a] = out
    for k in 'NF':
        for o, a, b in parts['hand' + k]:
            v = V0[a:b]; h = HAND[k]; d = np.stack([segd(v, [x, y]) for x, y in zip(h['base'], h['tip'])]); i = d.argmin(0); u = np.zeros(b - a)
            for q in range(len(d)): u[i == q] = ss(((v - h['base'][q]) @ n_(h['tip'][q] - h['base'][q]))[i == q], -.02, .015)
            W[a] = (i, u)
weights()

def pose(t):
    """Every moving vertex at time t, in the world. t = 0 gives the approved pose back exactly."""
    out = {}; y, T0, T1, T2 = body(t)
    put = lambda part, f: [out.__setitem__((a, b), f(V0[a:b])) for _, a, b in parts[part]]
    legM = []
    for k, ft, toe in (('N', footN, toeN), ('F', footF, toeF)):
        x = K(t, ft); an = x[:3]; h0, k0, a0 = LEG[k]; hp = ap(T0, h0); pole = Rz(y) @ (k0 - (h0 + a0) / 2) + (0 if t < .6 else 1) * left(y) * (.10 if k == 'N' else -.10) * float(ss(t, .6, 1.4))
        kn, s = ik(hp, an, np.linalg.norm(k0 - h0), np.linalg.norm(a0 - k0), pole, K(t, legs_)); legM += bones(LEG[k], hp, kn, an, s); put('boot' + k, lambda v: ap(about(a0, Rz(D(x[3])) @ Ry(D(K(t, toe))), an), v))
    for _, a, b in parts['legs']: out[(a, b)] = mix(V0[a:b], [T0, *legM], W[a])
    armM = {}
    for k in 'NF':
        h = HAND[k]; p, R, op = handpose(k, t, y, T1, T2); H = about(h['p'], R @ hf(h['f'], h['n']).T, p); s0, e0, w0 = ARM[k]; sg = 1 if k == 'N' else -1
        sh, wr = ap(T2, s0), ap(H, w0); rest = Rz(y) @ (e0 - (s0 + w0) / 2); w = float(ss(t, .5, .8)); hi = float(ss(t, 2.7, 3.15)); wing = float(ss(t, .55, .8) * (1 - ss(t, 1.0, 1.25))) if k == 'N' else 0.
        pole = n_(rest) * (1 - w) + left(y) * sg * 1.2 * w * (1 - w) + w * ((1 - hi) * (left(y) * sg * .8 - UP * (.3 - 1.1 * wing) - fwd(y) * (.7 + .5 * wing)) + hi * (left(y) * sg * 1. + fwd(y) * .25 - UP * .2))
        el, s = ik(sh, wr, np.linalg.norm(e0 - s0), np.linalg.norm(w0 - e0), pole, 1.); B = bones(ARM[k], sh, el, wr, s); armM[k] = [T2, *B]; put('fore' + k, lambda v: ap(B[1], v)); armM[k + 's'] = s
        for _, a, b in parts['hand' + k]:
            v = V0[a:b].copy(); i, u = W[a]; r = v.copy()
            for q, (bs, tp) in enumerate(zip(h['base'], h['tip'])):
                m = i == q; ax = n_(np.cross(n_(tp - bs), h['n'])); ang = -op * (.62 if q < len(h['base']) - 1 else .4); from_ = Matrix_axis(ax, ang); r[m] = (v[m] - bs) @ from_.T + bs
            v += (r - v) * u[:, None]; out[(a, b)] = ap(H, v)
        if k == 'N': HN = H
    # tails of the coat
    hang = float(ss(t, .78, 1.3)); yw = Rz(y); root = ap(T0, TAIL[0]); ang = 0; Ts = []
    for i, (g, gain) in enumerate(((13, .7), (4, 1.1), (2, 1.4))):
        dl = hang * (D(g) - TA0[i]) + hang * swing(t) * gain; R = yw @ Ry(-dl); M = about(TAIL[i], R, root); Ts.append(M); root = ap(M, TAIL[i + 1])
    skirt = float(ss(t, .85, 1.35)) * (1 - float(ss(K(t, lean), 18, 55)))                # standing, the coat falls and opens over the thighs
    def fall(v, q):
        k = ss(.82 - v[:, 2], 0, .30) * np.clip(q * 1.6 - .3, 0, 1) * skirt; r = v.copy(); r[:, 0] = .055 + (v[:, 0] - .055) * (1 + .42 * k); r[:, 1] *= 1 + .42 * k; r[:, 2] -= .20 * k; return r
    sew = A(.04 * float(ss(t, .5, .72)), 0, 0)                                                  # the buttons sit on the cloth once he moves
    for o_, a, b in parts['coat']: out[(a, b)] = mix(fall(V0[a:b] + (sew if o_.data.materials[0].name == 'latao' else 0), W[a][0] + W[a][1] + W[a][2]), [T0, T1, T2, *Ts, *armM['N'], *armM['F']], W[a])
    # head, hair, scarf
    NP = A(-.11, 0, 1.25); hd = lambda t: (lambda y, a, b, c: about(NP, Rz(y) @ Ry(D(K(t, look))), ap(c, NP)))(*body(t)); Th = hd(t); put('head', lambda v: mix(v, [T2, Th], (lambda q: [1 - q, q])(ss(v[:, 2], 1.20, 1.31))))
    def hair(v):
        d = np.clip(np.linalg.norm(v - A(-.135, -.02, 1.53), axis=1) - .15, 0, .3) / .2; r = ap(Th, v); lag = ap(hd(max(t - .10, 0)), v) - r; ph = v[:, 2] * 16 + v[:, 1] * 9; wv = 2 * math.pi * 1.6 * t
        return r + lag * (d * np.array([.40, .40, .16])[:, None]).T + np.stack([.012 * (np.sin(ph - wv) - np.sin(ph)), .010 * (np.sin(ph * .7 - wv) - np.sin(ph * .7)), .020 * (np.sin(ph + 1 - wv) - np.sin(ph + 1))], 1) * d[:, None]
    put('hair', hair); put('loops', lambda v: ap(T2, v))
    for k, (Lg, ph) in enumerate(((.78, 0), (.58, .35))):
        def cloth(v):
            u = np.clip((v[:, 0] + .09 - .08) / Lg, 0, 1.1); w = 2 * math.pi * 1.05 * t; q = np.zeros_like(v)
            ts = np.linspace(0, 1.1, 12); AN = np.array([ap(body(max(t - .16 * x, 0))[3], A(-.01, -.03, 1.29)) for x in ts]) - A(-.01, -.03, 1.29)
            for c_ in range(3): q[:, c_] = np.interp(u, ts, AN[:, c_])
            q[:, 2] += .085 * u ** .6 * (np.sin(5.2 * u + ph - w) - np.sin(5.2 * u + ph)); q[:, 1] += .07 * u * (np.sin(4 * u + ph - .8 * w) - np.sin(4 * u + ph)); return v + q
        if 'tail%d' % k in parts: put('tail%d' % k, cloth)
    # props
    aw = float(ss(t, .80, .98)); at0 = A(-.475, -.20, 1.325); held = ap(HN, at0)
    tp = max(t, 0); inp = ap(T1, A(.045, -.10, .70)); c = held + (inp - held) * aw; put('apple', lambda v: (v - at0) @ (HN[:3, :3].T) * (1 - .45 * aw) + c)
    put('laptop', lambda v: v + K(t, lap))
    dc = K(t, dronek); fl = float(ss(t, 3.2, 3.6)); tilt = Rx(.10 * fl * math.sin(t * 5)) @ Ry(.12 * fl * math.sin(t * 4 + 1)); Dm = about(C0, tilt, dc); put('drone', lambda v: ap(Dm, v))
    ca = np.linspace(0, 2 * math.pi, 40, endpoint=False); disc = [ap(Dm, C0 + A(math.cos(a_), math.sin(a_), 0) * .47 * .74 + A(0, 0, .15 * .74) + np.stack([np.cos(ca), np.sin(ca), 0 * ca], 1) * .205 * .74) for a_ in [-2.3 + math.pi / 4 + i * math.pi / 2 for i in range(4)]]
    sp = 0 if t < 2.88 else (round((t - 2.88) * 12)) * 1.9
    for i in range(4):
        a_ = -2.3 + math.pi / 4 + i * math.pi / 2; q = C0 + A(math.cos(a_), math.sin(a_), 0) * .47 * .74; put('blade%d' % i, lambda v: ap(Dm @ about(q, Rz(sp * (1 if i % 2 else -1))), v))
    # the robot
    x = K(t, rheadk); R0 = np.array(Euler(aim0).to_matrix()); R = np.array(Euler(tuple(x[3:])).to_matrix()); M = X @ about(rheadk[0][1][:3], R @ R0.T, x[:3]) @ Xi; put('rhead', lambda v: ap(M, v))
    P = neckpath(x[:3], tuple(x[3:]), aim0); Ms = [X @ about(P0[i], r2(tang(P0, i), tang(P, i)), P[i]) @ Xi for i in range(len(P0))]
    for part, L_ in parts.items():
        if part.startswith('ring'): put(part, lambda v: ap(Ms[int(part[4:])], v))
    def neck(v):
        i = np.linalg.norm(ap(Xi, v)[:, None] - P0[None], axis=2).argmin(1); return np.stack([ap(Ms[j], p[None])[0] for j, p in zip(i, v)])
    put('neck', neck); info = (armM['Ns'], armM['Fs'], np.array(disc)); return out, info
def Matrix_axis(ax, a): from mathutils import Matrix; return np.array(Matrix.Rotation(a, 3, V(ax)))

cam = bpy.context.scene.camera; CM0 = np.array(cam.matrix_world)
def camera_at(t):
    u = max(t - 3.75, 0) / 1.25; s = u * u * (1.25 - .25 * u); return m4(np.eye(3), A(.0, -2.1, 1.35) * s) @ CM0 @ m4(Rx(D(3.0) * s))
r0, _ = pose(0); err = max(np.abs(v - V0[a:b]).max() for (a, b), v in r0.items()); print('# frame 0 against the approved pose, worst vertex (m):', round(float(err), 5))
np.savez(os.path.join(OUT, 'geo.npz'), v0=V0.astype(np.float32), tri=np.concatenate(T), mat=np.concatenate(TM), obj=np.concatenate(TO), cam0=CM0, moving=np.array(sorted(r0)), W=ns['W'] * PCT // 100, H=ns['H'] * PCT // 100)

# ---- the passes
s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
c = s.cycles; c.device = 'GPU'; c.max_bounces = 0; c.use_adaptive_sampling = False; s.render.use_persistent_data = False; c.denoising_use_gpu = False
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
for n in w.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs[0].default_value = (0, 1, 0, 1); n.inputs[1].default_value = 1
s.view_settings.view_transform = 'Raw'; s.render.film_transparent = True; s.render.resolution_percentage = PCT
vl = s.view_layers[0]; x = vl.aovs.add(); x.name = 'fid'; x.type = 'VALUE'
for m in bpy.data.materials:
    if m.node_tree:
        a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'fid'; o = m.node_tree.nodes.new('ShaderNodeOutputAOV'); o.aov_name = 'fid'; m.node_tree.links.new(a.outputs['Fac'], o.inputs['Value'])
im = s.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.exr_codec = 'ZIP'
dn = PCT >= 60
for f in frames:
    if LIGHT and os.path.exists(os.path.join(OUT, f'ok{f:03d}')): continue
    t0 = time.time(); t = f / FPS; po, info = pose(t); byv = {d['v0']: o for o, d in zip(obs, OB)}
    for (a, b), v in po.items(): me = byv[a].data; me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update()
    CM = camera_at(t); from mathutils import Matrix; cam.matrix_world = Matrix(CM.tolist())
    ks = sorted(po); np.savez(os.path.join(OUT, f'v{f:03d}.npz'), v=np.concatenate([po[k] for k in ks]).astype(np.float32), cam=CM, disc=info[2])
    vl.use_pass_normal = vl.use_pass_position = False; c.samples = SPP; c.use_denoising = dn; c.pixel_filter_type = 'BOX'; im.color_depth = '16'
    s.render.filepath = os.path.join(OUT, f'l{f:03d}.exr')
    if LIGHT: bpy.ops.render.render(write_still=True)
    vl.use_pass_normal = vl.use_pass_position = True; c.samples = 1; c.use_denoising = False; c.pixel_filter_type = 'GAUSSIAN'; c.filter_width = .01; im.color_depth = '32'
    s.render.filepath = os.path.join(OUT, f'd{f:03d}.exr')
    if LIGHT: bpy.ops.render.render(write_still=True)
    open(os.path.join(OUT, f'ok{f:03d}'), 'w').close()
    print(f'# {f} arm stretch {info[0]:.2f} {info[1]:.2f} {time.time() - t0:.1f} s')
