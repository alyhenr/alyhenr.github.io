"""grade.py <linear.npy> <out.webp|png> [key=value ...]: exposure, bloom, a filmic curve, split tone, vignette, grain."""
import sys, numpy as np; from scipy.ndimage import gaussian_filter, zoom; from PIL import Image
a = np.load(sys.argv[1]).astype('f'); k = dict(ev=0., bloom=.10, sat=1.08, grain=.012, vig=.22, warm=.04, q=84, thr=1.2, toe=.0, pow=1.18, punch=1.28); arg = dict(x.split('=') for x in sys.argv[3:])
k.update(dict(montanha=dict(ev=.24, pow=1.27), subida=dict(ev=.40, bloom=.14), espaco=dict(ev=.15, vig=.12)).get(arg.pop('scene', ''), {})); k.update({a_: float(b_) for a_, b_ in arg.items()})
a = np.nan_to_num(a) * 2 ** k['ev']; h, w = a.shape[:2]
hi = np.minimum(np.maximum(a - k['thr'], 0), 12); b = sum(np.stack([gaussian_filter(hi[..., c], h * s) for c in range(3)], -1) * g for s, g in ((.006, .4), (.022, .33), (.075, .27))); a = a + b * k['bloom'] * 4
l = (a @ np.array([.2126, .7152, .0722], 'f'))[..., None]; a = np.maximum(l + (a - l) * k['sat'], 0)
# AgX (Troy Sobotka's transform, public polynomial fit): orange light stays orange as it burns out
M = np.array([[.842479, .0784336, .0792237], [.0423283, .878469, .0791661], [.0423757, .0784336, .879142]], 'f').T
a = np.clip((np.log2(np.maximum(a @ M, 1e-10)) + 12.47393) / 16.5, 0, 1); x = a; x2 = x * x; x4 = x2 * x2
a = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232
l = (a @ np.array([.2126, .7152, .0722]))[..., None]; a = np.maximum(l + (np.maximum(a, 0) ** k['pow'] - l) * k['punch'], 0)
a = np.clip(a @ np.linalg.inv(M), 0, 1)
l = (a @ np.array([.2126, .7152, .0722]))[..., None]; a = a + (1 - l) ** 2 * l * np.array([-.35, -.10, 1.]) * k['warm'] * 1.4 + l ** 2 * (1 - l) * np.array([1., .35, -.8]) * k['warm'] * 2 + k['toe'] * (1 - l) ** 4
y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; a = a * (1 - k['vig'] * np.clip((x * x + y * y) / 2, 0, 1) ** 1.3)[..., None]
r = np.random.default_rng(3); g = gaussian_filter(r.normal(0, 1, (h, w)), .6) * 1.9; a = a + (g * k['grain'] * (1.15 - np.clip(l[..., 0], 0, 1)))[..., None]
im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); im.save(sys.argv[2], quality=int(k['q']), method=6) if sys.argv[2].endswith('webp') else im.save(sys.argv[2])
