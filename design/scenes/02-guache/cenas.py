"""Builds one shot and writes its light and index passes.
Blender -b --factory-startup -P cenas.py -- <out folder> <montanha|subida|espaco> <desktop|phone> [percent] [samples]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, Matrix as M, Euler, noise
from formas import *
from gente import *

out, shot, size = sys.argv[sys.argv.index('--') + 1:][:3]
rest = sys.argv[sys.argv.index('--') + 4:]
pct = int(rest[0]) if rest else 100; spp = int(rest[1]) if len(rest) > 1 else 48
W, H = (2880, 1800) if size == 'desktop' else (1290, 2793)
phone = size == 'phone'
reset(); random.seed(4)


def puffs(seed, x0, x1, y, z, r, n, mat='nuvem', flat=.55):
    rnd = random.Random(seed); o = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.uniform(-.3, .3)) / max(n - 1, 1); k = rnd.uniform(.55, 1.25)
        o.append(ball((x, y + rnd.uniform(-1, 1) * r, z + rnd.uniform(-.2, .25) * r), (r * k * 1.35, r * k, r * k * flat), mat, seg=20))
    return o


def montanha():
    def g(x, y):
        z = .05 * noise.noise(V((x * 1.3, y * 1.3, 0))) + .02 * noise.noise(V((x * 4, y * 4, 3)))
        edge = 1.15 + .35 * math.sin(x * .9 + 1) + .25 * noise.noise(V((x * 1.1, 0, 7)))
        return z - .35 * max(-2.35 - x, 0) ** 1.35 - .9 * max(y - edge, 0) ** 1.4
    ground((16, 7), 72, g, 'chao', (-.5, .6))
    crate((.08, .02, 0), (.62, .60, .50), .06)
    inventor()
    group(robot(head_at=(.50, -.10, 1.10), aim=(-.30, -.30, -.52)), at((-1.44 if not phone else -1.36, -.02, .02), -.06, 1.06))
    if not phone:
        crate((1.12, .10, 0), (.62, .5, .36), -.18, 5); group(drone(), at((1.12, .06, .62), -2.35, .92))
    else: group(drone(), at((-.60, -1.7, .22), -2.3, .74))
    # the shelter: posts, a rail, tools, a striped canvas
    q = -.30 if phone else 0
    post((.62 + q, .75, 0), 2.62, .05, .04); post((3.0, .85, -.1), 2.6, .05, -.05)
    tube([(.40 + q, .72, 1.93, .030), (1.7, .74, 1.90, .028), (3.4, .82, 1.88, .030)], 'madeira2', seg=9)
    tarp((.30 + q, .10, 2.06), (3.9, .0, 1.98), (3.9, 1.5, 2.66), (.42 + q, 1.4, 2.76), .06, 13)
    for x in (.62 + q, .78 + q): tube([(x, .72, 1.95, .010), (x, .70, 1.85, .010)], 'corda')
    hooks = (1.16, 1.42, 1.72) if not phone else (.56, .80, 1.1)
    hammer((hooks[0], .68, 1.74), (0, .06, 0), 1.15); wrench((hooks[1], .68, 1.74), (0, -.05, 0), 1.2); coil((hooks[2], .68, 1.77), .12)
    for x in hooks: tube([(x, .70, 1.90, .007), (x, .67, 1.76, .007)], 'corda')
    rnd = random.Random(8)
    for i in range(60):
        x, y = rnd.uniform(-4.6, 3.6), rnd.uniform(-1.3, 1.2)
        if -1.9 < x < 1.6 and -.45 < y < .5: continue
        tuft((x, y, g(x, y)), rnd.uniform(.5, 1.05), i, wind=.16)
    for i in range(18):
        x, y = rnd.uniform(-4.4, 3.4), rnd.uniform(-1.2, 1.1)
        if -1.9 < x < 1.6 and -.5 < y < .5: continue
        r = rnd.uniform(.08, .24); ball((x, y, g(x, y)), (r * 1.3, r, r * .8), 'chao', 6, (rnd.random(), rnd.random(), rnd.random() * 3), smooth=False)
    wrench((.62, -.62, .05), (1.5, 1.2, .3), 1.0)
    # the range
    if not phone:
        peak((16.5, 62, -19), 37, 34, 5, rot=.55); peak((-24, 105, -22), 34, 25, 12, ('pico2', 'neve')); peak((-52, 120, -22), 34, 33, 22, ('pico2', 'neve')); peak((60, 90, -20), 36, 36, 21, ('pico2', 'neve'))
        for i, x in enumerate((-125, -88, -40, 5, 38, 90, 130)): peak((x, 190, -30), 46, 34 + 8 * ((i * 7) % 3), 30 + i, ('longe', 'longe2'), n=16, rings=6)
        puffs(2, -90, 100, 118, -14, 9, 26, 'nuvem2'); puffs(5, -60, 60, 50, -14.5, 5, 24)
        camera((-2.0, -6.2, 1.25), (-.90, 0, 1.33), 50, W, H)
    else:
        peak((9.5, 62, -20), 31, 33, 5, rot=.55, power=.70, ridge=.42); peak((21, 66, -20), 22, 25, 9); peak((-22, 95, -22), 32, 30, 12, ('pico2', 'neve'))
        for i, x in enumerate((-62, -30, 10, 48)): peak((x, 190, -30), 40, 36 + 8 * ((i * 7) % 3), 30 + i, ('longe', 'longe2'), n=16, rings=6)
        puffs(2, -60, 60, 118, -14, 9, 20, 'nuvem2'); puffs(5, -40, 40, 50, -14.5, 5, 18)
        camera((-1.7, -7.4, 1.9), (-.60, 0, 1.86), 35, W, H)
    sun((-1.0, -.62, .62), (1, 0, 0), 3.2); sun((.5, .8, .5), (0, 0, 1), 2.5)


def summit():
    """The workshop seen from far above: the same things, on a small shelf of the peak."""
    crate((.08, .02, 0), (.62, .60, .50), .06)
    group(inventor_standing(), at((-1.15, -.75, 0), .25, 1.12))
    group(robot(head_at=(.13, 0, 1.08), aim=(0, -.6, 0), neck=1.7), at((-1.95, .15, 0), 2.2, 1.1))
    crate((1.12, .10, 0), (.62, .5, .36), -.18, 5)
    post((.62, .95, 0), 2.32, .05, .04); post((2.75, .95, 0), 2.15, .05, -.05)
    post((.55, 2.4, 0), 2.6, .05); post((2.9, 2.4, 0), 2.5, .05)
    tarp((.40, .75, 2.1), (3.1, .75, 2.0), (3.1, 2.6, 2.6), (.50, 2.6, 2.7), .08, 9)
    box((.1, .0, .54), (.27, .40, .028), 'metal'); box((.29, .0, .66), (.022, .40, .25), 'tela', (0, .28, 0))
    lantern((1.1, .1, .4), 1.4); hammer((-.3, -.9, .06), (0, 1.6, .5), 1.2)


def subida():
    summit()
    c = V((.5, .6, 0)); vs, fs, n, rings = [(c.x, c.y, 0)], [], 40, 30; rnd = random.Random(5)
    for i in range(1, rings + 1):                # one rock: a flat shelf on top, then ridges down into the cloud
        d = .5 * i if i < 8 else 3.5 + (i - 7) ** 1.55 * .72
        for j in range(n):
            a = 2 * math.pi * j / n; rg = abs(((a * 5 / math.pi + .5 + math.sin(d * .25)) % 2) - 1) * 2 - 1
            e = max(d - 2.9 - .5 * math.sin(a * 3 + 1), 0)
            z = -1.35 * e ** .93 + rg * min(e, 6) * .34 + rnd.uniform(-.12, .12) * min(e, 3) + .04 * noise.noise(V((d * math.cos(a), d * math.sin(a), 0)))
            dd = d * (1 + rnd.uniform(-.03, .03)); vs.append((c.x + dd * math.cos(a), c.y + dd * math.sin(a), z))
    for j in range(n): fs.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(rings - 1):
        for j in range(n):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; fs += [(a, a + n, b + n), (a, b + n, b)] if (i + j) % 2 else [(a, a + n, b), (b, a + n, b + n)]
    o = mk('ilha', vs, fs, ['chao', 'pico', 'neve'], False)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if max(v.co.z for v in e.verts) > -14], cuts=3, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons:
        z = p.center.z; p.material_index = 0 if z > -.55 + .5 * noise.noise(p.center * 1.1) else (2 if z > -1.9 + 2.6 * noise.noise(p.center * .45) else 1)
    rnd = random.Random(11)
    for i in range(26):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(2.1, 3.0); tuft((c.x + d * math.cos(a), c.y + d * math.sin(a), 0), rnd.uniform(.8, 1.3), i)
    for i, (x, y, h, r) in enumerate(((-64, 100, 25, 34), (-8, 150, 31, 36), (44, 120, 30, 36), (96, 170, 32, 44), (-130, 170, 30, 50), (66, 60, 18, 22), (-40, 48, 13, 18))):
        peak((x, y, -18), r, h * .82, 40 + i, ('pico2', 'neve') if y < 135 else ('longe', 'longe2'), n=20, rings=8)
    rnd = random.Random(3); lvl = -7.5
    def loaf(x, y, r, m):                        # one cumulus: a tall dome, smaller ones piled round it
        ball((x, y, lvl), (r * 1.05, r, r * .92), m, 32)
        for n_, dist, size_ in ((6, .95, .62), (9, 1.62, .40)):
            o = rnd.uniform(0, 6)
            for q in range(n_):
                a = o + 2 * math.pi * q / n_ + rnd.uniform(-.25, .25); k = r * size_ * rnd.uniform(.75, 1.2)
                ball((x + 1.35 * r * dist * math.cos(a), y + .85 * r * dist * math.sin(a), lvl), (k * 1.1, k, k * .9), m, 24)
    for i in range(13):                          # the ring the island stands in
        a = 2 * math.pi * i / 13 + rnd.uniform(-.1, .1); d = rnd.uniform(9.5, 13); loaf(c.x + d * math.cos(a), c.y + d * math.sin(a), rnd.uniform(1.0, 2.0), 'nuvem')
    for i in range(95):
        d = 17 + 210 * rnd.random() ** 1.7; a = rnd.uniform(-.75, 1.55)
        loaf(-12 + d * math.sin(a), -18 + d * math.cos(a), rnd.uniform(1.1, 2.6) * (1 + d / 38), 'nuvem' if i % 3 else 'nuvem2')
    ground((3000, 3000), 2, lambda x, y: lvl, 'mar', (0, 1300))
    for o in bpy.data.objects:                   # cloud takes light but throws no shadow: clean masses
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name in ('nuvem', 'nuvem2'): o.visible_shadow = False
    if not phone:
        cam = camera((-12.0, -18.0, 8.6), (-7.2, 1.4, 5.8), 23, W, H, roll=-.10); at_, k = (.50, .47, -2.9), 1.15
    else:
        cam = camera((-12.0, -18.0, 8.8), (-1.6, -1.0, 6.7), 23, W, H, roll=-.07); at_, k = (.02, .27, -2.9), .86
    group(drone(), M.Translation(cam.matrix_world @ V(at_)) @ cam.matrix_world.to_3x3().to_4x4() @ Euler((-1.22, .30, 0)).to_matrix().to_4x4() @ M.Rotation(-1.05, 4, 'Z') @ M.Scale(k, 4))
    sun((-1.0, -.30, .42), (1, 0, 0), 3.2); sun((.6, .9, .35), (0, 0, 1), 2.5)


def on(R, lat, lon, h=0):
    a, b = math.radians(lat), math.radians(lon)
    n = V((math.cos(a) * math.sin(b), -math.cos(a) * math.cos(b), math.sin(a)))
    q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return M.Translation(n * (R + h)) @ q


def lumpy(R, mat, seed, amp=.035, sub=4, mat2=None, th=.1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    vs = [v.co * R * (1 + amp * noise.noise(v.co * 2.2 + V((seed, 0, 0)))) for v in bm.verts]; fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    o = mk('mundo', vs, fs, [mat, mat2 or mat], True)
    for p in o.data.polygons:
        p.material_index = 1 if mat2 and noise.noise(p.center / R * 1.7 + V((seed * 3, 1, 0))) > th else 0
    return o


def planet_jarvis():
    """Little workshops all wired together."""
    b = set(bpy.data.objects); R = 1.0; rnd = random.Random(2)
    lumpy(R, 'mundo1', 1, mat2='grama', th=.12)
    spots = [(38, -48), (62, 10), (30, 2), (34, 52), (0, -28), (-4, 26), (-32, -4), (6, -66), (2, 70), (-34, 46), (-30, -50), (80, -120)]
    tops = []
    for i, (la, lo) in enumerate(spots):
        k = set(bpy.data.objects); s = 1.0 if i in (1, 2, 4) else .82
        w, d, h = .30, .24, .17 + .05 * (i % 3)
        box((0, 0, h / 2 - .02), (w, d, h), 'lata' if i % 2 else 'casaco', bevel=.006)
        if i % 3 == 0:                          # saw-tooth factory roof
            for t in range(3):
                x = -w / 2 + w / 3 * (t + .5)
                mk('dente', [(x - w / 6, -d / 2, h - .02), (x + w / 6, -d / 2, h - .02), (x - w / 6, -d / 2, h + .09), (x - w / 6, d / 2, h - .02), (x + w / 6, d / 2, h - .02), (x - w / 6, d / 2, h + .09)],
                   [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], 'telhado', False)
        else:
            mk('telhado', [(-w * .58, -d * .62, h - .03), (w * .58, -d * .62, h - .03), (w * .58, d * .62, h - .03), (-w * .58, d * .62, h - .03), (-w * .5, 0, h + .13), (w * .5, 0, h + .13)],
               [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], 'telhado', False)
        tube([(w * .28, .03, h, .024), (w * .28, .03, h + .2, .022)], 'latao')
        for x in (-.075, .035): box((x, -d / 2 - .004, h * .48), (.058, .012, .07), 'janela')
        box((.10, -d / 2 - .004, .05), (.05, .012, .1), 'tinta')
        tube([(-w * .4, 0, h, .010), (-w * .4, 0, h + .20, .009)], 'madeira2')
        m = on(R, la, lo) @ Euler((0, 0, rnd.uniform(-.5, .5))).to_matrix().to_4x4() @ M.Scale(s, 4)
        group(new_since(k), m); tops.append(m @ V((-w * .4, 0, h + .19)))
    for a, c in ((0, 1), (1, 2), (1, 3), (2, 4), (2, 5), (4, 6), (5, 6), (0, 7), (3, 8), (5, 9), (6, 9), (6, 10), (4, 7), (4, 10), (0, 2), (2, 3), (8, 9), (1, 11)):
        p, q = tops[a], tops[c]
        pts = []                                 # the wire follows the ground and sags between posts
        for u in range(9):
            t = u / 8; w = p.lerp(q, t).normalized() * (p.length * (1 - t) + q.length * t - .30 * 4 * t * (1 - t) * min((p - q).length, 1)); w = w.normalized() * max(w.length, R * 1.05); pts.append((*w, .010))
        tube(pts, 'fio', n=3, seg=6)
    for t in tops: ball(t, .024, 'janela', 10)
    return new_since(b)


def planet_alvaras():
    """Buildings going up, a crane, and a ring made of a calendar's days."""
    b = set(bpy.data.objects); R = .86; rnd = random.Random(5)
    lumpy(R, 'mundo2', 5, mat2='mundo3', th=.2)
    for i, (la, lo, fl, w) in enumerate(((66, -20, 5, .30), (46, 34, 4, .26), (34, -46, 3, .26), (24, 0, 2, .26), (12, 52, 3, .22), (-22, -30, 2, .24), (-20, 24, 3, .22), (70, 100, 4, .24), (8, -78, 3, .2), (-50, 0, 2, .2))):
        k = set(bpy.data.objects); fh = .115; done = fl - 2
        for f in range(fl + 1): box((0, 0, f * fh), (w, w * .85, .018), 'concreto')
        for sx in (-1, 0, 1):
            for sy in (-1, 1): box((sx * w * .43, sy * w * .36, fl * fh / 2 + .02), (.018, .018, fl * fh + .05 + .05 * rnd.random()), 'concreto')
        for f in range(max(done, 1)): box((0, 0, (f + .5) * fh), (w * .9, w * .76, fh * .8), 'papel' if i % 2 else 'casaco'); [box((x * w * .27, -w * .385, (f + .5) * fh), (.045, .01, .05), 'janela' if (f + x) % 2 else 'tinta') for x in (-1, 0, 1)]
        for sx in (-1, 1):
            tube([(sx * w * .56, -w * .5, 0, .006), (sx * w * .56, -w * .5, fl * fh + .05, .006)], 'andaime', seg=6)
        for f in range(fl): tube([(-w * .56, -w * .5, (f + .9) * fh, .006), (w * .56, -w * .5, (f + (.9 if f % 2 else .4)) * fh, .006)], 'andaime', seg=6)
        group(new_since(k), on(R, la, lo) @ Euler((0, 0, rnd.uniform(-.4, .4))).to_matrix().to_4x4())
    k = set(bpy.data.objects)                    # the crane
    for sx in (-1, 1):
        for sy in (-1, 1): tube([(sx * .03, sy * .03, 0, .009), (sx * .03, sy * .03, .95, .009)], 'andaime', seg=6)
    for f in range(9): tube([(-.03, -.03, f * .105, .006), (.03, -.03, f * .105 + .1, .006)], 'andaime', seg=6)
    tube([(-.24, 0, .97, .016), (.62, 0, .97, .012)], 'andaime', seg=6); tube([(-.2, 0, .98, .006), (0, 0, 1.12, .006), (.55, 0, .98, .006)], 'andaime', seg=6, n=1)
    box((-.2, 0, .93), (.10, .07, .09), 'tinta'); tube([(.46, 0, .97, .005), (.46, 0, .70, .005)], 'fio', seg=6); box((.46, 0, .67), (.12, .05, .045), 'madeira')
    group(new_since(k), on(R, 52, 8))
    m = Euler((.42, -.30, 0)).to_matrix().to_4x4()
    n = 28
    for i in range(n):                           # calendar pages; one day marked red
        a = 2 * math.pi * i / n; k = set(bpy.data.objects); r = 1.46
        day = 'vermelho' if i == 20 else ('anel' if i % 7 not in (0, 6) else 'cachecol')
        box((0, 0, 0), (.30, .295, .02), 'papel' if i != 20 else 'vermelho', bevel=.004); 
        box((.115, 0, .012), (.06, .295, .008), day)
        if i != 20:
            for u in range(3):
                for v in range(3): box((-.105 + u * .068, -.09 + v * .09, .012), (.036, .05, .006), 'anel')
        group(new_since(k), m @ M.Rotation(a, 4, 'Z') @ M.Translation((r, 0, 0)) @ Euler((0, 0, 0)).to_matrix().to_4x4())
    return new_since(b)


