# Draws the Ezequiel 25 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def camel(x, y, s, col="#3a2e26", kneel=False):
    if kneel:
        return (f'<path d="M{x-40*s} {y} C{x-44*s} {y-20*s} {x-30*s} {y-34*s} {x-10*s} {y-40*s} C{x} {y-56*s} {x+20*s} {y-50*s} {x+28*s} {y-34*s} '
                f'C{x+36*s} {y-36*s} {x+40*s} {y-50*s} {x+44*s} {y-62*s} L{x+56*s} {y-64*s} L{x+58*s} {y-56*s} C{x+52*s} {y-50*s} {x+50*s} {y-30*s} {x+44*s} {y} Z" fill="{col}"/>')
    return (f'<path d="M{x-40*s} {y-40*s} C{x-36*s} {y-70*s} {x-10*s} {y-80*s} {x} {y-64*s} C{x+10*s} {y-80*s} {x+30*s} {y-70*s} {x+34*s} {y-50*s} '
            f'C{x+44*s} {y-56*s} {x+48*s} {y-80*s} {x+54*s} {y-92*s} L{x+68*s} {y-94*s} L{x+68*s} {y-86*s} C{x+60*s} {y-80*s} {x+58*s} {y-56*s} {x+50*s} {y-40*s} '
            f'C{x+44*s} {y-34*s} {x+34*s} {y-32*s} {x+26*s} {y-32*s} L{x+28*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-22*s} {y-30*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-34*s} Z" fill="{col}"/>')


def camp(x0, x1, y, n, s, col, seed=1, lit=None):
    r = random.Random(seed)
    return "".join(tent(x0 + (x1 - x0) * i / (n - 1), y + r.uniform(-14, 14), 150 * s, 100 * s, color=col, lit=lit if i % 2 else None) for i in range(n))


def cliff(x0, x1, ytop, col, seed):
    rnd = random.Random(seed); pts = [f"{x0},1990"]
    for i in range(12):
        x = x0 + (x1 - x0) * i / 11; pts.append(f"{x:.0f},{ytop + rnd.uniform(-60, 60) + (abs(i-5.5)*-10):.0f}")
    pts.append(f"{x1},1990")
    bands = "".join(f'<path d="M{x0} {ytop+80+k*70} L{x1} {ytop+60+k*70}" stroke="#000" stroke-width="6" opacity="0.08"/>' for k in range(10))
    return f'<g><polygon points="{" ".join(pts)}" fill="{col}"/>{bands}</g>'


def common_defs(seed=1):
    return f'''
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="{seed}"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.97  0 0 0 0 0.95  0 0 0 0 0.9  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <filter id="clouds" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.0015 0.006" numOctaves="4" seed="{seed+1}"/>
    <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 0.98  0 0 0 0 0.95  1.6 0 0 0 -0.7"/>
    <feGaussianBlur stdDeviation="16"/>
  </filter>
  <filter id="ground" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.012 0.05" numOctaves="4" seed="{seed+2}" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.26  0 0 0 0 0.18  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="leaf" x="-20%" y="-20%" width="140%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="{seed+3}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="22" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="smokef" x="-200%" y="-20%" width="500%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.03 0.012" numOctaves="2" seed="{seed+4}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="24" xChannelSelector="R" yChannelSelector="G"/>
    <feGaussianBlur stdDeviation="5"/>
  </filter>
  <linearGradient id="smoke" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#e8e2d8" stop-opacity="0.7"/><stop offset="1" stop-color="#e8e2d8" stop-opacity="0"/>
  </linearGradient>
  <filter id="far" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="b3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
  <filter id="b20" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="20"/></filter>
  <filter id="near" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.4"/></filter>
'''


