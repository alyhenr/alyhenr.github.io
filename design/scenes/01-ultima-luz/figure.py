"""The inventor: poses the CC0 base body, simulates his clothes over it, grows his hair.
   Blender -b --factory-startup -P figure.py -- <assets> <out> <pose: sit|look> [preview]
Writes <out>/figure-<pose>.blend with a collection "figure" (faces -Y, feet at z=0)."""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

ASSETS, OUT, POSE = sys.argv[sys.argv.index('--') + 1:][:3]
rng = np.random.default_rng(7)
bpy.ops.wm.read_homefile(use_empty=True)
S = bpy.context.scene
COL = bpy.data.collections.new('figure'); S.collection.children.link(COL)
V = Vector

with bpy.data.libraries.load(f'{ASSETS}/human/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend') as (s, d):
    d.objects = ['GEO-body_male_realistic']
body = d.objects[0]; COL.objects.link(body); body.location = (0, 0, 0); body.name = 'body'

# ---------------------------------------------------------------- skeleton (rest, his left is +x)
MID = {'pelvis': (None, (0, .03, .87), (0, .02, .97)), 'spine1': ('pelvis', (0, .02, .97), (0, .01, 1.10)),
       'spine2': ('spine1', (0, .01, 1.10), (0, .02, 1.22)), 'chest': ('spine2', (0, .02, 1.22), (0, .04, 1.38)),
       'neck': ('chest', (0, .04, 1.38), (0, .0, 1.47)), 'head': ('neck', (0, .0, 1.47), (0, -.01, 1.68))}
SIDE = {'clav': ('chest', (.03, .01, 1.37), (.165, .025, 1.335)), 'uarm': ('clav', (.165, .025, 1.335), (.285, .035, 1.115)),
        'farm': ('uarm', (.285, .035, 1.115), (.377, -.063, .879)), 'hand': ('farm', (.377, -.063, .879), (.413, -.10, .80)),
        'thigh': ('pelvis', (.095, .0, .86), (.145, .005, .48)), 'shin': ('thigh', (.145, .005, .48), (.185, .06, .09)),
        'foot': ('shin', (.185, .06, .09), (.215, -.09, .03)),
        'th1': ('hand', (.373, -.102, .868), (.367, -.134, .849)), 'th2': ('th1', (.367, -.134, .849), (.369, -.161, .831)), 'th3': ('th2', (.369, -.161, .831), (.369, -.178, .808)),
        'in1': ('hand', (.407, -.13, .807), (.42, -.153, .787)), 'in2': ('in1', (.42, -.153, .787), (.421, -.161, .764)), 'in3': ('in2', (.421, -.161, .764), (.421, -.166, .745)),
        'mi1': ('hand', (.415, -.11, .796), (.43, -.126, .764)), 'mi2': ('mi1', (.43, -.126, .764), (.435, -.136, .742)), 'mi3': ('mi2', (.435, -.136, .742), (.437, -.145, .723)),
        'ri1': ('hand', (.418, -.09, .796), (.432, -.10, .76)), 'ri2': ('ri1', (.432, -.10, .76), (.435, -.106, .738)), 'ri3': ('ri2', (.435, -.106, .738), (.435, -.111, .717)),
        'pi1': ('hand', (.415, -.069, .799), (.427, -.063, .763)), 'pi2': ('pi1', (.427, -.063, .763), (.429, -.062, .744)), 'pi3': ('pi2', (.429, -.062, .744), (.43, -.062, .725))}
BONES = {k: (p, V(a), V(b)) for k, (p, a, b) in MID.items()}
for s, m in (('L', 1), ('R', -1)):
    for k, (p, a, b) in SIDE.items():
        pp = p if p in MID else p + s
        BONES[k + s] = (pp, V((a[0] * m, a[1], a[2])), V((b[0] * m, b[1], b[2])))

arm = bpy.data.objects.new('rig', bpy.data.armatures.new('rig')); S.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, (p, a, b) in BONES.items():
    e = arm.data.edit_bones.new(n); e.head, e.tail = a, b
    if p: e.parent = arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
body.modifiers['Multires'].levels = body.modifiers['Multires'].render_levels = 0
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('weights: unweighted verts', sum(1 for v in body.data.vertices if not v.groups))
rest = np.array([v.co for v in body.data.vertices])

