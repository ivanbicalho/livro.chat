# Draws the Gênesis 6 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(6)
W,H=1080,1920
HZ=1300  # horizon

def cypress(x,y,h,w,col,hi):
    # tall narrow flame-shaped tree, edge broken by small bumps
    pts=[]
    n=28
    for i in range(n+1):
        t=i/n; yy=y-h*t
        ww=w*math.sin(math.pi*min(1,t*1.05+0.02))**0.7*(1-t*0.35)
        pts.append((x-ww*random.uniform(0.85,1.05),yy))
    right=[]
    for i in range(n,-1,-1):
        t=i/n; yy=y-h*t
        ww=w*math.sin(math.pi*min(1,t*1.05+0.02))**0.7*(1-t*0.35)
        right.append((x+ww*random.uniform(0.85,1.05),yy))
    d="M"+" L".join(f"{a:.0f} {b:.0f}" for a,b in pts+right)+" Z"
    return f'<path d="{d}" fill="{col}"/><path d="{d}" fill="{hi}" filter="url(#foliage)" opacity="0.5"/>'

# ark hull, side view: long, low, flat-bottomed box with slightly raised ends
AX0,AX1,AY=230,860,HZ+28   # ends and keel line
AH=118                     # hull height
def hull_top(t):  # deck line, slight sheer
    return AY-AH-10*(abs(t-0.5)*2)**2
ribs=""
for i in range(0,29):
    t=i/28; x=AX0+(AX1-AX0)*t
    ribs+=f'<path d="M{x:.0f} {AY} Q{x+8:.0f} {(AY+hull_top(t))/2:.0f} {x:.0f} {hull_top(t):.0f}" stroke="#7a6248" stroke-width="6" fill="none"/>'
# planked lower part (two thirds of the length), tarred dark
plank_end=AX0+(AX1-AX0)*0.62
planks=""
for k in range(9):
    y0=AY-k*13
    planks+=f'<rect x="{AX0}" y="{y0-13}" width="{plank_end-AX0:.0f}" height="13" fill="{"#2e2822" if k%2 else "#36302a"}" stroke="#1c1814" stroke-width="1"/>'
# the next strakes are still bare wood, a few boards reaching past the tar
for k in range(3):
    y0=AY-k*13
    planks+=f'<rect x="{plank_end:.0f}" y="{y0-13}" width="{60-k*18}" height="13" fill="#9a8262" stroke="#5a4632" stroke-width="1"/>'
# keel and deck beams
frame=f'<path d="M{AX0-10} {AY} L{AX1+10} {AY}" stroke="#4a3a2a" stroke-width="10"/>'
frame+=f'<path d="M{AX0} {hull_top(0):.0f} '+" ".join(f'L{AX0+(AX1-AX0)*t:.0f} {hull_top(t):.0f}' for t in [i/20 for i in range(21)])+'" stroke="#6a523a" stroke-width="7" fill="none"/>'
frame+=f'<path d="M{AX0} {AY-AH*0.5:.0f} L{AX1} {AY-AH*0.5:.0f}" stroke="#6a523a" stroke-width="4"/>'
# scaffold poles at the open end
scaf="".join(f'<path d="M{x} {AY+6} L{x+4} {AY-AH-50}" stroke="#7a6248" stroke-width="4"/>' for x in (880,930))
scaf+=f'<path d="M870 {AY-60} L940 {AY-62} M872 {AY-120} L942 {AY-122}" stroke="#7a6248" stroke-width="3"/>'

def log_pile(x,y,n,r):
    s=""
    row=0
    while n>0:
        cnt=max(1,4-row)
        for i in range(min(cnt,n)):
            cx=x+i*r*2+row*r; cy=y-row*r*1.7
            s+=f'<rect x="{cx-r*4:.0f}" y="{cy-r:.0f}" width="{r*4:.0f}" height="{r*2:.0f}" fill="#7a6248"/>'
            s+=f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="#b49a76" stroke="#6a523a" stroke-width="2"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r*0.4:.0f}" fill="none" stroke="#8a7254" stroke-width="1.5"/>'
        n-=cnt; row+=1
    return s

trees_far="".join(cypress(x,HZ+4,random.uniform(150,220),random.uniform(18,26),"#5e645a","#767c70") for x in (120,165,950,1000,1040))
trees_near=cypress(40,1960,1100,90,"#333a30","#4a5444")+cypress(150,1960,820,70,"#3a4236","#535c4c")+cypress(1030,1960,1180,95,"#333a30","#4a5444")+cypress(930,1960,760,62,"#3a4236","#535c4c")

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#5c6670"/><stop offset="0.35" stop-color="#7e8890"/>
    <stop offset="0.6" stop-color="#a4a8a6"/><stop offset="0.66" stop-color="#d6caa6"/><stop offset="0.68" stop-color="#b8b4a0"/>
  </linearGradient>
  <filter id="clouds" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.0025 0.008" numOctaves="4" seed="31"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.33  0 0 0 0 0.37  2 0 0 0 -0.7"/>
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <linearGradient id="cloudG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="0.3" stop-color="#fff"/><stop offset="0.5" stop-color="#000"/>
  </linearGradient>
  <mask id="cm"><rect width="{W}" height="{H}" fill="url(#cloudG)"/></mask>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8c8a72"/><stop offset="0.3" stop-color="#76725a"/><stop offset="1" stop-color="#4e4a3a"/>
  </linearGradient>
  <filter id="dust" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.06" numOctaves="4" seed="16" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.25  0 0 0 0 0.24  0 0 0 0 0.18  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="foliage" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.06 0.03" numOctaves="3" seed="8" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.4 0 0 0 -1.1" result="c"/>
    <feComposite in="SourceGraphic" in2="c" operator="in"/>
  </filter>
  <linearGradient id="smoke" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#b4b2aa" stop-opacity="0.85"/><stop offset="1" stop-color="#9a9890" stop-opacity="0"/>
  </linearGradient>
  <filter id="smokef" x="-200%" y="-20%" width="500%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.01" numOctaves="2" seed="5" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="40" xChannelSelector="R" yChannelSelector="G"/>
    <feGaussianBlur stdDeviation="8"/>
  </filter>
  <filter id="far" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="b3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b6" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g mask="url(#cm)" opacity="0.8"><rect width="{W}" height="{H}" filter="url(#clouds)"/></g>
<!-- far low hills -->
<path d="M-40 {HZ} L-40 {HZ-26} C160 {HZ-40} 340 {HZ-30} 520 {HZ-22} C700 {HZ-36} 900 {HZ-40} 1120 {HZ-24} L1120 {HZ} Z" fill="#7e8278" filter="url(#b6)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="url(#ground)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#dust)" opacity="0.4"/>
<g filter="url(#far)" opacity="0.85">{trees_far}</g>
<!-- the ark under construction -->
<g filter="url(#far)">
  {ribs}{planks}{frame}{scaf}
  {log_pile(300,AY+36,9,7)}{log_pile(720,AY+40,6,6)}
</g>
<path d="M600 {AY+30} C596 {AY-40} 606 {AY-120} 598 {AY-220}" stroke="url(#smoke)" stroke-width="30" fill="none" filter="url(#smokef)"/>
<ellipse cx="600" cy="{AY+34}" rx="16" ry="9" fill="#2a2420" filter="url(#far)"/>
<!-- cypresses framing the sides -->
<g filter="url(#b3)">{trees_near}</g>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
