# Draws the Tiago 5 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def big_jar(x, y, s=1.0, col="#b4744a", crack=False):
    """Large two-handled clay jar standing at (x, y); `crack` lets light out."""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M-44 -250 C-110 -235 -112 -165 -72 -170 M44 -250 C110 -235 112 -165 72 -170" stroke="{shade_hex(col, 0.8)}" stroke-width="15" fill="none"/>'
    o += f'<path d="M-40 -268 L-34 -228 C-118 -190 -112 -70 -36 0 H36 C112 -70 118 -190 34 -228 L40 -268 Z" fill="{col}"/><path d="M14 -268 L18 -228 C76 -180 70 -70 12 0 H36 C112 -70 118 -190 34 -228 L40 -268 Z" fill="#000" opacity="0.13"/><ellipse cx="0" cy="-268" rx="42" ry="11" fill="{shade_hex(col, 0.6)}"/><path d="M-88 -150 Q0 -128 88 -150" stroke="{shade_hex(col, 0.75)}" stroke-width="5" fill="none"/>'
    if crack:
        o += '<ellipse cx="0" cy="-268" rx="34" ry="8" fill="#ffe9a8"/><path d="M-30 -190 L-14 -150 L-34 -120 L-8 -84 L-18 -44 L2 -86 L-18 -118 L4 -152 L-20 -192 Z M-14 -150 L22 -128 L46 -140 L20 -118 Z" fill="#fff0b8"/>'
    return o + '</g>'


def chest(x, y, s=1.0, col="#8a5c34", dark="#5e3c20"):
    """Wooden chest with a slot in the lid."""
    o = f'<path d="M{x-150*s} {y-150*s} L{x-110*s} {y-200*s} H{x+110*s} L{x+150*s} {y-150*s} Z" fill="{shade_hex(col,1.2)}"/><rect x="{x-150*s}" y="{y-150*s}" width="{300*s}" height="{150*s}" fill="{col}"/>'
    o += f'<rect x="{x-34*s}" y="{y-181*s}" width="{68*s}" height="{11*s}" rx="{5*s}" fill="#1e120a"/>'
    o += "".join(f'<path d="M{x-150*s} {y-dy*s} H{x+150*s}" stroke="{dark}" stroke-width="{5*s}"/>' for dy in (150, 100, 50, 2)) + "".join(f'<rect x="{x+dx*s}" y="{y-150*s}" width="{20*s}" height="{150*s}" fill="#b08a48"/>' for dx in (-120, 100))
    return o


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


def coin_bag(x, y, s=1.0, col="#a88458"):
    """Tied leather purse with a few coins beside it."""
    o = "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{19*s}" ry="{8*s}" fill="{c}" stroke="#8a6a2a" stroke-width="{2*s}"/>' for dx, dy, c in ((92, 0, "#d8b04c"), (128, 4, "#c8c4b8"), (108, -11, "#e0bc5c"), (-88, 2, "#d8b04c")))
    return o + f'<g transform="translate({x} {y}) scale({s})"><path d="M-22 -104 C-90 -70 -78 6 -40 8 H40 C78 6 90 -70 22 -104 Z" fill="{col}"/><path d="M-20 -104 L-40 -138 Q0 -122 40 -138 L20 -104 Z" fill="{shade_hex(col, 0.86)}"/><path d="M-24 -104 H24" stroke="#5a3e26" stroke-width="9" stroke-linecap="round"/></g>'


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def stook(x, y, s=1.0, col="#d8b464"):
    """Sheaf of wheat standing on the ground, tied in the middle, ears on top."""
    d = shade_hex(col, 0.78); o = f'<g transform="translate({x} {y}) scale({s})"><path d="M-62 0 L-20 -118 L-66 -218 H66 L20 -118 L62 0 Q0 12 -62 0 Z" fill="{col}"/>'
    for i in range(-5, 6):
        o += f'<path d="M{i*11} 2 L{i*3.6:.0f} -118 L{i*13} -226" stroke="{d}" stroke-width="3" fill="none" opacity="0.6"/><ellipse cx="{i*14}" cy="{-236+abs(i)*3}" rx="7" ry="25" fill="{shade_hex(col, 1.1 if i % 2 else 0.95)}" transform="rotate({i*5} {i*14} {-236+abs(i)*3})"/>'
    return o + f'<path d="M-24 -122 Q0 -112 24 -122" stroke="#8a6430" stroke-width="13" fill="none"/></g>'


random.seed(45305)
HZ = 1270
top = cloud(180, 800, 2.4, "#7e868c", 0.75) + cloud(420, 760, 2.0, "#8c9498", 0.65)
body = (hills(HZ, ("#a4aca8", "#a8a888"), 41) + rain(20, 520, HZ-420, HZ+90, 170, "#eef2f4", -14, 2, 0.4, 40) + ridge(HZ+110, 18, "#c4ac70", 61) + field(HZ+140, H+20, "#ccb272", "#a88c4c", 4) + "".join(stook(x, HZ+y, s) for x, y, s in ((640, 260, 0.7), (800, 280, 0.8), (960, 270, 0.75), (120, 400, 1.1))) + chest(330, HZ+590, 0.95, "#74583e", "#54402e") + coin_bag(560, HZ+600, 0.8) + big_jar(860, HZ+590, 0.95))
svg = scene(5, [(0, '#5e6874'), (0.4, '#8a9298'), (0.68, '#c8c0ae')], [(0, '#c8ae70'), (1, '#8a7444')], HZ, body, seed=440, glow=(840, HZ + -80, 560, '#fff0c4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
