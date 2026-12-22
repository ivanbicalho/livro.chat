# Draws the Salmos 47 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def horn(x, y, s=1.0, col="#d8c49a"):
    return (f'<path d="M{x} {y} C{x+40*s} {y-10*s} {x+90*s} {y-40*s} {x+110*s} {y-100*s} L{x+128*s} {y-96*s} C{x+110*s} {y-30*s} {x+50*s} {y+14*s} {x} {y+18*s} Z" fill="{col}"/>'
            f'<path d="M{x+20*s} {y+4*s} l{8*s} {12*s} M{x+50*s} {y-8*s} l{8*s} {12*s} M{x+80*s} {y-30*s} l{10*s} {10*s}" stroke="{shade_hex(col,0.7)}" stroke-width="{3*s:.1f}"/>')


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


def shield(x, y, s=1.0, col="#b08a44", rim="#7a5a26"):
    """Round shield standing on the ground."""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{10*s}" fill="#000" opacity="0.18"/><circle cx="{x}" cy="{y-66*s}" r="{62*s}" fill="{col}" stroke="{rim}" stroke-width="{8*s}"/>'
            f'<circle cx="{x}" cy="{y-66*s}" r="{38*s}" fill="none" stroke="{rim}" stroke-width="{3*s}" opacity="0.6"/><circle cx="{x}" cy="{y-66*s}" r="{16*s}" fill="{shade_hex(col,1.25)}"/>')


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def throne(x, y, s=1.0, col="#e4d8bc", gold="#c89c40", cloth="#6a3a5a"):
    o = "".join(f'<rect x="{x-(130+k*36)*s}" y="{y-(3-k)*26*s}" width="{(260+k*72)*s}" height="{27*s}" fill="{shade_hex(col,0.98-k*0.08)}"/>' for k in range(3))
    b = y - 78 * s
    o += f'<path d="M{x-80*s} {b} V{b-270*s} C{x-70*s} {b-320*s} {x+70*s} {b-320*s} {x+80*s} {b-270*s} V{b} Z" fill="{gold}"/><path d="M{x-62*s} {b-20*s} V{b-260*s} C{x-54*s} {b-296*s} {x+54*s} {b-296*s} {x+62*s} {b-260*s} V{b-20*s} Z" fill="{cloth}"/>'
    o += f'<rect x="{x-96*s}" y="{b-100*s}" width="{192*s}" height="{26*s}" fill="{shade_hex(gold,1.1)}"/><rect x="{x-96*s}" y="{b-76*s}" width="{20*s}" height="{76*s}" fill="{shade_hex(gold,0.85)}"/><rect x="{x+76*s}" y="{b-76*s}" width="{20*s}" height="{76*s}" fill="{shade_hex(gold,0.85)}"/>'
    o += f'<rect x="{x-104*s}" y="{b-160*s}" width="{26*s}" height="{64*s}" rx="6" fill="{shade_hex(gold,0.92)}"/><rect x="{x+78*s}" y="{b-160*s}" width="{26*s}" height="{64*s}" rx="6" fill="{shade_hex(gold,0.92)}"/>'
    return o


def trumpet(x, y, s=1.0, ang=0, col="#cfd2d4"):
    return (f'<g transform="rotate({ang} {x} {y})"><path d="M{x} {y-5*s} L{x+260*s} {y-8*s} L{x+300*s} {y-40*s} L{x+300*s} {y+40*s} L{x+260*s} {y+8*s} L{x} {y+5*s} Z" fill="{col}"/>'
            f'<rect x="{x-10*s}" y="{y-8*s}" width="{16*s}" height="{16*s}" rx="3" fill="#a8acb0"/><path d="M{x+120*s} {y-7*s} V{y+7*s}" stroke="#a8acb0" stroke-width="{6*s:.1f}"/></g>')


random.seed(2047)
HZ = 1240
top = ''
body = glow_at(540, HZ-40, 420, 380, "#fff6d8", 0.8) + throne(540, HZ+60, 0.8) + cloud(380, HZ+70, 2.4, "#fff6e4", 0.9) + cloud(700, HZ+80, 2.4, "#fff6e4", 0.9) + cloud(540, HZ+110, 2.6, "#fffaf0", 0.9) + horn(240, HZ+500, 2.4) + horn(560, HZ+540, 2.6) + trumpet(780, HZ+470, 1.4, -24) + shield(120, HZ+330, 1.3) + shield(960, HZ+330, 1.3)
svg = scene(47, [(0, '#b89a72'), (0.45, '#e2c48c'), (0.7, '#f8e2aa')], [(0, '#c0a062'), (1, '#7e6438')], HZ, body, seed=2047, glow=(int(540), HZ + (-220), 600, '#fff0c0'), top=top, far=('#b89c78', 44), near=('#a88a5c', 22), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
