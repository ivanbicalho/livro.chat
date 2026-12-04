# Draws the Gênesis 8 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(8)
W,H=1080,1920

def ridge(y0,amp,rough,x0=-40,x1=1120,step=12,peaks=()):
    pts=[]
    for x in range(x0,x1+step,step):
        y=y0
        for px,ph,pw in peaks:
            y-=ph*math.exp(-((x-px)/pw)**2)
        y+=random.uniform(-rough,rough)+amp*math.sin(x/97)
        pts.append((x,y))
    return pts

def poly(pts,bottom=1960):
    return "M"+" L".join(f"{x:.0f} {y:.0f}" for x,y in pts)+f" L{pts[-1][0]} {bottom} L{pts[0][0]} {bottom} Z"

far=ridge(1230,6,3,peaks=((300,260,170),(760,180,140),(980,120,120)))
mid=ridge(1330,8,4,peaks=((140,150,160),(620,110,180),(1000,170,130)))
near=ridge(1470,10,5,peaks=((520,190,260),(-40,140,160),(1120,120,160)))

def ridge_y(pts,x):
    return min(pts,key=lambda p:abs(p[0]-x))[1]

def ark(x,y,L,hgt,rot):
    s=f'<g transform="rotate({rot} {x+L/2} {y})">'
    s+=f'<path d="M{x} {y} L{x+L} {y} L{x+L+4} {y-hgt} L{x-4} {y-hgt} Z" fill="#3a3028"/>'
    s+=f'<path d="M{x-2} {y-hgt} L{x+L*0.08:.0f} {y-hgt*1.6:.0f} L{x+L*0.92:.0f} {y-hgt*1.6:.0f} L{x+L+2} {y-hgt} Z" fill="#54473a"/>'
    s+=f'<rect x="{x+L*0.1:.0f}" y="{y-hgt*1.45:.0f}" width="{L*0.8:.0f}" height="{hgt*0.14:.0f}" fill="#221c16"/></g>'
    return s

def olive_branch(x,y,L,ang):
    a=math.radians(ang)
    ex=x+math.cos(a)*L; ey=y+math.sin(a)*L
    s=f'<path d="M{x} {y} Q{(x+ex)/2+30:.0f} {(y+ey)/2-20:.0f} {ex:.0f} {ey:.0f}" stroke="#5a4a38" stroke-width="7" fill="none" stroke-linecap="round"/>'
    for i in range(2,30):
        t=i/30; px=x+(ex-x)*t+30*4*t*(1-t); py=y+(ey-y)*t-20*4*t*(1-t)
        for sd in (1,-1):
            la=a+sd*random.uniform(0.6,1.0)
            ll=random.uniform(80,120)*(1-t*0.4)
            lx=px+math.cos(la)*ll; ly=py+math.sin(la)*ll
            mx=(px+lx)/2; my=(py+ly)/2; nx=-(ly-py)/ll*14; ny=(lx-px)/ll*14
            col=random.choice(["#6e7a5a","#7c8866","#8a9474","#a4ac90"])
            s+=f'<path d="M{px:.0f} {py:.0f} Q{mx+nx:.0f} {my+ny:.0f} {lx:.0f} {ly:.0f} Q{mx-nx:.0f} {my-ny:.0f} {px:.0f} {py:.0f} Z" fill="{col}"/>'
    for _ in range(5):
        t=random.uniform(0.3,0.9); px=x+(ex-x)*t; py=y+(ey-y)*t
        s+=f'<ellipse cx="{px+random.uniform(-14,14):.0f}" cy="{py+random.uniform(6,20):.0f}" rx="7" ry="10" fill="#5e6a48"/>'
    return s

def dove(x,y,sz):
    return (f'<g transform="translate({x} {y}) scale({sz})" fill="#f2efe6" opacity="0.85">'
            '<path d="M-30 0 C-18 -18 -6 -22 0 -4 C6 -22 18 -18 30 0 C18 -8 8 -6 0 2 C-8 -6 -18 -8 -30 0 Z"/>'
            '<ellipse cx="0" cy="0" rx="5" ry="3"/></g>')

ax=430; ay=max(ridge_y(near,ax+20),ridge_y(near,ax+160))+8
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9fb2bc"/><stop offset="0.3" stop-color="#c4d0d2"/>
    <stop offset="0.55" stop-color="#e4e4d8"/><stop offset="0.66" stop-color="#ece4cc"/>
  </linearGradient>
  <radialGradient id="light" cx="700" cy="80" r="800" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fffbee" stop-opacity="0.95"/><stop offset="0.4" stop-color="#fff6e0" stop-opacity="0.35"/><stop offset="1" stop-color="#fff6e0" stop-opacity="0"/>
  </radialGradient>
  <filter id="clouds" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.009" numOctaves="4" seed="51"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.56  0 0 0 0 0.6  2 0 0 0 -0.85"/>
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <linearGradient id="cloudG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="0.22" stop-color="#fff"/><stop offset="0.42" stop-color="#000"/>
  </linearGradient>
  <mask id="cm"><rect width="{W}" height="{H}" fill="url(#cloudG)"/></mask>
  <linearGradient id="water" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#dfe4e0"/><stop offset="1" stop-color="#9eaeb0"/>
  </linearGradient>
  <linearGradient id="farG" x1="0" x2="0" gradientUnits="userSpaceOnUse" y1="960" y2="1260">
    <stop offset="0" stop-color="#e6eaea"/><stop offset="0.3" stop-color="#b8c2c8"/><stop offset="1" stop-color="#a0acb4"/>
  </linearGradient>
  <filter id="rock" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="4" seed="19" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.25  0 0 0 0 0.27  0 0 0 0 0.25  2 0 0 0 -0.85" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="33"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.95  0 0 0 0 0.93  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.5" stop-color="#000"/><stop offset="0.62" stop-color="#fff"/><stop offset="0.68" stop-color="#fff"/><stop offset="0.76" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="b6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.2"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#light)"/>
<g mask="url(#cm)" opacity="0.7"><rect width="{W}" height="{H}" filter="url(#clouds)"/></g>
{dove(620,560,0.9)}
<!-- far peaks with snow caps -->
<path d="{poly(far)}" fill="url(#farG)" filter="url(#b6)"/>

<!-- receding water in the valleys -->
<rect x="-40" y="1250" width="1160" height="140" fill="url(#water)" opacity="0.9"/>
<path d="{poly(mid)}" fill="#8a968e"/>
<path d="{poly(mid)}" fill="#000" filter="url(#rock)" opacity="0.4"/>
<g mask="url(#mm)" opacity="0.5"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<rect x="-40" y="1440" width="1160" height="80" fill="url(#water)" opacity="0.8"/>
<path d="{poly(near)}" fill="#6e7866"/>
<path d="{poly(near)}" fill="#000" filter="url(#rock)" opacity="0.45"/>
<!-- the ark resting on the near slope -->
<g filter="url(#b1)">{ark(ax,ay,180,26,-3)}</g>
<!-- olive branch from the lower left edge -->
<g filter="url(#b1)">{olive_branch(-40,1880,560,-32)}</g>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
