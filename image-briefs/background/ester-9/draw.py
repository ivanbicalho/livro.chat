# Draws the Ester 9 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920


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


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def moon(x, y, r, col="#f4f0e0"):
    return (f'<circle cx="{x}" cy="{y}" r="{r*3}" fill="{col}" opacity="0.12" filter="url(#b20)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><circle cx="{x+r*0.3}" cy="{y-r*0.2}" r="{r*0.18}" fill="#000" opacity="0.06"/>')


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


def basket(x, y, s=1.0):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{24*s}" fill="#6a4a26"/>'
            f'<path d="M{x-70*s} {y} C{x-70*s} {y-36*s} {x+70*s} {y-36*s} {x+70*s} {y} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-60*s+i*12*s} {y-22*s} q4 10 0 20" stroke="#5a3a1a" stroke-width="2" fill="none"/>' for i in range(11)))


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


def basket_bread(x, y, s=1.0):
    return (f'<path d="M{x-90*s} {y-60*s} L{x-70*s} {y} L{x+70*s} {y} L{x+90*s} {y-60*s} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-80*s+i*16*s} {y-56*s} l{4*s} {54*s}" stroke="#5a3a1a" stroke-width="{2*s:.1f}"/>' for i in range(11))
            + loaves(x + 40 * s, y - 66 * s, 4, 0.9 * s))


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def goblet(x, y, s=1.0, col="#c89c44", wine="#6a2436"):
    return (f'<path d="M{x-40*s} {y-108*s} H{x+40*s} C{x+38*s} {y-48*s} {x+20*s} {y-36*s} {x+6*s} {y-34*s} V{y-12*s} H{x+28*s} V{y} H{x-28*s} V{y-12*s} H{x-6*s} V{y-34*s} C{x-20*s} {y-36*s} {x-38*s} {y-48*s} {x-40*s} {y-108*s} Z" fill="{col}"/>'
            f'<ellipse cx="{x}" cy="{y-107*s}" rx="{40*s}" ry="{9*s}" fill="{wine}"/>')


random.seed(749)
HZ = 1240
body = stars(80, 40, 900, 749) + moon(770, 330, 68) + "".join(house(x, HZ+110, w, h, c, "#ffd48a") for x, w, h, c in ((90, 210, 190, "#7e6a78"), (330, 180, 150, "#8a7480"), (560, 200, 210, "#7a6674"), (800, 190, 160, "#88727e"), (1010, 190, 200, "#7e6a78")))
body += f'<path d="M-20 {HZ-150} C200 {HZ-70} 340 {HZ-70} 540 {HZ-130} C740 {HZ-70} 900 {HZ-70} 1100 {HZ-150}" stroke="#5a4650" stroke-width="5" fill="none"/>' + "".join(glow_at(x, HZ+y, 90, 90, "#ffd080", 0.7) + f'<ellipse cx="{x}" cy="{HZ+y}" rx="17" ry="22" fill="#ffd890"/>' for x, y in ((130, -80), (290, -58), (440, -76), (640, -76), (800, -56), (960, -84)))
body += glow_at(540, HZ+420, 620, 240, "#ffc880", 0.4) + f'<rect x="60" y="{HZ+410}" width="960" height="50" fill="#94683e"/><path d="M130 {HZ+460} V{H} M950 {HZ+460} V{H}" stroke="#704a2a" stroke-width="44"/><path d="M340 {HZ+410} H740 L720 {HZ+530} H360 Z" fill="#e8dcc4"/><path d="M362 {HZ+510} H722" stroke="#8a4a6a" stroke-width="10"/>'
body += loaves(210, HZ+404, 4, 1.4, "#e8cc98") + goblet(420, HZ+410, 1.0) + basket_bread(560, HZ+404, 1.3) + goblet(700, HZ+410, 1.0) + "".join(f'<circle cx="{x}" cy="{HZ+y}" r="30" fill="#a8404a"/><path d="M{x-9} {HZ+y-28} l4 -14 l5 9 l5 -9 l4 14 Z" fill="#8a323c"/>' for x, y in ((820, 380), (880, 380), (850, 334))) + basket(280, HZ+620, 1.5) + basket(800, HZ+620, 1.5)
svg = scene(9, [(0, "#2e3460"), (0.42, "#64588a"), (0.7, "#b4849a")], [(0, "#6e5a64"), (1, "#3e303c")], HZ, body, seed=749, far=("#4e4874", 40), near=None, ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