def ridge(y, amp, color, seed, step=40, freq=(0.004, 0.011), bottom=None, opacity=1, extra=""):
    """A hill line across the image, filled down to `bottom`."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for x in range(-40, W + 41, step):
        yy = y - amp * (0.6 * math.sin(x * freq[0] + ph[0]) + 0.3 * math.sin(x * freq[1] + ph[1]) + 0.1 * math.sin(x * 0.03 + ph[2]))
        pts.append(f"{x},{yy:.0f}")
    b = bottom if bottom is not None else H + 40
    return f'<polygon points="-40,{b} {" ".join(pts)} {W+40},{b}" fill="{color}" opacity="{opacity}" {extra}/>'


def ruins(x, y, s=1.0, col="#8a8070"):
    return "".join(f'<rect x="{x+dx*s}" y="{y-h*s}" width="{30*s}" height="{h*s}" fill="{col}"/>' for dx, h in ((0, 80), (40, 40), (80, 110), (130, 30), (170, 60))) + f'<rect x="{x-20*s}" y="{y-8*s}" width="{240*s}" height="{8*s}" fill="{col}"/>'


def scene(ch, sky_stops, land_stops, hz, body, glow=None, top="", seed=1, far=("#8a8a8a", 40), near=("#6a6a6a", 22), ground_op=0.25):
    g = ""
    if glow:
        gx, gy, gr, gc = glow
        g = (f'<radialGradient id="glo" cx="{gx}" cy="{gy}" r="{gr}" gradientUnits="userSpaceOnUse">'
             f'<stop offset="0" stop-color="{gc}" stop-opacity="0.8"/><stop offset="0.5" stop-color="{gc}" stop-opacity="0.2"/><stop offset="1" stop-color="{gc}" stop-opacity="0"/></radialGradient>')
    ridges = ""
    if far:
        ridges += f'<g filter="url(#far)">{ridge(hz, far[1], far[0], seed*7+1, freq=(0.003, 0.01))}</g>'
    if near:
        ridges += ridge(hz + 40, near[1], near[0], seed*7+2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{common_defs(seed)}
  {sky(sky_stops)}{g}
  {sky(land_stops, "land")}
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{'<rect width="%d" height="%d" fill="url(#glo)"/>' % (W, H) if glow else ''}
{top}
{ridges}
<rect x="-40" y="{hz+40}" width="1160" height="{H-hz}" fill="url(#land)"/>
<rect x="-40" y="{hz+40}" width="1160" height="{H-hz}" fill="#000" filter="url(#ground)" opacity="{ground_op}"/>
{body}
</svg>"""


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def tent(x, y, w, h, color="#2e2622", lit=None, stripe="#4a3e34"):
    """Black goat-hair tent with a sagging roof; `lit` colours the open front."""
    s = (f'<path d="M{x-w/2} {y} L{x-w*0.46} {y-h*0.8} C{x-w*0.25} {y-h*1.02} {x-w*0.1} {y-h*0.85} {x} {y-h} '
         f'C{x+w*0.1} {y-h*0.85} {x+w*0.25} {y-h*1.02} {x+w*0.46} {y-h*0.8} L{x+w/2} {y} Z" fill="{color}"/>')
    s += f'<path d="M{x-w*0.46} {y-h*0.55} L{x+w*0.46} {y-h*0.55}" stroke="{stripe}" stroke-width="{max(1,h*0.06):.1f}" opacity="0.6"/>'
    if lit:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="{lit}"/>'
    else:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="#000" opacity="0.4"/>'
    return s


random.seed(26025)
HZ = 1240
top = ''
body = cliff(760, 1100, HZ-140, '#a87e62', 25) + ruins(300, HZ+110, 1.6) + camp(420, 780, HZ+180, 2, 1.1, '#5a4434', 25) + camel(300, HZ+420, 1.8) + camel(660, HZ+500, 2.0, '#5a4634')
svg = scene(25, [(0, '#bac0bd'), (0.45, '#e2d4b8'), (0.7, '#f1e4c9')], [(0, '#cbaf86'), (1, '#947554')], HZ, body, seed=26025, glow=(540, HZ - 200, 560, '#fbf3dd'), top=top, far=('#bea58c', 44), near=('#ad9071', 24), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
