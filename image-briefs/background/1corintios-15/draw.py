# Draws the 1 Coríntios 15 background (brief.md in this folder) as SVG.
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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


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


def road(x0, y0, x1, y1, w0, w1, col="#d0bc94"):
    m = (x0 + x1) / 2 + 120
    return f'<path d="M{x0-w0/2} {y0} C{m-w0*0.4} {y0+(y1-y0)*0.4} {m-w1*0.5} {y0+(y1-y0)*0.6} {x1-w1/2} {y1} L{x1+w1/2} {y1} C{m+w1*0.6} {y0+(y1-y0)*0.6} {m+w0*0.5} {y0+(y1-y0)*0.4} {x0+w0/2} {y0} Z" fill="{col}" opacity="0.8" filter="url(#b3)"/>'


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def sun(x, y, r, col="#fff0c4", op=0.9):
    """Low sun with a soft edgeless halo."""
    return glow_at(x, y, r * 4.5, r * 4.5, col, 0.5) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="{op}"/>'


def tomb(x, y, w, h, rock="#9a8e7a", open_=True, stone="#8a8070"):
    o = f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="{rock}"/>'
    o += f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="#000" filter="url(#ground)" opacity="0.3"/>'
    r = h * 0.42
    o += f'<path d="M{x-r*0.8} {y} L{x-r*0.8} {y-r*0.9} C{x-r*0.8} {y-r*1.7} {x+r*0.8} {y-r*1.7} {x+r*0.8} {y-r*0.9} L{x+r*0.8} {y} Z" fill="#1e1814"/>'
    if open_:
        sx = x + r * 1.9
        o += f'<circle cx="{sx}" cy="{y-r*1.05}" r="{r*1.05}" fill="{stone}"/><circle cx="{sx}" cy="{y-r*1.05}" r="{r*0.8}" fill="none" stroke="#000" stroke-width="4" opacity="0.12"/>'
    return o


def wheat(x,y,h,lean,col,head):
    tx=x+lean; ty=y-h
    s=f'<path d="M{x:.0f} {y} Q{x+lean*0.2:.0f} {y-h*0.6:.0f} {tx:.0f} {ty:.0f}" stroke="{col}" stroke-width="2.4" fill="none"/>'
    # ear: stacked grains drooping slightly
    ang=math.atan2(-(h*0.4),lean*0.8+0.01)
    for k in range(9):
        px=tx+math.cos(ang)*k*-7; py=ty+k*7.5
        for sd in (-1,1):
            s+=f'<ellipse cx="{px+sd*4:.0f}" cy="{py:.0f}" rx="3.2" ry="6" fill="{head}" transform="rotate({sd*25} {px+sd*4:.0f} {py:.0f})"/>'
    s+=f'<line x1="{tx:.0f}" y1="{ty:.0f}" x2="{tx+lean*0.1:.0f}" y2="{ty-40:.0f}" stroke="{head}" stroke-width="1.2"/>'
    return s


random.seed(7260)
HZ = 1270
top = ""
body = ""
top = stars(18, 60, 420, 31)
body += hills(HZ, ("#bcaeb0","#b4a898"), 9) + sun(720, HZ+10, 95) + ridge(HZ+80, 16, "#b0a47c", 61) + tomb(270, HZ+360, 560, 400, "#a89a84", True, "#8e806c") + road(400, HZ+350, 560, H+20, 90, 330, "#d8c69c") + "".join(wheat(x, HZ+y, h, l, "#a8904c", "#dcb45c") for x, y, h, l in ((800, 610, 300, 20), (850, 620, 350, -10), (900, 600, 320, 24), (950, 620, 370, 12), (1000, 610, 310, -14), (1040, 625, 340, 10), (760, 620, 240, -16)))
svg = scene(15, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#b0a47c'), (1, '#786c4c')], HZ, body, seed=281, glow=(720, HZ -20, 740, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
