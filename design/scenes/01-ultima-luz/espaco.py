"""espaco.py -- <assets> <scratch> <desktop|phone> [percent] [samples]: four worlds, all from formulas. Writes planets.json beside this file."""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mundo import *; from mathutils.kdtree import KDTree
A, O, F = sys.argv[sys.argv.index('--') + 1:][:3]; rest = sys.argv[sys.argv.index('--') + 4:]; pct = int(rest[0]) if rest else 25; spp = int(rest[1]) if len(rest) > 1 else 24
S = start(); ph = F == 'phone'; size = (860, 1862) if ph else (1920, 1200); asp = size[1] / size[0]; DIST = 40.; W = DIST * 36 / 85
camera(S, (0, 0, 0), (0, 0, -1), 85, size)
# centre x, centre y, radius: per cent of the frame's width, height, width
POS = dict(jarvis=(33, 32.5, 24), alvaras=(66, 52.5, 17.5), lab=(28, 68.5, 16), embreve=(77, 76, 7)) if ph else dict(jarvis=(24, 47.5, 11.6), alvaras=(54, 38, 8.2), lab=(82, 49, 8.2), embreve=(70, 17.5, 2.5))
f = f'{HERE}/planets.json'; J = json.load(open(f)) if os.path.exists(f) else {}
J['unit'] = 'cx: % of the frame width, cy: % of its height, r: % of its width'; J[F] = {k: dict(cx=a, cy=b, r=c) for k, (a, b, c) in POS.items()}; json.dump(J, open(f, 'w'), indent=1)
def at(k): a, b, c = POS[k]; return V(((a / 100 - .5) * W, (.5 - b / 100) * W * asp, -DIST)), c / 100 * W
L = V((-.86, .40, .24)).normalized(); rng = np.random.default_rng(5)
l = bpy.data.lights.new('key', 'SUN'); l.energy = 5.2; l.color = (1., .86, .70); l.angle = .004; o = bpy.data.objects.new('key', l); S.collection.objects.link(o); o.rotation_euler = L.to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .018, .034, 1)

def sphere(n=640):
    th = np.linspace(.0005, np.pi - .0005, n); a = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False); T_, A_ = np.meshgrid(th, a, indexing='ij')
    return np.stack([np.sin(T_) * np.cos(A_), np.sin(T_) * np.sin(A_), np.cos(T_)], -1).reshape(-1, 3), n
def ball(name, P, n, R, C, attrs, mat, drop=None):
    X = (P * R[:, None]).reshape(n, 2 * n, 3); o = grid(name, X[..., 0], X[..., 1], X[..., 2], True)
    # normals must look outwards
    v = np.empty(3, 'f'); p = o.data.polygons[n * n]; 
    if p.normal.dot(p.center) < 0: o.data.flip_normals()
    for k, q in attrs.items():
        at_ = o.data.attributes.new(k, 'FLOAT_VECTOR' if q.ndim == 2 else 'FLOAT', 'POINT'); at_.data.foreach_set('vector' if q.ndim == 2 else 'value', q.astype('f').ravel())
    if drop is not None:
        b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.flatnonzero(drop)], context='VERTS'); b.to_mesh(o.data); b.free()
    o.data.materials.append(mat); return o
def put(o, k, rot=(0, 0, 0), rel=1.): c, r = at(k); o.location = c; o.scale = (r * rel,) * 3; o.rotation_euler = [math.radians(a) for a in rot]; return o
def lerp(a, b, t): return np.array(a)[None] * (1 - t[:, None]) + np.array(b)[None] * t[:, None]
def attr(t, k, vec=True): a = t.n('Attribute'); a.attribute_name = k; return a.outputs['Vector'] if vec else a.outputs['Fac']
def surf(name, rough=.85, spec=.25, sss=0):
    m, t, b = new(name); t.link(attr(t, 'col'), b.inputs['Base Color']); t.link(attr(t, 'rough', False), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = spec
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.03, .05, .08); b.inputs['Subsurface Scale'].default_value = 1.
    return m, t, b
