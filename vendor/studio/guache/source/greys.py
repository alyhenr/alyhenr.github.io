"""each drawing's 8 x 8 greys, for the checks: greys.py <drawings> <out.json>"""
import sys, glob, json, cv2, numpy as np
o = []
for f in sorted(glob.glob(sys.argv[1] + '/*.png')):
    im = cv2.resize(cv2.imread(f), (64, 64), interpolation=cv2.INTER_AREA).astype(float) @ [.0722, .7152, .2126]
    o.append([round(x, 1) for x in im.reshape(8, 8, 8, 8).mean((1, 3)).ravel()])
json.dump(o, open(sys.argv[2], 'w'))
