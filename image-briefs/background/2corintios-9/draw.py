# Draws the 2 Coríntios 9 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def field(y0, y1, col, line, seed=4):
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for _ in range(int((y1 - y0) * 1.2)):
        x = rnd.uniform(0, W); y = rnd.uniform(y0 + 8, y1)
        hh = 6 + (y - y0) / (y1 - y0) * 24
        s += f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-3,3):.0f} {-hh:.0f}" stroke="{line}" stroke-width="{1+ (y-y0)/(y1-y0)*2:.1f}" opacity="0.6"/>'
    return s


def furrows(cx, y0, y1, col):
    return "".join(f'<path d="M{cx+k*34} {y0} Q{cx+k*58} {(y0+y1)/2:.0f} {cx+k*118} {y1}" stroke="{col}" stroke-width="{9+abs(k)*0.6:.1f}" fill="none" opacity="0.55"/>' for k in range(-12, 13))


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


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


def seed_basket(x, y, s=1.0):
    """Low basket full of grain, some spilled."""
    o = f'<path d="M{x-110*s} {y-80*s} H{x+110*s} L{x+84*s} {y} H{x-84*s} Z" fill="#9a7444"/><ellipse cx="{x}" cy="{y-82*s}" rx="{110*s}" ry="{30*s}" fill="#e0c078"/>'
    o += "".join(f'<path d="M{x-(104-k*8)*s} {y-(62-k*22)*s} H{x+(104-k*8)*s}" stroke="#6a4c2a" stroke-width="{5*s}" stroke-dasharray="{20*s} {8*s}" opacity="0.6"/>' for k in range(3))
    rnd = random.Random(8)
    return o + "".join(f'<ellipse cx="{x+rnd.uniform(-96, 96)*s:.0f}" cy="{y-82*s+rnd.uniform(-20, 18)*s:.0f}" rx="{8*s:.0f}" ry="{4*s:.0f}" fill="#b8924c"/>' for _ in range(34)) + "".join(f'<ellipse cx="{x+rnd.uniform(90, 230)*s:.0f}" cy="{y+rnd.uniform(-8, 24)*s:.0f}" rx="{8*s:.0f}" ry="{4*s:.0f}" fill="#e0c078"/>' for _ in range(16))


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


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


random.seed(7309)
HZ = 1270
top = ""
body = (hills(HZ, ("#b4bcb0","#b0b490"), 9) + field(HZ+90, HZ+240, "#d0b468", "#a88a44", 4) + ridge(HZ+240, 8, "#a88c60", 61) + furrows(560, HZ+300, H+20, "#7c6240") + seed_basket(320, HZ+530, 1.25) + "".join(wheat(x, HZ+y, h, l, "#d0b060", "#e8c46c") for x, y, h, l in ((820, 620, 300, 20), (870, 630, 360, -10), (920, 610, 320, 24), (970, 630, 380, 12), (1020, 620, 310, -14), (1060, 630, 340, 10))))
svg = scene(9, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#a88c60'), (1, '#6e583a')], HZ, body, seed=330, glow=(760, HZ + -80, 660, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
