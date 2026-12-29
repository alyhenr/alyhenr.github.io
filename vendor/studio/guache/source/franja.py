"""The bank's leading edge as a loaded brush running dry: franja.py <size> <geo> <dir with id passes> <drawings joined, in place> <a-b>
Streaks of the cloud's own colour run past its edge, thinner the further they go; the drone stays in front."""
import sys, cv2, numpy as np, OpenEXR
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from base import Geo
size, geo, d, out, fr = sys.argv[1:6]; g = Geo(geo); a, b = map(int, fr.split('-')); tag = np.zeros(len(g.V0), np.uint8)
for p, k in [('bank', 1), ('drone', 2)] + [(f'blade{i}', 2) for i in range(4)]:
    for _, u, v, _ in g.parts[p]: tag[u:v] = k
tt = np.r_[0, tag[g.tri[:, 0]]]; r = np.random.default_rng(5)
def streaks(H, W, ang, ln, th, seed):
    """Long bristle marks, 0..1, laid along the stroke."""
    n = cv2.GaussianBlur(np.random.default_rng(seed).random((H * 2, W * 2)).astype(np.float32), (0, 0), th); K = int(ln) | 1; n = cv2.blur(n, (K, 1)); M = cv2.getRotationMatrix2D((W, H), ang, 1); n = cv2.warpAffine(n, M, (W * 2, H * 2), borderMode=cv2.BORDER_REFLECT)[H // 2:H // 2 + H, W // 2:W // 2 + W]; n = (n - n.mean()) / n.std(); return .5 + .5 * np.tanh(n * .9)
for f in range(a, b + 1):
    p = f'{out}/{f:03d}.png'; im = cv2.imread(p).astype(np.float32); H, W = im.shape[:2]; E = {k: c.pixels for q in OpenEXR.File(f'{d}/d{f:03d}.exr', separate_channels=True).parts for k, c in q.channels.items()}
    k = [x for x in E if 'fid' in x][0]; t = tt[E[k].round().astype(int)]; up = lambda m: cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 1.2) > .5; bk, dr = up(t == 1), up(cv2.dilate((t == 2).astype(np.uint8), np.ones((3, 3)))); full = bk
    if bk.mean() < .002: print(f, 'no bank yet'); continue
    dist, lab = cv2.distanceTransformWithLabels((~full).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(full); L = np.zeros((lab.max() + 1, 2), int); L[lab[ys, xs]] = np.stack([ys, xs], 1)
    ks = (int(W * .05) | 1, 9); only = (bk & ~dr).astype(np.float32); soft = cv2.blur(im * only[..., None], ks) / np.maximum(cv2.blur(only, ks), 1e-3)[..., None]; s = L[lab]; yy = np.clip(s[..., 0] - int(H * .012), 0, H - 1); col = soft[yy, s[..., 1]]; no = cv2.blur(only, ks)[yy, s[..., 1]] < .05; col[no] = im[only > 0].mean(0)
    D = H * (.085 if size == 'phone' else .12); st = streaks(H, W, 7, W * .28, H * .0016, 40 + f // 2) * .72 + streaks(H, W, 7, W * .5, H * .006, 90) * .28; reach = dist / D
    al = np.clip((st - (.18 + .75 * reach)) * 7, 0, 1) * (reach < 1) * ~full * ~dr; al = cv2.GaussianBlur(al.astype(np.float32), (0, 0), .6)[..., None] * .96; tone = (streaks(H, W, 7, W * .2, H * .002, 7)[..., None] - .5) * 26
    im = im * (1 - al) + np.clip(col + tone, 0, 255) * al; cv2.imwrite(p, np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); print(f, f'bank {bk.mean():.0%}, fringe {al.mean():.1%}')
