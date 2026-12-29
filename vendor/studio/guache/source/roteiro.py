"""The clock: how many drawings each part has, where the bank of cloud is, and the camera of the first set."""
from base import *
LET = {'phone': 3.24, 'desktop': 3.62}
# set 1: the still, then 12 drawings a second. Set 2 opens inside the cloud; OV drawings are painted in both.
N1 = {'phone': 57, 'desktop': 61}; OV = 4; EMERGE = 15; RISE = 24; OV3 = 4; N3 = 50; HOLD = EMERGE
S1 = {k: [0.] + [round(.5 + i / 12, 4) for i in range(1, n)] for k, n in N1.items()}
COVER = {k: n - OV for k, n in N1.items()}                               # the drawing of set 1 that is set 2's first
N2 = EMERGE + 1 + RISE; GAP = 2.2                                         # set 2: out of the cloud, the held still, then up into the dark; set 3 ends on its still
def OFF(size, act, f):
    """The bank's height in the frame: comes down from above, slows while it fills the frame, leaves below."""
    q = f if act == 1 else COVER[size] + f; u = q - (COVER[size] + (OV - 1) / 2); z = 9.6 if size == 'phone' else 8.4
    a = abs(u); return float(-np.sign(u) * (min(a, 2.5) * .26 + max(a - 2.5, 0) ** 1.18 * (.74 if u < 0 else .60))) if (u > -18 and u < 13) else float(-np.sign(u) * 40)
def cam1(size, C0, lens, t):
    """It climbs after the drone, a beat late, and draws back a little: he and the workshop slide down out of the frame."""
    from figura import P as F
    z0, w, back = (3.55, .30, 1.6) if size == 'phone' else (2.42, .28, 2.0); zd = np.mean([K(t - q, F[size]['drone'])[2] for q in (0, .06, .12, .18)]); r = w * math.log1p(math.exp((zd - z0) / w)) if zd > z0 - 2 else 0.; r = max(r - .012, 0); s = 1 - math.exp(-r / 1.6)
    return m4(np.eye(3), A(0, -back * s, r)) @ C0 @ m4(Rx(D(3.5) * s)), lens

NEAR = .42; GO = 13                                                       # set 1's bank is drawn this much closer (the same picture), so it passes in front of him; GO drawings before it covers, the drone leaves for the camera
def cloud_drone(size, q, a, b):
    """The drone in front of the cloud, the whole way through it: from where set 1 has it (a, at q 0) to the held climb (b), for both sets."""
    n = GO + EMERGE; mid = (.60, .30) if size == 'phone' else (.40, .30); u = q / n; e = float(ss(u, 0, 1)); w = math.sin(math.pi * u) ** 2
    xy = K(q, [(0, a['xy']), (n * .52, mid), (n, b['xy'])]); sz = math.exp(math.log(a['size']) * (1 - e) + math.log(b['size']) * e - .22 * w)
    return dict(xy=xy, size=sz, R=Rz(.14 * w * math.sin(q * .5)) @ Rx(.16 * w * math.sin(q * .37 + 1)) @ slerp(a['R'], b['R'], float(ss(u, .1, .95))), s=0)
def shared_drone(size, g, geo2, geo3):
    """The drone after the held climb, g drawings later, as seen by the camera (both sets draw it from this): x, y as parts of the frame, its size, its turn."""
    a, b = still_drone(geo2, size, 2), still_drone(geo3, size, 3); T = RISE + N3 - OV3; path = VOO[size][3]; end = 17; t0 = T - end
    P = spline([(x, y) for x, y, _ in path], 12); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P * A(*((1, 1862 / 860) if size == 'phone' else (1, .625))), axis=0).T))]; at = lambda s: A(np.interp(s * L[-1], L, P[:, 0]), np.interp(s * L[-1], L, P[:, 1])); s_ = float(1 - (1 - np.clip((g - t0) / end, 0, 1)) ** 1.9)
    way = [(0, a['xy']), (7, a['xy'] + A(.02, -.03)), (16, (.50, .40)), (26, (.40, .60) if size == 'phone' else (.56, .62)), (36, (.30, .80) if size == 'phone' else (.40, .74)), (t0 - 5, (.43, .665) if size == 'phone' else (-.06, .52)), (t0, at(0) + A(0, -.044) if size == 'phone' else (-.10, .20))]
    xy = K(g, way) if g <= t0 else at(s_) + (b['xy'] - at(1)) * s_ ** 3 + A(0, -.044 if size == 'phone' else -.055) * (1 - float(ss(s_, .12, .52))); sz = math.exp(K(g, [(0, math.log(a['size'])), (10, math.log(a['size'] * .93)), (30, math.log(b['size'] * 1.75)), (t0, math.log(b['size'] * .85)), (T, math.log(b['size']))]))
    u = float(ss(g, 4, T - 3)); R = slerp(a['R'], b['R'], u); w = 1 - float(ss(g, T - 6, T)); w *= float(ss(g, 0, 6)); R = Rz(.16 * w * math.sin(g * .45)) @ Rx(.12 * w * math.sin(g * .31)) @ R
    return dict(xy=xy, size=sz, R=R, behind=False, s=s_)
VOO = {'desktop': {2: [(.665, .625, 5), (.61, .665, 12), (.50, .66, 24), (.435, .59, 36), (.455, .46, 46), (.53, .375, 52), (.60, .34, 40)], 3: [(-.02, .30, 8), (.08, .235, 16), (.18, .215, 24), (.27, .235, 28), (.325, .245, 20)]},
       'phone': {2: [(.44, .685, 5), (.34, .70, 12), (.20, .67, 24), (.13, .60, 34), (.20, .50, 42), (.36, .435, 46), (.52, .41, 36)], 3: [(.60, .655, 6), (.74, .635, 14), (.87, .60, 22), (.93, .55, 24), (.875, .505, 14)]}}
def still_drone(geo, size, act):
    """Where the approved still has the drone, read back from its script."""
    C = geo.cam0; asp = geo.info['W'] / geo.info['H']; lens = geo.info['lens']
    if act == 2: at_, k = (A(.50, .47, -2.9), 1.15) if size == 'desktop' else (A(.02, .27, -2.9), .86); Rc = Rx(0) @ Eu((-1.22, .30, 0)) @ Rz(-1.05); pos = at_
    else: d, q = (A(-2.05, -2.2, 1.85), .62) if size == 'desktop' else (A(1.72, -2, .02), .46); k = q * 1.5; Rc = C[:3, :3].T @ Eu((.35, -.32, -.75)); pos = (d - C[:3, 3]) @ C[:3, :3]
    f = lens / 24 / -pos[2]; M0 = m4(C[:3, :3] @ Rc * k, C[:3, :3] @ pos + C[:3, 3]); return dict(xy=A(.5 + pos[0] * f / asp, .5 - pos[1] * f), size=k * f, R=Rc, k=k, M0=M0)
