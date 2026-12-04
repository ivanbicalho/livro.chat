# Draws the Gênesis 4 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(4)
W,H=1080,1920
HZ=1290  # horizon

def altar(x,y,w,h,col,dark):
    s=""
    rows=int(h/16)
    for r in range(rows):
        yy=y-r*16; ww=w*(1-r*0.06); xx=x-ww/2
        while xx<x+ww/2-10:
            sw=random.uniform(18,30)
            s+=f'<rect x="{xx:.0f}" y="{yy-15:.0f}" width="{min(sw,x+ww/2-xx):.0f}" height="15" rx="5" fill="{random.choice(col)}" stroke="{dark}" stroke-width="1.5"/>'
            xx+=sw
    return s

def wheat(x,y,h,lean,col,head):
    tx=x+lean; ty=y-h
    s=f'<path d="M{x:.0f} {y} Q{x+lean*0.2:.0f} {y-h*0.6:.0f} {tx:.0f} {ty:.0f}" stroke="{col}" stroke-width="2.4" fill="none"/>'
    # ear: stacked grains drooping slightly
    ang=math.atan2(-(h*0.4),lean*0.8+0.01)
    for k in range(9):
        px=tx+math.cos(ang)*k*-7; py=ty+k*7.5
        for sd in (-1,1):
            s+=f'<ellipse cx="{px+sd*4:.0f}" cy="{py:.0f}" rx="3.2" ry="6" fill="{head}" transform="rotate({sd*25} {px+sd*4:.0f} {py:.0f})"/>'
    s+=f'<line x1="{tx:.0f}" y1="{ty:.0f}" x2="{tx+lean*0.1:.0f}" y2="{ty-40:.0f}" stroke="{head}" stroke-width="1.2"/>'
    return s

def grass_tuft(x,y,h,n,col):
    s=""
    for _ in range(n):
        a=math.radians(random.uniform(-125,-55)); L=random.uniform(h*0.5,h)
        ex=x+math.cos(a)*L; ey=y+math.sin(a)*L
        s+=f'<path d="M{x+random.uniform(-6,6):.0f} {y} Q{(x+ex)/2:.0f} {(y+ey)/2-10:.0f} {ex:.0f} {ey:.0f}" stroke="{col}" stroke-width="{random.uniform(2,3.5):.1f}" fill="none" stroke-linecap="round"/>'
    return s

wheat_l="".join(wheat(random.uniform(-20,300), 1930+random.uniform(0,30), random.uniform(330,560), random.uniform(10,60), random.choice(["#857852","#8f8058"]), random.choice(["#a8946a","#b29c72","#9a8862"])) for _ in range(46))
grass_r="".join(grass_tuft(random.uniform(800,1100), 1930+random.uniform(0,20), random.uniform(160,300), 14, random.choice(["#6a7454","#5e6a4c","#77805c"])) for _ in range(20))
furrows="".join(f'<path d="M{560+i*14:.0f} {HZ+2} Q{560+i*60:.0f} {HZ+300} {560+i*150:.0f} 1960" stroke="#5a4430" stroke-width="{1.5+abs(i)*0.3:.1f}" fill="none" opacity="0.14"/>' for i in range(-14,15))

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6f6f80"/><stop offset="0.35" stop-color="#9c97a0"/>
    <stop offset="0.58" stop-color="#cdbba8"/><stop offset="0.67" stop-color="#dcc0a0"/>
  </linearGradient>
  <radialGradient id="sun" cx="300" cy="{HZ-60}" r="520" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#f2d2a0" stop-opacity="0.75"/><stop offset="0.4" stop-color="#e8c8a0" stop-opacity="0.3"/><stop offset="1" stop-color="#e8c8a0" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#a39278"/><stop offset="0.3" stop-color="#8c7458"/><stop offset="1" stop-color="#5e4834"/>
  </linearGradient>
  <linearGradient id="smoke" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#ece6dc" stop-opacity="0.95"/><stop offset="1" stop-color="#e8e2d8" stop-opacity="0"/>
  </linearGradient>
  <filter id="dust" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.05" numOctaves="4" seed="9" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.32  0 0 0 0 0.26  0 0 0 0 0.18  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="23"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.9  0 0 0 0 0.86  0 0 0 0 0.84  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.5" stop-color="#000"/><stop offset="0.6" stop-color="#fff"/><stop offset="0.66" stop-color="#fff"/><stop offset="0.72" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="smokef" x="-200%" y="-20%" width="500%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.01" numOctaves="2" seed="5" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="40" xChannelSelector="R" yChannelSelector="G"/>
    <feGaussianBlur stdDeviation="8"/>
  </filter>
  <filter id="far" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="b5" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<circle cx="300" cy="{HZ-60}" r="520" fill="url(#sun)"/>
<!-- low far hills -->
<path d="M-40 {HZ} C140 {HZ-40} 300 {HZ-30} 460 {HZ-14} C640 {HZ-36} 860 {HZ-46} 1120 {HZ-10} L1120 {HZ+20} L-40 {HZ+20} Z" fill="#8a8476" filter="url(#b5)" opacity="0.7"/>
<!-- field -->
<path d="M-40 {HZ} C260 {HZ-6} 600 {HZ+4} 1120 {HZ-2} L1120 1960 L-40 1960 Z" fill="url(#ground)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#dust)" opacity="0.45"/>
{furrows}
<!-- two altars on the horizon; smoke rises straight from one -->
<path d="M612 {HZ-40} C606 {HZ-200} 620 {HZ-360} 612 {HZ-560}" stroke="url(#smoke)" stroke-width="60" fill="none" filter="url(#smokef)"/>
<g filter="url(#far)">
  {altar(612,HZ+6,96,64,["#8a8072","#7c7266","#968c7c"],"#5a5248")}
  {altar(450,HZ+8,84,52,["#857b6e","#776d62","#8f8576"],"#5a5248")}
</g>
<ellipse cx="612" cy="{HZ-44}" rx="22" ry="10" fill="#e6a060" opacity="0.5" filter="url(#b5)"/>
<g mask="url(#mm)" opacity="0.55"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<!-- ripe grain at the left edge, pasture grass at the right -->
<g filter="url(#b1)">{wheat_l}</g>
<g filter="url(#b1)">{grass_r}</g>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