# ---------------------------------------------------------------- pose: aim each bone, optional twist (deg) round itself
def D(x, y, z): return V((x, y, z)).normalized()
if POSE == 'sit':      # on the crate, elbow bent, apple close to his mouth, watching the robot
    root = V((0, 0, .575))
    AIM = {'pelvis': (D(0, .06, 1), 0), 'spine1': (D(0, -.16, 1), 0), 'spine2': (D(0, -.34, 1), 0), 'chest': (D(0, -.42, 1), 0),
           'neck': (D(0, -.70, 1), 0), 'head': (D(.03, -.30, 1), 0),
           'clavL': (D(1, -.25, -.02), 0), 'uarmL': (D(.34, -.62, -.80), 0), 'farmL': (D(-.36, -.42, .86), -35), 'handL': (D(-.42, .02, .9), 0),
           'clavR': (D(-1, -.2, -.1), 0), 'uarmR': (D(-.34, .10, -.95), 0), 'farmR': (D(.10, -.80, -.52), -50), 'handR': (D(.10, -.86, -.52), 0),
           'thighL': (D(.20, -1, -.07), 0), 'shinL': (D(.02, -.10, -1), 0), 'footL': (D(.16, -1, -.40), 0),
           'thighR': (D(-.26, -1, .06), 0), 'shinR': (D(-.02, .42, -1), 0), 'footR': (D(-.2, -1, -.42), 0)}
    CURL = {'L': dict(th=(10, 25, 25), fi=(38, 42, 28)), 'R': dict(th=(5, 10, 10), fi=(18, 25, 18))}
else:                  # standing, controller in both hands, face up to the drone
    root = V((0, 0, .885))
    AIM = {'pelvis': (D(0, .0, 1), 0), 'spine1': (D(0, .08, 1), 0), 'spine2': (D(0, .12, 1), 0), 'chest': (D(0, .10, 1), 0),
           'neck': (D(0, .05, 1), 0), 'head': (D(0, .62, 1), 0),
           'clavL': (D(1, -.1, -.05), 0), 'uarmL': (D(.30, -.35, -.90), 0), 'farmL': (D(-.45, -.95, .10), -40), 'handL': (D(-.4, -.9, .15), 0),
           'clavR': (D(-1, -.1, -.05), 0), 'uarmR': (D(-.30, -.35, -.90), 0), 'farmR': (D(.45, -.95, .10), 40), 'handR': (D(.4, -.9, .15), 0),
           'thighL': (D(.18, -.12, -1), 0), 'shinL': (D(.10, .12, -1), 0), 'footL': (D(.25, -1, -.40), 0),
           'thighR': (D(-.18, .06, -1), 0), 'shinR': (D(-.10, .20, -1), 0), 'footR': (D(-.3, -1, -.40), 0)}
    CURL = {s: dict(th=(15, 25, 20), fi=(45, 50, 30)) for s in 'LR'}

R, H = {}, {}   # world rotation of each bone against rest; posed head
for n, (p, a, b) in BONES.items():
    Rp = R[p] if p else Matrix.Identity(3)
    H[n] = (H[p] + R[p] @ (a - BONES[p][1])) if p else root
    cur = (Rp @ (b - a)).normalized()
    if n in AIM:
        d, tw = AIM[n]
        R[n] = Quaternion(d, math.radians(tw)).to_matrix() @ cur.rotation_difference(d).to_matrix() @ Rp
    elif n[:2] in ('th', 'in', 'mi', 'ri', 'pi') and n[2:3].isdigit():
        s = n[-1]; c = CURL[s]['th' if n.startswith('th') else 'fi'][int(n[2]) - 1]
        m = 1 if s == 'L' else -1
        # flexion axis at rest: the knuckle line (along +y); the thumb folds across the palm
        ax = V((0, 1, 0)) if not n.startswith('th') else V((-.2 * m, .35, 1)).normalized()
        ang = c * m if not n.startswith('th') else c * m
        ax = (Rp @ ax).normalized()
        R[n] = Quaternion(ax, math.radians(ang)).to_matrix() @ Rp
    else: R[n] = Rp.copy()
for n, (p, a, b) in BONES.items():
    pb = arm.pose.bones[n]
    pb.matrix = Matrix.Translation(H[n]) @ (R[n] @ arm.data.bones[n].matrix_local.to_3x3()).to_4x4()
    bpy.context.view_layer.update()
body.modifiers['Armature' if 'Armature' in body.modifiers else 'rig'].use_deform_preserve_volume = True

def baked(obj, name, levels=0):
    if 'Multires' in obj.modifiers: obj.modifiers['Multires'].levels = levels
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg)); me.name = name
    o = bpy.data.objects.new(name, me); COL.objects.link(o); return o
low = baked(body, 'body_low')
hi = baked(body, 'skin', 2)
hi_rest_src = body
posed = np.array([v.co for v in low.data.vertices])
kd = KDTree(len(posed)); [kd.insert(V(p), i) for i, p in enumerate(posed)]; kd.balance()
part = np.array([max(((g.weight, body.vertex_groups[g.group].name) for g in v.groups), default=(0, 'pelvis'))[1] for v in body.data.vertices])

for o in list(COL.objects):
    if o is body: COL.objects.unlink(o); S.collection.objects.link(o); o.hide_render = True
arm.hide_render = True