def air(k, col, h=.06, inner=.55, outer=1.1, wrap=.22, ip=7):
    """A lit shell: brightest at the limb, gone outside, only on the day side."""
    Rs = 1 + h; bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=96, radius=Rs); o = bpy.context.object; o.data.shade_smooth(); m, t, b = new('air' + k); m.node_tree.nodes.remove(b); g = t.n('NewGeometry')
    fz = t.vm('DOT_PRODUCT', g.outputs['Normal'], g.outputs['Incoming']); bb = t.m('MULTIPLY', t.m('SQRT', t.m('MAXIMUM', t.m('SUBTRACT', 1, t.m('MULTIPLY', fz, fz)), 0)), Rs)
    ins = t.m('MULTIPLY', t.m('POWER', t.m('MINIMUM', bb, 1), ip), inner); ou = t.m('MULTIPLY', t.m('POWER', t.rng(bb, Rs, 1.), 2.4), outer); lit = t.m('POWER', t.rng(t.vm('DOT_PRODUCT', g.outputs['Normal'], tuple(L)), -wrap, .75), 1.3)
    s = t.m('MULTIPLY', t.m('MULTIPLY', t.mix(t.m('GREATER_THAN', bb, 1), t.comb(ins, ins, ins), t.comb(ou, ou, ou)), lit), t.m('SUBTRACT', 1, g.outputs['Backfacing']))
    e = t.n('Emission'); e.inputs[0].default_value = (*col, 1); t.link(s, e.inputs[1]); a = t.n('AddShader'); t.link(e.outputs[0], a.inputs[0]); t.link(t.n('BsdfTransparent').outputs[0], a.inputs[1]); t.link(a.outputs[0], m.node_tree.nodes['Material Output'].inputs[0])
    o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return put(o, k)
def craters(P, n, seed, rmin, rmax):
    r_ = np.random.default_rng(seed); h = np.zeros(len(P), 'f')
    for i in range(n):
        c = r_.normal(size=3); c /= np.linalg.norm(c); rr = rmin * (rmax / rmin) ** (r_.random() ** 2.6); d = np.arccos(np.clip(P @ c, -1, 1)) / rr; k = d < 1.9
        h[k] += rr * (.16 * np.where(d[k] < 1, d[k] ** 2 - 1, 0) + .10 * np.exp(-((d[k] - 1) / .20) ** 2))
    return h
P, n = sphere(640)

