"""Flat-colour animatic: python folha.py <exr dir> <out.jpg|out.mp4> [frames]"""
import sys, os, re, glob, subprocess, numpy as np, cv2, OpenEXR
sys.path.insert(0, 'work/guache-src/02-guache'); from paleta import DIA; from acentos import hexa
MATS = re.sub(r"['\n ]", '', open('work/guache-src/02-guache/formas.py').read().split('MATS = [')[1].split(']')[0]).split(',')
lut = np.array([[hexa(c) for c in DIA[m].split()] for m in MATS]); d, out = sys.argv[1:3]
g = np.load(f'{d}/geo.npz'); mat = np.r_[0, g['mat']]
def ch(p): return {k.split('.', 1)[1]: c.pixels.astype(np.float32) for q in OpenEXR.File(p, separate_channels=True).parts for k, c in q.channels.items()}
def frame(n):
    L, Q = ch(f'{d}/l{n:03d}.exr'), ch(f'{d}/d{n:03d}.exr'); k = [x for x in Q if x.startswith('fid')][0]; f = Q[k].round().astype(int); m = mat[f]
    r = cv2.GaussianBlur(L['Combined.R'], (0, 0), .8); gg = L['Combined.G']; t = np.ones(m.shape, int); t[gg < .4] = 0; t[r > .17] = 2; t[r > .4] = 3; t[r > .9] = 4
    im = lut[m, t]; im[f == 0] = hexa('#ACCD9B'); im = (im[..., ::-1] * 255).astype(np.uint8); im = cv2.resize(im, (430, 931)); cv2.putText(im, f'{n}  {n/12:.2f}s', (8, 26), 0, .7, (0, 0, 0), 2); return im
ns = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else sorted(int(os.path.basename(x)[1:4]) for x in glob.glob(f'{d}/d*.exr'))
if out.endswith('jpg'):
    F = [frame(n) for n in ns]; c = 6; F += [np.zeros_like(F[0])] * (-len(F) % c); cv2.imwrite(out, np.vstack([np.hstack(F[i:i + c]) for i in range(0, len(F), c)]), [1, 82])
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '430x931', '-r', '12', '-i', '-', '-vf', 'crop=430:930', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE); [p.stdin.write(frame(n).tobytes()) for n in ns]; p.stdin.close(); p.wait()
