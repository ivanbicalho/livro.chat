# Draws the Ezequiel 24 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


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


def flames(x, y, s=1.0, seed=3):
    rnd = random.Random(seed)
    o = ""
    for dx, c in ((-50, "#e07a30"), (46, "#e07a30"), (-20, "#f4a444"), (20, "#f0943a"), (0, "#ffe09a")):
        h = (120 + rnd.uniform(0, 70)) * s
        o += f'<path d="M{x+dx*s} {y} C{x+dx*s-34*s} {y-h*0.35:.0f} {x+dx*s-6*s} {y-h*0.6:.0f} {x+dx*s+4*s} {y-h:.0f} C{x+dx*s+30*s} {y-h*0.6:.0f} {x+dx*s+32*s} {y-h*0.3:.0f} {x+dx*s} {y} Z" fill="{c}" opacity="0.85"/>'
    return f'<g filter="url(#b3)">{o}</g>'


def garment(x, y, w, h, col="#e4dcc8"):
    return (f'<path d="M{x-w/2-40} {y-h-10} L{x+w/2+40} {y-h-10}" stroke="#4a3a2a" stroke-width="4"/>'
            f'<path d="M{x-w/2} {y-h} L{x+w/2} {y-h} L{x+w/2-10} {y} L{x-w/2+10} {y} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x-w/2+i*w/6:.0f} {y-h} V{y}" stroke="#000" stroke-width="2" opacity="0.1"/>' for i in range(1, 6)))


def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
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


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


random.seed(26024)
HZ = 1240
top = ''
body = logs(400, HZ+390+110, 1.4) + flames(400, HZ+390+90, 1.1) + bowl(400, HZ+390, 2.8, '#5a4640', '#8a6a4a') + smoke(400, HZ+390-50, 520, 34) + garment(860, HZ+480, 190, 120, '#e4dcc8') + city(840, HZ+60, 280, 140, '#6a4c42', '#2e1e1c', 25)
svg = scene(24, [(0, '#46333a'), (0.45, '#8e524c'), (0.7, '#d68e60')], [(0, '#674a3d'), (1, '#362722')], HZ, body, seed=26024, glow=(540, HZ - 200, 560, '#feb277'), top=top, far=('#624449', 44), near=('#503840', 24), ground_op=0.3)
(Path(__file__).parent / 'image.svg').write_text(svg)
