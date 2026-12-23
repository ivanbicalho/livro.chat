# Draws the Apocalipse 14 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


def big_sickle(x, y, s=1.0, ang=0):
    """Sharp iron sickle with a wooden handle."""
    return f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M0 130 V30" stroke="#6a4a2c" stroke-width="16" stroke-linecap="round"/><path d="M-5 38 C80 20 100 -90 -20 -150 C50 -80 26 0 -12 18 Z" fill="#c0c8cc" stroke="#7a868c" stroke-width="3"/></g>'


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


def field(y0, y1, col, line, seed=4):
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for _ in range(int((y1 - y0) * 1.2)):
        x = rnd.uniform(0, W); y = rnd.uniform(y0 + 8, y1)
        hh = 6 + (y - y0) / (y1 - y0) * 24
        s += f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-3,3):.0f} {-hh:.0f}" stroke="{line}" stroke-width="{1+ (y-y0)/(y1-y0)*2:.1f}" opacity="0.6"/>'
    return s


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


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


def vine(x, y, s, leaf="#3e5a2e", grape="#5a3a5a", trunk="#4a3a2a", seed=6, arms=3):
    rnd = random.Random(seed)
    o = f'<path d="M{x} {y} C{x-10*s} {y-60*s} {x+14*s} {y-120*s} {x} {y-170*s}" stroke="{trunk}" stroke-width="{10*s:.1f}" fill="none" stroke-linecap="round"/>'
    for k in range(arms):
        a = -1 if k % 2 else 1
        yy = y - 170 * s + k * 20 * s
        ex = x + a * rnd.uniform(110, 170) * s; ey = yy - rnd.uniform(30, 70) * s
        o += f'<path d="M{x} {yy:.0f} Q{(x+ex)/2:.0f} {ey-40*s:.0f} {ex:.0f} {ey:.0f}" stroke="{trunk}" stroke-width="{5*s:.1f}" fill="none"/>'
        for t in (0.3, 0.55, 0.8, 1.0):
            px = x + (ex - x) * t; py = yy + (ey - yy) * t - 30 * s * math.sin(t * math.pi)
            o += f'<g filter="url(#leaf)"><circle cx="{px:.0f}" cy="{py:.0f}" r="{22*s:.0f}" fill="{leaf}"/><circle cx="{px+14*s:.0f}" cy="{py-8*s:.0f}" r="{16*s:.0f}" fill="{shade_hex(leaf,1.15)}"/></g>'
            if t in (0.55, 1.0):
                for gi in range(7):
                    o += f'<circle cx="{px + (gi%3-1)*7*s:.0f}" cy="{py + 18*s + (gi//3)*9*s:.0f}" r="{5*s:.1f}" fill="{grape}"/>'
    return o


def wheat_ears(x0, x1, y, n, col="#d8ac4c", seed=8):
    """Ripe wheat in the foreground: bending stalks with full ears."""
    r = random.Random(seed); o = ""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + r.uniform(-0.3, 0.3)) / n; h = r.uniform(190, 330); b = r.uniform(-30, 46); c = r.choice([col, shade_hex(col, 0.86), shade_hex(col, 1.1)])
        o += f'<path d="M{x:.0f} {y} Q{x:.0f} {y-h*0.6:.0f} {x+b:.0f} {y-h:.0f}" stroke="{shade_hex(c, 0.85)}" stroke-width="5" fill="none"/>'
        o += "".join(f'<ellipse cx="{x+b+b*0.16*k/3+(7 if k%2 else -7):.0f}" cy="{y-h-k*11:.0f}" rx="7" ry="14" fill="{c}" transform="rotate({(22 if k%2 else -22)+b*0.3:.0f} {x+b:.0f} {y-h-k*11:.0f})"/>' for k in range(7))
    return o


def white_lamb(x, y, s=1.0):
    """White lamb standing, facing right."""
    return ("".join(f'<rect x="{x+dx*s}" y="{y-26*s}" width="{6*s}" height="{26*s}" fill="#d8ccb8"/>' for dx in (-28, -16, 10, 22)) + "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{14*s}" fill="#fffcf4"/>' for dx, dy in ((-30, -40), (-12, -46), (6, -44), (22, -38), (-22, -28), (0, -30), (18, -26)))
            + f'<path d="M{x+28*s} {y-52*s} C{x+30*s} {y-66*s} {x+50*s} {y-66*s} {x+54*s} {y-54*s} L{x+62*s} {y-44*s} C{x+60*s} {y-36*s} {x+46*s} {y-36*s} {x+38*s} {y-38*s} Z" fill="#f4e8d4"/><path d="M{x+36*s} {y-60*s} L{x+22*s} {y-56*s} L{x+34*s} {y-50*s} Z" fill="#e4d2ba"/><circle cx="{x+48*s}" cy="{y-54*s}" r="{2.4*s}" fill="#3a2a20"/>')


random.seed(63114)
HZ = 1250
top = ''
body = (cloud(720, HZ-170, 2.5, "#fffcf4", 0.95) + big_sickle(720, HZ-190, 0.85, 20) + mound(260, HZ+190, 760, 250, "#a49c70") + white_lamb(260, HZ-52, 1.0) + field(HZ+150, HZ+420, "#d4b060", "#a8843c") + ridge(HZ+420, 10, "#b8924a", 141) + wheat_ears(-10, 700, HZ+690, 34) + vine(900, HZ+640, 1.35))
svg = scene(14, [(0, "#7890b0"), (0.44, "#ccc4b4"), (0.67, "#fcdc9c")], [(0, "#cca858"), (1, "#7c6030")], HZ, body, seed=414, glow=(620, HZ-40, 720, "#fff2c4"), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / "image.svg").write_text(svg)
