# Draws the Salmos 147 background (brief.md in this folder) as SVG.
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


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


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


def snow(x0, x1, y0, y1, n, seed=3):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(x0,x1):.0f}" cy="{r.uniform(y0,y1):.0f}" r="{r.uniform(2,6):.1f}" fill="#fff" opacity="{r.uniform(0.35,0.85):.2f}"/>' for _ in range(n))


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


random.seed(2147)
HZ = 1240
top = stars(240, 30, 1000, 147)
body = peak(200, HZ+60, 560, 340, "#3c4a6c", 6, "#dce6f0") + peak(900, HZ+60, 560, 380, "#36446a", 9, "#dce6f0") + mound(540, HZ+230, 740, 260, "#c8d4e2") + city(260, HZ+30, 560, 70, "#8a93a8", "#2c3350", 147, lit=0.5, houses=20) + f'<path d="M-40 {HZ+260} Q540 {HZ+190} 1120 {HZ+270} V{H+40} H-40 Z" fill="#dce6f0"/><path d="M-40 {HZ+430} Q300 {HZ+360} 640 {HZ+440} T1120 {HZ+420} V{H+40} H-40 Z" fill="#c4d2e2"/>' + snow(-20, 1100, 600, 1880, 160, 147)
svg = scene(147, [(0, '#121a30'), (0.5, '#26345a'), (0.72, '#445478')], [(0, '#3a4660'), (1, '#1c2234')], HZ, body, seed=2147, glow=None, top=top, far=('#2c3856', 44), near=('#28324a', 22), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
