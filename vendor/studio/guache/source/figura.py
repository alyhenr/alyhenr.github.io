"""The inventor lifts the drone: every moving vertex at any time t (seconds). t <= .5 is the approved still. One table of keys for each
framing; the fingers close on the drone's real surface; the coat is pano.py's cloth, hung on the skeleton made here."""
from base import *
PEL = A(.05, 0, .66)
LEG = {'N': (A(.05, -.10, .62), A(-.47, -.17, .70), A(-.49, -.18, .17)), 'F': (A(.05, .10, .62), A(-.45, .15, .72), A(-.69, .15, .19))}
ARM = {'N': (A(-.02, -.20, 1.15), A(-.27, -.35, .90), A(-.455, -.27, 1.13)), 'F': (A(-.03, .20, 1.15), A(-.03, .43, .90), A(-.20, .235, .895))}
HAND = {'N': dict(p=A(-.485, -.25, 1.225), f=n_(A(-.03, .02, .095)), n=A(.3, 1, 0)), 'F': dict(p=A(-.25, .16, .885), f=n_(A(-.6, -.6, -.05)), n=A(0, 0, -1))}
TAIL = [A(.10, 0, .72), A(.24, 0, .565), A(.32, 0, .34), A(.375, 0, .22)]
TA0 = [math.atan2(b[0] - a[0], a[2] - b[2]) for a, b in zip(TAIL, TAIL[1:])]
def hf(f, n): f = n_(f); n = n_(n - f * np.dot(n, f)); return np.stack([f, np.cross(-n, f), -n], 1)      # columns: fingers, across, back of the hand
fwd = lambda y: A(-math.cos(y), -math.sin(y), 0)
left = lambda y: A(math.sin(y), -math.cos(y), 0)

