# Draws the Apocalipse 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


def aqueduct(x0, x1, y, h, col="#cdb894", n=8):
    """Roman aqueduct: a row of arches under a water channel."""
    w = (x1 - x0) / n
    o = f'<path fill-rule="evenodd" d="M{x0} {y} V{y-h} H{x1} V{y} Z ' + "".join(f'M{x0+i*w+w*0.16:.0f} {y+2} V{y-h*0.45:.0f} A{w*0.34:.0f} {w*0.34:.0f} 0 0 1 {x0+i*w+w*0.84:.0f} {y-h*0.45:.0f} V{y+2} Z ' for i in range(n)) + f'" fill="{col}"/>'
    return o + f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h*0.1:.0f}" fill="{shade_hex(col, 1.12)}"/><rect x="{x0}" y="{y-h*0.9:.0f}" width="{x1-x0}" height="5" fill="#000" opacity="0.12"/>'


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


def folded_cloth(x, y, s=1.0, cols=("#5a4a40", "#6e5a4a", "#80695a"), needle=False):
    """Stack of folded heavy cloth, optionally with a needle and thread on top."""
    o = "".join(f'<rect x="{x-(120-k*6)*s}" y="{y-(k+1)*38*s}" width="{(240-k*12)*s}" height="{36*s}" rx="{15*s}" fill="{c}"/><path d="M{x-(108-k*6)*s} {y-(k*38+19)*s} H{x+(96-k*6)*s}" stroke="#000" stroke-width="{3*s}" opacity="0.2"/>' for k, c in enumerate(cols))
    if needle:
        t = y - len(cols) * 38 * s
        o += f'<path d="M{x-60*s} {t-4*s} L{x+40*s} {t-26*s}" stroke="#d0d2d0" stroke-width="{5*s}" stroke-linecap="round"/><path d="M{x+38*s} {t-26*s} C{x+90*s} {t-60*s} {x+110*s} {t+10*s} {x+138*s} {t+40*s} S{x+150*s} {y-30*s} {x+190*s} {y-6*s}" stroke="#e8dcc0" stroke-width="{3*s}" fill="none"/>'
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def ingots(x, y, s=1.0, col="#d0a544", rows=3):
    o = ""
    for k in range(rows):
        for i in range(rows - k + 1):
            px = x + (i - (rows - k) / 2) * 84 * s; py = y - k * 34 * s
            o += f'<path d="M{px-40*s} {py} L{px-30*s} {py-32*s} L{px+30*s} {py-32*s} L{px+40*s} {py} Z" fill="{shade_hex(col,0.9+0.07*((i+k)%3))}"/><path d="M{px-30*s} {py-32*s} H{px+30*s}" stroke="#fff0c0" stroke-width="{3*s}" opacity="0.6"/>'
    return o


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


def open_door(x, y, w, h, light="#ffe2a4", wood="#7a5636", frame="#c8b28c"):
    """House doorway with the door swung open and light inside."""
    return (f'<rect x="{x-w/2-24}" y="{y-h-30}" width="{w+48}" height="{h+30}" fill="{frame}"/><rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{light}"/><path d="M{x+w/2} {y-h} L{x+w*1.02} {y-h-26} V{y+34} L{x+w/2} {y} Z" fill="{wood}"/>'
            + "".join(f'<path d="M{x+w*(0.5+0.52*t):.0f} {y-h-26*t:.0f} V{y+34*t:.0f}" stroke="#000" stroke-width="4" opacity="0.18"/>' for t in (0.25, 0.5, 0.75)) + f'<circle cx="{x+w*0.93:.0f}" cy="{y-h*0.45:.0f}" r="9" fill="#3a2a1e"/>')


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


def terraces(x, y, s=1.0):
    """White travertine terraces with pools (Hierapolis)."""
    o = ""
    for i in range(6):
        w = (150 + i * 62) * s; yy = y + i * 44 * s; xx = x - w / 2 + (i % 2) * 26 * s
        o += f'<path d="M{xx:.0f} {yy:.0f} C{xx:.0f} {yy+58*s:.0f} {xx+w:.0f} {yy+58*s:.0f} {xx+w:.0f} {yy:.0f} Z" fill="#f2eee6"/><ellipse cx="{xx+w/2:.0f}" cy="{yy:.0f}" rx="{w/2:.0f}" ry="{13*s:.0f}" fill="#a8d0d4"/><ellipse cx="{xx+w/2:.0f}" cy="{yy:.0f}" rx="{w/2:.0f}" ry="{13*s:.0f}" fill="none" stroke="#fffdf8" stroke-width="{5*s:.0f}"/>'
    return o


random.seed(63103)
HZ = 1250
top = ''
body = (hills(HZ-20, ("#b4a8ac", "#a89c90"), 24) + aqueduct(380, 1100, HZ+90, 110, "#c4b08c", 8) + ridge(HZ+110, 14, "#ac9c78", 27) + mound(830, HZ+470, 760, 330, "#e4ddd0") + terraces(830, HZ+200, 0.92) + house(210, HZ+440, 460, 500, "#c4a67e") + glow_at(210, HZ+350, 300, 300, "#ffe0a4", 0.5) + open_door(210, HZ+440, 190, 340) + folded_cloth(500, HZ+610, 1.1, ("#e8e2d4", "#f2eee4", "#fbf8f0")) + ingots(760, HZ+620, 0.8))
svg = scene(3, [(0, "#7c8cac"), (0.44, "#ccb8b4"), (0.68, "#f8d8a8")], [(0, "#b09a74"), (1, "#6e5c44")], HZ, body, seed=403, glow=(620, HZ-20, 700, "#fff0c8"), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / "image.svg").write_text(svg)
