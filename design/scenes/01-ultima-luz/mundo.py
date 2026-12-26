"""The world of "Última luz": noise, the range, its haze, materials, the props, the robot and the drone. Imported by the scene scripts."""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector as V, Matrix, Euler, Quaternion

# ------------------------------------------------------------ setup
def start(blend=None):
    if blend: bpy.ops.wm.open_mainfile(filepath=blend)
    else: bpy.ops.wm.read_homefile(use_empty=True)
    S = bpy.context.scene
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'GPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    S.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in S.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    return S

def camera(S, loc, look, lens, size, fstop=None, focus=None, shift=(0, 0), roll=0):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); S.collection.objects.link(o); S.camera = o
    o.location = loc; o.rotation_euler = ((V(look) - V(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)).to_euler()
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = lens; c.clip_start = .05; c.clip_end = 200000; c.shift_x, c.shift_y = shift
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus
    S.render.resolution_x, S.render.resolution_y = size
    return o

def render(S, out, samples, scale=100):
    """Linear pixels to <out>.npy; grade.py turns them into the picture."""
    S.cycles.samples = samples; S.cycles.adaptive_threshold = .02; S.render.resolution_percentage = scale
    S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '32'; S.render.filepath = out + '.exr'
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(out + '.exr', check_existing=False); im.colorspace_settings.name = 'Non-Color'
    a = np.empty(im.size[0] * im.size[1] * 4, 'f'); im.pixels.foreach_get(a)
    np.save(out + '.npy', a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]); os.remove(out + '.exr')

# ------------------------------------------------------------ noise
_p = np.random.default_rng(11).permutation(256); PERM = np.concatenate([_p, _p, _p]).astype(np.int32)
GA = np.linspace(0, 2 * np.pi, 256, endpoint=False); GX, GY = np.cos(GA).astype('f'), np.sin(GA).astype('f')
def perlin(x, y, seed=0):
    x = x + seed * 17.31; y = y - seed * 9.77
    xi, yi = np.floor(x), np.floor(y); xf, yf = (x - xi).astype('f'), (y - yi).astype('f'); xi = xi.astype(np.int64) & 255; yi = yi.astype(np.int64) & 255
    u, w = xf * xf * xf * (xf * (xf * 6 - 15) + 10), yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    def g(ix, iy, fx, fy): h = PERM[PERM[ix] + iy]; return GX[h] * fx + GY[h] * fy
    a = g(xi, yi, xf, yf); b = g(xi + 1, yi, xf - 1, yf); c = g(xi, yi + 1, xf, yf - 1); d = g(xi + 1, yi + 1, xf - 1, yf - 1)
    return (a + u * (b - a) + w * ((c + u * (d - c)) - (a + u * (b - a)))) * 1.5
def ridged(x, y, octaves=8, seed=0, gain=.5, lac=2.03):
    s = np.zeros_like(x, 'f'); amp, w, tot = 1., 1., 0
    for i in range(octaves):
        n = (1 - np.abs(perlin(x, y, seed + i))) ** 2; s += amp * n * w; w = np.clip(n * 1.6, 0, 1); tot += amp; amp *= gain; x, y = x * lac, y * lac
    return s / tot
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ------------------------------------------------------------ the range: a summit terrace at the origin, everything else far below
def height(x, y):
    r = np.hypot(x, y) + 1e-6; cx, cy = x / r, y / r
    r0 = 4.0 + 3.6 * np.clip(cx, 0, 1) ** 2 - .9 * np.clip(-cx, 0, 1) + .9 * perlin(cx * 1.7 + 5, cy * 1.7, 3) + .35 * perlin(cx * 6, cy * 6, 4)
    d = np.maximum(r - r0, 0)
    # the terrace: worn slabs, a little rubble
    slab = perlin(x * .55 + .4 * perlin(x * .9, y * .9, 6), y * .8, 7); step = .045 * (smooth(slab, -.06, .0) + smooth(slab, .22, .27)) - .045
    flat = step * smooth(np.hypot(x - .2, (y - .1) * .8), 1.9, 3.0) + .018 * perlin(x * 2.3, y * 2.3, 8) + .010 * ridged(x * 5, y * 5, 4, 9) + .0018 * perlin(x * 31, y * 31, 5)
    flat = flat + .22 * smooth(r, r0 - .9, r0 - .1) * np.clip(perlin(x * .9, y * .9, 12) + .25, 0, 1)
    peak = flat - (.60 * d + 34 * (1 - np.exp(-d / 17)))
    warp = 60 * perlin(x / 300, y / 300, 21); L, k = 1500., 0
    while L > .25:
        lim = np.clip(d / (L * .8), 0, 1)
        n = ridged((x + warp * (L > 40)) / L, (y - warp * (L > 40)) / L, 2, 30 + k); peak = peak + .24 * L * (n - .62) * lim; L *= .46; k += 1
    wx = x + 1500 * perlin(x / 7000, y / 7000, 51); wy = y + 1500 * perlin(x / 7000, y / 7000, 52)
    R = ridged(wx / 6200, wy / 6200, 10, 60, gain=.47)
    far = -1750 + (2150 + 500 * smooth(r, 6000, 22000)) * R ** 1.15
    far = far - 900 * (1 - smooth(r, 900, 5200))
    m = np.maximum(peak, far); k = 60.; t = np.clip(.5 + .5 * (peak - far) / k, 0, 1)
    return np.where(d > 60, far + (peak - far) * t + k * t * (1 - t), peak)

