# Draws the Isaías 8 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def clay_tablet(x, y, s=1.0, col="#b48e62", ang=0):
    """Clay tablet with dashes, no legible signs."""
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-60*s}" y="{y-78*s}" width="{120*s}" height="{156*s}" rx="{18*s}" fill="{col}"/><rect x="{x-60*s}" y="{y-78*s}" width="{16*s}" height="{156*s}" rx="{8*s}" fill="{shade_hex(col, 0.85)}"/>'
            + "".join(f'<path d="M{x-34*s} {y+(-54+i*22)*s} h{80*s}" stroke="{shade_hex(col, 0.72)}" stroke-width="{5*s}" stroke-dasharray="{9*s} {7*s}"/>' for i in range(6)) + '</g>')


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


def reeds(x0, x1, y, h, n, col="#5a6a3a", seed=9):
    rnd = random.Random(seed)
    s = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.5, 1.1); lean = rnd.uniform(-14, 14)
        s += f'<path d="M{x:.0f} {y} q{lean/2:.0f} {-hh/2:.0f} {lean:.0f} {-hh:.0f}" stroke="{col}" stroke-width="3" fill="none"/>'
        if rnd.random() < 0.3:
            s += f'<ellipse cx="{x+lean:.0f}" cy="{y-hh:.0f}" rx="6" ry="10" fill="{col}"/>'
    return s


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


random.seed(23008)
HZ = 1240
top = ''
body = city(640, HZ+90, 420, 230, '#a8a08c', '#6a6254', 8) + waves(HZ+240, H, '#5c7c88', n=7, seed=8) + reeds(0, 260, HZ+330, 260, 26) + clay_tablet(870, HZ+420, 1.3)
svg = scene(8, [(0, '#9bb8bd'), (0.45, '#ced9d7'), (0.7, '#f0e4d9')], [(0, '#779c9e'), (1, '#456d71')], HZ, body, seed=23008, glow=(260, HZ - 200, 560, '#fef6ea'), top=top, far=('#9aafae', 44), near=('#82a0a0', 24), ground_op=0.12)
(Path(__file__).parent / 'image.svg').write_text(svg)
