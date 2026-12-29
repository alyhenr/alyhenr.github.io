"""Joins the three sets into the film: junta.py <size> <set1> <set2> <set3> <out>. Where two sets overlap they show the same thing, and one dissolves into the other."""
import os, sys, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from roteiro import N1, N2, N3, OV, OV3
size, a, b, c, out = sys.argv[1:6]; os.makedirs(out, exist_ok=True); n1 = N1[size]
def f(d, i): return (d, i)
seq = [(f(a, i), None, 0) for i in range(n1 - OV)] + [(f(a, n1 - OV + k), f(b, k), (k + 1) / (OV + 1)) for k in range(OV)]
seq += [(f(b, i), None, 0) for i in range(OV, N2 - OV3)] + [(f(b, N2 - OV3 + k), f(c, k), (k + 1) / (OV3 + 1)) for k in range(OV3)] + [(f(c, i), None, 0) for i in range(OV3, N3)]
def rd(q): return cv2.imread(f'{q[0]}/{q[1]:03d}.png').astype(np.float32)
def go(n):
    x, y, w = seq[n]; im = rd(x)
    if y: im = im * (1 - w) + rd(y) * w
    cv2.imwrite(f'{out}/{n:03d}.png', np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
with ThreadPoolExecutor(5) as ex: list(ex.map(go, range(len(seq))))
print(size, len(seq), 'cloud join', n1 - OV, 'held climb', n1 - OV + 15, 'sky join', n1 - OV + N2 - OV3)
