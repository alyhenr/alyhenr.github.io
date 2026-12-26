"""subida.py -- <assets> <scratch> <desktop|phone> [percent] [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mundo import *; import terraco, ceu
A, O, F = sys.argv[sys.argv.index('--') + 1:][:3]; rest = sys.argv[sys.argv.index('--') + 4:]; pct = int(rest[0]) if rest else 25; spp = int(rest[1]) if len(rest) > 1 else 24
S = start(f'{O}/figure-look.blend'); ph = F == 'phone'; M = hands()
e = bpy.data.objects.new('him', None); S.collection.objects.link(e)
for o in list(bpy.data.collections['figure'].objects):
    if o.parent is None: o.parent = e
z = np.load(f'{O}/figure-look.npz'); hc = V((z['handL_h'] + z['handR_h']) / 2) + V((0, -.05, .01)); k = Kit('controle'); k.box((0, 0, 0), (.17, .10, .036), M['ash'], bev=.01); k.box((0, .01, .02), (.09, .05, .01), M['brass'], bev=.003); k.rod((.06, -.04, .015), (.075, -.07, .16), .003, M['iron']); k.place(hc); k.e.parent = e
e.location = (1.15, -.75, ground(1.15, -.75)); e.rotation_euler.z = math.radians(98)
sky = Sky(ceu.dusk(182, 1.15), (0, 0, 0), 1., 30.); sky.world(stars=3.)
R = rock(A, sky, A=1 / 21000, B=1 / 1900, zf=-900, H=130, lift=.012, gain=.62, cool=((.018, .062, .118), 9000, 42000, .010)); terrain(R, 180, 125, (1700, 520), (2400, 1000)); terraco.nature(A); terraco.props(A, M, False, True)
robot(M, look=(38, 0, 0), arm=1.).place((1.25, -1.75, ground(1.25, -1.75)), (0, 0, -84), 1.25)
sun(25, 38, .42, (.42, .62, 1.), 8.); g = ground(2.5, -.1); bring(A, 'vintage_oil_lamp', loc=(2.5, -.1, g), scale=.6); Kit('f').ball((2.5, -.1, g + .30), .016, glow('flame2', (1., .42, .10), 60.), (1, 1, 2)); point((2.7, -.3, 1.15), 34, (1., .60, .30), .1); point((-.1, .1, 2.2), 260, (1., .60, .30), .10)
cl = V((21.5, 4., 20.)) if ph else V((24.5, 2.4, 11.8))
if ph: cam = camera(S, cl, cl + V((-math.cos(math.radians(19)), -.06, -math.sin(math.radians(19)))), 55, (860, 1862), 9, 2.6)
else: cam = camera(S, cl, cl + V((-math.cos(math.radians(11.5)), .10, -math.sin(math.radians(11.5)))), 27, (1920, 1200), 9, 2.6)
bpy.context.view_layer.update(); q = cam.matrix_world
at = q @ (V((.03, -.08, -1.80)) if ph else V((.46, -.01, -1.52)))
k = drone(M, spin=15); k.place(at); tilt(k, 30 if not ph else 24, 214)
area(q @ V((-2.5, 2.2, -.5)), at, 95, (.55, .68, 1.), 2.); area(at + V((-3, -.6, .35)), at, 150, (1., .46, .16), 1.2)
point(at + V((0, 0, -.09)), .5, (1., .5, .18), .02)
render(S, f'{O}/{F}-subida', spp, pct)