P = {'phone': dict(
    rob=(-1.36, -.02, .02), C0=A(-.60, -1.7, .22), dyaw0=-2.3, ds=.74, grab=2.32, lift=3.0, let=3.24, cam=3.55,
    pelvis=[(.5, PEL), (.74, (.03, 0, .67)), (.98, (-.24, -.02, .84)), (1.2, (-.42, -.14, 1.0)), (1.45, (-.45, -.44, 1.02)), (1.75, (-.34, -.98, 1.0)), (2.0, (-.28, -1.16, .82)), (2.2, (-.25, -1.17, .64)), (2.36, (-.25, -1.17, .64)), (2.62, (-.29, -1.23, 1.03)), (2.88, (-.30, -1.24, 1.01)), (3.17, (-.34, -1.29, 1.08)), (3.45, (-.34, -1.29, 1.07)), (3.9, (-.33, -1.27, 1.04))],
    yaw=[(.95, 0), (1.25, 16), (1.55, 40), (1.8, 48)],
    lean=[(.5, 0), (.76, 30), (.98, 30), (1.3, 8), (1.6, 10), (1.9, 34), (2.2, 66), (2.36, 66), (2.7, 12), (2.88, 10), (3.17, -7), (3.5, -12), (5, -14)],
    look=[(.5, 0), (.76, 6), (1.2, 2), (1.6, -14), (2.0, -30), (2.3, -36), (2.7, -8), (2.9, 4), (3.17, 40), (3.6, 50), (5, 44)],
    footN=[(1.2, (*LEG['N'][2], 0)), (1.4, (-.36, -.78, .34, 24)), (1.6, (-.13, -1.30, .17, 44))], footF=[(1.48, (*LEG['F'][2], 0)), (1.68, (-.60, -.50, .36, 26)), (1.9, (-.43, -1.06, .17, 52))],
    toeN=[(1.1, 0), (1.25, -28), (1.4, -14), (1.55, 14), (1.65, 0)], toeF=[(1.2, 0), (1.48, -34), (1.68, -16), (1.84, 14), (1.94, 0)],
    legs=[(.6, 1), (1.2, .90), (2.2, .90), (2.6, .845), (3.15, .835), (5, .835)],
    drone=[(2.32, (-.60, -1.7, .22)), (2.48, (-.60, -1.68, .55)), (2.72, (-.62, -1.60, 1.26)), (2.88, (-.63, -1.61, 1.22)), (3.02, (-.74, -1.76, 1.74)), (3.16, (-.58, -1.55, 2.27)), (3.24, (-.57, -1.54, 2.34)), (3.4, (-.58, -1.54, 2.58)), (3.8, (-.62, -1.5, 3.20)), (4.4, (-.70, -1.45, 4.25)), (5.0, (-.78, -1.4, 5.85)), (5.7, (-.8, -1.3, 8.6))],
    dyaw=[(0, 0)], phi=[(2.0, -80), (2.36, -72), (2.7, -12), (2.9, 0), (3.12, 82)],
    rhead=[(.5, (.50, -.10, 1.10, -.30, -.30, -.52)), (.80, (.24, -.04, 1.16, -.12, -.34, -.36)), (1.3, (.20, -.07, 1.20, -.05, -.45, -.72)), (1.7, (.28, -.12, 1.17, .05, -.25, -.92)), (2.3, (.36, -.16, 1.06, .10, .10, -.95)), (2.75, (.31, -.12, 1.15, .02, -.15, -.95)), (3.2, (.25, -.09, 1.24, -.05, -.60, -.95)), (3.8, (.22, -.07, 1.27, -.12, -.88, -.90)), (5, (.20, -.06, 1.28, -.16, -1.0, -.85))],
    free0=(1.34, 1.42), free1=(1.64, 1.66), reach=2.2),
 'desktop': dict(
    rob=(-1.44, -.02, .02), C0=A(1.12, .06, .62), dyaw0=-2.35, ds=.92, grab=2.44, lift=3.26, let=3.62, cam=3.95,
    pelvis=[(.5, PEL), (.74, (.03, 0, .67)), (.98, (-.24, -.04, .84)), (1.18, (-.36, -.34, 1.0)), (1.5, (-.12, -.76, 1.04)), (1.8, (.26, -.76, 1.03)), (2.1, (.52, -.50, 1.0)), (2.3, (.58, -.42, .95)), (2.46, (.58, -.42, .95)), (2.75, (.53, -.50, 1.02)), (3.05, (.40, -.68, 1.03)), (3.26, (.38, -.70, 1.0)), (3.52, (.38, -.70, 1.08)), (3.8, (.38, -.70, 1.07)), (4.3, (.38, -.69, 1.04))],
    yaw=[(1.0, 0), (1.25, 40), (1.55, 105), (1.85, 165), (2.12, 205), (2.5, 205), (2.8, 172), (3.12, 118), (3.3, 110)],
    lean=[(.5, 0), (.76, 30), (.98, 30), (1.3, 8), (1.6, 6), (1.9, 12), (2.28, 44), (2.46, 44), (2.8, 10), (3.1, 8), (3.26, 10), (3.52, -7), (3.9, -12), (5, -14)],
    look=[(.5, 0), (.76, 6), (1.2, 2), (1.6, -6), (2.0, -14), (2.3, -20), (2.7, -8), (3.2, -2), (3.5, 40), (4.0, 50), (5, 46)],
    footN=[(1.1, (*LEG['N'][2], 0)), (1.24, (-.26, -.46, .34, 40)), (1.38, (.02, -.62, .17, 88)), (1.62, (.02, -.62, .17, 88)), (1.76, (.36, -.50, .33, 150)), (1.9, (.58, -.30, .17, 196)), (2.86, (.58, -.30, .17, 196)), (2.98, (.60, -.48, .30, 150)), (3.1, (.54, -.63, .17, 112))],
    footF=[(1.28, (*LEG['F'][2], 0)), (1.46, (-.30, -.72, .36, 60)), (1.64, (.12, -.93, .17, 112)), (1.88, (.12, -.93, .17, 112)), (2.0, (.34, -.80, .32, 170)), (2.12, (.50, -.66, .17, 200)), (2.62, (.50, -.66, .17, 200)), (2.75, (.36, -.76, .30, 150)), (2.88, (.23, -.79, .17, 116))],
    toeN=[(1.0, 0), (1.12, -28), (1.24, -14), (1.36, 12), (1.42, 0), (1.55, 0), (1.66, -26), (1.8, -6), (1.88, 12), (1.94, 0), (2.8, 0), (2.9, -22), (3.04, 6), (3.12, 0)], toeF=[(1.2, 0), (1.36, -34), (1.5, -16), (1.62, 14), (1.68, 0), (1.82, 0), (1.92, -26), (2.1, 10), (2.16, 0), (2.56, 0), (2.66, -22), (2.82, 8), (2.9, 0)],
    legs=[(.6, 1), (1.2, .90), (2.2, .90), (2.6, .87), (3.5, .835), (5, .835)],
    drone=[(2.46, (1.12, .06, .62)), (2.62, (1.09, .02, .86)), (2.8, (.98, -.32, 1.14)), (3.04, (.64, -1.06, 1.27)), (3.26, (.55, -1.13, 1.20)), (3.40, (.62, -1.36, 1.74)), (3.54, (.50, -1.04, 2.27)), (3.62, (.46, -.95, 2.34)), (3.78, (.46, -.95, 2.56)), (4.15, (.40, -.93, 3.10)), (4.7, (.22, -.9, 4.0)), (5.3, (.0, -.85, 5.5)), (6.0, (-.2, -.8, 8.0))],
    dyaw=[(1.5, 0), (2.0, -20.4), (2.5, -20.4), (2.8, -53.4), (3.12, -107.4), (3.3, -115.4), (3.62, -115.4), (4.3, 0)], phi=[(2.1, -30), (2.46, -18), (2.8, 0), (3.28, 0), (3.5, 82)],
    rhead=[(.5, (.50, -.10, 1.10, -.30, -.30, -.52)), (.80, (.24, -.04, 1.16, -.12, -.34, -.36)), (1.3, (.20, -.07, 1.20, -.05, -.45, -.50)), (1.8, (.28, -.10, 1.18, .02, -.24, -.42)), (2.4, (.34, -.10, 1.14, .06, -.02, -.12)), (3.1, (.32, -.10, 1.16, .02, -.16, -.34)), (3.6, (.25, -.08, 1.24, -.05, -.52, -.42)), (4.1, (.22, -.07, 1.27, -.10, -.78, -.44)), (5.2, (.20, -.06, 1.28, -.14, -1.0, -.46))],
    free0=(1.32, 1.4), free1=(1.8, 1.84), reach=2.36)}
