"""Set 1, the mountain: writes the moved vertices of each drawing. python ato1.py <phone|desktop> <out dir> [first-last]"""
import sys, time
from base import *; from figura import Figura; from pano import Pano
from roteiro import *
size, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); H = os.path.dirname(os.path.abspath(__file__)); g = Geo(f'{H}/../geo/montanha-{size}.npz'); F = Figura(g, size); C = Pano(F); t0 = time.time()
G2 = Geo(f'{H}/../geo/subida-{size}.npz'); st2 = still_drone(G2, size, 2); asp = g.info['W'] / g.info['H']; ps = F.p['ds']; go = COVER[size] - GO; a0 = None
for f, t in enumerate(S1[size]):
    if t > .5: C.to(t)
    po, info = F.pose(t, C); CM, lens = cam1(size, g.cam0, g.info['lens'], t); off = OFF(size, 1, f)
    for _, a, b, _ in g.parts['bank']: po[(a, b)] = bank(g.V0[a:b], off, lens, size, CM, NEAR)
    if f >= go:                                              # from here it is placed as the camera sees it, close, in front of the cloud
        own = F.drone(t)[1]; c = (own[:3, 3] - CM[:3, 3]) @ CM[:3, :3]; fl = lens / 24 / -c[2]; nat = dict(xy=A(.5 + c[0] * fl / asp, .5 - c[1] * fl), size=ps * fl, R=CM[:3, :3].T @ own[:3, :3] / ps)
        if a0 is None: a0 = nat; np.savez(f'{H}/../geo/solta-{size}.npz', **a0)
        d = cloud_drone(size, f - go, a0, st2); w = float(ss(f - go, 0, 7)); d = dict(xy=nat['xy'] * (1 - w) + d['xy'] * w, size=math.exp(math.log(nat['size']) * (1 - w) + math.log(d['size']) * w), R=slerp(nat['R'], d['R'], w))
        near = .30; dist = near * ps * lens / 24 / d['size']; M = CM @ m4(d['R'] * near * ps, A((d['xy'][0] - .5) * asp * dist * 24 / lens, (.5 - d['xy'][1]) * dist * 24 / lens, -dist)) @ np.linalg.inv(own)
        for p_ in ['drone'] + [f'blade{i}' for i in range(4)]:
            for _, a, b, _ in g.parts[p_]: po[(a, b)] = ap(M, po[(a, b)])
        info['disc'] = ap(M, info['disc'])
    ks = sorted(po)
    if f == 0: print('drawing 0 against the still, worst vertex but the bank (m):', max(float(np.abs(po[k] - g.V0[k[0]:k[1]]).max()) for k in ks if po[k][0, 2] > -300 and k not in {(a, b) for _, a, b, _ in g.parts['bank']} | {(a, b) for m in ('maoN', 'maoF') for _, a, b, _ in g.parts[m]}))
    np.savez(f'{out}/v{f:03d}.npz', v=np.concatenate([po[k] for k in ks]).astype(np.float32), moving=np.array(ks), cam=CM, lens=lens, disc=info['disc'], spin=float(np.clip((t - F.p['let'] + .36) * 4, 0, 1)), t=t, bank=off)
    if f % 6 == 0: print(f, round(t, 2), 'arms', [round(q, 2) for q in info['stretch']], round(time.time() - t0, 1), 's', flush=True)
