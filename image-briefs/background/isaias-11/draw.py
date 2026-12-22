# Draws the Isaías 11 background (brief.md in this folder) as SVG.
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


def cow(x, y, s=1.0, col="#a8442a"):
    return quad(x, y, s, col, "cow")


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


def lamb(x, y, s=1.0, col="#ece6d8"):
    wool = "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{14*s}" fill="{col}"/>' for dx, dy in ((-30, -40), (-12, -46), (6, -44), (22, -38), (-22, -28), (0, -30), (18, -26)))
    return (''.join(f'<rect x="{x+dx*s}" y="{y-24*s}" width="{6*s}" height="{24*s}" fill="#5a4a3a"/>' for dx in (-28, -16, 10, 22))
            + wool + f'<ellipse cx="{x+42*s}" cy="{y-46*s}" rx="{13*s}" ry="{9*s}" fill="#3a302a"/>')


def lion(x, y, s=1.0, col="#b08a50", mane="#7a5a30"):
    return (f'<path d="M{x-60*s} {y-60*s} C{x-50*s} {y-80*s} {x+20*s} {y-82*s} {x+36*s} {y-70*s} L{x+40*s} {y} L{x+26*s} {y} L{x+20*s} {y-34*s} L{x-34*s} {y-34*s} L{x-40*s} {y} L{x-54*s} {y} Z" fill="{col}"/>'
            f'<circle cx="{x+46*s}" cy="{y-78*s}" r="{30*s}" fill="{mane}"/><ellipse cx="{x+56*s}" cy="{y-76*s}" rx="{18*s}" ry="{17*s}" fill="{col}"/>'
            f'<path d="M{x-60*s} {y-58*s} C{x-90*s} {y-50*s} {x-84*s} {y-20*s} {x-96*s} {y-14*s}" stroke="{col}" stroke-width="{6*s}" fill="none"/><circle cx="{x-97*s}" cy="{y-13*s}" r="{7*s}" fill="{mane}"/>')


def quad(x, y, s, col, kind="cow", load=None):
    """Cow or donkey silhouette, facing right; `load` draws two sacks."""
    if kind == "cow":
        body = f'<path d="M{x-36*s} {y-40*s} C{x-38*s} {y-58*s} {x+24*s} {y-60*s} {x+30*s} {y-46*s} L{x+46*s} {y-50*s} L{x+50*s} {y-36*s} L{x+34*s} {y-30*s} L{x+30*s} {y-24*s} L{x+28*s} {y} L{x+22*s} {y} L{x+20*s} {y-22*s} L{x-24*s} {y-22*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-26*s} Z" fill="{col}"/>'
        body += f'<path d="M{x+40*s} {y-50*s} l-4 {-8*s} M{x+46*s} {y-50*s} l4 {-8*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>'
    else:
        body = f'<path d="M{x-28*s} {y-34*s} C{x-30*s} {y-46*s} {x+16*s} {y-48*s} {x+20*s} {y-38*s} L{x+34*s} {y-56*s} L{x+42*s} {y-52*s} L{x+40*s} {y-42*s} L{x+26*s} {y-28*s} L{x+24*s} {y} L{x+19*s} {y} L{x+16*s} {y-20*s} L{x-18*s} {y-20*s} L{x-20*s} {y} L{x-25*s} {y} L{x-27*s} {y-22*s} Z" fill="{col}"/>'
        body += f'<path d="M{x+36*s} {y-56*s} l-2 {-12*s} M{x+40*s} {y-54*s} l2 {-12*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>'
    if load:
        body += f'<ellipse cx="{x-12*s}" cy="{y-40*s}" rx="{13*s}" ry="{11*s}" fill="{load}"/><ellipse cx="{x+8*s}" cy="{y-40*s}" rx="{13*s}" ry="{11*s}" fill="{shade_hex(load,0.9)}"/>'
    return body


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


def sprout_stump(x, y, s=1.0):
    """A felled tree whose stump sprouts again."""
    o = f'<path d="M{x-90*s} {y} C{x-60*s} {y-30*s} {x-62*s} {y-90*s} {x-58*s} {y-120*s} H{x+58*s} C{x+62*s} {y-90*s} {x+60*s} {y-30*s} {x+96*s} {y} Z" fill="#6e5238"/><ellipse cx="{x}" cy="{y-120*s}" rx="{58*s}" ry="{17*s}" fill="#c8a478"/><ellipse cx="{x}" cy="{y-120*s}" rx="{34*s}" ry="{10*s}" fill="none" stroke="#9a7650" stroke-width="{4*s}"/>'
    for dx, h, a in ((-54, 120, -18), (-20, 170, -4), (30, 140, 8), (62, 100, 22)):
        o += f'<g transform="rotate({a} {x+dx*s} {y-110*s})"><path d="M{x+dx*s} {y-104*s} v{-h*s}" stroke="#6e8a48" stroke-width="{7*s}"/>' + "".join(f'<ellipse cx="{x+(dx+(13 if k%2 else -13))*s}" cy="{y-(130+k*24)*s}" rx="{15*s}" ry="{7*s}" fill="#86a858" transform="rotate({-30 if k%2 else 30} {x+(dx+(13 if k%2 else -13))*s} {y-(130+k*24)*s})"/>' for k in range(int(h/26))) + "</g>"
    return o


random.seed(23011)
HZ = 1240
top = ''
body = hills(HZ+50, ['#a8bc8c','#94ac74'], 11, 90) + sprout_stump(230, HZ+400, 2.4) + lion(780, HZ+430, 2.6) + lamb(560, HZ+520, 2.4) + cow(900, HZ+570, 2.2, '#9a6a40') + flowers(0, W, HZ+560, HZ+660, 40, s=1.2)
svg = scene(11, [(0, '#a3b9c3'), (0.45, '#d6e3d3'), (0.7, '#f4f5d9')], [(0, '#95b07c'), (1, '#5a754b')], HZ, body, seed=23011, glow=(540, HZ - 200, 560, '#fefee6'), top=top, far=('#9eb49f', 44), near=('#88a17f', 24), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