LAP = [(.5, (0, 0, 0)), (.64, (.0, .16, .03)), (.78, (.12, .46, .12)), (.92, (.32, .36, .0)), (1.06, (.36, .08, -.285))]
AP0 = A(-.475, -.20, 1.325)


class Figura:
    def __init__(s, geo, size):
        s.g, s.size, s.p = geo, size, P[size]; s.fast = False; s.spin0 = 1.9 * ({'phone': 53, 'desktop': 57}[size] + 15); s.V0 = geo.V0; s.W = {}; s.J = geo.info['extra']
        # N is his left hand: the palm-down left hand has its thumb to the right, which is the mesh built with the other sign
        s.mao = {'N': 'maoF', 'F': 'maoN'}; s.hand_weights(); s.weights()
        X = m4(Rz(-.06), s.p['rob']); X[:3, :3] *= 1.06; s.X, s.Xi = X, np.linalg.inv(X)
        s.SW = [0.]; sv = 0.
        for k in range(1, 6 * 240 + 1):
            t = k / 240; y = D(K(t, s.p['yaw'])); a, b = K(t, s.p['pelvis']), K(t - 1 / 60, s.p['pelvis']); vel = float((a - b) @ fwd(y)) * 60; vz = float((a - b)[2]) * 60
            q = 70 * (np.clip(vel * .30 - vz * .18, -.35, .6) - s.SW[-1]) - 9 * sv; sv += q / 240; s.SW.append(s.SW[-1] + sv / 240)

    # ---------------------------------------------------------------- hands
    def hand_weights(s):
        s.HW = {}
        for k in ('maoN', 'maoF'):
            J = s.J[k]; (_, a, b, _), = s.g.parts[k]; v = s.V0[a:b]; seg = []; own = []
            for i in range(5):
                for j in range(3): seg.append(segd(v, [J[f'f{i}'][j], J[f'f{i}'][j + 1]]) / J[f'r{i}']); own.append((i, j))
            palm = np.minimum(segd(v, [(-.085, 0, 0), (0, 0, 0)]) / .036, np.linalg.norm(v / A(.056, .050, .03), axis=1)); q = np.stack([palm] + seg); q = np.maximum(q, .3) ** -9.; s.HW[k] = q / q.sum(0)
    def fingers(s, k, flex, spread=0., thumb=(0, 0)):
        """Joint matrices of a hand, from three flexions a finger; the thumb bends on its own axis and swings over the palm."""
        J = s.J[k]; sg = 1 if k == 'maoN' else -1; Ms = [np.eye(4)]
        for i in range(5):
            p = [A(*q) for q in J[f'f{i}']]; M = np.eye(4)
            axis = A(0, 1, 0) if i < 4 else n_(np.cross(p[3] - p[0], A(0, 0, -1)))
            for j in range(3):
                R = ax(axis, flex[i][j])
                if j == 0: R = (ax(A(0, 0, 1), spread * sg * (1.5 - i) * .30) if i < 4 else ax(A(1, 0, 0), -sg * thumb[0]) @ ax(A(0, 0, 1), sg * thumb[1])) @ R
                M = M @ about(p[j], R); Ms.append(M)
        return Ms
    def grasp(s, k, H, Dm):
        """Close every joint until its bone touches the drone's body (an ellipsoid as wide and as tall as the tin)."""
        J = s.J[k]; r = A(.188, .188, .118); inv = np.linalg.inv(Dm); sc = s.p['ds']; key = np.round(np.r_[(inv @ H).ravel(), sc], 3).tobytes(); s.memo = getattr(s, 'memo', {})
        if key in s.memo: return s.memo[key]
        if s.fast: return [[0, 0, 0]] * 5                  # the cloth's ticks don't look at fingers
        def dist(q): q = ap(inv, q) / 1.; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6) * sc
        flex = [[-.12, 0., 0.] for _ in range(4)] + [[-.5, 0., 0.]]; th = (.75, .1)
        for i in range(5):
            p = [A(*q) for q in J[f'f{i}']]; rad = J[f'r{i}'] * .92; top = (1.5, 1.6, 1.0)
            for j in range(3):
                best = flex[i][j]
                for a in np.arange(flex[i][j], top[j], .04):
                    flex[i][j] = a; M = s.fingers(k, flex, .1, th)[1 + i * 3 + j]; q = np.linspace(p[j], p[j + 1], 5)[1:]
                    if dist(ap(H @ M, q)).min() < rad: break
                    best = a
                flex[i][j] = best
        s.memo[key] = flex; return flex

    # ---------------------------------------------------------------- the skeleton
    def body(s, t):
        p = s.p; y, l = D(K(t, p['yaw'])), D(K(t, p['lean'])); T0 = about(PEL, Rz(y) @ Ry(-l * .45), K(t, p['pelvis']))
        T1 = T0 @ about((.055, 0, .85), Ry(-l * .27)); return y, T0, T1, T1 @ about((.02, 0, 1.03), Ry(-l * .28))
    def drone(s, t):
        """The whole drone's move from its place in the still, and its own frame (belly, lens along x) in the world."""
        p = s.p; fl = float(ss(t, p['let'], p['let'] + .4)); tilt = Rx(.10 * fl * math.sin(t * 5)) @ Ry(.12 * fl * math.sin(t * 4 + 1))
        M = about(p['C0'], tilt @ Rz(D(K(t, p['dyaw']))), K(t, p['drone'])); own = M @ m4(Rz(p['dyaw0']) * p['ds'], p['C0']); return M, own
    def handpose(s, side, t, y, T1, T2):
        """Palm centre, palm frame, finger flexions, spread, thumb."""
        h = HAND[side]; sg = 1 if side == 'N' else -1; p = s.p; F, L = fwd(y), left(y); sh = ap(T2, ARM[side][0]); k = s.mao[side]
        rest = [[.35, .45, .3]] * 4 + [[.1, .2, .2]]; loose = (rest, .1, (.5, .1))
        def hold(tt=None):
            Dm, own = s.drone(t if tt is None else tt); q = own[:3, 1] / p['ds']; q = q if q @ (L * sg) > 0 else -q; Fh = np.cross(UP, q); Fh = Fh if Fh @ F > 0 else -Fh; ph = D(K(t, p['phi']))
            f = Fh * math.cos(ph) + UP * math.sin(ph); c = own[:3, 3]; el = -.16; nrm = n_(q * math.cos(el) + UP * math.sin(el)); pc = c + nrm * (.186 * p['ds'] + .026); R = hf(f, -nrm); H = m4(R, pc - R @ A(-.004, 0, 0)); return H, s.grasp(k, H, own), .1, (.75, .1)
        def near():                                       # open hands on their way in, round the body
            H, fl, sp, th = hold(p['grab']); H = H.copy(); q = n_(H[:3, 3] - s.drone(p['grab'])[1][:3, 3]); H[:3, 3] += q * .07 + UP * .03; return H, [[a * .35 - .05 for a in f] for f in fl], .3, (.4, .5)
        def free(a, b, u): return m4(hf(A(0, 0, -1.) + F * .35, -L * sg), sh + F * a + L * sg * b + UP * u), *loose
        def up():
            u0 = t - p['let']; e = K(u0, [(0, 0), (.36, .45), (1.1, 1), (1.8, 1.12)]); wv = float(ss(u0, .3, .7)) * math.sin((u0 - .2) * 8.5 + (0 if sg > 0 else 1)); f = UP + L * sg * (.10 + .34 * e + .10 * wv) + F * .06
            return m4(hf(f, -L * sg * .45 + F * .9), sh + F * (.17 + .02 * e) + L * sg * (.13 + .15 * e + .03 * wv) + UP * (.70 - .12 * e)), [[-.10, .02, .04], [-.14, .02, .02], [-.12, .04, .04], [-.06, .06, .06], [-.35, -.1, -.05]], 1.0, (.1, .75)
        g0, l0, l1 = p['grab'], *p['free1']; far = (p['let'] + .30, 99, up); last = p['let']
        if side == 'N':
            pk = ap(T1, A(.045, -.246, .862)); pocket = lambda: (m4(hf(-UP - F * .15, -L), pk + L * .10 + UP * .06 + F * .02), [[.5, .7, .4]] * 4 + [[.3, .4, .3]], 0., (.7, 0.))
            still = lambda: (about(h['p'], np.eye(3)) @ m4(hf(h['f'], h['n']), h['p']), *pocket()[1:])
            seq = [(-1, .5, still), (.80, 1.12, pocket), (*p['free0'], lambda: free(.10, .16, -.62)), (l0, l1, lambda: free(.26, .14, -.55)), (g0 - .12, g0 - .1, near), (g0, last, hold), far]
        else:
            M = m4(np.eye(3), K(t, LAP)); flat = lambda: (M @ m4(hf(h['f'], h['n']), h['p']), [[.25, .3, .2]] * 4 + [[.0, .1, .1]], .1, (.4, .3))
            seq = [(-1, 1.05, flat), (l0 - .05, l1 - .02, lambda: free(.16, .14, -.6)), (g0 - .12, g0 - .1, near), (g0, last, hold), far]
        for i, (a, b, fn) in enumerate(seq):
            if t <= b or i == len(seq) - 1:
                if t >= a: return fn()
                u = float(ss(t, seq[i - 1][1], a)); (H0, f0, s0, h0), (H1, f1, s1, h1) = seq[i - 1][2](), fn(); u2 = float(ss(u, .35, 1)) if fn is far[2] or fn is near else u
                if fn is up: u2 = min(u * 1.6, 1)
                H = m4(slerp(H0[:3, :3], H1[:3, :3], u), H0[:3, 3] + (H1[:3, 3] - H0[:3, 3]) * u); return H, (np.array(f0) * (1 - u2) + np.array(f1) * u2).tolist(), s0 + (s1 - s0) * u2, tuple(np.array(h0) * (1 - u2) + np.array(h1) * u2)
    def swing(s, t): return s.SW[min(int(round(max(t, 0) * 240)), len(s.SW) - 1)]
    def frames(s, t):
        """Every bone at t."""
        p = s.p; B = {}; y, T0, T1, T2 = s.body(t); B.update(y=y, T0=T0, T1=T1, T2=T2); L = left(y)
        for k, ft, toe in (('N', 'footN', 'toeN'), ('F', 'footF', 'toeF')):
            x = K(t, p[ft]); an = x[:3]; h0, k0, a0 = LEG[k]; hp = ap(T0, h0); w = float(ss(t, .6, 1.4)); pole = Rz(y) @ (k0 - (h0 + a0) / 2) + L * (.10 if k == 'N' else -.10) * w
            kn, st = ik(hp, an, np.linalg.norm(k0 - h0), np.linalg.norm(a0 - k0), pole, K(t, p['legs'])); B['leg' + k] = bones(LEG[k], hp, kn, an, st); B['kn' + k] = (hp, kn, an); B['boot' + k] = about(a0, Rz(D(x[3])) @ Ry(D(K(t, p[toe]))), an)
        for k in 'NF':
            sg = 1 if k == 'N' else -1; H, fl, sp, th = s.handpose(k, t, y, T1, T2); h = HAND[k]; s0, e0, w0 = ARM[k]; old = H @ np.linalg.inv(m4(hf(h['f'], h['n']), h['p']))
            swap = t > (.90 if k == 'N' else .5); wr = ap(H, A(-.088, 0, 0)) if swap else ap(old, w0)
            if k == 'N' and .5 < t: u = float(ss(t, .72, .9)); wr = ap(old, w0) * (1 - u) + ap(H, A(-.088, 0, 0)) * u
            if k == 'F' and .5 < t: u = float(ss(t, .5, .8)); wr = ap(old, w0) * (1 - u) + ap(H, A(-.088, 0, 0)) * u
            sh = ap(T2, s0); rest = Rz(y) @ (e0 - (s0 + w0) / 2); w = float(ss(t, .5, .8)); hi = float(ss(t, p['lift'] - .2, p['lift'] + .2)); wing = float(ss(t, .55, .8) * (1 - ss(t, 1.0, 1.25))) if k == 'N' else 0.
            pole = n_(rest) * (1 - w) + L * sg * 1.2 * w * (1 - w) + w * ((1 - hi) * (L * sg * .8 - UP * (.3 - 1.1 * wing) - fwd(y) * (.7 + .5 * wing)) + hi * (L * sg * 1. + fwd(y) * .25 - UP * .2))
            el, st = ik(sh, wr, np.linalg.norm(e0 - s0), np.linalg.norm(w0 - e0), pole, 1.); B['arm' + k] = bones(ARM[k], sh, el, wr, st); B['el' + k] = (sh, el, wr); B['st' + k] = st; B['H' + k] = H; B['old' + k] = old; B['swap' + k] = swap; B['fing' + k] = (fl, sp, th)
        hang = float(ss(t, .78, 1.3)); yw = Rz(y); root = ap(T0, TAIL[0]); Ts = []
        for i, (g, gain) in enumerate(((13, .7), (4, 1.1), (2, 1.4))):
            dl = hang * (D(g) - TA0[i]) + hang * s.swing(t) * gain; M = about(TAIL[i], yw @ Ry(-dl), root); Ts.append(M); root = ap(M, TAIL[i + 1])
        B['tails'] = Ts; return B

    def weights(s):
        V0 = s.V0
        for _, a, b, _ in s.g.parts['legs']:
            v = V0[a:b]; out = [np.zeros(b - a)]
            for k, sg in (('N', -1), ('F', 1)):
                h0, k0, a0 = LEG[k]; sd = ss(v[:, 1] * sg, -.02, .02); r = ss((v - h0) @ n_(k0 - h0), -.06, .10); u = ss((v - k0) @ n_(n_(k0 - h0) + n_(a0 - k0)), -.08, .08); out[0] = out[0] + sd * (1 - r); out += [sd * r * (1 - u), sd * r * u]
            s.W[a] = out
    @staticmethod
    def slim(v, W, k):
        """Under the coat the thighs are a little thinner once he stands, so they never show through it."""
        for i, sd in ((1, 'N'), (3, 'F')):
            h0, k0, _ = LEG[sd]; u = np.clip((v - h0) @ (k0 - h0) / ((k0 - h0) @ (k0 - h0)), -.2, 1); o = h0 + u[:, None] * (k0 - h0); m = (W[i] + W[0] * (v[:, 1] * (-1 if sd == 'N' else 1) > 0)) * (1 - ss(u, .55, .95)); v = v + (o - v) * (.24 * k * m)[:, None]
        return v
    @staticmethod
    def coat_weights(v):
        """Torso (3), tails (3), near arm (3), far arm (3)."""
        t_ = np.minimum(segd(v, [(.05, -.05, .55), (.055, -.06, .84), (0, -.09, 1.06), (-.05, -.10, 1.19)]), segd(v, [(.05, .05, .55), (.055, .06, .84), (0, .09, 1.06), (-.05, .10, 1.19)])) / .165
        tl = np.minimum(segd(v, [(.18, -.08, .63), (.24, -.09, .56), (.31, -.1, .30), (.36, -.1, .15)]), segd(v, [(.18, .08, .64), (.24, .09, .58), (.33, .08, .38), (.39, .08, .22)])) / .11
        ar = [segd(v, [ARM[k][0], (-.13, -.30, .99) if k == 'N' else (-.03, .36, 1.0), ARM[k][1], ARM[k][2]]) / .088 for k in 'NF']
        q = np.stack([np.maximum(x, .25) ** -7. for x in (t_, tl, *ar)]); q /= q.sum(0); z = v[:, 2]; w1, w2 = ss(z, .74, .95), ss(z, .93, 1.13); out = [q[0] * (1 - w1), q[0] * w1 * (1 - w2), q[0] * w1 * w2]
        j = [ss((v - TAIL[i]) @ n_(n_(TAIL[i] - TAIL[i - 1]) + n_(TAIL[i + 1] - TAIL[i])), -.06, .06) for i in (1, 2)]; out += [q[1] * (1 - j[0]), q[1] * j[0] * (1 - j[1]), q[1] * j[0] * j[1]]
        for k, x in zip('NF', q[2:]):
            s0, e0, w0 = ARM[k]; u = ss((v - e0) @ n_(n_(e0 - s0) + n_(w0 - e0)), -.06, .06); r = ss((v - s0) @ n_(e0 - s0), -.08, .08); out += [x * (1 - r), x * r * (1 - u), x * r * u]
        return np.array(out)
    def coat_bones(s, B): return [B['T0'], B['T1'], B['T2'], *B['tails'], B['T2'], *B['armN'], B['T2'], *B['armF']]

    # ---------------------------------------------------------------- everything but the coat
    def pose(s, t, coat=None):
        """{(first vertex, last): positions}. coat: pano.Pano, already stepped to t."""
        V0, parts, p = s.V0, s.g.parts, s.p; B = s.frames(t); y, T0, T1, T2 = B['y'], B['T0'], B['T1'], B['T2']; out = {}; w_ = max(t - .5, 0)
        put = lambda part, f: [out.__setitem__((a, b), f(V0[a:b])) for _, a, b, _ in parts.get(part, [])]
        gone = lambda v: v * 0 + A(0, 0, -400.)
        for _, a, b, _ in parts['legs']: out[(a, b)] = mix(s.slim(V0[a:b], s.W[a], float(ss(t, .8, 1.2))), [T0, *B['legN'], *B['legF']], s.W[a])
        for k in 'NF':
            put('boot' + k, lambda v: ap(B['boot' + k], v)); put('fore' + k, lambda v: ap(B['arm' + k][1], v)); m = s.mao[k]
            if B['swap' + k]:
                put('hand' + k, gone); Ms = s.fingers(m, *[B['fing' + k][0], B['fing' + k][1], B['fing' + k][2]]); put(m, lambda v: ap(B['H' + k], mix(v, Ms, s.HW[m])))
            else: put('hand' + k, lambda v: ap(B['old' + k], v)); put(m, gone)
        if coat is not None: out.update(coat.fine(t))
        NP = A(-.11, 0, 1.25); hd = lambda t: (lambda y, a, b, c: about(NP, Rz(y) @ Ry(D(K(t, p['look']))), ap(c, NP)))(*s.body(t)); Th = hd(t); put('head', lambda v: mix(v, [T2, Th], (lambda q: [1 - q, q])(ss(v[:, 2], 1.20, 1.31))))
        def hair(v):
            d = np.clip(np.linalg.norm(v - A(-.135, -.02, 1.53), axis=1) - .15, 0, .3) / .2; r = ap(Th, v); lag = ap(hd(max(t - .10, 0)), v) - r; ph = v[:, 2] * 16 + v[:, 1] * 9; wv = 2 * math.pi * 1.6 * w_
            return r + lag * (d[:, None] * A(.40, .40, .16)) + np.stack([.012 * (np.sin(ph - wv) - np.sin(ph)), .010 * (np.sin(ph * .7 - wv) - np.sin(ph * .7)), .020 * (np.sin(ph + 1 - wv) - np.sin(ph + 1))], 1) * d[:, None]
        put('hair', hair); put('loops', lambda v: ap(T2, v)); o_ = A(-.01, -.03, 1.29)
        for k, (Lg, ph) in enumerate(((.78, 0), (.58, .35))):
            def cloth(v):
                u = np.clip((v[:, 0] + .01) / Lg, 0, 1.1); w = 2 * math.pi * 1.05 * w_; q = np.zeros_like(v); ts = np.linspace(0, 1.1, 12); AN = np.array([ap(s.body(max(t - .16 * x, 0))[3], o_) for x in ts]) - o_
                for c_ in range(3): q[:, c_] = np.interp(u, ts, AN[:, c_])
                q[:, 2] += .085 * u ** .6 * (np.sin(5.2 * u + ph - w) - np.sin(5.2 * u + ph)); q[:, 1] += .07 * u * (np.sin(4 * u + ph - .8 * w) - np.sin(4 * u + ph)); return v + q
            put('tail%d' % k, cloth)
        aw = float(ss(t, .86, 1.12)); held = ap(B['oldN'], AP0); inp = ap(T1, A(.045, -.10, .70)); c = held + (inp - held) * aw; put('apple', lambda v: (v - AP0) @ B['oldN'][:3, :3].T * (1 - .45 * aw) + c)
        put('laptop', lambda v: v + K(t, LAP)); Dm, own = s.drone(t); put('drone', lambda v: ap(Dm, v)); sp = 0 if t < p['let'] - .36 else -round((t - .5) * 12) * 1.9 + s.spin0; ca = np.linspace(0, 2 * math.pi, 40, endpoint=False); disc = []
        for i in range(4):
            a_ = p['dyaw0'] + math.pi / 4 + i * math.pi / 2; q = p['C0'] + A(math.cos(a_), math.sin(a_), 0) * .47 * p['ds']; put('blade%d' % i, lambda v: ap(Dm @ about(q, Rz(sp * (1 if i % 2 else -1))), v)); disc.append(ap(Dm, q + A(0, 0, .15 * p['ds']) + np.stack([np.cos(ca), np.sin(ca), 0 * ca], 1) * .205 * p['ds']))
        x = K(t, p['rhead']); r0 = p['rhead'][0][1]; R0, R = Eu(r0[3:]), Eu(x[3:]); M = s.X @ about(r0[:3], R @ R0.T, x[:3]) @ s.Xi; put('rhead', lambda v: ap(M, v))
        def path(hd_, R): return spline([(.0, 0, .73), (.02, 0, min(.90, hd_[2] - .2)), (.14, 0, min(1.04, hd_[2] - .10)), tuple(A(*hd_[:3]) + R @ R0.T @ A(-.10, 0, -.02))])
        P0, P1 = path(r0, R0), path(x, R); tg = lambda P, i: n_(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); Ms_ = [s.X @ about(P0[i], between(tg(P0, i), tg(P1, i)), P1[i]) @ s.Xi for i in range(len(P0))]
        for part in parts:
            if part.startswith('ring'): put(part, lambda v: ap(Ms_[int(part[4:])], v))
        def neck(v): i = np.linalg.norm(ap(s.Xi, v)[:, None] - P0[None], axis=2).argmin(1); return np.stack([ap(Ms_[j], q) for j, q in zip(i, v)])
        put('neck', neck); return out, dict(stretch=(B['stN'], B['stF']), disc=np.array(disc), B=B)
