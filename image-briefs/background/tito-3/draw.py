# Draws the Tito 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def cliff(x0, x1, ytop, col, seed):
    rnd = random.Random(seed); pts = [f"{x0},1990"]
    for i in range(12):
        x = x0 + (x1 - x0) * i / 11; pts.append(f"{x:.0f},{ytop + rnd.uniform(-60, 60) + (abs(i-5.5)*-10):.0f}")
    pts.append(f"{x1},1990")
    bands = "".join(f'<path d="M{x0} {ytop+80+k*70} L{x1} {ytop+60+k*70}" stroke="#000" stroke-width="6" opacity="0.08"/>' for k in range(10))
    return f'<g><polygon points="{" ".join(pts)}" fill="{col}"/>{bands}</g>'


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def reeds(x0, x1, y, h, n, col="#5a6a3a", seed=9):
    rnd = random.Random(seed)
    s = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.5, 1.1); lean = rnd.uniform(-14, 14)
        s += f'<path d="M{x:.0f} {y} q{lean/2:.0f} {-hh/2:.0f} {lean:.0f} {-hh:.0f}" stroke="{col}" stroke-width="3" fill="none"/>'
        if rnd.random() < 0.3:
            s += f'<ellipse cx="{x+lean:.0f}" cy="{y-hh:.0f}" rx="6" ry="10" fill="{col}"/>'
    return s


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


def sprout(x, y, s=1.0, col="#7c9a50"):
    """Young shoot."""
    return f'<path d="M{x} {y} q{-4*s} {-30*s} 0 {-56*s}" stroke="{shade_hex(col, 0.8)}" stroke-width="{5*s}" fill="none"/>' + "".join(f'<path d="M{x} {y-h*s} q{k*30*s} {-30*s} {k*46*s} {-6*s} q{-k*22*s} {16*s} {-k*46*s} {6*s} Z" fill="{col}"/>' for h, k in ((24, 1), (32, -1), (50, 1), (54, -1)))


def waterfall(x, y0, y1, w, col="#cfe0e2", seed=3):
    rnd = random.Random(seed)
    s = f'<path d="M{x-w/2} {y0} L{x+w/2} {y0} L{x+w*0.65} {y1} L{x-w*0.65} {y1} Z" fill="{col}" opacity="0.85"/>'
    s += "".join(f'<path d="M{x+rnd.uniform(-w/2,w/2):.0f} {y0+rnd.uniform(0,(y1-y0)*0.4):.0f} v{rnd.uniform(40,(y1-y0)*0.5):.0f}" stroke="#ffffff" stroke-width="3" opacity="0.5"/>' for _ in range(int(w / 5)))
    return s + f'<ellipse cx="{x}" cy="{y1}" rx="{w}" ry="{w*0.22}" fill="#f2f6f6" opacity="0.7" filter="url(#b8)"/>'


random.seed(8203)
HZ = 1270
top = ""
body = (hills(HZ, ("#b0bcbc","#acb898"), 9) + cliff(560, 1120, HZ-170, "#aca890", 5) + waterfall(800, HZ-80, HZ+270, 110, "#d8ecf0", 3) + f'<path d="M-20 {HZ+230} C300 {HZ+200} 560 {HZ+230} 1100 {HZ+240} V{H+20} H-20 Z" fill="#a8b480"/><path d="M330 {HZ+330} C440 {HZ+250} 960 {HZ+240} 1010 {HZ+320} C1050 {HZ+420} 900 {HZ+470} 640 {HZ+470} C400 {HZ+470} 260 {HZ+410} 330 {HZ+330} Z" fill="#94c0ca"/><path d="M430 {HZ+350} h180 M720 {HZ+400} h200 M520 {HZ+425} h140" stroke="#eaf6f6" stroke-width="5" opacity="0.7"/>' + glow_at(800, HZ+280, 200, 70, "#ffffff", 0.55) + reeds(300, 420, HZ+390, 130, 16, "#6e8450") + "".join(sprout(x, HZ+y, s) for x, y, s in ((120, 480, 1.4), (270, 580, 1.7), (470, 560, 1.3), (680, 590, 1.7), (900, 560, 1.4), (1010, 610, 1.6))))
svg = scene(3, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#a4b07c'), (1, '#66744c')], HZ, body, seed=227, glow=(540, HZ + -120, 660, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
