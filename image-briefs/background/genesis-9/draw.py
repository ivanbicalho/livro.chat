# Draws the Gênesis 9 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(9)
W,H=1080,1920
HZ=1300

def ridge(y0,rough,peaks,step=12):
    pts=[]
    for x in range(-40,1121,step):
        y=y0-sum(ph*math.exp(-((x-px)/pw)**2) for px,ph,pw in peaks)+random.uniform(-rough,rough)
        pts.append((x,y))
    return "M"+" L".join(f"{x} {y:.0f}" for x,y in pts)+" L1120 1960 L-40 1960 Z"

def vine_row(x0,y0,x1,y1,n,scale):
    s=f'<path d="M{x0} {y0} L{x1} {y1}" stroke="#6a5a44" stroke-width="{1.5*scale:.1f}" opacity="0.7"/>'
    for i in range(n):
        t=i/(n-1); x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        sc=scale*(0.6+0.4*t)
        h=70*sc
        s+=f'<path d="M{x:.0f} {y:.0f} L{x:.0f} {y-h:.0f}" stroke="#7a6a52" stroke-width="{3*sc:.1f}"/>'
        s+=f'<path d="M{x:.0f} {y:.0f} C{x+8*sc:.0f} {y-h*0.4:.0f} {x-10*sc:.0f} {y-h*0.7:.0f} {x+4*sc:.0f} {y-h*0.95:.0f}" stroke="#5a4a36" stroke-width="{2.4*sc:.1f}" fill="none"/>'
        for _ in range(7):
            lx=x+random.uniform(-26,26)*sc; ly=y-h*random.uniform(0.45,1.05)
            r=random.uniform(8,13)*sc
            col=random.choice(["#7d8e5c","#8c9c68","#6e7e50","#9aa874"])
            s+=f'<path d="M{lx:.0f} {ly+r:.0f} C{lx-r*1.3:.0f} {ly:.0f} {lx-r*0.6:.0f} {ly-r:.0f} {lx:.0f} {ly-r*0.6:.0f} C{lx+r*0.6:.0f} {ly-r:.0f} {lx+r*1.3:.0f} {ly:.0f} {lx:.0f} {ly+r:.0f} Z" fill="{col}"/>'
    return s

rows=""
for k in range(6):
    y=1500+k*85
    rows+=vine_row(-40,y,330-k*10,y-60,6,0.8+k*0.22)
    rows+=vine_row(1120,y,760+k*10,y-60,6,0.8+k*0.22)

bands=["#d9a8a8","#e2c4a0","#e4dca8","#b8d0a8","#a8c0d0","#b8acd0"]
arc=""
for i,c in enumerate(bands):
    r=560-i*16
    arc+=f'<circle cx="540" cy="{HZ+80}" r="{r}" fill="none" stroke="{c}" stroke-width="17" opacity="0.4"/>'

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8ea2ae"/><stop offset="0.3" stop-color="#b6c4c8"/>
    <stop offset="0.55" stop-color="#dcdcd0"/><stop offset="0.68" stop-color="#e8e2cc"/>
  </linearGradient>
  <filter id="clouds" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.009" numOctaves="4" seed="61"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.5  0 0 0 0 0.55  2 0 0 0 -0.85"/>
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <linearGradient id="cloudG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="0.22" stop-color="#fff"/><stop offset="0.4" stop-color="#000"/>
  </linearGradient>
  <mask id="cm"><rect width="{W}" height="{H}" fill="url(#cloudG)"/></mask>
  <linearGradient id="arcFade" x1="0" x2="0" gradientUnits="userSpaceOnUse" y1="{HZ-520}" y2="{HZ+60}">
    <stop offset="0" stop-color="#fff" stop-opacity="0.35"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.9"/><stop offset="1" stop-color="#fff" stop-opacity="0.2"/>
  </linearGradient>
  <mask id="am"><rect width="{W}" height="{H}" fill="url(#arcFade)"/></mask>
  <linearGradient id="valley" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#a6b08c"/><stop offset="0.4" stop-color="#8e9a72"/><stop offset="1" stop-color="#6e7656"/>
  </linearGradient>
  <filter id="grass" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.015 0.06" numOctaves="4" seed="21" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.34  0 0 0 0 0.22  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="37"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.95  0 0 0 0 0.92  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.52" stop-color="#000"/><stop offset="0.63" stop-color="#fff"/><stop offset="0.68" stop-color="#fff"/><stop offset="0.74" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="b14" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="b6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g mask="url(#cm)" opacity="0.6"><rect width="{W}" height="{H}" filter="url(#clouds)"/></g>
<!-- soft rainbow rising from the valley -->
<g mask="url(#am)" filter="url(#b14)">{arc}</g>
<!-- mountains -->
<path d="{ridge(HZ-30,3,((240,230,180),(560,140,160),(900,200,170)))}" fill="#a2b0ba" filter="url(#b6)" opacity="0.9"/>
<path d="{ridge(HZ+10,4,((60,90,160),(1040,110,170),(500,40,200)))}" fill="#8e9c94" filter="url(#b2)"/>
<!-- valley -->
<path d="M-40 {HZ+40} C200 {HZ+20} 500 {HZ+34} 760 {HZ+24} C900 {HZ+18} 1020 {HZ+30} 1120 {HZ+26} L1120 1960 L-40 1960 Z" fill="url(#valley)"/>
<path d="M-40 {HZ+40} L1120 {HZ+20} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#grass)" opacity="0.35"/>
<!-- a small dark tent far off -->
<g filter="url(#b1)"><path d="M610 {HZ+46} L640 {HZ+22} L676 {HZ+46} Z" fill="#4a4038"/><path d="M640 {HZ+22} L640 {HZ+46}" stroke="#2e2822" stroke-width="2"/></g>
<g mask="url(#mm)" opacity="0.5"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<!-- young vines on stakes at the lower sides -->
<g filter="url(#b1)">{rows}</g>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
