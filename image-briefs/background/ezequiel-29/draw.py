# Draws the Ezequiel 29 background (brief.md in this folder) as SVG.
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


def fish(x, y, s=1.0, col="#7a8a94"):
    return f'<ellipse cx="{x}" cy="{y}" rx="{24*s}" ry="{9*s}" fill="{col}" opacity="0.7"/><path d="M{x-22*s} {y} l{-14*s} {-9*s} l0 {18*s} Z" fill="{col}" opacity="0.7"/>'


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


def papyrus(x0, x1, y, h, n, col="#5a6a34", head="#7a8a44", seed=9):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.6, 1.1); lean = rnd.uniform(-30, 30)
        tx, ty = x + lean, y - hh
        out += f'<path d="M{x:.0f} {y} Q{x+lean*0.3:.0f} {y-hh*0.6:.0f} {tx:.0f} {ty:.0f}" stroke="{col}" stroke-width="4" fill="none"/>'
        out += "".join(f'<path d="M{tx:.0f} {ty:.0f} l{28*math.cos(math.radians(a)):.0f} {28*math.sin(math.radians(a)):.0f}" stroke="{head}" stroke-width="2.5"/>' for a in range(-170, -5, 14))
    return out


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


random.seed(26029)
HZ = 1240
top = ''
body = river(HZ+60, HZ+500, '#8aa898', '#5e8274', 29) + papyrus(-10, 240, HZ+540, 460, 16) + papyrus(880, 1090, HZ+500, 420, 14) + leviathan(560, HZ+330, 1.5, '#4e6a4e', False) + fish(360, HZ+590, 1.3) + fish(560, HZ+620, 1.1) + '<path d="M640 %d l130 -30 l20 26 l130 -60" stroke="#a89858" stroke-width="15" fill="none"/>' % (HZ+600)
svg = scene(29, [(0, '#a7c6c5'), (0.45, '#dfe6d7'), (0.7, '#f6efde')], [(0, '#aab380'), (1, '#6c794d')], HZ, body, seed=26029, glow=(820, HZ - 200, 560, '#fefaea'), top=top, far=('#a8b7a2', 44), near=('#97a482', 24), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