# ---- Jarvis: a slate world of seas and ranges; on its night side the settlements are wired to each other
c = fbm3(P * 2.1 + 3.7 + .8 * np.stack([fbm3(P * 2, 4, 70), fbm3(P * 2, 4, 71), fbm3(P * 2, 4, 72)], -1), 8, 1); r_ = fbm3(P * 5, 8, 20, .55, True); land = smooth(c, -.02, .05); h = land * (.006 + .034 * np.clip(r_, 0, 1) * smooth(c, .0, .22)) * .62
v = .5 + .5 * fbm3(P * 9, 5, 40); col = lerp((.013, .013, .034), (.060, .050, .066), land); col = col * (1 - (land * smooth(r_, .35, .7))[:, None]) + np.array((.27, .215, .235)) * (land * smooth(r_, .35, .7))[:, None]; col *= (.7 + .6 * v)[:, None]
ice = smooth(np.abs(P[:, 2]) + .10 * c, .84, .90); col = col * (1 - ice[:, None]) + .75 * ice[:, None]
cl = smooth(fbm3(P * np.array([2.2, 2.2, 4.4]) + .9 * fbm3(P * 2.4, 5, 80)[:, None], 8, 60, .56), .10, .42); city = np.clip(fbm3(P * 34, 4, 90) * 3 - .5, 0, 1) * land * smooth(fbm3(P * 5, 3, 95), .0, .3)
m, t, b = surf('jarvis', spec=.5); g = t.n('NewGeometry'); night = t.rng(t.vm('DOT_PRODUCT', g.outputs['Normal'], tuple(L)), .12, -.12); b.inputs['Emission Color'].default_value = (1., .50, .17, 1); t.link(t.m('MULTIPLY', t.m('MULTIPLY', attr(t, 'city', False), night), 1.5), b.inputs['Emission Strength'])
rot = (68, 14, 20); put(ball('jarvis', P, n, 1 + h, None, dict(col=col, rough=.35 + .5 * land, city=city), m), 'jarvis', rot)
m, t, b = new('clouds'); b.inputs['Base Color'].default_value = (.85, .85, .86, 1); b.inputs['Roughness'].default_value = 1; t.link(t.m('MULTIPLY', attr(t, 'a', False), .85), b.inputs['Alpha']); Pc, nc = P, n; put(ball('clouds', P, n, np.full(len(P), 1.026), None, dict(a=cl), m), 'jarvis', rot)
air('jarvis', (.46, .36, 1.), .075, .40, .85)
Rj = Euler([math.radians(a) for a in rot]).to_matrix(); night_c = (-L * .45 + V((.20, -.02, .90))).normalized(); q = rng.normal(size=(5200, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q = q[(q @ np.array(night_c) > .10) & (q @ np.array(L) < .04) & (q[:, 2] > -.05)]; pts = []
for x in q:
    if all(np.linalg.norm(x - y) > (.13 if len(pts) < 60 else .085) for y in pts): pts.append(x)
    if len(pts) > 125: break
K = Kit('net'); node = glow('node', (1., .56, .20), 9.); wire = glow('wire', (1., .44, .14), 1.7); pts = np.array(pts); deg = rng.random(len(pts))
for i, x in enumerate(pts): K.ball(x * 1.045, .0058 + .011 * deg[i] ** 5, node)
E_ = set()
for i, x in enumerate(pts):
    d = np.linalg.norm(pts - x, axis=1); near = np.argsort(d)[1:4 if deg[i] > .55 else 3]; E_ |= {tuple(sorted((i, int(j)))) for j in near if d[j] < .42}
    if deg[i] > .90: E_ |= {tuple(sorted((i, int(j)))) for j in rng.choice(len(pts), 3) if .3 < d[j] < 1.0}
for i, j in E_:
    a, b_ = pts[i], pts[j]; D_ = np.linalg.norm(a - b_); u = np.linspace(0, 1, 26)[:, None]; m_ = a * (1 - u) + b_ * u; m_ /= np.linalg.norm(m_, axis=1)[:, None]; K.wire([tuple(z) for z in m_ * (1.045 + min(.05, .16 * D_ ** 2) * 4 * u * (1 - u))], (.0013 + .0012 * (D_ < .2)), wire)
put(K.e, 'jarvis')

# ---- Alvarás: an ochre world still being built: plates missing, the frame showing, scaffold rings around it
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); cen = np.array([f_.calc_center_median().normalized() for f_ in bm.faces]); ev = [(np.array(e.verts[0].co), np.array(e.verts[1].co)) for e in bm.edges]; bm.free()
bd = np.array(V((.42, .50, .76)).normalized()); score = cen @ bd + .30 * fbm3(cen * 2.6, 3, 7) + rng.normal(0, .06, len(cen)); open_ = score > .66; kd = KDTree(len(cen)); [kd.insert(V(c_), i) for i, c_ in enumerate(cen)]; kd.balance()
f1 = P @ cen.T if False else None; idx = np.empty(len(P), int)
for s_ in range(0, len(P), 40000): idx[s_:s_ + 40000] = (P[s_:s_ + 40000] @ cen.T).argmax(1)
r_ = fbm3(P * 3.2, 8, 120, .55, True); d_ = fbm3(P * 2.2, 6, 130); h = .030 * np.clip(r_, 0, 1) + .012 * d_ + craters(P, 90, 3, .02, .16) * .55; part = np.sort(P[::1] @ cen.T, axis=1)[:, -2:] if False else None
col = lerp((.23, .085, .035), (.52, .30, .13), smooth(d_ + .4 * r_, -.15, .45)); col *= (.75 + .5 * smooth(fbm3(P * 14, 5, 140), -.3, .3))[:, None]; pl = (np.random.default_rng(2).random(len(cen)) * .35 + .8)[idx]; new_ = smooth(score[idx], .30, .55); col = col * (1 - .75 * new_[:, None]) + (np.array((.30, .285, .27)) * pl[:, None]) * .75 * new_[:, None]
h = h * (1 - .8 * new_); m, t, b = surf('alvaras'); rot = (0, 0, 0); put(ball('alvaras', P, n, 1 + h, None, dict(col=col, rough=np.full(len(P), .8)), m, open_[idx]), 'alvaras')
steel = metal('steel', (.36, .20, .07), (.55, .42, .25), .4, .9, .4, 5); dark = plain('inner', (.045, .036, .030), .6, .6); work = glow('work', (1., .62, .26), 22.); K = Kit('frame'); K.ball((0, 0, 0), .84, dark)
so = lambda x: x @ bd + .30 * fbm3(x[None] * 2.6, 3, 7)[0]
for a, b_ in ev:
    if so((a + b_) / 2) > .56: K.rod(a * .988, b_ * .988, .0085, steel, bev=0, n=8); (so(a) > .66) and K.rod(a * .985, a * .84, .006, steel, bev=0, n=6)
K.at = Matrix.Identity(4); vs_ = [c_ for c_, s_ in zip(cen, score) if s_ > .60]
for i in rng.choice(len(vs_), min(16, len(vs_)), False): K.ball(vs_[i] * rng.choice([.86, .99]), .011, work)
def truss(R0, wd, ht, a0, a1, N, rot):
    K.at = Euler([math.radians(a) for a in rot]).to_matrix().to_4x4(); A_ = np.linspace(math.radians(a0), math.radians(a1), N); pt = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
    rails = [(R0, -ht), (R0, ht), (R0 + wd, -ht), (R0 + wd, ht)]
    for r, z in rails: K.wire([pt(a, r, z) for a in A_], .0062, steel)
    for i in range(N):
        a = A_[i]; [K.wire([pt(a, *rails[p]), pt(a, *rails[q])], .0036, steel) for p, q in ((0, 1), (2, 3), (0, 2), (1, 3))]
        if i + 1 < N: e_ = A_[i + 1]; [K.wire([pt(a, *rails[p]), pt(e_, *rails[q])], .0030, steel) for p, q in (((0, 3), (1, 2))[i % 2], (2, 3) if i % 2 else (3, 2))]
        if i % 12 == 0: K.ball(pt(a, R0 + wd, ht), .010, work)
truss(1.30, .075, .030, 0, 360, 121, (-72, 16, 0)); truss(1.50, .05, .024, 150, 392, 90, (-72, 16, 0))
for a in (20, 110, 200, 290): x = math.radians(a); K.at = Euler([math.radians(q) for q in (-72, 16, 0)]).to_matrix().to_4x4(); K.wire([(1.0 * math.cos(x), 1.0 * math.sin(x), 0), (1.31 * math.cos(x), 1.31 * math.sin(x), 0)], .010, steel)
put(K.e, 'alvaras'); air('alvaras', (1., .52, .24), .05, .22, .40)

# ---- Lab: a pale glass-storm world, bands wound into cyclones, splinters of ice in orbit
Q = P.copy()
for i in range(26):
    c_ = rng.normal(size=3) * (1, 1, .75); c_ /= np.linalg.norm(c_); s_ = rng.uniform(.10, .36) if i else .52; c_ = c_ if i else np.array(V((-.25, -.82, .30)).normalized()); d = np.arccos(np.clip(P @ c_, -1, 1)); an = 5.5 * np.exp(-(d / s_) ** 2 * 2.5) * (1 if c_[2] > 0 else -1); cs, sn = np.cos(an)[:, None], np.sin(an)[:, None]; Q = Q * cs + np.cross(c_, Q) * sn + c_ * (Q @ c_)[:, None] * (1 - cs)
warp = fbm3(Q * 3, 5, 200); band = fbm3(np.stack([Q[:, 0] * 1.1, Q[:, 1] * 1.1, Q[:, 2] * 6.5], -1) + .55 * warp[:, None], 8, 210, .56); fil = fbm3(np.stack([Q[:, 0] * 4, Q[:, 1] * 4, Q[:, 2] * 22], -1) + warp[:, None], 6, 220, .6, True)
b1 = smooth(band, -.30, .30); col = lerp((.035, .20, .24), (.42, .66, .66), b1); w_ = smooth(band + .35 * fil, .12, .52); col = col * (1 - w_[:, None]) + np.array((.90, .93, .90)) * w_[:, None]; h = .010 * band + .010 * np.clip(fil, 0, 1)
crack = smooth(fbm3(Q * 7, 6, 230, .5, True), .62, .80); col = col * (1 - .5 * crack[:, None]) + np.array((.55, .95, .95)) * .5 * crack[:, None]
m, t, b = surf('lab', spec=.6, sss=.25); b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .22; put(ball('lab', P, n, 1 + h, None, dict(col=col, rough=.28 + .4 * w_), m), 'lab', (76, 20, 0)); air('lab', (.35, .92, 1.), .075, .50, .90)
m, t, b = new('splinter'); b.inputs['Base Color'].default_value = (.62, .84, .86, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Metallic'].default_value = .35; N = 5200; vs, fs = [], []; Rr = np.array(Euler([math.radians(a) for a in (-68, -24, 0)]).to_matrix())
octa = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], 'f'); of = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
for i in range(N):
    a = rng.uniform(0, 6.283); g_ = rng.choice([1.36, 1.47, 1.60], p=[.35, .45, .20]); r = g_ + rng.normal(0, .022); z = rng.normal(0, .007); s_ = .0025 + .011 * rng.random() ** 7; q = np.linalg.qr(rng.normal(size=(3, 3)))[0]; X = (octa * (s_ * .55, s_ * .5, s_ * 1.7)) @ q + (r * math.cos(a), r * math.sin(a), z); k_ = len(vs); vs += [tuple(x) for x in X @ Rr.T]; fs += [tuple(k_ + j for j in f_) for f_ in of]
