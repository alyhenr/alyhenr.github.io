"""The summit terrace, dressed: used by montanha (he sits) and subida (he stands and looks up)."""
from mundo import *
def code(t, b):  # a few lines of something half written, on a dim old screen
    x, y, z = t.sep(t.n('TexCoord').outputs['Object']); r = t.m('MULTIPLY', z, 34); row = t.m('FLOOR', r); on = t.m('LESS_THAN', t.m('FRACT', r), .42); n = t.noise(t.comb(t.m('MULTIPLY', x, 11), t.m('MULTIPLY', row, 7.3), 0), 1., 1); ln = t.m('SUBTRACT', t.m('MULTIPLY', t.noise(t.comb(row, 3.1, 0), 2.7, 0), .75), .36)
    on = t.m('MULTIPLY', t.m('MULTIPLY', on, t.m('GREATER_THAN', n, .44)), t.m('MULTIPLY', t.m('GREATER_THAN', x, -.24), t.m('LESS_THAN', x, ln))); t.link(t.mix(on, (.010, .022, .026, 1), (.55, .95, .72, 1)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9
    for l in list(b.inputs['Base Color'].links): t.t.links.remove(l)
    b.inputs['Base Color'].default_value = (.01, .014, .016, 1)
def props(A, M, phone=False, dusk=False):
    ty = .82 if phone else 1.18; tx = -.95; top = .80
    bring(A, 'wooden_table_02', loc=(tx, ty, ground(tx, ty) - .012), rot=(0, 0, 90)); g = ground(tx, ty) - .012 + top
    lap = bring(A, 'classic_laptop', loc=(tx - .02, ty + (.10 if phone else .06), g), rot=(0, 0, 62), scale=.56)
    for o in lap.children:
        for m in o.data.materials:
            if m.name.startswith('classic_laptop_screen'): b = m.node_tree.nodes.get('Principled BSDF') or next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); code(T(m.node_tree), b)
    if phone: lap.location = (.02, .66, ground(0, .36) + .447); lap.rotation_euler.z = math.radians(74)
    lamp = V((tx + .22, ty + (.20 if phone else .44), g)); bring(A, 'vintage_oil_lamp', loc=lamp, scale=.60)
    bring(A, 'vintage_hand_drill', loc=(tx + .27, ty + .16, g + .035), rot=(90, 0, 70), scale=.9); bring(A, 'pliers', loc=(tx + .28, ty - .30, g + .010), rot=(90, 0, 20))
    bring(A, 'cross_pein_hammer', loc=(tx + .24, ty - .08, g + .014), rot=(90, 0, 105)); bring(A, 'hand_plane_no4', loc=(tx - .24, ty + .30, g), rot=(0, 0, 60))
    bring(A, 'wooden_crate_01', loc=(0, .33, ground(0, .36) + .014), rot=(0, 0, 91), scale=1.32)
    tb = (.55, 1.35) if not phone else (.62, .80); bring(A, 'metal_toolbox', loc=(*tb, ground(*tb)), rot=(0, 0, 115)); bring(A, 'adjustable_wrench', loc=(.95, .55, ground(.95, .55) + .02), rot=(90, 0, 50))
    if not phone: bring(A, 'wooden_bucket_01', loc=(-.35, 2.15, ground(-.35, 2.15)), rot=(0, 0, 20))
    fl = lamp + V((0, 0, .50 * .60)); k = Kit('flame'); k.ball(fl, .011, glow('flame', (1., .42, .10), 60.), (1, 1, 2.1)); point(fl + V((.0, .0, .03)), 60 if dusk else 6., (1., .50, .17), .018)
    for m in bpy.data.materials:                                      # old dry wood: no lacquer glare against the sun
        if m.name.startswith('wooden_') and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Specular IOR Level'].default_value = .12
    return dict(table=(tx, ty, g), lamp=lamp)
def nature(A, seed=4, near=True):
    rng = np.random.default_rng(seed)
    cx = [bring(A, 'namaqualand_boulder_05', loc=(-2.9, 2.9, ground(-2.9, 2.9) - .25), rot=(0, 0, 40), scale=.55), bring(A, 'namaqualand_boulder_02', loc=(-2.7, -3.3, ground(-2.7, -3.3) - .30), rot=(0, 0, 200), scale=.42)]
    src = bring(A, 'rock_moss_set_01'); st = []
    for o in list(src.children):
        me = o.data.copy(); c = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); c -= (c.min(0) + c.max(0)) / 2; me.vertices.foreach_set('co', c.ravel()); o.data = me; o.matrix_basis = Matrix.Identity(4); o.hide_render = True; st.append(o)
    a = rng.uniform(0, 6.28, 260); r = rng.uniform(1.5, 5.2, 260); P = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    keep = [p for p in P if not (abs(p[0] + .2) < 1.5 and -1.9 < p[1] < 2.4)]; scatter(st, keep, rng, .015, .075, .15, 40)
    a = rng.uniform(0, 6.28, 1500); r = 7.5 * rng.uniform(.02, 1, 1500) ** .6; P = np.stack([r * np.cos(a), r * np.sin(a)], 1); P = [p for p in P if not (abs(p[0] + .1) < .75 and -1.7 < p[1] < 2.0) and height(np.array([p[0]]), np.array([p[1]]))[0] > -1.5]; scatter(st, P, rng, .006, .034, .1, 60)
    g = bring(A, 'grass_medium_01'); gs = [o for o in g.children]; print('grass', [o.name for o in gs])
    for o in gs: o.hide_render = True; o.matrix_basis = Matrix.Identity(4)
    a = rng.uniform(0, 6.28, 900); r = rng.uniform(1.7, 5.6, 900); P = np.stack([r * np.cos(a), r * np.sin(a)], 1); n = perlin(P[:, 0] * .9, P[:, 1] * .9, 12)
    P = [p for p, q in zip(P, n) if q > .06 and not (abs(p[0] + .2) < 1.25 and -1.7 < p[1] < 2.3)]; scatter(gs, P[:300], rng, .7, 1.5, .01, 8)
