"""The cast: the inventor, the robot, the drone and the workshop, all made of formas.py shapes."""
import bpy, math, random
from mathutils import Vector as V, Matrix as M, Euler
from formas import *


def at(p, rz=0, s=1.0, rx=0, ry=0):
    return M.Translation(V(p)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ M.Scale(s, 4)


def hair(c, seed=3, wind=1.0, k=1.0):
    rnd = random.Random(seed); c = V(c); o = []
    o.append(ball(c + V((.035, 0, .045)), (.155, .15, .15), 'cabelo'))
    for i in range(34):
        a = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(.05, 1.45)
        d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        if d.x < -.45 and e < .75: continue
        b = c + V((.03, 0, .04)) + d * .12
        L = rnd.uniform(.11, .2) * k
        m = b + d * L * .6 + V((.03 * wind, 0, .02)); t = m + d * L * .25 + V((.10 * wind, rnd.uniform(-.03, .03), rnd.uniform(-.02, .05)))
        o.append(tube([(*b, .05), (*m, .034), (*t, .004)], 'cabelo', n=4))
    return fuse(o, 'cabelo', .009, 3)


def goggles(c, tilt=-.45):
    before = set(bpy.data.objects)
    c = V(c)
    ring = [(c.x + .168 * math.cos(a), c.y + .163 * math.sin(a), c.z + .085 - .055 * math.cos(a) * 1.0) for a in [2 * math.pi * i / 24 for i in range(25)]]
    tube([(*p, .017) for p in ring], 'tinta', n=2)
    for s in (-1, 1):
        q = c + V((-.158, s * .062, .135))
        r = (0, -math.pi / 2 - tilt * -1, s * .32)
        lathe([(.0, 0), (.058, 0), (.062, .02), (.062, .05), (.048, .052), (.046, .04)], 'latao', q + V((.03, 0, 0)), r)
        lathe([(0, .046), (.047, .044)], 'lente', q + V((.03, 0, 0)), r)
    return new_since(before)


def head(c, chew=True, wind=1.0):
    """Faces -X. A big nose, a big moustache, a full cheek."""
    c = V(c); before = set(bpy.data.objects)
    P = lambda x, y, z: c + V((x, y, z))
    parts = [ball(c, (.148, .138, .165), 'pele'), ball(P(-.03, 0, -.085), (.115, .11, .10), 'pele'),
             tube([(*P(-.12, 0, .03), .026), (*P(-.18, 0, .0), .036), (*P(-.205, 0, -.022), .043)], 'pele'),
             tube([(*P(.02, 0, -.1), .075), (*P(.06, 0, -.24), .075)], 'pele')]
    if chew: parts += [ball(P(-.075, -.085, -.06), .062, 'pele'), ball(P(-.075, .07, -.06), .045, 'pele')]
    for s in (-1, 1): parts.append(ball(P(.025, s * .14, -.005), (.035, .02, .048), 'pele'))
    fuse(parts, 'pele', .008, 4)
    for s in (-1, 1):
        ball(P(-.134, s * .066, .036), (.018, .024, .036), 'tinta', rot=(0, 0, s * .5))
        tube([(*P(-.137, s * .028, .092), .012), (*P(-.142, s * .062, .110), .019), (*P(-.105, s * .115, .098), .008)], 'bigode')
        tube([(*P(-.172, 0, -.058), .026), (*P(-.160, s * .05, -.070), .036), (*P(-.115, s * .112, -.082), .030), (*P(-.055, s * .150, -.070), .017), (*P(-.030, s * .158, -.035), .005)], 'bigode')
    hair(c + V((0, 0, .02)), wind=wind)
    goggles(c)
    return new_since(before)


def scarf(c, wind=1.0, tails=True, side=-1):
    c = V(c); before = set(bpy.data.objects)
    for dz, r, w in ((0, .118, .046), (.045, .105, .04)):
        tube([(c.x + r * math.cos(a) * 1.05, c.y + r * math.sin(a), c.z + dz - .03 * math.cos(a + .4), w) for a in [2 * math.pi * i / 14 for i in range(15)]], 'lenco', n=3)
    if tails:
        for k, (L, z0, ph) in enumerate(((.78, .02, 0), (.58, -.03, .35))):
            pts, vs, fs = 14, [], []
            for i in range(pts + 1):
                t = i / pts
                x = c.x + .08 + L * t * wind; z = c.z + z0 + .10 * math.sin(t * 5.2 + ph) * t ** .5 + .16 * t * wind
                y = c.y + side * .05 + .08 * math.sin(t * 4 + ph)
                h = .052 + .035 * t
                vs += [(x, y, z - h), (x + .02, y + .02, z + h)]
            for i in range(pts): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
            mk('ponta', vs, fs, 'lenco')
            for j in range(4):
                e = V(vs[-2]).lerp(V(vs[-1]), (j + .5) / 4)
                tube([(*e, .012), (*(e + V((.07, 0, .012 * j - .01))), .007)], 'lenco')
    return new_since(before)


def boot(a, toe, mat='bota'):
    """a: ankle, toe: tip of the foot."""
    a, t = V(a), V(toe); d = (t - a); d.z = 0; d.normalize()
    h = V((a.x, a.y, t.z)) - d * .05
    fuse([tube([(a.x, a.y, a.z + .10, .088), (*a, .08), (*(h + V((0, 0, .03))), .085)], mat),
          tube([(*(h + V((0, 0, .02))), .085), (*(h.lerp(t, .6) + V((0, 0, .025))), .082), (*(t + V((0, 0, .01))), .078)], mat)], mat, .012, 5)
    tube([(a.x + .093 * math.cos(k * math.pi / 6), a.y + .093 * math.sin(k * math.pi / 6), a.z + .165, .024) for k in range(13)], mat, n=2)
    tube([(*(h + V((0, 0, -.052))), .09), (*(h.lerp(t, .5) + V((0, 0, -.052))), .086), (*(t + V((0, 0, -.05))), .084)], 'tinta', flat=.32)
    for k in (.0, .33, .66):
        q = a.lerp(h.lerp(t, .55) + V((0, 0, .09)), k) + d * .075
        n = V((-d.y, d.x, 0))
        tube([(*(q - n * .04), .008), (*(q + n * .04), .008)], 'cachecol')


def apple(c, r=.068, bite=(1, -.35, .1)):
    c = V(c)
    prof = [(.0, .62), (.18, .74), (.45, .86), (.78, .72), (.98, .3), (1, 0), (.9, -.45), (.62, -.85), (.32, -.98), (.12, -.9), (0, -.84)]
    a = lathe([(x * r, y * r) for x, y in prof], 'maca', c, (.15, .1, 0), seg=26)
    a.data.materials.append(bpy.data.materials['polpa'])
    b = V(bite).normalized()
    cut = [c + b * r * 1.12, c + b * r * 1.0 + V((0, 0, r * .55)), c + b * r * .98 - V((0, 0, r * .5))]
    for v in a.data.vertices:
        for q in cut:
            d = v.co - q; R = r * .60
            if d.length < R: v.co = q + d.normalized() * R - b * r * .12
    for p in a.data.polygons:
        if any((p.center - q).length < r * .64 for q in cut) : p.material_index = 1
    tube([(*(c + V((0, 0, r * .7))), .006), (*(c + V((-.012, 0, r * 1.25))), .005)], 'madeira2')
    lf = c + V((-.012, 0, r * 1.15))
    ball(lf + V((-.03, -.01, .012)), (.034, .016, .006), 'folha', rot=(.3, .5, .3))


def hand(w, palm, tips, thumb, mat='pele', glove=True):
    """w wrist, palm centre, four finger paths' [mid, tip], thumb [mid, tip]."""
    w, p = V(w), V(palm); o = [tube([(*w, .038), (*w.lerp(p, .5), .043), (*p, .05)], mat)]
    for m, t in tips + [thumb]:
        o.append(tube([(*p, .03), (*m, .021), (*t, .018)], mat, n=5))
    f = fuse(o, mat, .0065, 3)
    return f


def inventor(z=0):
    """Sitting, facing -X, seat at .50: laptop on his knees, a bitten apple in his near hand."""
    before = set(bpy.data.objects)
    fuse([tube([(.05, -.10, .62, .12), (-.22, -.15, .69, .105), (-.47, -.17, .70, .088), (-.49, -.175, .45, .08), (-.49, -.18, .24, .075)], 'calca', n=8),
          tube([(.05, .10, .62, .12), (-.22, .14, .69, .105), (-.45, .15, .72, .088), (-.60, .15, .48, .08), (-.68, .15, .26, .075)], 'calca', n=8)], 'calca', .014, 4)
    boot((-.49, -.18, .17), (-.76, -.24, .085)); boot((-.69, .15, .19), (-.96, .17, .13))
    # the coat: one big bell, collar up, tail over the crate
    fuse([tube([(.05, -.05, .64, .175), (.055, -.06, .84, .175), (.0, -.09, 1.06, .155), (-.05, -.10, 1.19, .115)], 'casaco'),
          tube([(.05, .05, .64, .175), (.055, .06, .84, .175), (.0, .09, 1.06, .155), (-.05, .10, 1.19, .115)], 'casaco'),
          tube([(.10, -.06, .72, .15), (.24, -.09, .56, .11), (.31, -.10, .30, .10), (.36, -.1, .20, .05)], 'casaco'),
          tube([(.10, .06, .72, .15), (.24, .09, .58, .11), (.33, .08, .38, .10), (.39, .08, .28, .04)], 'casaco'),
          tube([(-.02, -.20, 1.15, .092), (-.13, -.30, .99, .09), (-.27, -.35, .90, .082), (-.36, -.33, .985, .074)], 'casaco', n=8),
          tube([(-.03, .20, 1.15, .09), (-.10, .29, .97, .085), (-.20, .25, .88, .075)], 'casaco', n=8)], 'casaco', .013, 5)
    tube([(-.345, -.34, .955, .078), (-.385, -.325, 1.015, .080)], 'camisa')
    tube([(-.375, -.33, 1.0, .046), (-.455, -.27, 1.13, .038)], 'pele')
    # seams, pocket, buttons: the few ink lines
    box((.045, -.235, .80), (.15, .02, .13), 'casaco', (.05, 0, 0), .008)
    tube([(-.035, -.246, .862, .006), (.125, -.246, .862, .006)], 'tinta')
    for x in (.0, .05): tube([(x, -.25, .85, .013), (x - .005, -.262, .96, .013)], 'metal' if x else 'madeira')
    for z_ in (.74, .86, .98): ball((-.155 + (z_ - .74) * -.12, -.0, z_), .016, 'latao')
    head((-.17, -.02, 1.47)); scarf((-.09, 0, 1.275))
    a = V((-.475, -.20, 1.325)); apple(a, .078, bite=(.95, -.55, .25))
    hand((-.455, -.27, 1.13), (-.485, -.25, 1.225),
         [((-.565, -.235, 1.265), (-.56, -.20, 1.355)), ((-.55, -.275, 1.27), (-.53, -.275, 1.36)),
          ((-.51, -.295, 1.265), (-.485, -.288, 1.345)), ((-.56, -.19, 1.25), (-.55, -.15, 1.33))],
         ((-.43, -.235, 1.24), (-.40, -.185, 1.30)))
    # laptop on the knees
    R = (0, .05, 0)
    box((-.32, -.02, .825), (.30, .44, .030), 'metal', R, .008)
    box((-.30, .0, .842), (.18, .34, .006), 'tinta', R)
    box((-.545, -.02, .965), (.024, .44, .31), 'lata', (0, -.42, 0), .010)
    box((-.531, -.02, .969), (.012, .39, .26), 'tela', (0, -.42, 0))
    lathe([(0, .013), (.052, .013), (.05, 0)], 'cachecol', (-.555, -.06, .96), (0, -math.pi / 2 - .42, 0), 20)
    box((-.568, .10, 1.0), (.006, .10, .06), 'casaco', (.3, -.42, 0))
    hand((-.20, .235, .895), (-.25, .16, .885), [((-.32, .14, .89), (-.35, .13, .862)), ((-.32, .11, .89), (-.35, .09, .862)), ((-.30, .08, .885), (-.33, .055, .862))],
         ((-.27, .08, .87), (-.25, .05, .862)))
    tube([(-.19, .26, .88, .05), (-.215, .22, .89, .036)], 'pele')
    return new_since(before)


def inventor_standing(controller=True):
    """Standing, leaning back, face to the sky, controller in both hands. Faces -X."""
    before = set(bpy.data.objects)
    fuse([tube([(.0, -.10, .86, .12), (-.03, -.13, .5, .095), (.0, -.15, .2, .08)], 'calca'),
          tube([(.0, .10, .86, .12), (-.16, .13, .52, .095), (-.12, .15, .2, .08)], 'calca')], 'calca', .016, 4)
    boot((.0, -.15, .14), (-.24, -.18, .085)); boot((-.12, .15, .14), (-.38, .17, .085))
    fuse([tube([(.0, 0, .78, .20), (.02, 0, 1.0, .20), (.05, 0, 1.24, .19), (.07, 0, 1.38, .13)], 'casaco'),
          tube([(.06, 0, .9, .20), (.16, 0, .68, .17), (.24, 0, .52, .10)], 'casaco'),
          tube([(.06, -.2, 1.36, .09), (-.02, -.33, 1.18, .08), (-.24, -.22, 1.14, .07)], 'casaco', n=8),
          tube([(.06, .2, 1.36, .09), (-.02, .33, 1.18, .08), (-.24, .22, 1.14, .07)], 'casaco', n=8)], 'casaco', .015, 5)
    for s in (-1, 1): tube([(-.23, s * .22, 1.14, .045), (-.34, s * .12, 1.17, .05)], 'pele')
    box((-.38, 0, 1.18), (.12, .24, .05), 'lata', (0, .3, 0), .012)
    tube([(-.40, .08, 1.2, .006), (-.46, .1, 1.42, .005)], 'tinta')
    h = head((0, 0, 0), chew=False)
    group(h, M.Translation(V((.07, 0, 1.66))) @ Euler((0, .75, 0)).to_matrix().to_4x4())
    scarf((.07, 0, 1.46))
    return new_since(before)


def lens(c, r, rot, d=.09):
    lathe([(0, 0), (r, 0), (r * 1.06, d * .3), (r * 1.06, d), (r * .82, d * 1.05), (r * .78, d * .7)], 'latao', c, rot)
    lathe([(0, d * .86), (r * .5, d * .8), (r * .79, d * .72)], 'lente', c, rot)


def robot_head():
    """At the origin, looking at +X."""
    before = set(bpy.data.objects)
    box((0, 0, 0), (.32, .30, .25), 'lata', bevel=.035)
    box((-.02, 0, .0), (.10, .312, .262), 'cachecol', bevel=.03)
    lens(V((.15, -.03, .0)), .098, (0, math.pi / 2, 0), .10)
    lens(V((.155, .105, .055)), .034, (0, math.pi / 2, 0), .05)
    ball((.262, -.055, .035), (.008, .018, .022), 'branco')
    lathe([(0, 0), (.05, 0), (.05, .03), (.03, .045), (0, .045)], 'latao', (-.0, -.15, 0), (math.pi / 2, 0, 0))
    tube([(-.08, -.09, .12, .013), (-.08, -.09, .19, .013), (-.08, .09, .19, .013), (-.08, .09, .12, .013)], 'madeira', n=3)
    tube([(.04, .09, .12, .006), (.05, .10, .24, .005), (.0, .12, .35, .005)], 'tinta'); ball((.0, .12, .36), .022, 'latao')
    # the lid it lifts when curious
    box((.19, -.03, .135), (.13, .24, .016), 'lata', (0, -.45, 0), .005)
    return new_since(before)


def robot(head_at=(.52, 0, 1.13), aim=(0, .1, 0), neck=1.0):
    """Feet at the origin, facing +X. Tin can, brass, a bent neck."""
    before = set(bpy.data.objects)
    lathe([(0, .24), (.19, .24), (.215, .27), (.225, .45), (.215, .66), (.20, .69), (.12, .74), (.0, .75)], 'lata')
    for z, r in ((.30, .224), (.63, .222)): tube([(r * math.cos(a), r * math.sin(a), z, .015) for a in [2 * math.pi * i / 20 for i in range(21)]], 'latao', n=2)
    lathe([(.2265, .40), (.2285, .46), (.2265, .52)], 'cachecol')
    lathe([(0, .02), (.06, .02), (.066, 0)], 'papel', (.02, -.222, .47), (math.pi / 2, 0, 0))
    lathe([(.06, .0), (.072, .02), (.06, .03)], 'latao', (.02, -.222, .47), (math.pi / 2, 0, 0))
    tube([(.02, -.25, .47, .005), (.045, -.25, .505, .004)], 'tinta')
    for s in (-1, 1):
        tube([(0, s * .10, .26, .035), (.02, s * .12, .16, .032), (0, s * .12, .08, .035)], 'metal')
        fuse([ball((.04, s * .125, .055), (.13, .078, .06), 'bota')], 'bota', .012, 2)
    p = spline([(.0, 0, .73), (.02, 0, min(.90, head_at[2] - .2)), (.14 if neck == 1 else .03, 0, min(1.04, head_at[2] - .10)), tuple(V(head_at) - V((.10, 0, .02)))], 6)
    tube([(*q, .034 * neck) for q in p], 'tinta' if neck == 1 else 'latao', n=1)
    for i, q in enumerate(p[::1]):
        a, b = V(p[max(i - 1, 0)]), V(p[min(i + 1, len(p) - 1)]); d = (b - a).normalized()
        u = d.orthogonal().normalized(); w = d.cross(u)
        tube([(*(V(q) + (u * math.cos(t) + w * math.sin(t)) * .042 * neck), .0125 * neck) for t in [2 * math.pi * j / 12 for j in range(13)]], 'latao', n=1, seg=8)
    group(robot_head(), M.Translation(V(head_at)) @ Euler(aim).to_matrix().to_4x4())
    for s in (-1, 1):
        lathe([(0, 0), (.06, 0), (.06, .03), (0, .045)], 'latao', (0, s * .21, .60), (-s * math.pi / 2, 0, 0))
        e = (.06, -.35, .40) if s < 0 else (.12, .33, .44)
        h = (.27, -.31, .57) if s < 0 else (.36, .22, .70)
        tube([(0, s * .245, .60, .024), (*e, .024), (*h, .022)], 'metal')
        ball(e, .036, 'latao')
        for k in (-1, 1): tube([(*h, .02), (h[0] + .03 + k * .04, h[1] + k * .02, h[2] + .05 - k * .02, .016), (h[0] + .06 + k * .02, h[1], h[2] + .11, .011)], 'latao')
    return new_since(before)


def drone(spin=True):
    """Origin at its belly, looking at +X; about .9 across. Same tin, wood and brass as the robot."""
    before = set(bpy.data.objects)
    lathe([(0, -.10), (.12, -.10), (.17, -.07), (.185, 0), (.17, .07), (.13, .10), (.05, .13), (0, .135)], 'lata')
    lathe([(.186, -.022), (.191, 0), (.186, .022)], 'cachecol')
    lens(V((.15, 0, -.01)), .078, (0, math.pi / 2 + .25, 0), .085)
    ball((.24, -.03, .01), (.007, .014, .017), 'branco')
    ball((0, 0, -.115), .035, 'vermelho')
    lathe([(0, 0), (.03, 0), (.03, .04), (0, .05)], 'latao', (0, 0, .13))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; d = V((math.cos(a), math.sin(a), 0))
        box(d * .30 + V((0, 0, .055)), (.36, .055, .03), 'madeira', (0, -.12, a), .006)
        q = d * .47 + V((0, 0, .075))
        lathe([(0, -.05), (.04, -.05), (.045, .03), (.02, .05), (0, .055)], 'latao', q)
        for g in (0, 1):
            b = a * 1.7 + g * math.pi + i
            box(q + V((math.cos(b), math.sin(b), 0)) * .10 + V((0, 0, .075)), (.19, .040, .008), 'madeira2', (.15, 0, b))
            if spin:                             # the blur of the blade: two loose arcs, not a plate
                for rr, a0, a1, w in ((.20, .35, 1.9, .0055), (.155, .2, 1.3, .004), (.11, .5, 1.5, .003)):
                    tube([(q.x + rr * math.cos(b + t), q.y + rr * math.sin(b + t), q.z + .078, w) for t in [a0 + (a1 - a0) * j / 8 for j in range(9)]], 'helice', n=2, seg=6)
    for s in (-1, 1):
        tube([(.10, s * .10, -.08, .010), (.13, s * .17, -.22, .010), (-.13, s * .17, -.22, .010), (-.10, s * .10, -.08, .010)], 'metal', n=5)
    return new_since(before)


def crate(c, s, rz=0, seed=1):
    rnd = random.Random(seed); before = set(bpy.data.objects); x, y, z = s
    box((0, 0, z / 2), (x * .94, y * .94, z * .96), 'tinta')
    n = 3
    for f in range(4):
        L, W, a = (x, y, 0) if f % 2 == 0 else (y, x, math.pi / 2)
        for k in range(n):
            h = z / n
            q = V((0, -W / 2 if f < 2 else W / 2, h * (k + .5)))
            if f % 2: q = V((-W / 2 if f < 2 else W / 2, 0, h * (k + .5)))
            box(q, (L * 1.0, .025, h * .88), 'madeira' if (k + f) % 2 else 'madeira2', (0, rnd.uniform(-.015, .015), a), .005, .003)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * x * .47, sy * (y / 2 + .012), z / 2), (.07, .03, z * 1.02), 'madeira2', bevel=.006)
    for k in range(4): box((0, (k - 1.5) * y / 4, z + .01), (x * 1.03, y / 4 * .92, .028), 'madeira' if k % 2 else 'madeira2', bevel=.006, wob=.003)
    return group(new_since(before), at(c, rz))


