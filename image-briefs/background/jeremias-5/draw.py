# Draws the Jeremias 5 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def basket(x, y, s=1.0):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{24*s}" fill="#6a4a26"/>'
            f'<path d="M{x-70*s} {y} C{x-70*s} {y-36*s} {x+70*s} {y-36*s} {x+70*s} {y} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-60*s+i*12*s} {y-22*s} q4 10 0 20" stroke="#5a3a1a" stroke-width="2" fill="none"/>' for i in range(11)))


def birds(cx, cy, rx, ry, n, col="#5a4a3a", seed=4, s=1.0):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = cx + rnd.uniform(-rx, rx); y = cy + rnd.uniform(-ry, ry); k = rnd.uniform(0.6, 1.3) * s
        out += f'<path d="M{x-14*k:.0f} {y:.0f} q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0 q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0" stroke="{col}" stroke-width="{2.5*k:.1f}" fill="none"/>'
    return out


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


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def path_road(x0, y0, x1, y1, w0, w1, col="#c8b48e"):
    return (f'<path d="M{x0-w0/2} {y0} C{x0-w0/2+80} {y0-(y0-y1)*0.4} {x1-w1/2-60} {y1+(y0-y1)*0.3} {x1-w1/2} {y1} '
            f'L{x1+w1/2} {y1} C{x1+w1/2-60} {y1+(y0-y1)*0.3} {x0+w0/2+80} {y0-(y0-y1)*0.4} {x0+w0/2} {y0} Z" fill="{col}"/>')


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


random.seed(24005)
HZ = 1240
top = ''
body = house(150, HZ+260, 330, 330, '#9a7a64') + house(930, HZ+280, 330, 370, '#8e705c') + house(330, HZ+120, 170, 160, '#a4846c') + house(740, HZ+120, 180, 180, '#a08068') + path_road(540, HZ+90, 540, H, 60, 420, '#c09a7c') + basket(230, HZ+590, 1.9) + birds(520, 700, 260, 120, 7, '#5a3e40', 5, 1.4)
svg = scene(5, [(0, '#736589'), (0.45, '#c69582'), (0.7, '#f8cf88')], [(0, '#957857'), (1, '#5a472d')], HZ, body, seed=24005, glow=(820, HZ - 200, 560, '#ffe2a2'), top=top, far=('#84687a', 44), near=('#725a5a', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
