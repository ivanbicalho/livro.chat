# Draws the Hebreus 8 background (brief.md in this folder) as SVG.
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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def linen_fence(x0, x1, y, h, posts=12, col="#ece6d8", post="#8a6a3a"):
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    step = (x1 - x0) / posts
    out += "".join(f'<rect x="{x0+i*step-4:.0f}" y="{y-h-10}" width="8" height="{h+10}" fill="{post}"/>' for i in range(posts + 1))
    return out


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


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def scroll(x, y, s=1.0, col="#e8d8b0"):
    o = f'<path d="M{x-150*s} {y-60*s} C{x-60*s} {y-76*s} {x+60*s} {y-44*s} {x+150*s} {y-60*s} L{x+150*s} {y+60*s} C{x+60*s} {y+76*s} {x-60*s} {y+44*s} {x-150*s} {y+60*s} Z" fill="{col}"/>'
    for dx in (-150, 150):
        o += f'<rect x="{x+dx*s-16*s}" y="{y-84*s}" width="{32*s}" height="{168*s}" rx="{14*s}" fill="#cdb684"/><rect x="{x+dx*s-7*s}" y="{y-108*s}" width="{14*s}" height="{216*s}" rx="{6*s}" fill="#7a5230"/>'
    return o


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def tablets(x, y, s=1.0, col="#a8a090", edge="#6a6458"):
    out = ""
    for dx in (-48, 48):
        cx = x + dx * s
        out += (f'<path d="M{cx-42*s} {y} L{cx-42*s} {y-100*s} C{cx-42*s} {y-140*s} {cx+42*s} {y-140*s} {cx+42*s} {y-100*s} L{cx+42*s} {y} Z" fill="{col}" stroke="{edge}" stroke-width="{3*s:.1f}"/>')
    return out


def shrine(x, y, s=1.0, glow="#ffe6b0"):
    """Tabernacle seen from the front: linen court, dark tent and a coloured entrance screen."""
    o = glow_at(x, y - 190 * s, 330 * s, 260 * s, glow, 0.7) + linen_fence(x - 330 * s, x + 330 * s, y, 80 * s, 14)
    o += f'<path d="M{x-150*s} {y} V{y-190*s} L{x} {y-240*s} L{x+150*s} {y-190*s} V{y} Z" fill="#5e4a42"/><path d="M{x-164*s} {y-186*s} L{x} {y-244*s} L{x+164*s} {y-186*s}" stroke="#7a5c4e" stroke-width="{12*s}" fill="none"/>'
    cols = ("#4a5a8e", "#74507e", "#9a4a4a", "#e4dcc8")
    o += "".join(f'<rect x="{x-80*s+k*20*s:.0f}" y="{y-160*s}" width="{20*s+1:.0f}" height="{160*s}" fill="{cols[k % 4]}"/>' for k in range(8))
    return o + "".join(f'<rect x="{x+d*s-5*s}" y="{y-166*s}" width="{10*s}" height="{166*s}" fill="#c89c4a"/>' for d in (-86, 0, 86))


random.seed(45208)
HZ = 1270
top = stars(110, 20, 800, 6)
body = (peak(800, HZ+70, 900, 520, "#8a8294", 6) + ridge(HZ+80, 18, "#a8906e", 61) + shrine(420, HZ+290, 1.0) + rock(150, HZ+670, 420, 200, "#8c7860") + rock(900, HZ+670, 480, 270, "#8c7860") + tablets(880, HZ+430, 1.5, "#bcb09a", "#6e6658") + scroll(470, HZ+560, 0.9))
svg = scene(8, [(0, '#26304e'), (0.4, '#46567a'), (0.68, '#c8a894')], [(0, '#b0966e'), (1, '#6e5a42')], HZ, body, seed=343, glow=(420, HZ + -60, 620, '#ffe0b4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
