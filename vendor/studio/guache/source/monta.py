"""Blender side, once per set and size: builds the approved scene part by part and writes it as one flat list of triangles
(geo/<shot>-<size>.npz). No pose is made here. args: <direction folder> <out.npz> <montanha|subida|espaco> <desktop|phone>"""
import sys, os, math, random, json
import numpy as np
SRC, OUT, SHOT, SIZE = sys.argv[sys.argv.index('--') + 1:][:4]; sys.path.insert(0, SRC); phone = SIZE == 'phone'
sys.argv = ['x', '--', os.path.dirname(OUT), SHOT, SIZE, '100', '8']
ns = {'__file__': os.path.join(SRC, 'cenas.py'), '__name__': 'cenas'}
exec(compile(open(ns['__file__']).read().split("{'montanha': montanha")[0], 'cenas.py', 'exec'), ns)
import bpy, bmesh, gente
from formas import *
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
extra = {}
def tag(obs, part):
    for o in (obs if isinstance(obs, (list, set, tuple)) else [obs]):
        if 'part' not in o: o['part'] = part
    return obs
def part_of(name, f):
    q = set(bpy.data.objects); r = f(); tag(new_since(q), name); return r

anim = open(os.path.join(SRC, 'motion-test', 'anim.py')).read()
exec(anim[anim.index('def inventor():'):anim.index('# ---- one flat list')].replace("ns['montanha']()", ''))       # the test's own figure, robot and drone, part by part
inventor_sit = inventor

def mao(side):
    """A hand made to be posed: flat, palm centre at the origin, fingers along +X, the palm faces -Z, thumb toward +Y*side.
    Joints are kept beside it (mao.json) for the skinning."""
    s = side; J = {}
    for i, (y, L, r) in enumerate(((.046, .088, .0152), (.0155, .100, .0162), (-.0155, .094, .0158), (-.044, .074, .0142))):
        b = V((.048 - abs(y - .012) * .22, y * s, 0)); J[f'f{i}'] = [tuple(b), tuple(b + V((L * .48, y * .10 * s, 0))), tuple(b + V((L * .80, y * .15 * s, 0))), tuple(b + V((L * 1.12, y * .16 * s, 0)))]; J[f'r{i}'] = r
    J['f4'] = [(-.022, .036 * s, -.010), (.006, .068 * s, -.018), (.032, .086 * s, -.020), (.054, .094 * s, -.020)]; J['r4'] = .0185
    o = [ball((.0, 0, 0), (.056, .050, .027), 'pele', rot=(0, 0, 0)), ball((-.022, .022 * s, -.012), (.036, .030, .022), 'pele'), tube([(-.085, 0, 0, .036), (-.05, 0, 0, .037), (0, 0, 0, .036)], 'pele', flat=.8)]
    for i in range(5):
        r = J[f'r{i}']; p = J[f'f{i}']; o.append(tube([(*p[0], r * 1.12), (*p[1], r), (*p[2], r * .95), (*p[3], r * .86)], 'pele', n=4))
    f = fuse(o, 'pele', .0046, 2); return f, J

if SHOT == 'montanha':
    ns['inventor'], ns['robot'], ns['drone'] = inventor, robot, drone_
    ns['montanha']()
    for k, s in (('N', 1), ('F', -1)):
        f, J = mao(s); tag(f, 'mao' + k); extra['mao' + k] = J
else:
    ns['drone'] = drone_
    if SHOT == 'subida': ns['robot'] = gente_robot; ns['subida']()
    else:
        for n in ('jarvis', 'alvaras', 'lab'):
            k = 'planet_' + n; f0 = ns[k]; ns[k] = (lambda f0, n: lambda: tag(f0(), 'p_' + n))(f0, n)
        ns['espaco']()