def flask(kind, s=1.0, liq='liquido'):
    k = set(bpy.data.objects)
    if kind == 0:
        lathe([(0, 0), (.14, 0), (.15, .02), (.045, .21), (.042, .32), (.055, .33)], 'vidro'); lathe([(0, .008), (.147, .02), (.09, .135), (0, .137)], liq)
        for o in new_since(k)[:1]: o.data.materials[0] = bpy.data.materials[liq]
        lathe([(.048, .21), (.045, .32), (.056, .33), (.056, .34), (0, .34)], 'vidro'); tube([(0, 0, .33, .035), (0, 0, .37, .038)], 'madeira')
        lathe([(.112, .125), (.052, .2)], 'vidro')
    else:
        ball((0, 0, .13), .135, liq); lathe([(.10, .22), (.045, .26), (.045, .40), (.06, .41), (0, .41)], 'vidro'); tube([(0, 0, .41, .035), (0, 0, .45, .036)], 'madeira')
    return group(new_since(k), M.Scale(s, 4))


def planet_lab():
    """Flasks, stacked notes and an observatory."""
    b = set(bpy.data.objects); R = .74; rnd = random.Random(9)
    lumpy(R, 'mar', 8, mat2='nuvem2', th=.16)
    k = set(bpy.data.objects)                    # observatory
    lathe([(.0, -.05), (.25, -.05), (.24, .18), (.0, .18)], 'lata'); lathe([(.255, .17), (.265, .20), (.255, .22)], 'latao')
    lathe([(.245 * math.cos(a), .21 + .245 * math.sin(a)) for a in [math.pi / 2 * i / 10 for i in range(11)]], 'telhado')
    tube([(0, 0, .26, .06), (-.20, -.17, .50, .055)], 'latao'); tube([(-.185, -.155, .48, .068), (-.245, -.205, .55, .068)], 'metal')
    box((.02, -.245, .05), (.09, .02, .15), 'tinta'); [box((x, -.225, .11), (.045, .03, .05), 'janela') for x in (-.1, .13)]
    group(new_since(k), on(R, 72, -20) @ M.Scale(1.12, 4))
    for la, lo, kd, s, lq in ((40, -62, 0, 1.9, 'liquido2'), (44, 48, 1, 1.75, 'casaco'), (14, 74, 0, 1.25, 'liquido2')):
        o = flask(kd, s, lq); group(o, on(R, la, lo))
    for la, lo, n in ((16, -14, 7), (8, 34, 5), (-26, -34, 5), (-30, 18, 6), (-2, -62, 4)):     # stacks of short notes
        k = set(bpy.data.objects)
        for i in range(n): box((rnd.uniform(-.012, .012), rnd.uniform(-.012, .012), .015 + i * .03), (.27, .33, .022), 'papel' if i % 2 == 0 else ('cachecol' if i % 4 == 1 else 'casaco'), (0, 0, rnd.uniform(-.25, .25)))
        for j in range(4): box((-.01 if j < 3 else -.04, .07 - j * .045, .03 * n + .004), (.14 if j < 3 else .08, .010, .004), 'tinta')
        group(new_since(k), on(R, la, lo) @ Euler((0, 0, .3)).to_matrix().to_4x4())
    return new_since(b)


