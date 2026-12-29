"""Sets 2 and 3: out of the cloud to the held climb and up into the dark; then the worlds arrive. python ato23.py <phone|desktop> <2|3> <out dir>"""
import sys
from base import *; from roteiro import *
size, act, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True); H_ = os.path.dirname(os.path.abspath(__file__)); G2, G3 = Geo(f'{H_}/../geo/subida-{size}.npz'), Geo(f'{H_}/../geo/espaco-{size}.npz')
g = G2 if act == 2 else G3; C0, lens0 = g.cam0, g.info['lens']; asp = g.info['W'] / g.info['H']; st = still_drone(g, size, act); V0 = g.V0; L3 = G3.info['lens']; ph = size == 'phone'
a2 = math.asin(-G2.cam0[2, 2]); pitch = lambda r: D(66) * (lambda u: float(u ** 2 * (2.1 - 1.1 * u)))(max(r, 0) / RISE) - D(5) * float(np.clip(-r / HOLD, 0, 1)) ** 2.2
def sky2(r): th = pitch(r); return G2.info['lens'] / 24 * (math.tan(min(th, D(44)) + a2) - math.tan(a2)) + max(th - D(44), 0) * 1.35      # how far the dusk has slid down, in frame heights
sky3 = lambda r: sky2(r) - GAP if r <= RISE else K(r, [(RISE - 1, sky2(RISE - 1) - GAP), (RISE, sky2(RISE) - GAP), (RISE + 12, (sky2(RISE) - GAP) * .5), (RISE + N3 - OV3 - 6, 0)])
def drone(po, CM, lens, d, k, spin, R=None):
    """Put the drone where the camera should see it. d: xy, size, R. k: its real scale (with its distance; the picture is the same)."""
    dist = k * lens / 24 / d['size']; pos = A((d['xy'][0] - .5) * asp * dist * 24 / lens, (.5 - d['xy'][1]) * dist * 24 / lens, -dist); M = CM @ m4(d['R'] * k, pos) @ np.linalg.inv(st['M0']); disc = []; ca = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    for _, a, b, _ in g.parts['drone']: po[(a, b)] = ap(M, V0[a:b])
    for i in range(4):
        a_ = math.pi / 4 + i * math.pi / 2; q = A(math.cos(a_), math.sin(a_), 0) * .47; B = st['M0'] @ about(q, Rz(spin * (1 if i % 2 else -1))) @ np.linalg.inv(st['M0'])
        for _, a, b, _ in g.parts[f'blade{i}']: po[(a, b)] = ap(M @ B, V0[a:b])
        disc.append(ap(M @ st['M0'], q + A(0, 0, .15) + np.stack([np.cos(ca), np.sin(ca), 0 * ca], 1) * .205))
    return np.array(disc), M @ st['M0']
def save(f, po, CM, lens, disc, spin, **k):
    ks = sorted(po); np.savez(f'{out}/v{f:03d}.npz', v=np.concatenate([po[q] for q in ks]).astype(np.float32), moving=np.array(ks), cam=CM, lens=lens, disc=disc, spin=spin, **k)
