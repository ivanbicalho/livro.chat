# Draws the Gênesis 5 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(5)
W,H=1080,1920
HZ=1280  # horizon

def cairn(x,y,size,cols,dark):
    # stacked rounded stones, wide base narrowing to the top
    s=""; yy=y; w=size
    while w>size*0.18:
        n=max(1,int(w/(size*0.32)))
        xx=x-w/2
        sh=size*0.2
        for i in range(n):
            sw=w/n*random.uniform(0.9,1.1)
            s+=f'<ellipse cx="{xx+sw/2:.1f}" cy="{yy-sh/2:.1f}" rx="{sw/2:.1f}" ry="{sh/2:.1f}" fill="{random.choice(cols)}" stroke="{dark}" stroke-width="{max(0.6,size*0.02):.1f}"/>'
            xx+=sw
        yy-=sh*0.85; w*=0.72
    return s

# ten cairns, receding along a line toward the horizon (perspective)
vx=600
cairns=[]
for i in range(10):
    t=i/9                       # 0 near, 1 far
    y=1860-(1860-HZ-6)*(1-(1-t)**2.6)
    size=120*(1-t)**1.8+10
    x=900+(vx-900)*(1-(1-t)**1.6)
    cairns.append((y,x,size))
cairns_svg="".join(cairn(x,y,sz,["#9c9284","#8a8072","#a89e8e","#7e7568"],"#5e564c") for y,x,sz in sorted(cairns))

# path alongside them
path_pts=[(1960-(1960-HZ)*(1-(1-t)**2.6), 640+(vx-30-640)*(1-(1-t)**1.6), 90*(1-t)**1.4+2) for t in [i/40 for i in range(41)]]
pl=" ".join(f"{x-w:.0f},{y:.0f}" for y,x,w in path_pts)
pr=" ".join(f"{x+w:.0f},{y:.0f}" for y,x,w in reversed(path_pts))

def stones(n,x0,x1,y0,y1):
    out=""
    for _ in range(n):
        y=random.uniform(y0,y1); x=random.uniform(x0,x1); r=2+(y-HZ)/45*random.uniform(0.6,1.2)
        out+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r*1.4:.1f}" ry="{r:.1f}" fill="#7e7466" opacity="0.35"/>'
    return out

def dry_grass(x,y,h,n,col):
    s=""
    for _ in range(n):
        a=math.radians(random.uniform(-120,-60)); L=random.uniform(h*0.5,h)
        ex=x+math.cos(a)*L; ey=y+math.sin(a)*L
        s+=f'<path d="M{x+random.uniform(-8,8):.0f} {y} Q{(x+ex)/2+random.uniform(-10,10):.0f} {(y+ey)/2:.0f} {ex:.0f} {ey:.0f}" stroke="{col}" stroke-width="{random.uniform(1.6,3):.1f}" fill="none" stroke-linecap="round"/>'
    return s

grass_l="".join(dry_grass(random.uniform(-20,260),1930,random.uniform(120,240),12,random.choice(["#9a8a64","#8a7a58","#a89870"])) for _ in range(16))
grass_r="".join(dry_grass(random.uniform(860,1100),1930,random.uniform(120,260),12,random.choice(["#9a8a64","#8a7a58","#a89870"])) for _ in range(16))

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c9d6dc"/><stop offset="0.3" stop-color="#b6c6cc"/>
    <stop offset="0.55" stop-color="#d8d8c8"/><stop offset="0.67" stop-color="#e6dcc0"/>
  </linearGradient>
  <radialGradient id="light" cx="540" cy="-60" r="760" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fffbea" stop-opacity="0.95"/><stop offset="0.45" stop-color="#fff4d6" stop-opacity="0.35"/><stop offset="1" stop-color="#fff4d6" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#b8b098"/><stop offset="0.3" stop-color="#a39478"/><stop offset="1" stop-color="#7a6a52"/>
  </linearGradient>
  <filter id="dust" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.06" numOctaves="4" seed="15" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.32  0 0 0 0 0.24  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="27"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.95  0 0 0 0 0.92  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.52" stop-color="#000"/><stop offset="0.62" stop-color="#fff"/><stop offset="0.66" stop-color="#fff"/><stop offset="0.72" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="b6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1"/></filter>
  <filter id="b3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#light)"/>
<!-- low bluish mountains far away -->
<path d="M-40 {HZ} L-40 {HZ-60} C80 {HZ-110} 180 {HZ-90} 280 {HZ-70} C380 {HZ-120} 480 {HZ-140} 600 {HZ-90} C720 {HZ-60} 820 {HZ-130} 940 {HZ-110} C1020 {HZ-96} 1080 {HZ-80} 1120 {HZ-70} L1120 {HZ} Z" fill="#9eaab0" filter="url(#b6)" opacity="0.8"/>
<path d="M-40 {HZ} L-40 {HZ-30} C140 {HZ-50} 300 {HZ-40} 460 {HZ-28} C640 {HZ-50} 860 {HZ-56} 1120 {HZ-30} L1120 {HZ} Z" fill="#a9ada0" filter="url(#b3)" opacity="0.8"/>
<!-- plain -->
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="url(#ground)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#dust)" opacity="0.45"/>
<polygon points="{pl} {pr}" fill="#c4b898" opacity="0.35" filter="url(#b3)"/>
{stones(60,-20,1100,HZ+20,1900)}
<g mask="url(#mm)" opacity="0.55"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<g filter="url(#b1)">{cairns_svg}</g>
<g filter="url(#b1)">{grass_l}{grass_r}</g>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
