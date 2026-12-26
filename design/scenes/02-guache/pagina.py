# The page's own bits: the brush stroke symbol in index.html and the crops used in the menu.
# Run from design/directions/02-guache (Python with pillow): python ../../scenes/02-guache/pagina.py
import random,re
random.seed(11); out=[]
var={'d':'var(--primary-deep)','m':'var(--primary)','l':'var(--primary-lit)'}
g={'d':[], 'm':[], 'l':[]}
N=30
for k in range(N):
    y=6+88*k/(N-1); edge=abs(k/(N-1)-.5)*2
    a=random.uniform(0,26)+edge**3*30; b=1000-random.uniform(0,95)-edge**2*60
    c=[random.uniform(-2.2,2.2) for _ in range(3)]
    g['m'].append(f"M{a:.0f} {y+c[0]:.1f}Q{b*.3:.0f} {y-3+c[1]:.1f} {b*.62:.0f} {y+c[1]:.1f}T{b:.0f} {y+c[2]:.1f}")
for col,n in(('d',13),('l',11)):
    for _ in range(n):
        y=random.uniform(9,91); a=random.uniform(10,650); b=min(930,a+random.uniform(140,460)); 
        g[col].append(f"M{a:.0f} {y:.1f}Q{(a+b)/2:.0f} {y+random.uniform(-3,2):.1f} {b:.0f} {y+random.uniform(-1.5,1.5):.1f}")
s=''.join(f'<path d="{"".join(g[c])}" fill="none" stroke="{var[c]}" stroke-width="{w}" stroke-linecap="butt"/>' for c,w in(('m',4.3),('d',1.7),('l',1.5)))
p='index.html';t=open(p).read()
t=re.sub(r'(<symbol id="pincelada"[^>]*>).*?(</symbol>)',lambda m:m[1]+s+m[2],t,flags=re.S);open(p,'w').write(t)
from PIL import Image
im=Image.open('scene/desktop-espaco.webp').convert('RGB')
for n,x,y,h in(('jarvis',48.7,28.6,17),('alvaras',82.6,29.0,15.7),('lab',17.3,33.0,13.4)):
    f=19.2; im.crop([round(v*f) for v in(x-h,y-h,x+h,y+h)]).resize((420,420),Image.LANCZOS).save(f'scene/mundo-{n}.webp',quality=82)
m=Image.open('scene/desktop-montanha.webp').convert('RGB')
m.crop((730,490,1210,910)).save('scene/robo.webp',quality=82)