# the bank of cloud the camera climbs through, in the camera's own space (metres; x right, y up, z toward us): two loose edges and a full middle
if SHOT != 'espaco':
    rnd = random.Random(21); q = set(bpy.data.objects); sx = 1.0 if phone else 1.75
    def cumulo(x, y, z_, r):                       # one heap: a wide body, crowns piled on its top, a flat foot
        ball((x, y, z_), (r * 1.7, r * .72, r * .6), 'nuvem', 26, name='banco')
        for i in range(9):
            a = math.pi * (i + rnd.uniform(-.2, .2)) / 8; k = r * rnd.uniform(.42, .72) * (.75 + .45 * math.sin(a)); ball((x + 1.5 * r * math.cos(a), y + (.10 + .62 * math.sin(a)) * r, z_ + rnd.uniform(.0, .45) * r), (k * 1.18, k * .95, k * .8), 'nuvem', 20, name='banco')
    for dz, hh, n, r0 in ((-9.0, 5.0, 40, 1.0), (-7.8, 4.5, 34, .82), (-6.6, 3.7, 24, .62)):
        n = int(n * sx)
        for i in range(n):
            y = -hh + 2 * hh * ((i * .618) % 1) if i % 3 else rnd.choice((-1, 1)) * hh * rnd.uniform(.90, 1.02); cumulo(-3.3 * sx * abs(dz) / 7.6 + 6.6 * sx * abs(dz) / 7.6 * ((i * .7549) % 1), y, dz + rnd.uniform(-.25, .25), r0 * rnd.uniform(.65, 1.3))
    for dz, n, r0 in ((-8.6, 15, .95), (-7.2, 13, .72)):              # the side that comes down first: round bellies, no straight edge
        n = int(n * (1 if phone else 1.6)); wd = 7.4 * sx * abs(dz) / 7.6
        for i in range(n):
            x = -wd / 2 + wd * (i + rnd.uniform(.2, .8)) / n; r = r0 * rnd.uniform(.7, 1.35); y = -5.45 * (1 if dz < -8 else .90) + rnd.uniform(-.35, .35)
            for k in range(3): ball((x + rnd.uniform(-.7, .7) * r, y + (k - 1) * .38 * r, dz + rnd.uniform(.0, .5)), (r * rnd.uniform(.75, 1.0), r * rnd.uniform(.7, .9), r * .6), 'nuvem', 22, name='banco')
    mk('fundo', [(-16, -4.0, -9.9), (16, -4.0, -9.9), (16, 4.7, -9.9), (-16, 4.7, -9.9)], [(0, 1, 2, 3)], 'nuvem', False)
    tag(new_since(q), 'bank')

obs = [o for o in bpy.data.objects if o.type == 'MESH']; OB = []; VV = []; T = []; TM = []; TO = []; TS = []; nv = 0
for i, o in enumerate(obs):
    me = o.data; me.transform(o.matrix_world); o.matrix_world.identity()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    n = len(me.vertices); f = len(me.polygons); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(f * 3, np.int32); me.polygons.foreach_get('vertices', t)
    mi = np.empty(f, np.int32); me.polygons.foreach_get('material_index', mi); sm = np.empty(f, bool); me.polygons.foreach_get('use_smooth', sm); lut = np.array([IDX[m.name] for m in me.materials])
    OB.append(dict(part=o.get('part', ''), v0=nv, v1=nv + n, mat=me.materials[0].name, name=o.name, shadow=bool(o.visible_shadow) and o.get('part', '') != 'bank'))
    VV.append(v.reshape(-1, 3)); T.append(t.reshape(-1, 3) + nv); TM.append(lut[np.minimum(mi, len(lut) - 1)]); TO.append(np.full(f, i + 1)); TS.append(sm); nv += n
R = dict(v=np.concatenate(VV).astype(np.float32), tri=np.concatenate(T), mat=np.concatenate(TM), obj=np.concatenate(TO), smooth=np.concatenate(TS))
if SHOT == 'montanha':     # a coarse coat for the cloth, and where each fine vertex sits on it
    o = next(o for o in obs if o.get('part') == 'coat' and len(o.data.vertices) > 5000); c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    m = c.modifiers.new('d', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .026; me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); bm.faces.ensure_lookup_table(); tr = BVHTree.FromBMesh(bm); cv = np.array([v.co for v in bm.verts]); ct = np.array([[v.index for v in f.verts] for f in bm.faces])
    b = next(d for d in OB if d['name'] == o.name); fi = [tr.find_nearest(V(p))[2] for p in R['v'][b['v0']:b['v1']]]; R.update(cv=cv, ct=ct, cbind=np.array(fi)); print('# coat fine', b['v1'] - b['v0'], 'coarse', len(cv), len(ct))
cam = bpy.context.scene.camera; L = [o for o in bpy.data.objects if o.type == 'LIGHT']
info = dict(objects=OB, lens=cam.data.lens, W=ns['W'], H=ns['H'], lights=[dict(m=[list(r) for r in l.matrix_world], color=list(l.data.color), energy=l.data.energy, angle=l.data.angle) for l in L], extra=extra)
np.savez(OUT, cam=np.array(cam.matrix_world), info=json.dumps(info), **R)
from collections import Counter
print('#', SHOT, SIZE, 'vertices', nv, 'triangles', len(R['tri']), 'objects', len(OB)); c = Counter()
for d in OB: c[d['part']] += d['v1'] - d['v0']
print('#', dict(c))
