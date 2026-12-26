"""Shape helpers for Blender: tubes, blobs, boxes, lathes, faceted peaks. Everything is white
clay; the paint comes later (pintar.py), from the material index each object carries."""
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix as M, Euler, noise

MATS = ['ceu', 'pele', 'cabelo', 'casaco', 'calca', 'bota', 'cachecol', 'camisa', 'maca', 'polpa', 'folha',
        'lata', 'latao', 'lente', 'tinta', 'madeira', 'madeira2', 'metal', 'tela', 'lona', 'lona2', 'corda',
        'chao', 'grama', 'neve', 'pico', 'pico2', 'longe', 'longe2', 'nuvem', 'vermelho', 'luva', 'papel',
        'mundo1', 'mundo2', 'mundo3', 'vidro', 'liquido', 'janela', 'concreto', 'andaime', 'anel', 'fio',
        'helice', 'fita', 'mar', 'telhado', 'rasgo', 'nuvem2', 'branco', 'bigode', 'liquido2', 'lenco']
IDX = {n: i for i, n in enumerate(MATS)}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in MATS:
        m = bpy.data.materials.new(n)
        m.pass_index = IDX[n]
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        d = nt.nodes.new('ShaderNodeBsdfDiffuse')
        d.inputs[0].default_value = (1, 1, 1, 1)
        o = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(d.outputs[0], o.inputs[0])


