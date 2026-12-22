# Draws the Provérbios 11 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def basket_bread(x, y, s=1.0):
    return (f'<path d="M{x-90*s} {y-60*s} L{x-70*s} {y} L{x+70*s} {y} L{x+90*s} {y-60*s} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-80*s+i*16*s} {y-56*s} l{4*s} {54*s}" stroke="#5a3a1a" stroke-width="{2*s:.1f}"/>' for i in range(11))
            + loaves(x + 40 * s, y - 66 * s, 4, 0.9 * s))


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


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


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


def scale_big(x, y, s=1.0, col="#a8823e", tilt=8):
    o = f'<path d="M{x-10*s} {y} V{y-330*s} H{x+10*s} V{y} Z" fill="{col}"/><rect x="{x-70*s}" y="{y-16*s}" width="{140*s}" height="{18*s}" rx="{6*s}" fill="{shade_hex(col,0.8)}"/><g transform="rotate({tilt} {x} {y-330*s})"><path d="M{x-170*s} {y-330*s} H{x+170*s}" stroke="{col}" stroke-width="{14*s}" stroke-linecap="round"/></g><circle cx="{x}" cy="{y-330*s}" r="{15*s}" fill="{shade_hex(col,1.2)}"/>'
    dy = 170 * math.sin(math.radians(tilt))
    for sg in (-1, 1):
        px, py = x + sg * 168 * s, y - (330 - sg * dy) * s
        o += f'<path d="M{px} {py} L{px-54*s} {py+130*s} M{px} {py} L{px+54*s} {py+130*s}" stroke="{shade_hex(col,0.8)}" stroke-width="{4*s}"/><path d="M{px-62*s} {py+130*s} H{px+62*s} C{px+50*s} {py+168*s} {px-50*s} {py+168*s} {px-62*s} {py+130*s} Z" fill="{col}"/>'
    return o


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


def stones(cx, cy, w, h, n, colors, seed):
    """A low heap of rough stones (altar, well rim)."""
    rnd = random.Random(seed)
    s = ""
    rows = max(1, int(h / 18))
    for r in range(rows):
        yy = cy - r * h / rows
        ww = w * (1 - r * 0.12)
        k = max(2, int(n / rows))
        for i in range(k):
            xx = cx - ww / 2 + (i + 0.5) * ww / k + rnd.uniform(-4, 4)
            rx = ww / k * 0.55; ry = h / rows * 0.6
            s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rnd.choice(colors)}"/>'
    return s


def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


random.seed(3011)
HZ = 1240
top = ''
body = city(760, HZ+40, 520, 170, "#b8a284", "#5a4a3c", 311) + board(HZ+450, 60, 1020) + scale_big(540, HZ+450, 1.9, tilt=0) + stones(250, HZ+445, 160, 40, 6, ["#5e5a54", "#6e6a62", "#4e4a46"], 11) + basket_bread(840, HZ+450, 1.2)
svg = scene(11, [(0, '#7f98bc'), (0.42, '#d9bfbc'), (0.68, '#f6dcae')], [(0, '#a89a72'), (1, '#6e6648')], HZ, body, seed=3011, glow=(int(540), HZ + (-160), 560, '#ffe6b0'), top=top, far=('#a8a0a4', 44), near=('#988e74', 22), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