me = bpy.data.meshes.new('splinters'); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new('splinters', me); S.collection.objects.link(o); me.materials.append(m); put(o, 'lab')

# ---- the unlit one: only its edge says it's there
h = .05 * fbm3(P * 2.6, 8, 300, .55, True) + craters(P, 160, 9, .03, .30); m, t, b = surf('dark'); put(ball('dark', P, n, 1 + h, None, dict(col=np.full((len(P), 3), .040) * (.8 + .5 * fbm3(P * 4, 5, 310))[:, None], rough=np.full(len(P), .9)), m), 'embreve', (20, 30, 0))
o = bpy.data.objects.new('rimlight', bpy.data.lights.new('rimlight', 'AREA')); S.collection.objects.link(o); c_, r = at('embreve'); o.location = c_ + V((r * 3.2, r * 2.6, -r * 3.4)); o.rotation_euler = (c_ - o.location).to_track_quat('-Z', 'Y').to_euler(); o.data.size = r * 2; o.data.energy = 60 * r * r; o.data.color = (.45, .62, 1.); o.visible_camera = False

# ---- home: the curve of the earth along the bottom, the last light on its rim, one lamp still on
top = .905 if ph else .865; Re = W * (1.15 if ph else 1.30); ce = V((W * (.0 if ph else -.02), (.5 - top) * W * asp - Re, -DIST - 1)); nE = 900; Pe, ne = sphere(nE)
Rx = np.array(Euler((math.radians(-90), 0, 0)).to_matrix()); wP = Pe @ Rx.T; keep = wP[:, 1] < .55  # only the cap shows; the rest is dropped
cE = smooth(fbm3(Pe * np.array([14, 14, 14]) + 1.2 * fbm3(Pe * 9, 4, 400)[:, None], 8, 401, .58), .02, .36); re = np.clip(fbm3(Pe * 26, 7, 410, .55, True), 0, 1); col = lerp((.016, .028, .045), (.075, .070, .062), smooth(fbm3(Pe * 6, 6, 420), -.1, .1)); col = col * (.5 + re)[:, None]; col = col * (1 - cE[:, None]) + np.array((.40, .41, .44)) * cE[:, None]; dayE = smooth(-(Pe @ Rx.T)[:, 0], -.16, .26); col = col * (.03 + .60 * dayE)[:, None]
m, t, b = surf('home'); o = ball('home', Pe, ne, 1 + .0016 * re + .0022 * cE, None, dict(col=col, rough=np.full(len(Pe), .9)), m, keep); o.location = ce; o.scale = (Re,) * 3; o.rotation_euler.x = math.radians(-90); POS['home'] = (0, 0, Re / W * 100); a_ = air('home', (.30, .55, 1.), .028, .26, .85, .35, 90); a_.location = ce
a2 = a_.copy(); a2.data = a_.data.copy(); S.collection.objects.link(a2); a2.scale = [Re * 1.0012] * 3; mm = a2.data.materials[0].copy(); a2.data.materials[0] = mm; next(x for x in mm.node_tree.nodes if x.type == 'EMISSION').inputs[0].default_value = (1., .40, .12, 1); [setattr(x.inputs[1], 'default_value', 10.) for x in mm.node_tree.nodes if x.type == 'MATH' and x.operation == 'POWER' and abs(x.inputs[1].default_value - 2.4) < .01]
u = V((.10, 1, .200) if ph else (.17, 1, .13)).normalized(); K = Kit('lamp'); K.ball(ce + u * Re * 1.003, .020, glow('home lamp', (1., .55, .2), 90.)); point(ce + u * Re * 1.012, 1.6, (1., .5, .18), .02)

