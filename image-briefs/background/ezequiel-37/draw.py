# Draws the Ezequiel 37 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bones(x, y, s=1.0, col="#d8d0bc"):
    """A few dry bones on the ground."""
    return "".join(f'<g transform="translate({x+dx*s} {y+dy*s}) rotate({a}) scale({s})"><path d="M-34 0 H34" stroke="{col}" stroke-width="9"/><circle cx="-36" cy="-6" r="8" fill="{col}"/><circle cx="-36" cy="6" r="8" fill="{col}"/><circle cx="36" cy="-6" r="8" fill="{col}"/><circle cx="36" cy="6" r="8" fill="{col}"/></g>' for dx, dy, a in ((0, 0, 12), (60, 16, -24), (-50, 20, 40)))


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def sprout(x, y, s=1.0, col="#7c9a50"):
    """Young shoot."""
    return f'<path d="M{x} {y} q{-4*s} {-30*s} 0 {-56*s}" stroke="{shade_hex(col, 0.8)}" stroke-width="{5*s}" fill="none"/>' + "".join(f'<path d="M{x} {y-h*s} q{k*30*s} {-30*s} {k*46*s} {-6*s} q{-k*22*s} {16*s} {-k*46*s} {6*s} Z" fill="{col}"/>' for h, k in ((24, 1), (32, -1), (50, 1), (54, -1)))


random.seed(26037)
HZ = 1240
top = ''.join('<path d="M%d %d q120 -60 240 0 t240 0" stroke="#fff6e4" stroke-width="7" fill="none" opacity="0.5"/>' % (x, y) for x, y in ((60, 700), (420, 600), (180, 860), (560, 800)))
body = cliff(-20, 230, HZ-90, '#a48874', 37) + cliff(870, 1100, HZ-120, '#a88c78', 38) + bones(300, HZ+290, 1.4) + bones(720, HZ+270, 1.2) + bones(480, HZ+410, 1.9) + bones(860, HZ+460, 1.6) + bones(170, HZ+500, 1.5) + sprout(600, HZ+540, 1.4) + '<path d="M280 %d l420 -34 M290 %d l420 -30" stroke="#8a6038" stroke-width="17" stroke-linecap="round"/>' % (HZ+620, HZ+648)
svg = scene(37, [(0, '#a5acc0'), (0.45, '#e0cfb9'), (0.7, '#f5e9c1')], [(0, '#b3a780'), (1, '#786f51')], HZ, body, seed=26037, glow=(540, HZ - 200, 560, '#fcf2ce'), top=top, far=('#a49d9f', 44), near=('#968d7d', 24), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
