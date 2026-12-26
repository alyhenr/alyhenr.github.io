"""montanha.py -- <assets> <scratch> <desktop|phone> [percent] [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mundo import *; import terraco
A, O, F = sys.argv[sys.argv.index('--') + 1:][:3]; rest = sys.argv[sys.argv.index('--') + 4:]; pct = int(rest[0]) if rest else 25; spp = int(rest[1]) if len(rest) > 1 else 24
S = start(f'{O}/figure-sit.blend'); ap = bpy.data.objects['apple']; c_ = V((.0628, -.4012, 1.1273)); ap.matrix_world = Matrix.Translation(c_ + V((.014, .014, .006))) @ Matrix.Scale(1.18, 4) @ Matrix.Translation(-c_) @ ap.matrix_world; h_ = next(n for n in bpy.data.materials['hair'].node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'); hm = bpy.data.materials['hair']; hb = hm.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); hb.inputs['Base Color'].default_value = (.030, .017, .010, 1); hb.inputs['Roughness'].default_value = .5; hm.node_tree.links.new(hb.outputs[0], hm.node_tree.nodes['Material Output'].inputs[0]); ph = F == 'phone'; M = hands()
im = bpy.data.images.load(f'{A}/qwantani_sunset_puresky.exr'); AZ = 183 if not ph else 184
hd, sf = tame(im, 16., 40); sky = Sky(hd, (0, 0, math.radians(-35.86 - AZ)), .38, 40., (1., .86, .80), sf); sky.world(disc=(AZ, 5.2, 30.)); sun(AZ, 5.2, 9.5, (1., .52, .22), .7)
R = rock(A, sky, A=1 / 32000, B=1 / 1700, zf=-1040, H=150, lift=.03, gain=.84); terrain(R, 180, 48); terraco.nature(A); at = terraco.props(A, M, ph)
rx, ry = -.10, -1.13; bring(A, 'wooden_crate_01', loc=(rx, ry - .05, ground(rx, ry) - .01), rot=(0, 0, 97))
robot(M, look=(16, -6, -4), arm=.55).place((rx, ry, ground(rx, ry) + .316), (0, 0, -16), 1.08)
tx, ty, tz = at['table']; drone(M).place((tx + .16, ty - (.20 if ph else .32), tz + .125), (4, 17, 200), 1.0)
k = Kit('block'); k.box((0, 0, .03), (.10, .26, .06), M['ash']); k.place((tx + .02, ty - (.20 if ph else .32), tz), (0, 0, 12))
if ph: camera(S, (8.4, .10, 1.62), (0, -.16, 1.66), 117, (860, 1862), 3.2, 8.3)
else: camera(S, (7.2, .40, 1.34), (0, -.36, 1.05), 55, (1920, 1200), 2.0, 7.15)
area((4.5, -3.5, 3.4), (0, 0, .8), 85, (.93, .93, 1.), 3.)
render(S, f'{O}/{F}-montanha', spp, pct)
