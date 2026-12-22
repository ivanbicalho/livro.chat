# Draws the Isaías 31 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def birds(cx, cy, rx, ry, n, col="#5a4a3a", seed=4, s=1.0):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = cx + rnd.uniform(-rx, rx); y = cy + rnd.uniform(-ry, ry); k = rnd.uniform(0.6, 1.3) * s
        out += f'<path d="M{x-14*k:.0f} {y:.0f} q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0 q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0" stroke="{col}" stroke-width="{2.5*k:.1f}" fill="none"/>'
    return out


def chariot(x, y, s=1.0, col="#5a3e28", metal="#8a6a3a"):
    spokes = "".join(f'<path d="M{x} {y-50*s} L{x+48*s*math.cos(a*math.pi/4):.0f} {y-50*s+48*s*math.sin(a*math.pi/4):.0f}" stroke="{metal}" stroke-width="{5*s}"/>' for a in range(8))
    return (f'<path d="M{x-70*s} {y-62*s} L{x+60*s} {y-62*s} L{x+84*s} {y-160*s} C{x+40*s} {y-176*s} {x-10*s} {y-150*s} {x-60*s} {y-100*s} Z" fill="{col}"/>'
            f'<path d="M{x+60*s} {y-70*s} C{x+140*s} {y-60*s} {x+190*s} {y-60*s} {x+250*s} {y-20*s}" stroke="{col}" stroke-width="{10*s}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y-50*s}" r="{50*s}" fill="none" stroke="{metal}" stroke-width="{9*s}"/>{spokes}<circle cx="{x}" cy="{y-50*s}" r="{9*s}" fill="{metal}"/>')


def city(x, y, w, h, wall="#8a7a64", dark="#4a3e34", seed=1, gate=True, lit=None, towers=4, houses=10):
    """Walled Iron Age town on a low rise: flat-roofed houses stepping up behind a wall with square towers. x is the left edge."""
    rnd = random.Random(seed)
    o = ""
    for row in range(3, 0, -1):
        n = 3 + (4 - row) * 2
        span = w * (1 - row * 0.2)
        for i in range(n):
            bw = span / n * rnd.uniform(0.9, 1.25); bh = h * rnd.uniform(0.24, 0.4)
            bx = x + (w - span) / 2 + i * span / n; by = y - h * (0.3 + row * 0.17)
            c = shade_hex(wall, rnd.uniform(0.84, 1.12))
            o += f'<rect x="{bx:.0f}" y="{by - bh * 0.3:.0f}" width="{bw:.0f}" height="{h * 0.3 + row * h * 0.17 + bh * 0.3:.0f}" fill="{c}"/>'
            o += f'<rect x="{bx - 2:.0f}" y="{by - bh * 0.3 - 5:.0f}" width="{bw + 4:.0f}" height="7" fill="{shade_hex(wall, 0.76)}"/>'
            if rnd.random() < 0.75:
                o += f'<rect x="{bx + bw * rnd.uniform(0.25, 0.6):.0f}" y="{by - bh * 0.3 + 14:.0f}" width="{max(6, w * 0.018):.0f}" height="{max(8, h * 0.06):.0f}" fill="{lit if lit and rnd.random() < 0.6 else dark}"/>'
    wh = h * 0.36
    o += f'<rect x="{x}" y="{y - wh:.0f}" width="{w}" height="{wh:.0f}" fill="{wall}"/>'
    m = max(12, w / 26)
    o += "".join(f'<rect x="{x + i * 2 * m:.0f}" y="{y - wh - m * 0.8:.0f}" width="{m:.0f}" height="{m * 0.9:.0f}" fill="{wall}"/>' for i in range(int(w / (2 * m)) + 1) if i * 2 * m + m <= w + 1)
    for i in range(towers):
        tx = x + i * (w - w * 0.1) / max(1, towers - 1)
        o += f'<rect x="{tx:.0f}" y="{y - wh * 1.45:.0f}" width="{w * 0.1:.0f}" height="{wh * 1.45:.0f}" fill="{shade_hex(wall, 0.9)}"/><rect x="{tx - 4:.0f}" y="{y - wh * 1.45 - 8:.0f}" width="{w * 0.1 + 8:.0f}" height="10" fill="{shade_hex(wall, 0.78)}"/>'
    if gate:
        gx = x + w * 0.5; gw = w * 0.075; gh = wh * 0.72
        o += f'<path d="M{gx - gw:.0f} {y} V{y - gh * 0.6:.0f} Q{gx - gw:.0f} {y - gh:.0f} {gx:.0f} {y - gh:.0f} Q{gx + gw:.0f} {y - gh:.0f} {gx + gw:.0f} {y - gh * 0.6:.0f} V{y} Z" fill="{lit or dark}"/>'
    return f'<g>{o}</g>'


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


def horse(x, y, s=1.0, col="#6a4a34", mane="#33241a", cloth=None):
    """Standing horse, facing right."""
    o = (f'<path d="M{x-90*s} {y-150*s} C{x-40*s} {y-168*s} {x+30*s} {y-160*s} {x+62*s} {y-168*s} L{x+96*s} {y-250*s} C{x+108*s} {y-272*s} {x+128*s} {y-268*s} {x+140*s} {y-252*s} L{x+178*s} {y-212*s} L{x+164*s} {y-192*s} L{x+128*s} {y-212*s} C{x+118*s} {y-180*s} {x+104*s} {y-140*s} {x+92*s} {y-104*s} '
         f'L{x+90*s} {y} H{x+72*s} L{x+62*s} {y-86*s} C{x+20*s} {y-74*s} {x-30*s} {y-74*s} {x-58*s} {y-84*s} L{x-66*s} {y} H{x-84*s} L{x-92*s} {y-90*s} C{x-108*s} {y-112*s} {x-106*s} {y-142*s} {x-90*s} {y-150*s} Z" fill="{col}"/>')
    o += f'<path d="M{x+66*s} {y-172*s} L{x+98*s} {y-256*s} L{x+112*s} {y-268*s}" stroke="{mane}" stroke-width="{15*s}" fill="none"/><path d="M{x-94*s} {y-146*s} C{x-128*s} {y-120*s} {x-122*s} {y-70*s} {x-130*s} {y-46*s}" stroke="{mane}" stroke-width="{14*s}" fill="none"/>'
    if cloth:
        o += f'<path d="M{x-44*s} {y-164*s} H{x+34*s} L{x+40*s} {y-94*s} H{x-50*s} Z" fill="{cloth}"/><path d="M{x-49*s} {y-104*s} H{x+39*s}" stroke="#d4a848" stroke-width="{9*s}"/>'
    return o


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


random.seed(23031)
HZ = 1240
top = birds(540, 760, 380, 170, 14, '#4a3a40', 31, 1.6)
body = city(300, HZ+70, 460, 220, '#a07c68', '#5e4640', 31) + chariot(860, HZ+480, 1.8) + horse(230, HZ+500, 1.6)
svg = scene(31, [(0, '#796d88'), (0.45, '#bfa08f'), (0.7, '#ead39c')], [(0, '#917e62'), (1, '#584c36')], HZ, body, seed=23031, glow=(540, HZ - 200, 560, '#f8e4ad'), top=top, far=('#846f7b', 44), near=('#726260', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
