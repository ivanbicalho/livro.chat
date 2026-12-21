# Draws the Jó 41 background (brief.md in this folder) as SVG.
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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def river(y0, y1, top="#9aa8b0", bottom="#6a7a84", seed=5):
    rnd = random.Random(seed)
    s = f'<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    s += f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#riv)"/>'
    for _ in range(28):
        yy = rnd.uniform(y0 + 6, y1 - 6); xx = rnd.uniform(0, W); ll = rnd.uniform(30, 140)
        s += f'<path d="M{xx:.0f} {yy:.0f} h{ll:.0f}" stroke="#eef2f0" stroke-width="2" opacity="{rnd.uniform(0.15,0.4):.2f}"/>'
    return s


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def leviathan(x, y, s=1.0, col="#3e5e5c", fire=True):
    """Leviathan: scaled back rising from the water, crocodile-like head, facing right."""
    d = shade_hex(col, 0.7)
    o = f'<path d="M{x-420*s} {y} C{x-380*s} {y-70*s} {x-330*s} {y-70*s} {x-290*s} {y} Z M{x-270*s} {y} C{x-210*s} {y-130*s} {x-110*s} {y-130*s} {x-50*s} {y} Z" fill="{col}"/>'
    o += f'<path d="M{x-20*s} {y} C{x-10*s} {y-130*s} {x+40*s} {y-190*s} {x+110*s} {y-190*s} C{x+150*s} {y-200*s} {x+180*s} {y-176*s} {x+330*s} {y-150*s} L{x+340*s} {y-132*s} L{x+170*s} {y-128*s} L{x+326*s} {y-104*s} L{x+310*s} {y-90*s} C{x+220*s} {y-86*s} {x+150*s} {y-84*s} {x+120*s} {y} Z" fill="{col}"/>'
    for i in range(9):
        o += f'<path d="M{x+(-256+i*24)*s} {y-(24+92*math.sin((i+0.6)/9.2*3.14))*s} l{12*s} {-26*s} l{12*s} {24*s} Z" fill="{d}"/>'
    for i in range(7):
        o += f'<path d="M{x+(190+i*20)*s} {y-(129)*s} l{6*s} {13*s} l{6*s} {-13*s} Z" fill="#e8e0cc"/>'
    for r_ in range(4):
        o += "".join(f'<path d="M{x+(4+r_*8+c*22)*s} {y-(20+r_*28)*s} q{10*s} {-14*s} {20*s} 0" stroke="{d}" stroke-width="{4*s}" fill="none"/>' for c in range(5 - r_ // 2))
    o += f'<circle cx="{x+138*s}" cy="{y-168*s}" r="{10*s}" fill="#ffc860"/><circle cx="{x+140*s}" cy="{y-168*s}" r="{4*s}" fill="#1a1614"/>'
    if fire:
        o += glow_at(x + 390*s, y - 118*s, 170*s, 90*s, "#ffb050", 0.75) + "".join(f'<circle cx="{x+random.uniform(330,470)*s:.0f}" cy="{y-random.uniform(80,190)*s:.0f}" r="{random.uniform(2,6)*s:.1f}" fill="#ffd890"/>' for _ in range(22))
    return o


random.seed(791)
HZ = 1230
body = stars(60, 30, 700, 791) + river(HZ+10, H, "#3e5e6c", "#12283a", 791) + leviathan(480, HZ+300, 1.15, "#5e8a84") + "".join(f'<path d="M{x} {HZ+y} q60 -34 120 0 t120 0 t120 0" stroke="#a8c8d0" stroke-width="{w}" fill="none" opacity="0.5"/>' for x, y, w in ((-60, 310, 7), (300, 326, 8), (700, 306, 7), (60, 410, 6), (520, 440, 7), (820, 400, 6), (-40, 540, 6), (400, 570, 6), (760, 550, 6))) + f'<path d="M-20 {HZ+300} C40 {HZ+290} 80 {HZ+306} 120 {HZ+298}" stroke="#e8f4f4" stroke-width="12" fill="none" opacity="0.6"/>'
svg = scene(41, [(0, "#141e32"), (0.45, "#2e4258"), (0.72, "#5e7480")], [(0, "#2e4a5a"), (1, "#12283a")], HZ, body, seed=791, far=None, near=None, ground_op=0.02)
(Path(__file__).parent / 'image.svg').write_text(svg)
