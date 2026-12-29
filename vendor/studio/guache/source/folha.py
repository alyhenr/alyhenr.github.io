"""Flat-colour animatic. python folha.py <geo.npz> <exr dir> <out.jpg|out.mp4> [drawings a,b | a-b] [columns] [crop x0,y0,x1,y1 of 1]"""
import sys, os, re, glob, subprocess, numpy as np, cv2, OpenEXR
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); SRC = H + '/../../direction-guache/02-guache'; sys.path.insert(0, SRC)
from paleta import DIA; from acentos import hexa
MATS = re.sub(r"['\n ]", '', open(SRC + '/formas.py').read().split('MATS = [')[1].split(']')[0]).split(','); lut = np.array([[hexa(c) for c in DIA[m].split()] for m in MATS]); geo, d, out = sys.argv[1:4]
mat = np.r_[0, np.load(geo)['mat']]; obj = np.r_[0, np.load(geo)['obj']]; crop = [float(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else (0, 0, 1, 1)
def ch(p): return {k.split('.', 1)[1]: c.pixels.astype(np.float32) for q in OpenEXR.File(p, separate_channels=True).parts for k, c in q.channels.items()}
def frame(n):
    L, Q = ch(f'{d}/l{n:03d}.exr'), ch(f'{d}/d{n:03d}.exr'); k = [x for x in Q if x.startswith('fid')][0]; f = Q[k].round().astype(int); m = mat[f]; r = cv2.GaussianBlur(L['Combined.R'], (0, 0), .8); gg = L['Combined.G']; t = np.ones(m.shape, int); t[gg < .4] = 0; t[r > .17] = 2; t[r > .4] = 3; t[r > .9] = 4
    im = lut[m, t]; im[f == 0] = hexa('#ACCD9B'); o = obj[f] * 60 + m; e = (np.roll(o, 1, 0) != o) | (np.roll(o, 1, 1) != o); im = np.where(e[..., None], im * .55, im); h, w = m.shape; x0, y0, x1, y1 = crop; im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    im = (im[..., ::-1] * 255).astype(np.uint8).copy(); s = 440 / im.shape[0] if im.shape[1] > im.shape[0] else 720 / im.shape[0]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); im = im[:im.shape[0] // 2 * 2, :im.shape[1] // 2 * 2].copy(); cv2.putText(im, str(n), (6, 24), 0, .7, (0, 0, 0), 2); return im
a = sys.argv[4] if len(sys.argv) > 4 else ''; ns = [int(x) for x in a.split(',')] if ',' in a else list(range(int(a.split('-')[0]), int(a.split('-')[1]) + 1)) if '-' in a else sorted(int(os.path.basename(x)[1:4]) for x in glob.glob(f'{d}/d*.exr'))
with ThreadPoolExecutor(6) as p: F = list(p.map(frame, ns))
if out.endswith('jpg'): c = int(sys.argv[5]) if len(sys.argv) > 5 else 6; F += [np.zeros_like(F[0])] * (-len(F) % c); cv2.imwrite(out, np.vstack([np.hstack(F[i:i + c]) for i in range(0, len(F), c)]), [1, 82])
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{F[0].shape[1]}x{F[0].shape[0]}', '-r', '12', '-i', '-', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE); [p.stdin.write(x.tobytes()) for x in F]; p.stdin.close(); p.wait()