def mk(name, verts, faces, mat, smooth=True, xf=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    mats = [mat] if isinstance(mat, str) else mat
    for k in mats: me.materials.append(bpy.data.materials[k])
    for p in me.polygons: p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    if xf is not None: ob.matrix_world = xf
    bpy.context.scene.collection.objects.link(ob)
    return ob


def spline(pts, n=6):
    """Catmull-Rom through pts (any dimension tuples)."""
    P = [tuple(p) for p in pts]
    if len(P) < 3: return P
    P = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + P + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(P[-2])
    return out


def tube(pts, mat='pele', seg=14, n=6, flat=1.0, xf=None, name='tubo'):
    """A tapered round-ended tube; each point is (x, y, z, radius). flat squashes one axis."""
    S = spline(pts, n)
    c = [V(p[:3]) for p in S]; r = [max(p[3], .0004) for p in S]
    # round the ends
    def cap(a, b, ra, rev):
        d = (a - b).normalized(); o = []
        for k in (1, .92, .72, .4):
            o.append((a + d * ra * k, ra * math.sqrt(max(1 - k * k, .0004))))
        return o if rev else o[::-1]
    A = cap(c[0], c[1], r[0], True); B = cap(c[-1], c[-2], r[-1], False)
    c = [a for a, _ in A] + c + [b for b, _ in B]; r = [a for _, a in A] + r + [b for _, b in B]
    t0 = (c[1] - c[0]).normalized()
    u = t0.orthogonal().normalized()
    vs, fs = [], []
    for i in range(len(c)):
        t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized(); w = t.cross(u)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append(c[i] + (u * math.cos(a) + w * math.sin(a) * flat) * r[i])
    for i in range(len(c) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    fs.append(tuple(range(seg))); fs.append(tuple((len(c) - 1) * seg + k for k in range(seg)))
    return mk(name, vs, fs, mat, xf=xf)


def ball(c, r, mat, seg=24, rot=None, name='bola', smooth=True):
    if not hasattr(r, '__len__'): r = (r, r, r)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1)
    R = Euler(rot or (0, 0, 0)).to_matrix()
    vs = [V(c) + R @ V((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    return mk(name, vs, fs, mat, smooth)


def box(c, s, mat, rot=(0, 0, 0), bevel=.0, wob=.0, name='caixa', taper=1.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = taper if v.co.z > 0 else 1
        v.co = V((v.co.x * s[0] * k, v.co.y * s[1] * k, v.co.z * s[2])) + V([random.uniform(-wob, wob) for _ in range(3)])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.6)
    bm.verts.index_update()
    R = Euler(rot).to_matrix()
    vs = [V(c) + R @ v.co for v in bm.verts]; fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    return mk(name, vs, fs, mat, False)


def lathe(prof, mat, c=(0, 0, 0), rot=(0, 0, 0), seg=28, smooth=True, name='torno', a0=0, a1=2 * math.pi):
    """prof: (radius, height) pairs, turned around the local Z axis."""
    R = Euler(rot).to_matrix(); vs, fs = [], []
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    m = seg if full else seg + 1
    for r, h in prof:
        for k in range(m):
            a = a0 + (a1 - a0) * k / seg
            vs.append(V(c) + R @ V((max(r, .0005) * math.cos(a), max(r, .0005) * math.sin(a), h)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            j = (k + 1) % m
            fs.append((i * m + k, i * m + j, (i + 1) * m + j, (i + 1) * m + k))
    return mk(name, vs, fs, mat, smooth)


def fuse(obs, mat, voxel=.012, smooth=6, name='massa'):
    """Several overlapping shapes into one soft clay body."""
    bm = bmesh.new()
    for o in obs:
        t = o.data.copy(); t.transform(o.matrix_world); bm.from_mesh(t); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    a = ob.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel
    b = ob.modifiers.new('s', 'SMOOTH'); b.iterations = smooth; b.factor = .5
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); ob.data = me2
    me2.materials.clear(); me2.materials.append(bpy.data.materials[mat])
    for p in me2.polygons: p.use_smooth = True; p.material_index = 0
    return ob


def group(obs, xf):
    for o in obs: o.matrix_world = xf @ o.matrix_world
    return obs


def new_since(before):
    return [o for o in bpy.data.objects if o not in before]


def peak(c, R, H, seed, mats=('pico', 'neve'), n=30, rings=11, snow=.55, ridge=.32, power=.86, squash=1.0, rot=0):
    """A big simple mountain: a few strong ridges, flat planes, a jagged snow line."""
    rnd = random.Random(seed); vs, fs, mi = [V((c[0], c[1], c[2] + H))], [], []
    k = rnd.choice([4, 5]); ph = rnd.uniform(0, 6)
    warp = [rnd.uniform(-.3, .3) for _ in range(n)]
    for i in range(1, rings + 1):
        t = i / rings
        for j in range(n):
            a = 2 * math.pi * j / n + rot
            w = a * k + ph + warp[j] + 1.1 * math.sin(t * 5 + seed + a)
            rg = abs(((w / math.pi) % 2) - 1) * 2 - 1            # -1..1 triangle wave: ridge to gully
            r = R * t * (1 + rnd.uniform(-.045, .045))
            h = H * (1 - t ** power) + H * ridge * rg * t * (1 - t) * 1.25 + H * .035 * rnd.uniform(-1, 1) * (t < .97)
            vs.append(V((c[0] + r * math.cos(a), c[1] + r * math.sin(a) * squash, c[2] + h)))
    for j in range(n): fs.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(rings - 1):
        for j in range(n):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n
            q = (a, a + n, b + n, b)
            if (i + j) % 2: fs += [(a, a + n, b + n), (a, b + n, b)]
            else: fs += [(a, a + n, b), (b, a + n, b + n)]
    ob = mk('pico', vs, fs, list(mats), False)
    for p in ob.data.polygons:
        z = (p.center.z - c[2]) / H
        p.material_index = 1 if z > snow + .10 * noise.noise(p.center * (6 / R)) + .05 * rnd.uniform(-1, 1) else 0
    return ob


def ground(size, res, fn, mat, c=(0, 0), smooth=False):
    vs, fs = [], []
    for i in range(res + 1):
        for j in range(res + 1):
            x = c[0] + size[0] * (i / res - .5); y = c[1] + size[1] * (j / res - .5)
            vs.append((x, y, fn(x, y)))
    for i in range(res):
        for j in range(res):
            a = i * (res + 1) + j
            fs += [(a, a + res + 1, a + 1), (a + 1, a + res + 1, a + res + 2)]
    return mk('chao', vs, fs, mat, smooth)


def camera(pos, look, lens, w, h, roll=0, shift=(0, 0)):
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(cam)
    d = (V(look) - V(pos)).normalized()
    cam.matrix_world = M.Translation(V(pos)) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ M.Rotation(roll, 4, 'Z')
    cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = lens; cd.clip_end = 6000; cd.clip_start = .02
    cd.shift_x, cd.shift_y = shift
    s = bpy.context.scene; s.camera = cam; s.render.resolution_x, s.render.resolution_y = w, h
    return cam


def sun(direction, color, strength, angle=1.5):
    """direction: where the light comes FROM."""
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = strength; l.color = color; l.angle = math.radians(angle)
    o = bpy.data.objects.new('sol', l); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = V(direction).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return o


def render(path, samples=48, pct=100):
    """One multilayer EXR: light in the colour channels (R key sun, G open sky, B rim), plus
    material index, object index, normal, position and depth."""
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = True
    c = s.cycles; c.device = 'GPU'; c.samples = samples; c.use_denoising = True; c.max_bounces = 0
    c.use_adaptive_sampling = False; c.pixel_filter_type = 'BOX'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    for n in w.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs[0].default_value = (0, 1, 0, 1); n.inputs[1].default_value = 1
    s.view_settings.view_transform = 'Raw'
    s.render.film_transparent = True; s.render.resolution_percentage = pct
    vl = s.view_layers[0]
    vl.use_pass_material_index = vl.use_pass_object_index = vl.use_pass_normal = vl.use_pass_position = vl.use_pass_z = True
    for i, o in enumerate(x for x in bpy.data.objects if x.type == 'MESH'): o.pass_index = i + 1
    im = s.render.image_settings
    im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