# ---------------------------------------------------------------- clothes
def smooth_mesh(o, it, f=.5):
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = it; m.factor = f
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
KDS = {}
def shell(name, keep, off, voxel, cut, smooth=4):
    """A loose closed skin over part of the posed body: offset, fused by voxels, then opened where cut() says."""
    bm = bmesh.new(); bm.from_mesh(low.data); bm.verts.ensure_lookup_table(); bm.normal_update()
    o_ = [off(rest[v.index], part[v.index]) for v in bm.verts]
    for v, k in zip(bm.verts, o_): v.co += v.normal * k
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(rest[v.index], part[v.index])], context='VERTS')
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    near = KDTree(len(posed))
    for i, q in enumerate(posed):
        if keep(rest[i], part[i]): near.insert(V(q), i)
    near.balance(); o['k'] = 1; KDS[name] = near
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True
    smooth_mesh(o, smooth); apply(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = []
    for v in bm.verts:
        i = near.find(v.co)[1]
        if cut(rest[i], part[i], v.co): kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    # keep the biggest island
    seen, best = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, isl = [v], []; seen.add(v)
        while st:
            x = st.pop(); isl.append(x)
            for e in x.link_edges:
                w = e.other_vert(x)
                if w not in seen: seen.add(w); st.append(w)
        if len(isl) > len(best): best = isl
    b = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in b], context='VERTS')
    for _ in range(3):                                     # no saw teeth: drop the ear faces, then relax the open edges
        ears = [f for f in bm.faces if sum(e.is_boundary for e in f.edges) >= 2]
        bmesh.ops.delete(bm, geom=ears, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for _ in range(40):
        new = {}
        for v in bm.verts:
            if v.is_boundary:
                n = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
                if len(n) == 2: new[v] = v.co * .5 + (n[0] + n[1]) * .25
        for v, c in new.items(): v.co = c
    bm.to_mesh(o.data); bm.free()
    return o
def restof(o):
    k = KDS.get(o.name, kd)
    return [(rest[i], part[i]) for i in (k.find(v.co)[1] for v in o.data.vertices)]
def sim(o, colliders, grow, frames, bend, pin, mass=.35, thick=.004):
    for c in colliders:
        if not any(m.type == 'COLLISION' for m in c.modifiers): c.modifiers.new('c', 'COLLISION')
        c.collision.thickness_outer = thick; c.collision.cloth_friction = 12
    g = o.vertex_groups.new(name='pin')
    for v, (r, p) in zip(o.data.vertices, restof(o)):
        w = pin(r, p)
        if w > 0: g.add([v.index], w, 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings
    s.quality = 7; s.mass = mass; s.bending_model = 'ANGULAR'
    s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 9; s.bending_stiffness = bend
    s.tension_damping = s.compression_damping = 12; s.bending_damping = 2; s.air_damping = 4
    s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.2; s.shrink_min = -grow; s.shrink_max = -grow
    m.collision_settings.distance_min = .004; m.collision_settings.collision_quality = 3
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    S.frame_start, S.frame_end = 1, frames
    for f in range(1, frames + 1): S.frame_set(f)
    apply(o); o.vertex_groups.clear()
    a = np.array([v.co for v in o.data.vertices]); print(o.name, len(a), a.min(0).round(2), a.max(0).round(2))

ARM = ('uarm', 'farm', 'hand', 'th1', 'th2', 'th3', 'in', 'mi', 'ri', 'pi')
isarm = lambda p: p.startswith(('uarm', 'farm', 'hand', 'th1', 'th2', 'th3', 'in', 'mi', 'ri', 'pi'))
def along(r, p):  # how far down the arm, 0 at the shoulder, 1 elbow, 2 wrist
    s = 1 if r[0] > 0 else -1
    a, b, c = (np.array(SIDE[k][i]) * (s, 1, 1) for k, i in (('uarm', 1), ('uarm', 2), ('farm', 2)))
    if p.startswith('uarm'): return float(np.dot(r - a, b - a) / np.dot(b - a, b - a))
    if p.startswith(('clav', 'chest')): return -1
    return 1 + float(np.dot(r - b, c - b) / np.dot(c - b, c - b))

trousers = shell('trousers', lambda r, p: r[2] < 1.06 and r[2] > .06 and not isarm(p),
                 lambda r, p: .016 + .010 * (r[2] < .45) + .008 * (r[2] < .2), .009,
                 lambda r, p, co: r[2] < .115 or r[2] > 1.02)
sim(trousers, [low], .055, 26, 1.6, lambda r, p: 1 if r[2] > .97 else (.25 if r[2] < .14 else 0))

HEM = .865
def cutj(r, p, co):
    if isarm(p): return along(r, p) > 1.56
    return r[2] < HEM or (r[2] > 1.415 and abs(r[0]) < .11)
jacket = shell('jacket', lambda r, p: (r[2] > HEM - .04 and r[2] < 1.45 and (not isarm(p))) and not p.startswith(('thigh', 'head')) or (isarm(p) and along(r, p) < 1.75),
               lambda r, p: .034 if not isarm(p) else .028, .0088, cutj, 6)
sim(jacket, [low, trousers], .10, 32, 4.0, lambda r, p: .9 if (r[2] > 1.37 and abs(r[0]) < .10) else (.6 if (isarm(p) and along(r, p) > 1.45) or r[2] < HEM + .02 and not isarm(p) else 0), .5, .005)

# ---------------------------------------------------------------- the rest of him
def tag(o):  # rest-pose coordinates as an attribute, for patches, seams and wear
    a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
    a.data.foreach_set('vector', np.array([r for r, _ in restof(o)]).ravel())
tag(trousers); tag(jacket); tag(hi)
rest_hi = np.empty(len(hi.data.vertices) * 3); hi.data.attributes['rest'].data.foreach_get('vector', rest_hi)

def mesh(name, verts, faces, smooth=True, mat=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def tube(name, pts, ra, rb, up=None, closed=True, n=14, mat=None, twist=None):
    """An elliptical tube along pts: ra across (along `up`), rb thick."""
    P = [V(p) for p in pts]; N = len(P); vs, fs = [], []
    for i, p in enumerate(P):
        t = (P[(i + 1) % N] - P[i - 1]) if closed else (P[min(i + 1, N - 1)] - P[max(i - 1, 0)])
        t.normalize(); u = V(up[i] if up is not None else (0, 0, 1)); u = (u - t * u.dot(t)).normalized(); w = t.cross(u)
        a = ra[i] if hasattr(ra, '__len__') else ra; b = rb[i] if hasattr(rb, '__len__') else rb
        for k in range(n):
            g = 2 * math.pi * k / n
            vs.append(p + u * math.cos(g) * a + w * math.sin(g) * b)
    for i in range(N if closed else N - 1):
        for k in range(n):
            j, l = (i + 1) % N, (k + 1) % n
            fs.append((i * n + k, i * n + l, j * n + l, j * n + k))
    if not closed: fs += [tuple(range(n)), tuple(range((N - 1) * n, N * n))]
    return mesh(name, vs, fs, mat=mat)
def loops(o):
    bm = bmesh.new(); bm.from_mesh(o.data); seen, out = set(), []
    for e in bm.edges:
        if e.is_boundary and e not in seen:
            lp, v, cur = [e.verts[0].co.copy()], e.verts[1], e; seen.add(e)
            while True:
                lp.append(v.co.copy()); nx = [x for x in v.link_edges if x.is_boundary and x not in seen]
                if not nx: break
                cur = nx[0]; seen.add(cur); v = cur.other_vert(v)
            print('  loop', o.name, len(lp), 'closed', (lp[0] - lp[-1]).length < .02)
            if len(lp) > 25: out.append(lp)
    bm.free(); return out
def relax(P, it):
    P = np.array(P)
    for _ in range(it): P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25
    return P
def resample(P, n):
    P = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, d[-1], n, endpoint=False), d, P[:, k]) for k in range(3)], 1)

