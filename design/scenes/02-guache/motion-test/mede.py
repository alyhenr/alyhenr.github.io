"""How much the paint changes on a surface from one drawing to the next (0..255), with the movement taken out: each pixel
is compared with the pixel that showed the same point of the same surface in the drawing before.
python mede.py <painted dir> <uv dir> [first last]"""
import sys, numpy as np, cv2
d, uvd = sys.argv[1:3]; a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 59)
im = lambda n: cv2.resize(cv2.imread(f'{d}/{n:03d}.png'), (430, 931), interpolation=cv2.INTER_AREA).astype(np.float32)
prev = None; out = []
for n in range(a, b + 1):
    z = np.load(f'{uvd}/uv{n:03d}.npz'); ux, uy, mv = z['ux'], z['uy'], z['mv'][:931, :430]; cur = im(n)
    if prev is not None:
        pux, puy, pmv, pim = prev; G = np.full((1200, 700, 2), -1, np.int32); yy, xx = np.mgrid[0:931, 0:430]
        def cells(ux, uy): return np.clip((uy / 3).round().astype(int) + 130, 0, 1199), np.clip((ux / 3).round().astype(int) + 130, 0, 699)
        r = []
        for m, pm in ((mv, pmv), (~mv, ~pmv)):
            G[:] = -1; cy, cx = cells(pux, puy); G[cy[pm], cx[pm]] = np.stack([yy[pm], xx[pm]], 1); cy, cx = cells(ux, uy); q = G[cy, cx]; ok = m & (q[..., 0] >= 0)
            # the best of the 3 x 3 neighbours: a match lands up to a pixel off
            e = np.full((931, 430), 1e9, np.float32)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1): y, x = np.clip(q[..., 0] + i, 0, 930), np.clip(q[..., 1] + j, 0, 429); e = np.minimum(e, np.abs(cur - pim[y, x]).mean(2))
            r += [e[ok].mean() if ok.sum() > 50 else 0, (e[ok] > 12).mean() * 100 if ok.sum() > 50 else 0]
        out.append((n, *r))
    prev = (ux, uy, mv, cur)
o = np.array(out)
for lo, hi, name in ((0, 6, 'held'), (7, 21, 'stands, steps'), (22, 38, 'picks up, lifts'), (39, 45, 'lets go'), (46, 59, 'climb')):
    k = o[(o[:, 0] >= lo) & (o[:, 0] <= hi)]
    if len(k): print(f'{name:16s} moving: change {k[:,1].mean():5.2f}, repainted {k[:,2].mean():4.1f}%   set: change {k[:,3].mean():5.2f}, repainted {k[:,4].mean():4.1f}%')
