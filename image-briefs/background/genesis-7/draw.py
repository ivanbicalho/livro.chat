# Draws the Gênesis 7 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(7)
W,H=1080,1920
HZ=1290  # waterline at the horizon

def ark(x,y,L,hgt):
    # closed ark: long box hull, low pitched roof, door on the side
    s=f'<path d="M{x} {y} L{x+L} {y} L{x+L+6} {y-hgt} L{x-6} {y-hgt} Z" fill="#3a3028"/>'
    for k in range(1,6):
        yy=y-hgt*k/6
        s+=f'<path d="M{x-6*k/6:.0f} {yy:.0f} L{x+L+6*k/6:.0f} {yy:.0f}" stroke="#2a221c" stroke-width="1.5"/>'
    s+=f'<path d="M{x-2} {y-hgt} L{x+L*0.08:.0f} {y-hgt-hgt*0.6:.0f} L{x+L*0.92:.0f} {y-hgt-hgt*0.6:.0f} L{x+L+2} {y-hgt} Z" fill="#54473a"/>'
    s+=f'<rect x="{x+L*0.1:.0f}" y="{y-hgt-hgt*0.32:.0f}" width="{L*0.8:.0f}" height="{hgt*0.12:.0f}" fill="#221c16"/>'
    s+=f'<rect x="{x+L*0.62:.0f}" y="{y-hgt*0.86:.0f}" width="{L*0.07:.0f}" height="{hgt*0.6:.0f}" fill="#2c241e" stroke="#1c1612" stroke-width="2"/>'
    return s

waves=""
for i in range(46):
    t=i/45
    y=HZ+8+(1960-HZ)*t**1.6
    amp=2+18*t; wl=60+300*t
    ph=random.uniform(0,6)
    pts=" ".join(f"{x},{y+amp*math.sin(x/wl*2*math.pi+ph)*(0.5+0.5*math.sin(x/(wl*2.7)+ph*2)):.1f}" for x in range(-40,1130,20))
    waves+=f'<polyline points="{pts}" stroke="{"#d8dee0" if i%3==0 else "#3e4c52"}" stroke-width="{1+3*t:.1f}" fill="none" opacity="{0.06+0.12*t:.2f}"/>'

rain="".join(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x-30:.0f}" y2="{y+150:.0f}" stroke="#e8eef0" stroke-width="1.4" opacity="{random.uniform(0.04,0.1):.2f}"/>' for x,y in ((random.uniform(0,1140),random.uniform(-100,1800)) for _ in range(260)))

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#5a646a"/><stop offset="0.35" stop-color="#7c868a"/>
    <stop offset="0.6" stop-color="#a2aaaa"/><stop offset="0.67" stop-color="#b4bab6"/>
  </linearGradient>
  <filter id="clouds" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.0025 0.007" numOctaves="4" seed="41"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.28  0 0 0 0 0.31  0 0 0 0 0.33  2 0 0 0 -0.7"/>
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <linearGradient id="cloudG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="0.3" stop-color="#fff"/><stop offset="0.5" stop-color="#000"/>
  </linearGradient>
  <mask id="cm"><rect width="{W}" height="{H}" fill="url(#cloudG)"/></mask>
  <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9aa6a6"/><stop offset="0.25" stop-color="#6f8082"/><stop offset="1" stop-color="#3e4e52"/>
  </linearGradient>
  <filter id="water" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.004 0.04" numOctaves="3" seed="12" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.85  0 0 0 0 0.9  0 0 0 0 0.9  2.2 0 0 0 -1.1" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="29"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.86  0 0 0 0 0.89  0 0 0 0 0.9  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.48" stop-color="#000"/><stop offset="0.6" stop-color="#fff"/><stop offset="0.66" stop-color="#fff"/><stop offset="0.72" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="far" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.4"/></filter>
  <filter id="b8" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="8"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g mask="url(#cm)" opacity="0.85"><rect width="{W}" height="{H}" filter="url(#clouds)"/></g>
<!-- tops of drowned hills, fading into the mist at the edges -->
<path d="M-40 {HZ+4} L-40 {HZ-70} C20 {HZ-80} 80 {HZ-40} 150 {HZ+4} Z" fill="#6e7a78" filter="url(#b8)" opacity="0.7"/>
<path d="M940 {HZ+4} C990 {HZ-50} 1040 {HZ-64} 1120 {HZ-50} L1120 {HZ+4} Z" fill="#6e7a78" filter="url(#b8)" opacity="0.6"/>
<rect x="-40" y="{HZ}" width="1160" height="{H-HZ+40}" fill="url(#sea)"/>
<rect x="-40" y="{HZ}" width="1160" height="{H-HZ+40}" fill="#fff" filter="url(#water)" opacity="0.35"/>
{waves}
<g filter="url(#far)">{ark(410,HZ+16,300,44)}</g>
<path d="M410 {HZ+20} C480 {HZ+26} 660 {HZ+26} 730 {HZ+20}" stroke="#c8d0d0" stroke-width="3" fill="none" opacity="0.5"/>
<g mask="url(#mm)" opacity="0.6"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
{rain}
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