if act == 2:
    fwd_ = -C0[:3, 2]; a0 = math.asin(fwd_[2])                                   # how far the still looks down (radians, negative)
    hor = lambda th, l: .5 + l / 24 * math.tan(a0 + th)
    # the flight's stroke, set in depth: from the workshop to the drone
    P2 = VOO[size][2]; n = len(P2); dep = np.exp(np.linspace(math.log(np.linalg.norm(C0[:3, 3] - A(.4, 0, .8))), math.log(3.1), n)); W3 = [C0[:3, :3] @ A((x - .5) * asp * z * 24 / lens0, (.5 - y) * z * 24 / lens0, -z) + C0[:3, 3] for (x, y, _), z in zip(P2, dep)]
    dr0 = st['M0'][:3, 3]; fol = ss(np.linspace(0, 1, n), .45, 1.)
    a1 = dict(np.load(f'{H_}/../geo/solta-{size}.npz')); li = [np.array(l['m'])[:3, :3] for l in G2.info['lights']]; l3 = [G3.cam0[:3, :3].T @ np.array(l['m'])[:3, :3] for l in G3.info['lights']]
    for f in range(N2):
        po = {}; r = f - HOLD; e = (np.clip(-r / HOLD, 0, 1)) ** 2.2                                       # r < 0: rising out of the cloud, slower and slower
        u = max(r, 0) / RISE; th = D(66) * float(u ** 2 * (2.1 - 1.1 * u)); lens = float(K(r, [(13, lens0), (RISE - 4, L3)])) if r > 13 else lens0
        CM = m4(np.eye(3), A(0, 0, -5.6 * e + 16 * u ** 2.2) - A(*(fwd_[:2]), 0) * 3.0 * e) @ C0 @ m4(Rx(th - D(5) * e)); off = OFF(size, 2, f)
        h = sky2(r)
        for _, a, b, _ in g.parts['bank']: po[(a, b)] = bank(V0[a:b], off, lens, size, CM)
        if r <= 0:
            d = cloud_drone(size, GO + f, a1, st) if r < 0 else dict(st, s=0); spin = (HOLD - f) * 1.9
        else: d = shared_drone(size, r, G2, G3); spin = r * 1.9
        disc, M = drone(po, CM, lens, d, st['k'] * (.30 + .70 * float(ss(f, 9, HOLD))), spin)      # close to the camera while the cloud is there: the same picture, in front of it
        # the stroke follows the drone at its loose end
        now = M[:3, 3]; pts = []; fall = [w + (now - dr0) * k for w, k in zip(W3, fol)]
        for w, z0, (_, _, wd) in zip(fall, dep, P2): c = (w - CM[:3, 3]) @ CM[:3, :3]; z = max(-c[2], .4); pts.append((.5 + c[0] / z * lens / 24 / asp, .5 - c[1] / z * lens / 24, wd * z0 / z * lens / lens0))
        save(f, po, CM, lens, disc, float(np.clip(abs(r) / 4, 0, 1)), sky=h, bank=off, voo=np.array(pts), reveal=float(ss(f, 4, HOLD - 1)) if r < 0 else 1., drone=now, r=r, fade=1 - float(ss(r, 8, 15)), lights=np.array([m4(slerp(a, CM[:3, :3] @ b, float(ss(r, 9, 19)))) for a, b in zip(li, l3)]))      # its light turns to the next set's while only the drone is left to see it
else:
    L = {'jarvis': A(-.15, 0, .10), 'alvaras': A(3.86, 0, .20), 'lab': A(-3.85, 0, -.45)} if not ph else {'jarvis': A(-.80, 0, .20), 'alvaras': A(.82, 0, 2.62), 'lab': A(.98, 0, -2.55)}
    come = {'alvaras': (2, 25, (.6, 1.5, 5.2) if ph else (2.2, 1.5, 6.4), -1.0), 'jarvis': (12, 35, (-4.6, 1.0, 2.0) if ph else (-.6, 1.5, 8.4), .9), 'lab': (22, 45, (4.8, -.5, -1.2) if ph else (-5.4, .5, 1.6), -.8)}
    for f in range(N3):
        po = {}; CM = C0; T = RISE - OV3 + 1 + f; d = shared_drone(size, T, G2, G3); left_ = N3 - 1 - f
        for n, (a, b, o, tw) in come.items():
            e = (1 - np.clip((f - a) / (b - a), 0, 1)) ** 2.4; M = about(L[n], ax(A(.15, .1, 1), tw * e), L[n] + A(*o) * e)
            if f <= a: M = m4(np.eye(3), (0, 0, 400.))
            for _, p, q, _ in g.parts['p_' + n]: po[(p, q)] = ap(M, V0[p:q])
        k = st['k'] * (.40 + .60 * float(ss(f, 36, N3 - 3)));                                              # nearer than the worlds, out of their shadow
        disc, M = drone(po, CM, lens0, d, k, left_ * 1.9); q = (left_ / (N3 - 1))
        save(f, po, CM, lens0, disc, float(np.clip(left_ / 4, 0, 1)), sky=sky3(T), voo=np.array(VOO[size][3]), reveal=(d['s'] if d['s'] > .40 else 0.) if left_ else 1., pencil=np.array([np.clip((f - 33) / 12, 0, 1), np.clip((f - 36) / 12, 0, 1)]), drone=M[:3, 3], r=T)
        if f == N3 - 1: print('last drawing against the still, worst vertex (m):', max(float(np.abs(po[k_] - V0[k_[0]:k_[1]]).max()) for k_ in po))
