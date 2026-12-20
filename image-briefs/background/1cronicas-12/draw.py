# Draws the 1 Crônicas 12 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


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


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


def tent(x, y, w, h, color="#2e2622", lit=None, stripe="#4a3e34"):
    """Black goat-hair tent with a sagging roof; `lit` colours the open front."""
    s = (f'<path d="M{x-w/2} {y} L{x-w*0.46} {y-h*0.8} C{x-w*0.25} {y-h*1.02} {x-w*0.1} {y-h*0.85} {x} {y-h} '
         f'C{x+w*0.1} {y-h*0.85} {x+w*0.25} {y-h*1.02} {x+w*0.46} {y-h*0.8} L{x+w/2} {y} Z" fill="{color}"/>')
    s += f'<path d="M{x-w*0.46} {y-h*0.55} L{x+w*0.46} {y-h*0.55}" stroke="{stripe}" stroke-width="{max(1,h*0.06):.1f}" opacity="0.6"/>'
    if lit:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="{lit}"/>'
    else:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="#000" opacity="0.4"/>'
    return s


def city(x, y, w, h, wall="#8a7a64", dark="#4a3e34", seed=1, gate=True, lit=None, towers=4, houses=10):
    """A walled town: battered wall with towers, flat-roofed houses above, an optional gate."""
    rnd = random.Random(seed)
    s = ""
    for i in range(houses):
        hx = x + rnd.uniform(0.05, 0.85) * w; hw = rnd.uniform(0.06, 0.13) * w; hh = rnd.uniform(0.5, 1.1) * h
        s += f'<rect x="{hx:.0f}" y="{y-h-hh:.0f}" width="{hw:.0f}" height="{hh+4:.0f}" fill="{shade_hex(wall, rnd.uniform(0.8, 1.05))}"/>'
        if lit and rnd.random() < 0.3:
            s += f'<rect x="{hx+hw*0.4:.0f}" y="{y-h-hh*0.7:.0f}" width="{max(3,hw*0.15):.0f}" height="{max(4,hh*0.2):.0f}" fill="{lit}"/>'
    s += f'<path d="M{x} {y} L{x+8} {y-h} L{x+w-8} {y-h} L{x+w} {y} Z" fill="{wall}"/>'
    for i in range(towers):
        tx = x + (i + 0.5) * w / towers - w * 0.04
        s += f'<rect x="{tx:.0f}" y="{y-h*1.35:.0f}" width="{w*0.08:.0f}" height="{h*1.35:.0f}" fill="{shade_hex(wall, 0.92)}"/>'
    if gate:
        gx = x + w * 0.5
        s += f'<path d="M{gx-w*0.04:.0f} {y} L{gx-w*0.04:.0f} {y-h*0.55:.0f} Q{gx:.0f} {y-h*0.8:.0f} {gx+w*0.04:.0f} {y-h*0.55:.0f} L{gx+w*0.04:.0f} {y} Z" fill="{dark}"/>'
    s += f'<path d="M{x} {y} L{x+w} {y}" stroke="{dark}" stroke-width="3" opacity="0.4"/>'
    return s


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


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


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


def basket_bread(x, y, s=1.0):
    return (f'<path d="M{x-90*s} {y-60*s} L{x-70*s} {y} L{x+70*s} {y} L{x+90*s} {y-60*s} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-80*s+i*16*s} {y-56*s} l{4*s} {54*s}" stroke="#5a3a1a" stroke-width="{2*s:.1f}"/>' for i in range(11))
            + loaves(x + 40 * s, y - 66 * s, 4, 0.9 * s))


def banner(x, y, h, col, s=1.0):
    return (f'<path d="M{x} {y} V{y-h}" stroke="#4a3a2a" stroke-width="{6*s:.1f}"/>'
            f'<path d="M{x} {y-h} L{x+70*s} {y-h+14*s} L{x+60*s} {y-h+40*s} L{x} {y-h+50*s} Z" fill="{col}" opacity="0.9"/>')


def camp(x0, x1, y, n, s, col, seed=1, lit=None):
    r = random.Random(seed)
    return "".join(tent(x0 + (x1 - x0) * i / (n - 1), y + r.uniform(-14, 14), 150 * s, 100 * s, color=col, lit=lit if i % 2 else None) for i in range(n))


def shield(x, y, s=1.0, col="#b08a44", rim="#7a5a26"):
    """Round shield standing on the ground."""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{10*s}" fill="#000" opacity="0.18"/><circle cx="{x}" cy="{y-66*s}" r="{62*s}" fill="{col}" stroke="{rim}" stroke-width="{8*s}"/>'
            f'<circle cx="{x}" cy="{y-66*s}" r="{38*s}" fill="none" stroke="{rim}" stroke-width="{3*s}" opacity="0.6"/><circle cx="{x}" cy="{y-66*s}" r="{16*s}" fill="{shade_hex(col,1.25)}"/>')


random.seed(512)
HZ=1250
body = mound(820, HZ+70, 460, 170, "#a08c7c") + city(660, HZ-60, 320, 50, wall="#c8b294", seed=62, gate=True, towers=5, houses=10)
body += camp(-10, 620, HZ+120, 6, 0.8, "#6e5444", seed=8) + camp(60, 1040, HZ+260, 6, 1.1, "#7a5e48", seed=9, lit="#ffd08a")
body += "".join(banner(x, HZ+250, h, c, 0.9) for x, h, c in ((130, 330, "#9a4a3e"), (420, 380, "#4e6484"), (700, 340, "#a8843e"), (980, 390, "#5e7450")))
body += basket_bread(240, HZ+580, 1.3) + jar(440, HZ+580, 1.2) + jar(550, HZ+590, 0.9, "#b87a4a") + shield(800, HZ+590, 1.2) + shield(950, HZ+600, 1.0, "#9a6a3a")
svg = scene(12, [(0, "#8084a4"), (0.45, "#d0b4b0"), (0.7, "#f4cca0")], [(0, "#b09470"), (1, "#7a644a")], HZ, body, glow=(420, HZ-80, 580, "#ffe0b4"), seed=62, far=("#a0949c", 38), near=None, ground_op=0.17)
(Path(__file__).parent / 'image.svg').write_text(svg)