def hammer(c, rot, s=1):
    b = set(bpy.data.objects)
    tube([(0, 0, 0, .017), (0, 0, -.22, .015), (0, 0, -.36, .021)], 'madeira')
    box((.0, 0, .01), (.16, .05, .055), 'metal', bevel=.008); box((-.12, 0, .01), (.10, .045, .03), 'metal', taper=.4)
    return group(new_since(b), at(c, s=s) @ Euler(rot).to_matrix().to_4x4())


def saw(c, rot, s=1):
    b = set(bpy.data.objects)
    n = 18; T = [(.0 + .5 * i / n, -.09 + .05 * i / n - (.014 if i % 2 else 0)) for i in range(n + 1)]
    pts = [(0, .06)] + T + [(.5, .02)]
    v = [(x, y_, z) for y_ in (-.003, .003) for x, z in pts]; m = len(pts)
    mk('serra', v, [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)], 'metal', False)
    tube([(.0, 0, .05, .020), (-.10, 0, .07, .020), (-.14, 0, -.02, .022), (-.08, 0, -.10, .020), (.0, 0, -.06, .018)], 'madeira')
    return group(new_since(b), at(c, s=s) @ Euler(rot).to_matrix().to_4x4())


def wrench(c, rot, s=1):
    b = set(bpy.data.objects)
    box((0, 0, -.12), (.032, .014, .26), 'metal', bevel=.004)
    for k in (-1, 1): tube([(0, 0, .0, .02), (k * .04, 0, .03, .017), (k * .034, 0, .075, .012)], 'metal', flat=.6)
    lathe([(.018, -.007), (.034, -.007), (.034, .007), (.018, .007)], 'metal', (0, 0, -.27), (math.pi / 2, 0, 0))
    return group(new_since(b), at(c, s=s) @ Euler(rot).to_matrix().to_4x4())


