# Draws the 1 Timóteo 1 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def anchor(x, y, s=1.0, col="#5e4632", ang=0):
    """Ancient wooden anchor with a lead stock."""
    return f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M0 0 V-260" stroke="{col}" stroke-width="22"/><path d="M-96 -70 Q-70 6 0 8 Q70 6 96 -70" stroke="{col}" stroke-width="20" fill="none" stroke-linecap="round"/><path d="M-112 -60 L-96 -104 L-74 -62 Z M112 -60 L96 -104 L74 -62 Z" fill="#8a8c8e"/><rect x="-92" y="-232" width="184" height="26" rx="5" fill="#8a8c8e"/><circle cx="0" cy="-272" r="17" fill="none" stroke="#8a7a60" stroke-width="9"/></g>'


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


def roman_ship(x, y, s=1.0, tilt=0, hull="#5e4432", sail="#e0d4b8", furled=False, broken=False):
    """Alexandrian grain ship: deep hull, curved stern with a swan's neck, one square sail."""
    o = f'<g transform="translate({x} {y}) rotate({tilt}) scale({s})">'
    o += '<path d="M10 -70 V-420" stroke="#4a3628" stroke-width="14"/>' if not broken else '<path d="M10 -70 L70 -260" stroke="#4a3628" stroke-width="14"/><path d="M60 -230 l90 60 M66 -250 l-40 70" stroke="#4a3628" stroke-width="6"/>'
    if not broken:
        o += '<path d="M-150 -390 H170" stroke="#4a3628" stroke-width="10"/>'
        if furled:
            o += "".join(f'<ellipse cx="{-120+i*52}" cy="-374" rx="30" ry="15" fill="{sail}"/>' for i in range(6))
        else:
            o += f'<path d="M-146 -384 H166 C190 -300 186 -200 158 -130 C60 -104 -40 -104 -136 -130 C-108 -210 -112 -300 -146 -384 Z" fill="{sail}"/>' + "".join(f'<path d="M{-90+i*52} -384 C{-66+i*52} -300 {-68+i*50} -200 {-84+i*50} -118" stroke="#000" stroke-width="3" fill="none" opacity="0.12"/>' for i in range(5))
        o += '<path d="M10 -420 L-210 -96 M10 -420 L230 -100" stroke="#4a3628" stroke-width="3" opacity="0.7"/>'
    o += f'<path d="M-262 -150 C-240 -150 -236 -120 -214 -84 C-120 -58 120 -58 226 -96 L252 -130 C246 -50 200 14 140 24 H-130 C-200 14 -236 -50 -246 -110 C-250 -130 -270 -130 -262 -150 Z" fill="{hull}"/>'
    o += '<path d="M-224 -52 C-120 -28 120 -28 226 -62 M-206 -22 C-100 0 110 0 206 -32" stroke="#000" stroke-width="4" fill="none" opacity="0.2"/><path d="M-196 -100 L-236 30" stroke="#3e2c20" stroke-width="13"/>'
    if broken:
        o += '<path d="M140 24 L96 -20 L130 -44 L88 -74 L226 -96 L252 -130 L300 40 Z" fill="#6a94a0" opacity="0.92"/>'
    return o + '</g>'


def rope(x0, y0, x1, y1, sag=60, col="#9a7c50", w=12):
    return (f'<path d="M{x0} {y0} Q{(x0+x1)/2} {(y0+y1)/2+sag} {x1} {y1}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x0} {y0} Q{(x0+x1)/2} {(y0+y1)/2+sag} {x1} {y1}" stroke="{shade_hex(col, 0.65)}" stroke-width="{w*0.8}" fill="none" stroke-dasharray="4 12"/>')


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


def sun(x, y, r, col="#fff0c4", op=0.9):
    """Low sun with a soft edgeless halo."""
    return glow_at(x, y, r * 4.5, r * 4.5, col, 0.5) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="{op}"/>'


def waves(y0, y1, col, hl="#dfeaea", amp=16, n=6, seed=4):
    """Rows of sea waves, closer together towards the horizon."""
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for i in range(n):
        t = (i + 0.4) / n
        y = y0 + (y1 - y0) * t ** 1.5; a = amp * (0.3 + t); l = 60 + 150 * t; x = -l * rnd.random() - 40
        d = f"M{x:.0f} {y:.0f}"
        while x < W + 60:
            d += f" q{l*0.5:.0f} {-a*1.8:.0f} {l:.0f} 0"; x += l
        s += f'<path d="{d} V{y1} H-60 Z" fill="{shade_hex(col, 1 - 0.07 * (i % 2) - 0.03 * i)}"/><path d="{d}" stroke="{hl}" stroke-width="{1.5+3*t:.1f}" fill="none" opacity="0.4"/>'
    return s


random.seed(8001)
HZ = 1270
top = ""
body = (sun(780, HZ+10, 80) + waves(HZ+14, HZ+300, "#8ca0b4", "#f4e4d8", 9, 7, 5) + glow_at(780, HZ+140, 130, 150, "#ffe4b8", 0.45) + roman_ship(300, HZ+230, 0.8, 17, "#4e3a30", "#cdbfa8", True) + ridge(HZ+300, 14, "#ccb68e", 61) + f'<g transform="rotate(8 600 {HZ+470})"><rect x="480" y="{HZ+455}" width="250" height="26" fill="#7a5c44"/></g><g transform="rotate(-14 250 {HZ+560})"><rect x="150" y="{HZ+545}" width="210" height="24" fill="#6a4e3a"/></g>' + anchor(850, HZ+590, 1.0, "#5e4632", 14) + rope(790, HZ+345, 520, HZ+620, 70, "#a88c60", 9))
svg = scene(1, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#ccb48c'), (1, '#8c7654')], HZ, body, seed=25, glow=(760, HZ + -40, 700, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