def grid(name, X, Y, Z, wrap=False):
    nr, na = X.shape; co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype('f')
    i = np.arange((nr - 1) * na).reshape(nr - 1, na); j = np.roll(i, -1, 1)
    if not wrap: i, j = i[:, :-1], j[:, :-1]
    q = np.stack([i, i + na, j + na, j], -1).reshape(-1, 4).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    if len(me.polygons) and me.polygons[0].normal.z < 0: me.flip_normals()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def terrain(mat, az=180, half=65, near=(1500, 520), far=(1300, 1100)):
    """A fine disc for the terrace and a wedge that opens to 45 km; spacing grows with distance, so detail stays even on screen."""
    out = []
    for nm, (na, nr), (r0, r1), full in (('terrace', near, (.05, 15), True), ('range', far, (14.6, 45000), half >= 180)):
        a = np.linspace(0, 2 * np.pi, na, endpoint=False) if full else np.radians(np.linspace(az - half, az + half, na))
        r = np.geomspace(max(r0, .05), r1, nr) if nm == 'range' else np.r_[np.linspace(.01, 1.5, nr // 8, endpoint=False), np.geomspace(1.5, r1, nr - nr // 8)]
        A, Rr = np.meshgrid(a, r); X, Y = Rr * np.cos(A), Rr * np.sin(A)
        o = grid(nm, X, Y, height(X, Y), full); o.data.materials.append(mat); out.append(o)
    return out

# ------------------------------------------------------------ node helpers
class T:
    def __init__(s, tree): s.t = tree
    def n(s, kind, **k):
        x = s.t.nodes.new('ShaderNode' + kind)
        for a, b in k.items():
            if a.startswith('i_'): x.inputs[int(a[2:])].default_value = b
            else: setattr(x, a, b)
        return x
    def link(s, v, sock):
        if hasattr(v, 'links') or isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0.):
        x = s.n('Math', operation=op); s.link(a, x.inputs[0]); s.link(b, x.inputs[1]); s.link(c, x.inputs[2]); return x.outputs[0]
    def vm(s, op, a, b=(0, 0, 0)):
        x = s.n('VectorMath', operation=op); s.link(a, x.inputs[0]); s.link(b, x.inputs[1]); return x.outputs[1] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else x.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=blend); s.link(f, x.inputs[0]); s.link(a, x.inputs[6]); s.link(b, x.inputs[7]); return x.outputs[2]
    def noise(s, v, scale, detail=5, rough=.55, dist=0):
        x = s.n('TexNoise'); s.link(v, x.inputs['Vector']); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist; return x.outputs[0]
    def ramp(s, f, stops):
        x = s.n('ValToRGB'); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1) if len(c) == 3 else c
        s.link(f, x.inputs[0]); return x.outputs[0]
    def rng(s, f, a, b, c=0., d=1.):
        x = s.n('MapRange'); s.link(f, x.inputs[0]); [setattr(x.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b, c, d))]; return x.outputs[0]
    def sep(s, v): x = s.n('SeparateXYZ'); s.link(v, x.inputs[0]); return x.outputs
    def comb(s, a, b, c): x = s.n('CombineXYZ'); s.link(a, x.inputs[0]); s.link(b, x.inputs[1]); s.link(c, x.inputs[2]); return x.outputs[0]

