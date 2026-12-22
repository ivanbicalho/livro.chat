# Draws the Salmos 55 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def dove(x, y, s=1.0, col="#b8b4ac"):
    return (f'<ellipse cx="{x}" cy="{y-16*s}" rx="{26*s}" ry="{15*s}" fill="{col}"/><circle cx="{x+22*s}" cy="{y-30*s}" r="{9*s}" fill="{col}"/>'
            f'<path d="M{x+30*s} {y-30*s} l{7*s} {2*s} l{-7*s} {2*s} Z" fill="#8a6a4a"/><path d="M{x-24*s} {y-18*s} l{-22*s} {-6*s} l{4*s} {12*s} Z" fill="{shade_hex(col,0.8)}"/>'
            f'<path d="M{x-8*s} {y-24*s} C{x} {y-34*s} {x+12*s} {y-28*s} {x+14*s} {y-18*s}" stroke="{shade_hex(col,0.75)}" stroke-width="{2*s:.1f}" fill="none"/>')


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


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


def thorn_bush(cx,cy,w,h,color):
    s=""
    for _ in range(26):
        x0=cx+random.uniform(-w*0.2,w*0.2); y0=cy
        a=math.radians(random.uniform(-160,-20)); L=random.uniform(h*0.4,h)
        x1=x0+math.cos(a)*L; y1=y0+math.sin(a)*L
        s+=f'<path d="M{x0:.0f} {y0:.0f} Q{(x0+x1)/2+random.uniform(-30,30):.0f} {(y0+y1)/2:.0f} {x1:.0f} {y1:.0f}" stroke="{color}" stroke-width="{random.uniform(2,4):.1f}" fill="none"/>'
        for k in range(1,6):
            t=k/6; px=x0+(x1-x0)*t; py=y0+(y1-y0)*t; sd=random.choice((1,-1))
            s+=f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px+sd*12:.0f}" y2="{py-10:.0f}" stroke="{color}" stroke-width="1.8"/>'
    return s


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


random.seed(2055)
HZ = 1240
top = dove(720, 760, 3.0, '#f0ece0') + glow_at(860, 960, 420, 260, '#ffe6b8', 0.5) + cloud(260, 260, 3, '#4c5862', 0.7)
body = mound(180, HZ+190, 440, 200, "#5e5c54") + city(40, HZ, 280, 46, "#8c8272", "#2e2a28", 55) + hills(HZ+110, ["#8a8068", "#9a8c6c"], 55, 130) + thorn_bush(870, HZ+470, 170, 110, "#4c4a38") + dry_grass(560, HZ+560, 70, 60, "#6e6648", 7)
svg = scene(55, [(0, '#2e3640'), (0.45, '#566470'), (0.7, '#8c9494')], [(0, '#5a5c54'), (1, '#2e3230')], HZ, body, seed=2055, glow=None, top=top, far=('#4c565e', 50), near=('#4a504e', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
