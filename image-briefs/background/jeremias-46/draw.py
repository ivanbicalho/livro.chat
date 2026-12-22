# Draws the Jeremias 46 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def chariot(x, y, s=1.0, col="#5a3e28", metal="#8a6a3a"):
    spokes = "".join(f'<path d="M{x} {y-50*s} L{x+48*s*math.cos(a*math.pi/4):.0f} {y-50*s+48*s*math.sin(a*math.pi/4):.0f}" stroke="{metal}" stroke-width="{5*s}"/>' for a in range(8))
    return (f'<path d="M{x-70*s} {y-62*s} L{x+60*s} {y-62*s} L{x+84*s} {y-160*s} C{x+40*s} {y-176*s} {x-10*s} {y-150*s} {x-60*s} {y-100*s} Z" fill="{col}"/>'
            f'<path d="M{x+60*s} {y-70*s} C{x+140*s} {y-60*s} {x+190*s} {y-60*s} {x+250*s} {y-20*s}" stroke="{col}" stroke-width="{10*s}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y-50*s}" r="{50*s}" fill="none" stroke="{metal}" stroke-width="{9*s}"/>{spokes}<circle cx="{x}" cy="{y-50*s}" r="{9*s}" fill="{metal}"/>')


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


def shield(x, y, s=1.0, col="#b08a44", rim="#7a5a26"):
    """Round shield standing on the ground."""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{10*s}" fill="#000" opacity="0.18"/><circle cx="{x}" cy="{y-66*s}" r="{62*s}" fill="{col}" stroke="{rim}" stroke-width="{8*s}"/>'
            f'<circle cx="{x}" cy="{y-66*s}" r="{38*s}" fill="none" stroke="{rim}" stroke-width="{3*s}" opacity="0.6"/><circle cx="{x}" cy="{y-66*s}" r="{16*s}" fill="{shade_hex(col,1.25)}"/>')


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def spears(x, y, n=5, s=1.0, gap=26, h=330, col="#5e452c"):
    """Spears stuck in the ground, side by side."""
    return "".join(f'<path d="M{x+i*gap*s} {y+(i%2)*10*s} L{x+i*gap*s+(i-n/2)*7*s:.0f} {y-h*s}" stroke="{col}" stroke-width="{7*s}"/><path d="M{x+i*gap*s+(i-n/2)*7*s-10*s:.0f} {y-h*s} l{10*s} {-44*s} l{10*s} {44*s} Z" fill="#a8acb0"/>' for i in range(n))


def waves(y0, y1, col, hl="#dfeaea", amp=16, n=6, seed=4):
    """Rows of sea waves, closer together towards the horizon."""
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for i in range(n):
        t = (i + 0.4) / n
        y = y0 + (y1 - y0) * t ** 1.5; a = amp * (0.3 + t); l = 60 + 150 * t; x = -l * rnd.random() - 40
        d = f"M{x:.0f} {y:.0f}"
        while x < W + 60:
            d += f" q{l*0.5:.0f} {-a*1.8:.0f} {l:.0f} 0"; x += l
        s += f'<path d="{d} V{y1} H-60 Z" fill="{shade_hex(col, 1 - 0.07 * (i % 2) - 0.03 * i)}"/><path d="{d}" stroke="{hl}" stroke-width="{1.5+3*t:.1f}" fill="none" opacity="0.4"/>'
    return s


random.seed(24046)
HZ = 1240
top = ''
body = waves(HZ+70, HZ+330, '#5e7078', n=5, seed=46) + chariot(830, HZ+500, 1.9) + horse(330, HZ+500, 1.7) + spears(110, HZ+560, 5, 1.5, 34) + shield(560, HZ+610, 1.5) + shield(680, HZ+630, 1.2)
svg = scene(46, [(0, '#59636e'), (0.45, '#898e91'), (0.7, '#bbb5ab')], [(0, '#827464'), (1, '#4e453a')], HZ, body, seed=24046, glow=None, top=top, far=('#6d7479', 44), near=('#63605b', 24), ground_op=0.28)
(Path(__file__).parent / 'image.svg').write_text(svg)