# ------------------------------------------------------------ sky and haze share one image, so ridges dissolve into the sky behind them
def tame(im, top, blur):
    """The photographed sky with its sun rolled off without changing hue, and a blurred copy that lights the haze."""
    from numpy.fft import rfft2, irfft2
    w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]; m = a.max(-1, keepdims=True); a = a * (top * (1 - np.exp(-m / top)) / np.maximum(m, 1e-6)); out = []
    for q, s in ((a, 0), (a, blur)):
        if s:
            fx, fy = np.fft.rfftfreq(w), np.fft.fftfreq(2 * h)[:, None]; g = np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2)); q = np.stack([irfft2(rfft2(np.vstack([q[..., c], q[::-1, :, c]])) * g, s=(2 * h, w))[:h] for c in range(3)], -1)
        b = bpy.data.images.new('sky', w, h, alpha=False, float_buffer=True); b.colorspace_settings.name = 'Non-Color'; b.pixels.foreach_set(np.concatenate([np.maximum(q, 0), np.ones((h, w, 1))], -1).astype('f').ravel()); b.update(); out.append(b)
    return out
class Sky:
    def __init__(s, image, rot=(0, 0, 0), strength=1., clamp=30., tint=(1, 1, 1), soft=None): s.soft, s.im, s.rot, s.k, s.clamp, s.tint = soft, image, rot, strength, clamp, tint
    def sample(s, t, vec, soft=False):
        mp = t.n('Mapping'); mp.inputs['Rotation'].default_value = s.rot; t.link(vec, mp.inputs[0])
        e = t.n('TexEnvironment', image=s.soft if soft and s.soft else s.im); t.link(mp.outputs[0], e.inputs[0])
        return t.vm('MULTIPLY', t.vm('MINIMUM', e.outputs[0], (s.clamp,) * 3), tuple(c * s.k for c in s.tint))
    def world(s, stars=0, disc=None):
        w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; t = T(w.node_tree); bg = w.node_tree.nodes['Background']
        d = t.vm('NORMALIZE', t.n('TexCoord').outputs[0]); x, y, z = t.sep(d); c = s.sample(t, t.comb(x, y, t.m('MAXIMUM', z, .012)))
        if disc:                                                   # the sun itself: (azimuth, elevation, strength)
            a, e = math.radians(disc[0]), math.radians(disc[1]); k = t.vm('DOT_PRODUCT', d, (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); an = t.m('MULTIPLY', t.m('ARCCOSINE', t.m('MINIMUM', k, 1)), 57.2958)
            g = t.m('ADD', t.m('MULTIPLY', t.rng(an, .74, .40), disc[2]), t.m('MULTIPLY', t.m('EXPONENT', t.m('MULTIPLY', an, -.42)), disc[2] * .085)); lp = t.n('LightPath').outputs['Is Camera Ray']; g = t.m('MULTIPLY', g, lp); c = t.vm('ADD', c, t.vm('MULTIPLY', (1., .55, .22), t.comb(g, g, g)))
        if stars:
            for sc, th, k in ((150, .15, 1.), (60, .075, 3.)):
                v = t.n('TexVoronoi'); v.inputs['Scale'].default_value = sc; t.link(d, v.inputs['Vector']); r = t.sep(v.outputs['Color'])
                p = t.m('MULTIPLY', t.m('POWER', t.m('MAXIMUM', t.m('SUBTRACT', 1, t.m('DIVIDE', v.outputs['Distance'], th)), 0), 1.5), t.m('POWER', r[0], 5))
                p = t.m('MULTIPLY', p, t.rng(z, .035, .16)); c = t.vm('ADD', c, t.vm('SCALE', t.mix(r[1], (1, .8, .62, 1), (.65, .8, 1, 1)), 0)) if False else t.vm('ADD', c, t.vm('MULTIPLY', t.mix(r[1], (1, .8, .62, 1), (.65, .8, 1, 1)), t.comb(*[t.m('MULTIPLY', p, k * stars)] * 3)))
        t.link(c, bg.inputs[0]); return w
def hazed(t, shader, sky, A=1 / 11000, B=1 / 700, zf=-760, H=150, lift=.02, gain=1., cool=None):
    """Aerial perspective inside the material: thin air everywhere, a sea of mist that thickens under zf."""
    g = t.n('NewGeometry'); d = t.n('CameraData').outputs['View Distance']; z1 = t.sep(g.outputs['Position'])[2]
    c = t.n('CombineXYZ'); vd = t.vm('SCALE', g.outputs['Incoming']); vd.node.inputs['Scale'].default_value = -1; x, y, z = t.sep(vd)
    e1 = t.m('EXPONENT', t.m('MINIMUM', t.m('DIVIDE', t.m('SUBTRACT', zf, z1), H), 6)); dz = t.m('MAXIMUM', t.m('SUBTRACT', 0, z1), 30)
    tau = t.m('MULTIPLY', d, t.m('ADD', A, t.m('MULTIPLY', t.m('DIVIDE', t.m('MULTIPLY', e1, H), dz), B)))
    f = t.m('SUBTRACT', 1, t.m('EXPONENT', t.m('MULTIPLY', tau, -1)))
    col = sky.sample(t, t.comb(x, y, t.m('MAXIMUM', z, lift)), True); em = t.n('Emission'); t.link(col, em.inputs[0]); em.inputs[1].default_value = gain
    if cool: t.link(t.mix(t.rng(d, cool[1], cool[2]), t.vm('ADD', t.vm('MULTIPLY', col, (cool[3],) * 3), cool[0]), col), em.inputs[0])
    lp = t.n('LightPath').outputs['Is Camera Ray']; mx = t.n('MixShader'); t.link(t.m('MULTIPLY', f, lp), mx.inputs[0]); t.link(shader, mx.inputs[1]); t.link(em.outputs[0], mx.inputs[2]); return mx.outputs[0]

def new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = T(m.node_tree); b = m.node_tree.nodes['Principled BSDF']; return m, t, b
def bump(t, b, h, strength, dist, prev=None):
    x = t.n('Bump'); x.inputs['Strength'].default_value = strength; x.inputs['Distance'].default_value = dist; t.link(h, x.inputs['Height'])
    if prev: t.link(prev, x.inputs['Normal'])
    if b: t.link(x.outputs[0], b.inputs['Normal'])
    return x.outputs[0]

def rock(assets, sky, **haze):
    m, t, b = new('rock'); P = t.n('NewGeometry'); pos = P.outputs['Position']
    def tex(id_, key, scale, data=False):
        f = next(os.path.join(r, n) for r, _, fs in os.walk(f'{assets}/{id_}') for n in fs if key in n.lower() and n.lower().endswith(('.jpg', '.png', '.exr')))
        x = t.n('TexImage', projection='BOX', projection_blend=.35); x.image = bpy.data.images.load(f, check_existing=True)
        if data: x.image.colorspace_settings.name = 'Non-Color'
        mp = t.vm('SCALE', pos); mp.node.inputs['Scale'].default_value = 1 / scale; t.link(mp, x.inputs[0]); return x.outputs[0]
    near = t.mix(.42, t.mix(t.rng(t.noise(pos, .55, 4), .42, .58), tex('aerial_rocks_02', '_diff', 5.), tex('rocky_terrain_02', '_diff', 2.6)), (.135, .108, .086, 1))
    far = t.ramp(t.noise(pos, .012, 9, .68), [(.3, (.030, .026, .024)), (.5, (.085, .072, .062)), (.72, (.17, .145, .12))])
    dist = t.vm('LENGTH', pos); col = t.mix(t.rng(dist, 25, 160), near, far)
    nz = t.sep(P.outputs['Normal'])[2]; z = t.sep(pos)[2]; var = t.noise(pos, .02, 6)
    grass = t.m('MULTIPLY', t.m('MULTIPLY', t.rng(t.m('ADD', nz, t.m('MULTIPLY', var, .25)), .84, .95), t.rng(dist, 20, 90)), t.rng(z, 150, -300))
    col = t.mix(grass, col, t.mix(var, (.035, .036, .014, 1), (.12, .095, .035, 1)))
    snow = t.m('MULTIPLY', t.rng(t.m('ADD', nz, t.m('MULTIPLY', t.noise(pos, .008, 8), .4)), .86, .96), t.m('MULTIPLY', t.rng(t.m('ADD', z, t.m('MULTIPLY', var, 260)), -330, -120), t.rng(dist, 900, 2600)))
    col = t.mix(snow, col, (.72, .74, .78, 1)); t.link(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .86; b.inputs['Specular IOR Level'].default_value = .3
    h = tex('aerial_rocks_02', '_disp', 5., True); n1 = bump(t, None, h, 1., .09); n2 = bump(t, None, t.noise(pos, 24, 8, .7), .45, .012, n1); bump(t, b, t.noise(pos, .05, 10, .7), .7, 9., None) if False else t.link(n2, b.inputs['Normal'])
    t.link(hazed(t, b.outputs[0], sky, **haze), m.node_tree.nodes['Material Output'].inputs[0]); return m

def metal(name, base, worn, rough=.38, metallic=1., wear=.5, scale=18):
    """Painted or raw metal: the paint goes at the edges and in patches, showing the metal under it."""
    m, t, b = new(name); co = t.n('TexCoord').outputs['Object']; n = t.noise(co, scale, 8, .7)
    bv = t.n('Bevel'); bv.inputs[0].default_value = .004; ed = t.m('SUBTRACT', 1, t.vm('DOT_PRODUCT', bv.outputs[0], t.n('NewGeometry').outputs['Normal']))
    f = t.rng(t.m('ADD', t.m('MULTIPLY', ed, 3.), n), .72 - wear * .2, .80 - wear * .2)
    t.link(t.mix(f, t.mix(t.noise(co, scale * 3, 5), (*[c * .6 for c in base], 1), (*base, 1)), (*worn, 1)), b.inputs['Base Color'])
    t.link(t.m('MAXIMUM', f, metallic), b.inputs['Metallic']); t.link(t.rng(n, .3, .7, rough - .1, rough + .22), b.inputs['Roughness']); bump(t, b, t.noise(co, 90, 6), .12, .002); return m
def wood(name, a, c, axis=0, scale=1.):
    m, t, b = new(name); co = t.n('TexCoord').outputs['Object']; s = [38 * scale] * 3; s[axis] = 3 * scale
    n = t.noise(t.vm('MULTIPLY', co, tuple(s)), 1., 8, .65, .6); t.link(t.ramp(n, [(.3, [k * .4 for k in a]), (.5, a), (.7, c)]), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .62; bump(t, b, n, .35, .003); return m
def plain(name, col, rough=.6, metallic=0, sheen=0):
    m, t, b = new(name); co = t.n('TexCoord').outputs['Object']; t.link(t.mix(t.noise(co, 40, 6), (*[k * .6 for k in col], 1), (*[min(1, k * 1.3) for k in col], 1)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic; b.inputs['Sheen Weight'].default_value = sheen; bump(t, b, t.noise(co, 260, 4), .3, .002); return m
def glow(name, col, k):
    m, t, b = new(name); b.inputs['Base Color'].default_value = (*[c * .2 for c in col], 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = k; b.inputs['Roughness'].default_value = .1; return m

# ------------------------------------------------------------ props
def bring(assets, id_, match=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1., skip=(), stretch=(1, 1, 1)):
    """Appends an asset's meshes under one empty. match: a name prefix, or None for all but the LOD copies."""
    with bpy.data.libraries.load(f'{assets}/{id_}/{id_}.blend') as (s, d):
        d.objects = [o for o in s.objects if (o.startswith(match) if match else not any(k in o for k in ('LOD1', 'LOD2', 'LOD3', 'geometry_nodes'))) and not o.startswith('wdg')]
    e = bpy.data.objects.new(id_, None); col = bpy.context.scene.collection; col.objects.link(e)
    for o in d.objects:
        if o is None or o.type != 'MESH' or any(k in o.name for k in skip): continue
        col.objects.link(o)
        if o.parent is None or o.parent not in d.objects or o.parent.type != 'MESH': mw = o.matrix_basis.copy(); o.parent = e; o.matrix_parent_inverse.identity(); o.matrix_basis = mw
    e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = [scale * k for k in stretch]; return e

class Kit:
    """Small rounded parts, all under one empty: how he builds things."""
    def __init__(s, name): s.e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(s.e); s.at = Matrix.Identity(4)
    def _add(s, o, mat, M, bev=0):
        for c in list(o.users_collection): c.objects.unlink(o)
        bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); o.parent = s.e; o.matrix_basis = s.at @ M; o.data.shade_smooth()
        if bev: m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = 3; m.limit_method = 'ANGLE'; m.harden_normals = True
        return o
    def box(s, c, size, mat, rot=(0, 0, 0), bev=.006):
        me = bpy.data.meshes.new('box'); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts); b.to_mesh(me); b.free()
        return s._add(bpy.data.objects.new('box', me), mat, Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4(), bev)
    def rod(s, a, b_, r, mat, r2=None, bev=.0015, n=28):
        a, b_ = V(a), V(b_); d = b_ - a; me = bpy.data.meshes.new('rod'); b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length); b.to_mesh(me); b.free()
        return s._add(bpy.data.objects.new('rod', me), mat, Matrix.Translation((a + b_) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), bev)
    def ball(s, c, r, mat, sq=(1, 1, 1)):
        me = bpy.data.meshes.new('ball'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=r); b.to_mesh(me); b.free()
        return s._add(bpy.data.objects.new('ball', me), mat, Matrix.Translation(c) @ Matrix.Diagonal((*sq, 1)))
    def wire(s, pts, r, mat, cyclic=False):
        c = bpy.data.curves.new('wire', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
        for p, q in zip(sp.points, pts): p.co = (*q, 1)
        o = bpy.data.objects.new('wire', c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat); o.parent = s.e; o.matrix_basis = s.at.copy(); return o
    def place(s, loc, rot=(0, 0, 0), scale=1.): s.e.location = loc; s.e.rotation_euler = [math.radians(a) for a in rot]; s.e.scale = (scale,) * 3; return s.e

def hands():  # the materials the robot, the drone and the bench share
    return dict(teal=metal('teal', (.045, .115, .115), (.45, .26, .12), .45, 0., .55), copper=metal('copper', (.50, .20, .09), (.75, .42, .22), .32, 1., .4), brass=metal('brass2', (.48, .30, .11), (.75, .55, .28), .30, 1., .4),
        iron=metal('iron', (.05, .048, .045), (.32, .29, .26), .42, 1., .4), ash=wood('ash', (.24, .125, .055), (.40, .24, .12), 0), ashz=wood('ashz', (.24, .125, .055), (.40, .24, .12), 2), leather=plain('leather2', (.075, .032, .014), .5),
        cloth=plain('cloth', (.36, .075, .025), .9, 0, .6), glass=plain('dark glass', (.012, .018, .02), .06), eye=glow('eye', (1., .55, .20), 9.), dot=glow('dot', (1., .45, .12), 14.))

def robot(M, look=(-8, 0, 0), arm=0.):
    """About 48 cm: a tea tin for a body, a copper head with two odd lenses, wooden feet. Faces +Y. look: head pitch(up +), roll, yaw."""
    k = Kit('robot')
    for s in (-1, 1):
        x = s * .048; k.box((x, .014, .016), (.058, .098, .032), M['ash'], (0, 0, -s * 7), .010); k.rod((x, 0, .03), (x, 0, .082), .0095, M['iron']); k.ball((x, 0, .082), .0165, M['brass']); k.rod((x, 0, .085), (x * .9, 0, .135), .0095, M['iron'])
    k.rod((0, 0, .128), (0, 0, .146), .078, M['ash'], bev=.005, n=48); k.rod((0, 0, .146), (0, 0, .286), .083, M['teal'], bev=.006, n=48)
    for z in (.158, .272): k.rod((0, 0, z - .006), (0, 0, z + .006), .0858, M['brass'], n=48)
    for g in range(12): a = g * math.pi / 6; k.ball((.0862 * math.cos(a), .0862 * math.sin(a), .272), .0032, M['iron'])
    k.rod((0, .076, .218), (0, .094, .218), .030, M['brass'], n=36); k.rod((0, .090, .218), (0, .0955, .218), .0245, M['glass'], n=36); k.ball((.0, .095, .212), .005, M['dot'])
    k.box((.030, .083, .176), (.012, .012, .012), M['dot'], bev=.003); k.rod((-.026, .078, .177), (-.026, .092, .177), .006, M['iron'])
    k.box((0, -.098, .215), (.10, .038, .10), M['leather'], bev=.012); k.rod((-.03, -.10, .262), (.03, -.10, .262), .016, M['cloth'])
    k.rod((0, 0, .286), (0, 0, .300), .060, M['copper'], .045, n=40); k.rod((0, 0, .298), (0, 0, .335), .018, M['iron'])
    [k.wire([((R_ + .004 * math.sin(a * 5 + q)) * math.cos(a), (R_ + .004 * math.sin(a * 5 + q)) * math.sin(a) + .003, z_ + .005 * math.sin(a * 2 + q)) for a in np.linspace(0, 6.2832, 60, endpoint=False)], .0088, M['cloth'], True) for R_, z_, q in ((.058, .298, 0), (.052, .309, 1.7), (.044, .319, 3.4))]
    k.box((.034, .060, .280), (.026, .008, .062), M['cloth'], (14, 8, -20), .003); k.box((.056, .050, .284), (.022, .008, .045), M['cloth'], (10, 28, -34), .003)
    k.at = Matrix.Translation((0, 0, .335)) @ Euler([math.radians(a) for a in look]).to_matrix().to_4x4()
    k.box((0, .004, .058), (.150, .112, .098), M['copper'], bev=.022); k.box((0, .004, .112), (.110, .086, .014), M['ash'], bev=.005)
    for x, r, z in ((.034, .034, .064), (-.037, .025, .060)):
        k.rod((x, .050, z), (x, .088, z), r, M['brass'], n=40); k.rod((x, .084, z), (x, .096, z), r * 1.12, M['iron'], n=40); k.rod((x, .090, z), (x, .0975, z), r * .92, M['glass'], n=40); k.ball((x, .093, z), r * .50, M['eye'], (1, .5, 1))
    k.box((.036, .078, .108), (.066, .034, .005), M['iron'], (18, -7, 0), .002)
    for s in (-1, 1): k.rod((s * .072, 0, .058), (s * .088, 0, .058), .021, M['brass'], n=30); k.rod((s * .086, 0, .058), (s * .094, 0, .058), .011, M['iron'])
    k.wire([(-.045 + .007 * math.cos(a), -.02 + .007 * math.sin(a), .118 + a * .00125) for a in np.linspace(0, 30, 110)], .0014, M['iron']); k.wire([(-.045, -.02, .150), (-.047, -.022, .205)], .0014, M['iron']); k.ball((-.047, -.022, .208), .0075, M['dot'])
    k.at = Matrix.Identity(4)
    for s in (-1, 1):
        up = arm if s > 0 else 0; sh = V((s * .083, 0, .262)); el = sh + V((s * .040, .012 + .03 * up, -.066 + .05 * up)); ha = el + V((s * .004, .046, -.058 + .115 * up))
        k.ball(sh, .0185, M['brass']); k.rod(sh, el, .0082, M['iron']); k.ball(el, .0135, M['copper']); k.rod(el, ha, .0075, M['ash']); d = (ha - el).normalized(); k.rod(ha - d * .004, ha + d * .010, .0125, M['brass'])
        for q in (-1, 1): k.wire([ha + d * .008, ha + d * .022 + V((q * .015, 0, 0)), ha + d * .042 + V((q * .006, 0, 0))], .0035, M['iron'])
    return k

def drone(M, spin=None, lamp=0):
    """About 70 cm tip to tip: ash arms lashed to a small box, brass motors, carved propellers. Faces +Y. spin: degrees turned while the shutter is open."""
    k = Kit('drone'); k.box((0, 0, 0), (.125, .185, .046), M['ash'], bev=.010); k.box((0, -.012, .027), (.098, .120, .014), M['teal'], bev=.005); k.box((0, -.01, .040), (.050, .070, .016), M['brass'], bev=.004)
    for y in (-.055, .045): k.box((0, y, .004), (.131, .016, .062), M['leather'], bev=.004)
    k.wire([(.012, -.03, .046), (.05, -.05, .056), (.066, -.02, .030), (.075, .02, .012)], .0026, M['copper']); k.wire([(-.012, -.03, .046), (-.05, -.03, .058), (-.068, .01, .028), (-.075, .03, .012)], .0026, M['cloth'])
    k.rod((0, .088, -.004), (0, .118, -.004), .026, M['brass'], n=40); k.rod((0, .115, -.004), (0, .126, -.004), .029, M['iron'], n=40); k.rod((0, .121, -.004), (0, .1275, -.004), .0235, M['glass'], n=40); k.ball((0, .123, -.004), .012, M['eye'], (1, .5, 1))
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        a = V((sx * .045, sy * .055, .002)); b = V((sx * .225, sy * .205, .016)); d = (b - a).normalized(); ang = math.degrees(math.atan2(d.y, d.x)); k.box((a + b) / 2, ((b - a).length, .023, .017), M['ash'], (0, -math.degrees(math.asin(d.z)), ang), .005)
        u = d.cross(V((0, 0, 1))).normalized(); w = u.cross(d); st = a + d * .055; k.wire([st + d * (g * .00052) + u * .0140 * math.cos(g) + w * .0112 * math.sin(g) for g in np.linspace(0, 6.28 * 7, 160)], .0017, M['copper'])
        st = a + d * .165; k.wire([st + d * (g * .0005) + u * .0140 * math.cos(g) + w * .0112 * math.sin(g) for g in np.linspace(0, 6.28 * 5, 120)], .0017, M['copper'])
        k.rod(b + V((0, 0, -.012)), b + V((0, 0, .030)), .0225, M['brass'], n=36); k.rod(b + V((0, 0, .028)), b + V((0, 0, .036)), .017, M['iron'], n=30); k.rod(b + V((0, 0, .034)), b + V((0, 0, .056)), .0045, M['iron'])
        c = b + V((0, 0, .049)); me = bpy.data.meshes.new('prop'); vs, fs = [], []; N = 34
        for j in range(N + 1):
            q = (j / N - .5) * 2; aq = abs(q); ww = .0185 * (.42 + 1.0 * math.sin(min(1, aq * 1.12) * math.pi) ** .7) * (1 if aq < .97 else .6); tw = math.radians(30 - 20 * aq) * (1 if q > 0 else -1)
            for y_, z_ in ((-1, 0), (-.3, .22), (.4, .2), (1, 0), (.4, -.12), (-.3, -.12)):
                Y, Z = y_ * ww, z_ * .016 * (1.25 - aq); vs.append((q * .128, Y * math.cos(tw) - Z * math.sin(tw), Y * math.sin(tw) + Z * math.cos(tw)))
        for j in range(N):
            for g in range(6): fs.append((j * 6 + g, j * 6 + (g + 1) % 6, (j + 1) * 6 + (g + 1) % 6, (j + 1) * 6 + g))
        fs += [tuple(range(6)), tuple(range(N * 6, N * 6 + 6))]; me.from_pydata(vs, [], fs); me.update(); o = k._add(bpy.data.objects.new('prop', me), M['ash'], Matrix.Translation(c) @ Matrix.Rotation(math.radians([24, 100, -35, 62][i]), 4, 'Z')); k.ball(c + V((0, 0, .004)), .0095, M['brass'])
        if spin:
            z0 = o.rotation_euler.z; s_ = spin * (1 if i % 2 else -1)
            for f, q in ((0, -1), (2, 1)): o.rotation_euler.z = z0 + math.radians(s_ * q); o.keyframe_insert('rotation_euler', frame=f)
            for fc in (o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(o.animation_data.action, 'layers') else o.animation_data.action.fcurves):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        k.wire([b + V((0, 0, -.01)), b + V((sx * .010, sy * .008, -.055)), b + V((sx * .004, sy * .004, -.076))], .0036, M['iron']); k.ball(b + V((sx * .004, sy * .004, -.077)), .0075, M['leather'])
    if spin: S = bpy.context.scene; S.frame_set(1); S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1.
    k.rod((0, 0, -.023), (0, 0, -.036), .018, M['brass'], n=30); k.ball((0, 0, -.040), .013, M['dot'])
    return k
def sun(az, el, strength, col, angle=.6):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = col; l.angle = math.radians(angle); o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el); o.rotation_euler = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); return o
def point(loc, w, col, r=.02):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = w; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def area(loc, look, w, col, size):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = w; l.color = col; l.size = size; o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(look) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def tilt(k, deg, yaw, axis='Y'):
    k.e.rotation_euler = (Matrix.Rotation(math.radians(deg), 3, axis) @ Matrix.Rotation(math.radians(yaw), 3, 'Z')).to_euler()
_g3 = np.array([[1,1,0],[-1,1,0],[1,-1,0],[-1,-1,0],[1,0,1],[-1,0,1],[1,0,-1],[-1,0,-1],[0,1,1],[0,-1,1],[0,1,-1],[0,-1,-1]], 'f')
def perlin3(p, seed=0):
    p = p + np.array([seed * 7.13, -seed * 3.37, seed * 5.71]); i = np.floor(p); f = (p - i).astype('f'); i = i.astype(np.int64) & 255; u = f * f * f * (f * (f * 6 - 15) + 10); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                g = _g3[PERM[PERM[PERM[i[:, 0] + dx] + i[:, 1] + dy] + i[:, 2] + dz] % 12]; q = f - np.array([dx, dy, dz], 'f')
                out = out + (g * q).sum(1) * (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
    return out
def fbm3(p, o=7, seed=0, gain=.5, ridge=False):
    s, a, t = 0, 1., 0
    for k in range(o): n = perlin3(p, seed + k); s = s + a * ((1 - 2 * np.abs(n)) if ridge else n); t += a; a *= gain; p = p * 2.03
    return s / t
def ground(x, y): return float(height(np.array([x], float), np.array([y], float))[0])
def scatter(src, pts, rng, smin, smax, sink=.0, tilt=12):
    """Linked copies of the meshes in src on the terrace."""
    for x, y in pts:
        s = src[rng.integers(len(src))]; o = s.copy(); bpy.context.scene.collection.objects.link(o); o.parent = None; k = rng.uniform(smin, smax); o.scale = (k,) * 3; o.hide_render = False
        o.rotation_euler = (math.radians(rng.normal(0, tilt)), math.radians(rng.normal(0, tilt)), rng.uniform(0, 6.28)); o.location = (x, y, ground(x, y) - sink * k)
