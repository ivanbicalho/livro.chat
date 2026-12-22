# Draws the Oseias 6 background (brief.md in this folder) as SVG.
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


def flowers(x0, x1, y0, y1, n, cols=("#b8483e", "#d87a5a", "#e8d8c0"), seed=6, s=1.0):
    """Field anemones scattered in the grass."""
    rnd = random.Random(seed); o = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); c = rnd.choice(cols); k = s * (0.6 + 0.8 * (y - y0) / max(1, y1 - y0))
        o += f'<path d="M{x:.0f} {y:.0f} v{26*k:.0f}" stroke="#5a7044" stroke-width="{3*k:.1f}"/>' + "".join(f'<circle cx="{x+7*k*math.cos(a):.0f}" cy="{y+7*k*math.sin(a):.0f}" r="{6*k:.1f}" fill="{c}"/>' for a in (0, 1.26, 2.5, 3.77, 5)) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{4*k:.1f}" fill="#2a1e1c"/>'
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def rain(x0, x1, y0, y1, n, col="#e8eef4", slant=-20, seed=2, op=0.35, ln=30):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0,x1):.0f} {rnd.uniform(y0,y1):.0f} l{slant*ln/30:.0f} {ln}" stroke="{col}" stroke-width="2" opacity="{op}"/>' for _ in range(n))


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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def sun(x, y, r, col="#fff0c4", op=0.9):
    """Low sun with a soft edgeless halo."""
    return glow_at(x, y, r * 4.5, r * 4.5, col, 0.5) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="{op}"/>'


random.seed(28006)
HZ = 1240
top = sun(540, 1080, 90) + rain(60, 1020, 500, 1180, 90, slant=-14, seed=6)
body = hills(HZ+40, ['#a4b08a','#8ea074'], 6, 90) + field(HZ+170, HZ+420, '#9ab070', '#7e9656', 6) + flowers(40, 1040, HZ+470, HZ+650, 40, seed=6) + glow_at(540, HZ+60, 700, 70, '#f6f2e8', 0.6)
svg = scene(6, [(0, '#a4b0bd'), (0.45, '#ddc5b7'), (0.7, '#f2dcbf')], [(0, '#af997f'), (1, '#746451')], HZ, body, seed=28006, glow=(820, HZ - 200, 560, '#fbebce'), top=top, far=('#a29b9f', 44), near=('#93857c', 24), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
