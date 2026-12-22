# Draws the Isaías 15 background (brief.md in this folder) as SVG.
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


def ruins(x, y, s=1.0, col="#8a8070"):
    return "".join(f'<rect x="{x+dx*s}" y="{y-h*s}" width="{30*s}" height="{h*s}" fill="{col}"/>' for dx, h in ((0, 80), (40, 40), (80, 110), (130, 30), (170, 60))) + f'<rect x="{x-20*s}" y="{y-8*s}" width="{240*s}" height="{8*s}" fill="{col}"/>'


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


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


def stream(x0, x1, y, col="#8ab0bc"):
    return (f'<path d="M{x0} {y} C{(x0+x1)/2} {y-30} {(x0+x1)/2} {y+30} {x1} {y} L{x1} {y+50} C{(x0+x1)/2} {y+80} {(x0+x1)/2} {y+20} {x0} {y+50} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x0+i*60} {y+25} q20 -6 40 0" stroke="#e8f2f4" stroke-width="2" fill="none" opacity="0.5"/>' for i in range(int((x1-x0)/60))))


def willow(x, y, h, w, col="#7c8c5a", trunk="#5a4a38", seed=5):
    """Euphrates poplar / willow with hanging branches."""
    rnd = random.Random(seed)
    s = f'<path d="M{x-h*0.04} {y} C{x-h*0.02} {y-h*0.3} {x-h*0.05} {y-h*0.5} {x} {y-h*0.72} L{x+h*0.03} {y-h*0.72} C{x+h*0.02} {y-h*0.4} {x+h*0.04} {y-h*0.2} {x+h*0.06} {y} Z" fill="{trunk}"/>'
    s += f'<ellipse cx="{x}" cy="{y-h*0.78}" rx="{w*0.42}" ry="{h*0.2}" fill="{col}" filter="url(#leaf)"/>'
    for _ in range(70):
        px = x + rnd.uniform(-w * 0.46, w * 0.46); k = (px - x) / (w * 0.5); py = y - h * (0.94 - 0.2 * k * k); ln = h * rnd.uniform(0.3, 0.62)
        s += f'<path d="M{px:.0f} {py:.0f} q{k*30:.0f} {ln*0.3:.0f} {k*36+rnd.uniform(-8,8):.0f} {ln:.0f}" stroke="{shade_hex(col, rnd.uniform(0.75, 1.25))}" stroke-width="5" fill="none" opacity="0.8"/>'
    return s


random.seed(23015)
HZ = 1240
top = ''
body = cliff(520, 1120, HZ-60, '#7a5e58', 15) + ruins(700, HZ-40, 1.5, '#6a504a') + smoke(800, HZ-120, 620, 34) + smoke(930, HZ-90, 520, 24) + willow(170, HZ+380, 500, 420) + stream(0, W, HZ+520, '#a08a90')
svg = scene(15, [(0, '#706489'), (0.45, '#c78f80'), (0.7, '#fac785')], [(0, '#957356'), (1, '#5a432c')], HZ, body, seed=23015, glow=(260, HZ - 200, 560, '#ffdfa2'), top=top, far=('#84677b', 44), near=('#72595b', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
