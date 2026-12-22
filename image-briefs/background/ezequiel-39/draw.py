# Draws the Ezequiel 39 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bow_arrows(x, y, s=1.0):
    o = f'<path d="M{x-200*s} {y} C{x-110*s} {y-120*s} {x+110*s} {y-120*s} {x+200*s} {y}" stroke="#6a4426" stroke-width="{15*s}" fill="none" stroke-linecap="round"/><path d="M{x-200*s} {y} H{x+200*s}" stroke="#e8dcc0" stroke-width="{4*s}"/>'
    for i in range(3):
        yy = y + (40 + i * 30) * s
        o += f'<path d="M{x-150*s} {yy} H{x+140*s}" stroke="#8a6238" stroke-width="{7*s}"/><path d="M{x+138*s} {yy-12*s} l{34*s} {12*s} l{-34*s} {12*s} Z" fill="#8a9098"/><path d="M{x-150*s} {yy} l{-26*s} {-12*s} M{x-136*s} {yy} l{-26*s} {-12*s} M{x-150*s} {yy} l{-26*s} {12*s} M{x-136*s} {yy} l{-26*s} {12*s}" stroke="#d8c8a8" stroke-width="{4*s}"/>'
    return o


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


def flames(x, y, s=1.0, seed=3):
    rnd = random.Random(seed)
    o = ""
    for dx, c in ((-50, "#e07a30"), (46, "#e07a30"), (-20, "#f4a444"), (20, "#f0943a"), (0, "#ffe09a")):
        h = (120 + rnd.uniform(0, 70)) * s
        o += f'<path d="M{x+dx*s} {y} C{x+dx*s-34*s} {y-h*0.35:.0f} {x+dx*s-6*s} {y-h*0.6:.0f} {x+dx*s+4*s} {y-h:.0f} C{x+dx*s+30*s} {y-h*0.6:.0f} {x+dx*s+32*s} {y-h*0.3:.0f} {x+dx*s} {y} Z" fill="{c}" opacity="0.85"/>'
    return f'<g filter="url(#b3)">{o}</g>'


def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
    return o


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


random.seed(26039)
HZ = 1240
top = ''
body = peak(200, HZ+90, 700, 280, '#6e5a74', 39) + peak(860, HZ+90, 700, 300, '#7a6680', 40) + logs(540, HZ+480, 2.2) + spears(420, HZ+470, 5, 1.2, 50) + flames(540, HZ+440, 2.1) + shield(260, HZ+540, 1.7) + shield(800, HZ+560, 1.6) + bow_arrows(560, HZ+620, 1.2)
svg = scene(39, [(0, '#70657f'), (0.45, '#ba9584'), (0.7, '#e9cb8d')], [(0, '#88755a'), (1, '#4e422f')], HZ, body, seed=26039, glow=(260, HZ - 200, 560, '#f9e1a2'), top=top, far=('#7b6773', 44), near=('#6a5958', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