# --- materials
def mat(name, color, rough=.8, metal=0, var=.25, scale=9, bump=.15, bscale=120, sheen=0, sss=0, extra=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    co = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .65
    L.new(co.outputs['Object'], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    c = np.array(color); e[0].position, e[1].position = .3, .72
    e[0].color = (*(c * (1 - var)), 1); e[1].color = (*np.minimum(c * (1 + var), 1), 1)
    L.new(n.outputs['Fac'], r.inputs['Fac']); out = r.outputs['Color']
    if extra: out = extra(N, L, out)
    L.new(out, b.inputs['Base Color'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 5; L.new(co.outputs['Object'], n2.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004
    L.new(n2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .5
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.012, .005, .003); b.inputs['Subsurface Scale'].default_value = 1
    return m
def patch(centers, radius, color):
    """Leather patches round rest-pose points (elbows, knees), with a soft worn edge."""
    def f(N, L, out):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'rest'
        ab = N.new('ShaderNodeVectorMath'); ab.operation = 'ABSOLUTE'; L.new(a.outputs['Vector'], ab.inputs[0])
        for c in centers:
            d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = c; L.new(ab.outputs[0], d.inputs[0])
            k = N.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value = radius; k.inputs['From Max'].default_value = radius * .88; L.new(d.outputs['Value'], k.inputs['Value'])
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['B'].default_value = (*color, 1)
            L.new(k.outputs['Result'], x.inputs['Factor']); L.new(out, x.inputs['A']); out = x.outputs['Result']
        return out
    return f
M_SKIN = mat('skin', (.42, .22, .135), .5, var=.12, scale=14, bump=.05, bscale=400, sss=.12)
M_JACKET = mat('jacket', (.115, .085, .045), .82, var=.35, scale=6, bump=.25, bscale=260, sheen=.25, extra=patch([(.30, .06, 1.13)], .062, (.075, .032, .014)))
M_ROLL = mat('rolled', (.24, .17, .095), .9, var=.2, bump=.3, bscale=300, sheen=.4)
M_TROUSERS = mat('trousers', (.052, .057, .062), .88, var=.4, scale=5, bump=.3, bscale=300, sheen=.25, extra=patch([(.15, -.045, .49)], .07, (.10, .065, .04)))
M_SCARF = mat('scarf', (.36, .085, .028), .92, var=.25, scale=10, bump=.6, bscale=220, sheen=.6)
M_BOOT = mat('boot', (.075, .034, .016), .45, var=.5, scale=14, bump=.25, bscale=60)
M_SOLE = mat('sole', (.02, .016, .013), .85)
M_LEATHER = mat('strap', (.06, .026, .012), .5, var=.4, scale=20)
M_BRASS = mat('brass', (.55, .33, .12), .32, 1, var=.3, scale=30, bump=.1)
M_GLASS = mat('lens', (.02, .035, .04), .05, .2)
M_HAIR = bpy.data.materials.new('hair'); M_HAIR.use_nodes = True; t = M_HAIR.node_tree
h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'; h.inputs['Melanin'].default_value = .82; h.inputs['Melanin Redness'].default_value = .35
h.inputs['Roughness'].default_value = .35; h.inputs['Radial Roughness'].default_value = .5; h.inputs['Random Roughness'].default_value = .3; h.inputs['Random Color'].default_value = .3
t.links.new(h.outputs[0], t.nodes['Material Output'].inputs['Surface'])

for o, m in ((hi, M_SKIN), (jacket, M_JACKET), (trousers, M_TROUSERS)): o.data.materials.clear(); o.data.materials.append(m)

# rolled cuffs, hem and trouser turn-ups follow the open edges of the simulated cloth
for o, m in ((jacket, M_ROLL), (trousers, M_TROUSERS)):
    for lp in loops(o):
        P = relax(resample(relax(lp, 6), 72), 5); c = P.mean(0); r = rest[KDS[o.name].find(V(c))[1]]
        size = np.linalg.norm(P - c, axis=1).mean()
        nrm = V(np.linalg.svd(P - c)[2][2])
        if o is jacket and size < .085:
            w = np.array([.017 + .003 * noise.noise(V(p) * 30) for p in P])
            tube('cuff', P + (P - c) / size * .004, w, .0075, [nrm] * 72, mat=M_ROLL)
            Q = c + (P - c) * 1.02 + np.array(nrm) * .012
        elif o is jacket and c[2] < .9: tube('hem', P + (P - c) / size * .003, .019, .007, [nrm] * 72, mat=M_JACKET)
        elif o is trousers and size < .12: tube('turnup', P + (P - c) / size * .003, .019, .006, [nrm] * 72, mat=M_TROUSERS)
for o, th in ((jacket, .006), (trousers, .003)):
    m = o.modifiers.new('sol', 'SOLIDIFY'); m.thickness = th; m.offset = 0
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = 1
    o.data.shade_smooth()

# boots: a smooth shell over the foot, on a real sole
for s, m in (('L', 1), ('R', -1)):
    b = shell('boot' + s, lambda r, p: r[0] * m > 0 and r[2] < .24 and p.startswith(('foot', 'shin')), lambda r, p: .012 + .004 * (r[2] < .06), .008,
              lambda r, p, co: r[2] > .21, 9)
    b.data.materials.append(M_BOOT); b.data.shade_smooth()
    Rf, hf = R['foot' + s], H['foot' + s]; a0 = BONES['foot' + s][1]
    loc = np.array([np.array(Rf.transposed() @ (v.co - hf)) + np.array(a0) for v in b.data.vertices])     # back in rest space
    lowb = loc[loc[:, 2] < .035][:, :2]; c = lowb.mean(0); ang = np.arctan2(*(lowb - c).T[::-1]); ring = []
    for k in range(48):
        g = -math.pi + 2 * math.pi * k / 48; d = np.array([math.cos(g), math.sin(g)]); ring.append(c + d * ((lowb - c) @ d).max())
    ring = relax(np.array(ring), 3); c = ring.mean(0); vs, fs = [], []
    zs = [(-.010, 1.0), (-.028, 1.0), (-.028, .9), (-.010, .9)]
    for z, k in ((.010, 1.0), (.0, 1.03), (-.012, 1.03), (-.015, 1.0)):
        for q in ring: x = c + (q - c) * k; vs.append(hf + Rf @ (V((x[0], x[1], z)) - a0))
    for j in range(3):
        for i in range(48): fs.append((j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i))
    fs += [tuple(range(48)), tuple(range(144, 192))]
    mesh('sole', vs, fs, mat=M_SOLE)
    bv = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get())
    for i in range(5):                                                              # laces over the instep
        y, z = -.035 - .018 * i, .25; pts = []
        for k in range(9):
            x = BONES['foot' + s][1][0] + m * (.018 * (k / 8 - .5) * 2.2 + .008 + .06 * -(y))
            hit = bv.ray_cast(hf + Rf @ (V((x, y + .006 * math.sin(k * .8), z)) - a0), Rf @ V((0, 0, -1)))[0]
            if hit: pts.append(hit + Rf @ V((0, 0, .002)))
        if len(pts) > 4: tube('lace', pts, .0022, .0022, closed=False, n=6, mat=M_ROLL)

# scarf: two loose turns round the neck and an end the wind takes
Rn, hn = R['neck'], H['neck']
def neckp(x, y, z): return hn + Rn @ (V((x, y, z)) - BONES['neck'][1])
pts, wa, wb = [], [], []
for i in range(150):
    t = i / 149; g = t * 2 * math.pi * 2.15 + 1.2
    rx, ry = .082 + .012 * t, .088 + .014 * t
    n = noise.noise(V((math.cos(g) * 2, math.sin(g) * 2, t * 6)))
    pts.append(neckp(rx * math.cos(g) * (1 + .10 * n), .008 + ry * math.sin(g) * (1 + .12 * n), 1.405 + .042 * t + .013 * math.sin(g * 1.5 + 1) + .010 * n))
    wa.append(.031 + .009 * noise.noise(V((g * 1.7, 0, t * 5)))); wb.append(.017 + .006 * noise.noise(V((g * 2.3, 4, t * 5))))
scarf = tube('scarf', pts, wa, wb, closed=False, n=28, mat=M_SCARF)
sc = scarf.data
for v in sc.vertices:                                                                # creases that run along the cloth
    q = noise.noise(V((v.co.x * 9, v.co.y * 9, v.co.z * 85))); v.co += v.normal * (.0085 * q)
def ribbon(name, start, path, width, m, n=70, k=9):
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n; p, side = path(t)
        for j in range(k + 1):
            u = j / k - .5; w = width * (1 - .25 * t * (1 - t))
            f = .012 * math.sin(u * 9 + t * 5) * min(1, .4 + t) + .006 * noise.noise(V((u * 5, t * 7, 3)))
            vs.append(start + p + side * (u * w) + V((0, .0, 1)) * f * .6 + V((1, 0, 0)) * f)
    for i in range(n):
        for j in range(k): fs.append((i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j))
    o = mesh(name, vs, fs, mat=m); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .006; md = o.modifiers.new('b', 'SUBSURF'); md.levels = md.render_levels = 1; return o
WIND = V((.12, 1, .0))
nape = neckp(.045, .092, 1.42)
def tail(L, drop, ph, sx):
    def f(t):
        s = t * L
        p = V((sx * t + .03 * math.sin(t * 6 + ph), s * (.95 - .15 * t), .02 - drop * t ** 1.3 + (.045 * t + .008) * math.sin(t * 9 + ph)))
        g = .9 * math.sin(t * 5 + ph); return p, V((math.sin(g) * .5, .1, math.cos(g))).normalized()
    return f
ribbon('scarf_end', nape, tail(.34, .13, .4, .05), .10, M_SCARF)
ribbon('scarf_end2', nape + V((-.03, -.005, -.01)), tail(.24, .20, 2.1, -.02), .085, M_SCARF)

# --- hair and a short beard: strands from the posed skin, leaning with the wind
P = np.empty(len(hi.data.vertices) * 3); hi.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
RH = rest_hi.reshape(-1, 3)          # nearest base vertex: coarse, so rebuild it exactly from the head bone
Rh, hh = np.array(R['head']), np.array(H['head']); ph0 = np.array(BONES['head'][1])
isH = np.linalg.norm(P - hh, axis=1) < .26
loc = (P - hh) @ Rh + ph0
tri = np.empty(len(hi.data.polygons) * 4, int); ok = all(len(p.vertices) == 4 for p in hi.data.polygons); hi.data.polygons.foreach_get('vertices', tri); tri = tri.reshape(-1, 4)
cen = loc[tri].mean(1); nr = np.empty(len(tri) * 3); hi.data.polygons.foreach_get('normal', nr); nr = nr.reshape(-1, 3) @ Rh
ar = np.empty(len(tri)); hi.data.polygons.foreach_get('area', ar); near = isH[tri].all(1)
x, y, z = np.abs(cen[:, 0]), cen[:, 1], cen[:, 2]
line = np.interp(y, [-.16, -.118, -.078, -.060, -.034, -.012, .05], [1.67, 1.640, 1.600, 1.552, 1.575, 1.535, 1.492])
ear = (x > .0755) & (y > -.066) & (y < -.004) & (z < 1.585)
scalp = near & (z > line) & ~ear
jaw = near & (z > 1.445) & (z < np.interp(y, [-.15, -.10, -.06], [1.505, 1.515, 1.55])) & (y < -.045) & ~((x < .026) & (z > 1.488) & (z < 1.513)) & (nr[:, 2] > -.9) & (x < .078)
moust = near & (x < .032) & (z > 1.509) & (z < 1.523) & (y < -.13)
brow = near & (x > .012) & (x < .052) & (np.abs(z - (1.583 - .12 * np.abs(x - .032))) < .0045) & (y < -.10)
def strands(name, mask, n, length, steps, radius, dirf):
    f = np.flatnonzero(mask); f = rng.choice(f, n, p=ar[f] / ar[f].sum()); w = rng.dirichlet((1, 1, 1, 1), n)
    p = (loc[tri[f]] * w[:, :, None]).sum(1); d = nr[f]
    out = np.empty((n, steps, 3)); out[:, 0] = p - d * .001
    L = length(p) * rng.uniform(.6, 1.15, n)
    clump = np.array([noise.cell_vector(V(q * 55)) for q in p]) - .5
    for k in range(1, steps):
        d = dirf(p, d, k / steps, clump, n); d /= np.linalg.norm(d, axis=1)[:, None]
        p = p + d * (L / steps)[:, None]
        c = np.array([0, -.035, 1.585]); q = p - c; e = np.linalg.norm(q / (.079, .098, .098), axis=1)     # stay off the skull
        p = np.where((e < 1.0)[:, None], c + q / np.minimum(e, 1)[:, None], p); out[:, k] = p
    out = (out - ph0) @ Rh.T + hh
    cv = bpy.data.hair_curves.new(name); cv.add_curves([steps] * n)
    cv.attributes['position'].data.foreach_set('vector', out.ravel())
    ra = cv.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', (radius * (1 - .8 * np.tile(np.linspace(0, 1, steps), n))).astype(np.float32))
    o = bpy.data.objects.new(name, cv); COL.objects.link(o); cv.materials.append(M_HAIR); return o
wind = (np.array([.1, 1, .1]) @ Rh)
def hairdir(p, d, t, clump, n):
    fringe = np.clip((-.05 - p[:, 1]) / .08, 0, 1)[:, None]
    return d * .75 + clump * 1.5 + rng.normal(0, .20, (n, 3)) + wind * (.30 + .55 * t) + np.array([0, 0, .25 - 1.05 * t]) + fringe * np.array([0, .25, .55])
strands('hair', scalp, 15000, lambda p: np.where(p[:, 2] > 1.60, .068, .034), 9, .00042, hairdir)
strands('beard', jaw | moust, 9000, lambda p: np.full(len(p), .009), 4, .00026, lambda p, d, t, c, n: d * .5 + c * .15 + np.array([0, .1, -.8]) + rng.normal(0, .22, (n, 3)))
strands('brows', brow, 900, lambda p: np.full(len(p), .009), 4, .0003, lambda p, d, t, c, n: d * .3 + np.sign(p[:, :1]) * np.array([1, .3, .1]) + rng.normal(0, .15, (n, 3)))

# --- goggles pushed up on the forehead
def headp(v): return V(hh + (np.array(v) - ph0) @ Rh.T)
bvh = BVHTree.FromPolygons([V(q) for q in loc], [tuple(t) for t in tri[near]])
ring, ups = [], []
for i in range(64):
    g = 2 * math.pi * i / 64; d = V((math.sin(g), -math.cos(g), 0)); zc = 1.628 + .022 * math.cos(g)
    hit = bvh.ray_cast(V((0, -.03, zc)) + d * .3, -d)[0]; q = hit + d * (.011 if abs(g - math.pi) > .8 else .016)
    ring.append(headp(q)); ups.append(R['head'] @ V((0, 0, 1)))
tube('goggle_strap', relax(ring, 2), .0125, .003, ups, mat=M_LEATHER, n=10)
for sx in (-1, 1):
    ax = (R['head'] @ V((sx * .22, -1, .38))).normalized(); c = headp((sx * .034, -.139, 1.650))
    for r0, d0, d1, m in ((.027, -.018, .010, M_BRASS), (.030, .006, .013, M_BRASS), (.0245, .008, .0145, M_GLASS)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r0, depth=d1 - d0); o = bpy.context.object
        o.matrix_world = Matrix.Translation(c + ax * (d0 + d1) / 2) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        md = o.modifiers.new('b', 'BEVEL'); md.width = .0018; md.segments = 3; o.data.shade_auto_smooth() if hasattr(o.data, 'shade_auto_smooth') else None
        o.data.materials.append(m); S.collection.objects.unlink(o) if o.name in S.collection.objects else None; COL.objects.link(o); o.name = 'goggle'

# --- a satchel strap across the back and a tool belt with its pouch
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
vs, fs = [], []
for o in (jacket, trousers):
    me = o.evaluated_get(dg).to_mesh(); k = len(vs); vs += [v.co.copy() for v in me.vertices]; fs += [tuple(i + k for i in q.vertices) for q in me.polygons]
bv = BVHTree.FromPolygons(vs, fs)
def onto(c, d, off): h_ = bv.ray_cast(c + d * .45, -d)[0]; return (h_ + d * off) if h_ else c + d * .15
cc = (H['chest'] + H['spine2']) / 2; up = (H['neck'] - H['spine1']).normalized(); side = V((1, 0, 0)); fw = up.cross(side).normalized()
nn = (up * .80 + side * .62 + fw * .05).normalized(); a1 = nn.cross(fw).normalized(); a2 = nn.cross(a1)
pts = [onto(cc + up * .02, (a1 * math.cos(g) + a2 * math.sin(g)).normalized(), .003) for g in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
tube('strap', relax(pts, 5), .019, .0035, [nn] * 90, n=10, mat=M_LEATHER)
bc = H['spine1'] - up * .075
pts = [onto(bc, (side * math.cos(g) + fw * math.sin(g)).normalized(), .004) for g in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
P = relax(pts, 6); tube('belt', P, .022, .004, [up] * 90, n=10, mat=M_LEATHER)
for g, w_, h_, dd in ((.05, .10, .13, .045), (-.62, .055, .10, .03)):                       # pouches on his near hip
    d = (side * math.cos(g) - fw * math.sin(g)).normalized(); q = onto(bc, d, dd / 2 + .006) - up * .055
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = 'pouch'
    m3 = Matrix((d.cross(up), d, up)).transposed(); o.matrix_world = Matrix.Translation(q) @ m3.to_4x4() @ Matrix.Diagonal((w_, dd, h_, 1))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    md = o.modifiers.new('b', 'BEVEL'); md.width = .012; md.segments = 4; o.data.materials.append(M_LEATHER); o.data.shade_smooth()
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    COL.objects.link(o)
    bpy.ops.mesh.primitive_cube_add(size=1); f_ = bpy.context.object; f_.name = 'flap'
    f_.matrix_world = Matrix.Translation(q + up * h_ * .27 + d * .004) @ m3.to_4x4() @ Matrix.Diagonal((w_ * 1.04, dd * 1.08, h_ * .5, 1))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    md = f_.modifiers.new('b', 'BEVEL'); md.width = .010; md.segments = 4; f_.data.materials.append(M_LEATHER); f_.data.shade_smooth()
    for c_ in list(f_.users_collection): c_.objects.unlink(f_)
    COL.objects.link(f_)

# jacket collar, half turned up under the scarf
ring, ups = [], []
for i in range(60):
    g = 2 * math.pi * i / 60; k = .5 + .5 * math.sin(g)
    ring.append(neckp(.098 * math.cos(g), .012 + .098 * math.sin(g), 1.375 + .03 * k)); ups.append(Rn @ V((math.cos(g) * .55, math.sin(g) * .55, .9)))
tube('collar', ring, .032, .006, ups, mat=M_JACKET)

# --- the apple, bitten, in the hand that holds it
if POSE == 'sit':
    tips = [H[n] + R[n] @ (BONES[n][2] - BONES[n][1]) for n in ('th3L', 'in3L', 'mi3L', 'ri3L')]
    knk = (H['in1L'] + H['mi1L'] + H['ri1L']) / 3
    palm = (H['handL'] + knk * 2) / 3; pn = (R['handL'] @ V((-1, .0, -.35))).normalized()
    ac = palm + pn * .056 + (R['handL'] @ V((0, 0, -1))) * .022
    with bpy.data.libraries.load(f'{ASSETS}/food_apple_01/food_apple_01.blend') as (s_, d_): d_.objects = ['food_apple_01']
    ap = d_.objects[0]; COL.objects.link(ap); ap.name = 'apple'
    ap.matrix_world = Matrix.Translation(ac) @ Quaternion((1, 0, 0), .35).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -.042))
    M_FLESH = mat('flesh', (.78, .62, .33), .45, var=.12, scale=60, bump=.4, bscale=150, sss=.2)
    bpy.context.view_layer.update()
    tom = (headp((0, -.15, 1.503)) - ac).normalized()
    cu = bmesh.new()
    for off, r in (((.6, 0, .25), .020), ((-.1, 0, .35), .021), ((.3, 0, -.5), .019), ((1.1, 0, -.2), .017)):
        c = ac + (tom + V(off) * .42).normalized() * .043
        bmesh.ops.create_icosphere(cu, subdivisions=4, radius=r, matrix=Matrix.Translation(c))
    me = bpy.data.meshes.new('bite'); cu.to_mesh(me); cu.free(); me.materials.append(M_FLESH); bo = bpy.data.objects.new('bite', me); S.collection.objects.link(bo); bo.hide_render = True; bo.hide_viewport = False
    ap.data.materials.append(M_FLESH)
    md = ap.modifiers.new('bite', 'BOOLEAN'); md.object = bo; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.use_self = True; md.material_mode = 'TRANSFER'
    apply(ap); print('apple mats', [m.name for m in ap.data.materials], 'at', ac, 'mouth', headp((0, -.15, 1.503)))
    bpy.data.objects.remove(bo)

for o in list(S.collection.objects):
    if o.type == 'MESH' and o is not body: print('stray', o.name)
bpy.data.objects.remove(low); bpy.data.objects.remove(body); bpy.data.objects.remove(arm)
np.savez(f'{OUT}/figure-{POSE}.npz', **{f'{n}_h': np.array(H[n]) for n in BONES}, **{f'{n}_R': np.array(R[n]) for n in BONES})
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/figure-{POSE}.blend', compress=True)