def coil(c, r=.10, mat='corda'):
    pts = [(c[0] + (r + .012 * math.sin(i * .7)) * math.cos(i * .5), c[1] - .015 * math.sin(i * .31), c[2] - r + (r + .012 * math.cos(i * .9)) * 1.25 * math.sin(i * .5), .011) for i in range(60)]
    tube(pts, mat, n=2, seg=8)


def lantern(c, s=1):
    b = set(bpy.data.objects)
    lathe([(0, 0), (.07, 0), (.075, .03), (.05, .05)], 'latao'); lathe([(.045, .05), (.06, .10), (.045, .17)], 'janela')
    lathe([(.05, .17), (.065, .18), (.03, .23), (0, .235)], 'latao')
    for k in range(4): tube([(.068 * math.cos(k * 1.57), .068 * math.sin(k * 1.57), .02, .005), (.068 * math.cos(k * 1.57), .068 * math.sin(k * 1.57), .18, .005)], 'latao')
    tube([(-.05, 0, .2, .005), (0, 0, .33, .005), (.05, 0, .2, .005)], 'tinta')
    return group(new_since(b), at(c, s=s))


def tarp(A, B, C, D, sag=.18, stripes=9, n=36, mats=('lona', 'lona2')):
    """Four corners; hangs between them; painted in stripes along A-B."""
    A, B, C, D = map(V, (A, B, C, D)); vs, fs, mi = [], [], []
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n, j / n
            p = A.lerp(B, u).lerp(D.lerp(C, u), v)
            p.z -= sag * 4 * (u * (1 - u) * .6 + v * (1 - v) * .4) * (.7 + .3 * math.sin(u * 9 + v * 4))
            p.z += .02 * math.sin(u * 25 + v * 6) * v
            vs.append(p)
    ob = None
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j; fs.append((a, a + n + 1, a + n + 2, a + 1)); mi.append(int(i / n * stripes) % 2)
    ob = mk('lona', vs, fs, list(mats))
    for p, m in zip(ob.data.polygons, mi): p.material_index = m
    return ob


def post(c, h=2.3, r=.045, lean=0, mat='madeira'):
    x, y, z = c
    return tube([(x, y, z - .2, r * 1.15), (x + lean * .4 + .01, y, z + h * .5, r), (x + lean, y, z + h, r * .85)], mat, seg=9)


def tuft(c, s=1, seed=0, mat='grama', wind=.10, n=11):
    rnd = random.Random(seed); vs, fs = [], []
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .10) * s; h = rnd.uniform(.14, .34) * s; w = .012 * s
        b = V(c) + V((r * math.cos(a), r * math.sin(a), -.03))
        lean = V((math.cos(a) * .08 + wind, math.sin(a) * .08, 0)) * s
        k = len(vs)
        vs += [b + V((-w, 0, 0)), b + V((w, 0, 0)), b + lean * .4 + V((w * .8, 0, h * .6)), b + lean * .4 + V((-w * .8, 0, h * .6)), b + lean * 1.3 + V((0, 0, h))]
        fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    return mk('tufo', vs, fs, mat, False)