def espaco():
    L = {'jarvis': ((-.15, 0, .10), 1.58), 'alvaras': ((3.86, 0, .20), 1.14), 'lab': ((-3.85, 0, -.45), 1.42)}
    if phone: L = {'jarvis': ((-.80, 0, .20), 1.22), 'alvaras': ((.82, 0, 2.62), .98), 'lab': ((.98, 0, -2.55), 1.12)}
    turn = {'jarvis': (.18, .10, 0), 'alvaras': (.15, -.12, 0), 'lab': (.12, .16, 0)}
    for n, f in (('jarvis', planet_jarvis), ('alvaras', planet_alvaras), ('lab', planet_lab)):
        c, s = L[n]; group(f(), M.Translation(c) @ Euler(turn[n]).to_matrix().to_4x4() @ M.Scale(s, 4))
    d = ((-2.05, -2.2, 1.85), .62) if not phone else ((1.72, -2, .02), .46)
    group(drone(), M.Translation(d[0]) @ Euler((.35, -.32, -.75)).to_matrix().to_4x4() @ M.Scale(d[1] * 1.5, 4))
    if not phone: camera((0, -22, 0), (0, 0, 0), 72, W, H)
    else: camera((0, -22, 0), (0, 0, 0), 46, W, H)
    sun((-1.0, -.75, .8), (1, 0, 0), 3.2); sun((.9, .5, -.2), (0, 0, 1), 2.5)


    import json                                  # where each world is, for the page's hit areas
    vw = (7.333 * 1.6, 7.333) if not phone else (22 * 24 / 46 * W / H, 22 * 24 / 46); rad = {'jarvis': 1.0, 'alvaras': .86, 'lab': .74}
    json.dump({n: dict(x=round(50 + 100 * c[0] / vw[0], 1), y=round(50 - 100 * c[2] / vw[1], 1), r=round(100 * s * rad[n] / vw[0], 1)) for n, (c, s) in L.items()}, open(os.path.join(out, f'{size}-planetas.json'), 'w'))


{'montanha': montanha, 'subida': subida, 'espaco': espaco}[shot]()
render(os.path.join(out, f'{size}-{shot}.exr'), spp, pct)