# ---- the backdrop: stars and one faint lane of dust, painted at the frame's own size
hB, wB = size[1], size[0]; y, x = np.mgrid[0:hB, 0:wB].astype('f'); y /= wB; x /= wB; ang = math.radians(-34 if ph else -24); u = x * math.cos(ang) - y * math.sin(ang); v = x * math.sin(ang) + y * math.cos(ang); v0 = (.62 if ph else .10); q = perlin(x * 2.2, y * 2.2, 71) * .16
def fb(a, b, o, s): return sum(perlin(a * 2 ** i, b * 2 ** i, s + i) * .55 ** i for i in range(o))
lane = np.exp(-((v - v0 + q) / .17) ** 2); d1 = np.clip(.5 + .7 * fb(x * 3 + q, y * 3, 8, 500), 0, 1); dk = smooth(fb(x * 4.5 + 2 * q, y * 4.5, 8, 520), .0, .45) * np.exp(-((v - v0 + q) / .10) ** 2)
bg = np.array((.0016, .0026, .0060)) + (lane * d1 ** 2)[..., None] * np.array((.024, .021, .034)) + (np.exp(-((v - v0 + q) / .07) ** 2) * d1 ** 3)[..., None] * np.array((.055, .027, .018)); bg *= (1 - .8 * dk)[..., None]
n_ = 3000 if not ph else 2600; sx = rng.uniform(0, wB - 1, n_); sy = rng.uniform(0, hB - 1, n_); br = .05 + 2.4 * rng.random(n_) ** 14; wgt = .35 + .65 * lane[sy.astype(int), sx.astype(int)]
for i in range(n_):
    if rng.random() > wgt[i]: continue
    s_ = .60 + .55 * min(1, br[i]); x0, y0 = int(sx[i]), int(sy[i]); x1, x2, y1, y2 = max(0, x0 - 4), min(wB, x0 + 5), max(0, y0 - 4), min(hB, y0 + 5); yy, xx = np.mgrid[y1:y2, x1:x2]; c_ = np.array([(1, .78, .55), (1, .95, .88), (.70, .82, 1)][rng.integers(3)]); bg[y1:y2, x1:x2] += (br[i] * np.exp(-((xx - sx[i]) ** 2 + (yy - sy[i]) ** 2) / (2 * s_ * s_)))[..., None] * c_
im = bpy.data.images.new('bg', wB, hB, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([bg[::-1], np.ones((hB, wB, 1))], -1).astype('f').ravel()); im.update()
me = bpy.data.meshes.new('bg'); D2 = 90.; wd = D2 * 36 / 85 / 2; me.from_pydata([(-wd, -wd * asp, -D2), (wd, -wd * asp, -D2), (wd, wd * asp, -D2), (-wd, wd * asp, -D2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q_) for i, q_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
o = bpy.data.objects.new('bg', me); S.collection.objects.link(o); m, t, b = new('bg'); e = t.n('Emission'); ti = t.n('TexImage', image=im); t.link(ti.outputs[0], e.inputs[0]); t.link(e.outputs[0], m.node_tree.nodes['Material Output'].inputs[0]); me.materials.append(m); o.visible_diffuse = o.visible_glossy = False
render(S, f'{O}/{F}-espaco', spp, pct)
