# Draws the Obadias 1 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def city(x, y, w, h, wall="#8a7a64", dark="#4a3e34", seed=1, gate=True, lit=None, towers=4, houses=10):
    """A walled town: battered wall with towers, flat-roofed houses above, an optional gate."""
    rnd = random.Random(seed)
    s = ""
    for i in range(houses):
        hx = x + rnd.uniform(0.05, 0.85) * w; hw = rnd.uniform(0.06, 0.13) * w; hh = rnd.uniform(0.5, 1.1) * h
        s += f'<rect x="{hx:.0f}" y="{y-h-hh:.0f}" width="{hw:.0f}" height="{hh+4:.0f}" fill="{shade_hex(wall, rnd.uniform(0.8, 1.05))}"/>'
        if lit and rnd.random() < 0.3:
            s += f'<rect x="{hx+hw*0.4:.0f}" y="{y-h-hh*0.7:.0f}" width="{max(3,hw*0.15):.0f}" height="{max(4,hh*0.2):.0f}" fill="{lit}"/>'
    s += f'<path d="M{x} {y} L{x+8} {y-h} L{x+w-8} {y-h} L{x+w} {y} Z" fill="{wall}"/>'
    for i in range(towers):
        tx = x + (i + 0.5) * w / towers - w * 0.04
        s += f'<rect x="{tx:.0f}" y="{y-h*1.35:.0f}" width="{w*0.08:.0f}" height="{h*1.35:.0f}" fill="{shade_hex(wall, 0.92)}"/>'
    if gate:
        gx = x + w * 0.5
        s += f'<path d="M{gx-w*0.04:.0f} {y} L{gx-w*0.04:.0f} {y-h*0.55:.0f} Q{gx:.0f} {y-h*0.8:.0f} {gx+w*0.04:.0f} {y-h*0.55:.0f} L{gx+w*0.04:.0f} {y} Z" fill="{dark}"/>'
    s += f'<path d="M{x} {y} L{x+w} {y}" stroke="{dark}" stroke-width="3" opacity="0.4"/>'
    return s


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


def eagle(x, y, s=1.0, col="#4a382a"):
    return f'<path d="M{x} {y} C{x-40*s} {y-46*s} {x-110*s} {y-62*s} {x-180*s} {y-44*s} C{x-150*s} {y-36*s} {x-140*s} {y-26*s} {x-128*s} {y-16*s} C{x-90*s} {y-20*s} {x-50*s} {y} {x-22*s} {y+20*s} L{x-26*s} {y+58*s} L{x} {y+48*s} L{x+26*s} {y+58*s} L{x+22*s} {y+20*s} C{x+50*s} {y} {x+90*s} {y-20*s} {x+128*s} {y-16*s} C{x+140*s} {y-26*s} {x+150*s} {y-36*s} {x+180*s} {y-44*s} C{x+110*s} {y-62*s} {x+40*s} {y-46*s} {x} {y} Z" fill="{col}"/><circle cx="{x}" cy="{y-8*s}" r="{11*s}" fill="#d8c8a8"/>'


def nest(x, y, s=1.0, eggs=3):
    o = "".join(f'<ellipse cx="{x+(i-(eggs-1)/2)*26*s}" cy="{y-14*s}" rx="{13*s}" ry="{17*s}" fill="#e6e0d0"/>' for i in range(eggs))
    rnd = random.Random(int(x))
    o += f'<path d="M{x-66*s} {y-14*s} C{x-56*s} {y+38*s} {x+56*s} {y+38*s} {x+66*s} {y-14*s} C{x+30*s} {y+4*s} {x-30*s} {y+4*s} {x-66*s} {y-14*s} Z" fill="#7a5c3a"/>'
    return o + "".join(f'<path d="M{x+rnd.uniform(-60,20)*s:.0f} {y+rnd.uniform(-8,18)*s:.0f} q{26*s:.0f} {rnd.uniform(-10,12)*s:.0f} {50*s:.0f} {rnd.uniform(-8,4)*s:.0f}" stroke="{rnd.choice(["#5a4228","#94744a"])}" stroke-width="{3*s:.1f}" fill="none"/>' for _ in range(16))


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


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def crag(pts, col, seed, n=26):
    """A sandstone cliff with vertical clefts and soft strata."""
    rnd = random.Random(seed)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    d = " ".join(f"{x},{y}" for x, y in pts)
    s = f'<clipPath id="c{seed}"><polygon points="{d}"/></clipPath><polygon points="{d}" fill="{col}"/><g clip-path="url(#c{seed})">'
    for y in range(min(ys), max(ys), 58):
        s += f'<path d="M{min(xs)} {y+rnd.uniform(-14,14):.0f} Q{(min(xs)+max(xs))/2:.0f} {y+rnd.uniform(-34,34):.0f} {max(xs)} {y+rnd.uniform(-14,14):.0f}" stroke="{shade_hex(col, rnd.choice((0.9, 1.08)))}" stroke-width="{rnd.uniform(8,24):.0f}" fill="none" opacity="0.6"/>'
    for _ in range(n):
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys) - 100); ln = rnd.uniform(90, 300)
        s += f'<path d="M{x:.0f} {y:.0f} q{rnd.uniform(-14,14):.0f} {ln*0.5:.0f} {rnd.uniform(-10,10):.0f} {ln:.0f}" stroke="{shade_hex(col, 0.66)}" stroke-width="{rnd.uniform(3,9):.0f}" fill="none" stroke-linecap="round" opacity="0.55"/>'
    return s + '</g>'


random.seed(31001)
HZ = 1300
top = stars(60, 40, 620, 5) + eagle(690, 800, 0.8, '#54404a')
left = [(-40, 1960), (-40, 1020), (40, 1000), (90, 1030), (210, 1020), (262, 1075), (258, 1190), (330, 1230), (345, 1400), (450, 1470), (490, 1640), (600, 1760), (640, 1960)]
right = [(1120, 1960), (1120, 1130), (1010, 1110), (950, 1150), (930, 1270), (850, 1320), (830, 1480), (730, 1560), (700, 1720), (560, 1830), (520, 1960)]
body = f'<g filter="url(#far)">{ridge(HZ+70, 90, "#94707a", 71)}{ridge(HZ+170, 70, "#86606a", 72)}</g>' + city(-10, 1026, 230, 62, '#a8806c', '#4c3034', 3, towers=3, houses=6) + crag(right, '#96584e', 8) + crag(left, '#a4645a', 9) + nest(985, 1118, 0.9, 2)
svg = scene(1, [(0, '#3e4664'), (0.35, '#77708c'), (0.68, '#dcae9c')], [(0, '#8a5a56'), (1, '#4c3036')], HZ, body, seed=31, glow=(560, HZ, 620, '#f6cfa4'), top=top, far=('#a88490', 60), near=('#98727e', 30), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
