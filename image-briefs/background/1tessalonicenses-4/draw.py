# Draws the 1 Tessalonicenses 4 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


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


def flowers(x0, x1, y0, y1, n, cols=("#b8483e", "#d87a5a", "#e8d8c0"), seed=6, s=1.0):
    """Field anemones scattered in the grass."""
    rnd = random.Random(seed); o = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); c = rnd.choice(cols); k = s * (0.6 + 0.8 * (y - y0) / max(1, y1 - y0))
        o += f'<path d="M{x:.0f} {y:.0f} v{26*k:.0f}" stroke="#5a7044" stroke-width="{3*k:.1f}"/>' + "".join(f'<circle cx="{x+7*k*math.cos(a):.0f}" cy="{y+7*k*math.sin(a):.0f}" r="{6*k:.1f}" fill="{c}"/>' for a in (0, 1.26, 2.5, 3.77, 5)) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{4*k:.1f}" fill="#2a1e1c"/>'
    return o


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def light_rays(x, y, n, ln, spread=1.0, col="#fff6dc", op=0.16):
    """Wide soft rays fanning down from (x, y)."""
    o = f'<radialGradient id="ray" cx="{x}" cy="{y}" r="{ln}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{col}" stop-opacity="{op*2}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
    for i in range(n):
        a = math.radians(90 + (i - (n - 1) / 2) * spread * 90 / n); d = math.radians(spread * 22 / n)
        o += f'<path d="M{x} {y} L{x+ln*math.cos(a-d):.0f} {y+ln*math.sin(a-d):.0f} L{x+ln*math.cos(a+d):.0f} {y+ln*math.sin(a+d):.0f} Z" fill="url(#ray)" filter="url(#b8)"/>'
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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def tomb(x, y, w, h, rock="#9a8e7a", open_=True, stone="#8a8070"):
    o = f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="{rock}"/>'
    o += f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="#000" filter="url(#ground)" opacity="0.3"/>'
    r = h * 0.42
    o += f'<path d="M{x-r*0.8} {y} L{x-r*0.8} {y-r*0.9} C{x-r*0.8} {y-r*1.7} {x+r*0.8} {y-r*1.7} {x+r*0.8} {y-r*0.9} L{x+r*0.8} {y} Z" fill="#1e1814"/>'
    if open_:
        sx = x + r * 1.9
        o += f'<circle cx="{sx}" cy="{y-r*1.05}" r="{r*1.05}" fill="{stone}"/><circle cx="{sx}" cy="{y-r*1.05}" r="{r*0.8}" fill="none" stroke="#000" stroke-width="4" opacity="0.12"/>'
    return o


random.seed(7804)
HZ = 1270
top = ""
body = (light_rays(540, 100, 9, 1250, 1.1, "#fff4d0", 0.2) + cloud(170, 160, 2.8, "#f6e2d4", 0.95) + cloud(540, 100, 3.0, "#fff0dc", 0.97) + cloud(920, 170, 2.8, "#f6e2d4", 0.95) + hills(HZ, ("#b0a8b0","#b0a698"), 9) + ridge(HZ+110, 16, "#b0a880", 61) + tomb(190, HZ+370, 420, 300, "#a89c86", True, "#8e846e") + tomb(900, HZ+340, 380, 260, "#b0a48c", True, "#968a74") + flowers(0, 1080, HZ+430, H-10, 44, ("#f0e4cc", "#d87a5a", "#e8c05a"), 6, 1.1))
svg = scene(4, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#aea87c'), (1, '#726c4c')], HZ, body, seed=825, glow=(540, HZ + -100, 780, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
