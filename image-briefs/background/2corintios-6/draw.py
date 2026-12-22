# Draws the 2 Coríntios 6 background (brief.md in this folder) as SVG.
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


def field(y0, y1, col, line, seed=4):
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for _ in range(int((y1 - y0) * 1.2)):
        x = rnd.uniform(0, W); y = rnd.uniform(y0 + 8, y1)
        hh = 6 + (y - y0) / (y1 - y0) * 24
        s += f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-3,3):.0f} {-hh:.0f}" stroke="{line}" stroke-width="{1+ (y-y0)/(y1-y0)*2:.1f}" opacity="0.6"/>'
    return s


def furrows(cx, y0, y1, col):
    return "".join(f'<path d="M{cx+k*34} {y0} Q{cx+k*58} {(y0+y1)/2:.0f} {cx+k*118} {y1}" stroke="{col}" stroke-width="{9+abs(k)*0.6:.1f}" fill="none" opacity="0.55"/>' for k in range(-12, 13))


def greek_temple(x, y, s=1.0, col="#e0d8c4", n=6):
    """Greek temple front: steps, columns, entablature and gable."""
    w = 60 * n * s
    o = "".join(f'<rect x="{x-w/2-(3-i)*12*s:.0f}" y="{y-(i+1)*12*s:.0f}" width="{w+(3-i)*24*s:.0f}" height="{12*s+1:.0f}" fill="{shade_hex(col, 0.84+0.05*i)}"/>' for i in range(3))
    o += f'<rect x="{x-w/2+10*s:.0f}" y="{y-236*s:.0f}" width="{w-20*s:.0f}" height="{200*s:.0f}" fill="{shade_hex(col, 0.6)}"/>'
    for i in range(n):
        cx = x - w/2 + (i + 0.5) * 60 * s
        o += f'<path d="M{cx-13*s:.0f} {y-36*s:.0f} L{cx-10*s:.0f} {y-226*s:.0f} H{cx+10*s:.0f} L{cx+13*s:.0f} {y-36*s:.0f} Z" fill="{col}"/><path d="M{cx+3*s:.0f} {y-36*s:.0f} V{y-226*s:.0f} H{cx+10*s:.0f} L{cx+13*s:.0f} {y-36*s:.0f} Z" fill="#000" opacity="0.1"/><rect x="{cx-17*s:.0f}" y="{y-238*s:.0f}" width="{34*s:.0f}" height="{13*s:.0f}" fill="{col}"/>'
    o += f'<rect x="{x-w/2-8*s:.0f}" y="{y-268*s:.0f}" width="{w+16*s:.0f}" height="{32*s:.0f}" fill="{shade_hex(col, 0.94)}"/><path d="M{x-w/2-16*s:.0f} {y-268*s:.0f} L{x} {y-350*s:.0f} L{x+w/2+16*s:.0f} {y-268*s:.0f} Z" fill="{col}"/><path d="M{x-w/2+26*s:.0f} {y-275*s:.0f} L{x} {y-334*s:.0f} L{x+w/2-26*s:.0f} {y-275*s:.0f} Z" fill="{shade_hex(col, 0.82)}"/>'
    return o


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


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


def yoke(x, y, s=1.0, col="#7a5432", broken=False):
    """Wooden double yoke lying on the ground."""
    half = f'<path d="M8 -8 C60 -16 80 -62 140 -62 C200 -62 220 -16 262 -22 L262 4 C216 10 200 -30 140 -30 C90 -30 66 18 8 18 Z" fill="{col}"/><path d="M96 -42 V62 Q140 96 184 62 V-42" stroke="{shade_hex(col, 0.75)}" stroke-width="11" fill="none"/>'
    if broken:
        half = half.replace('M8 -8', 'M8 -8 L22 0 L4 6 L20 12').replace(' Z"', ' L24 10 Z"', 1)
        return f'<g transform="translate({x} {y}) scale({s})"><g transform="translate(34 8) rotate(9)">{half}</g><g transform="translate(-34 0) rotate(-13) scale(-1 1)">{half}</g></g>'
    return f'<g transform="translate({x} {y}) scale({s})">{half}<g transform="scale(-1 1)">{half}</g><rect x="-14" y="-12" width="28" height="34" rx="6" fill="{shade_hex(col, 0.7)}"/></g>'


random.seed(7306)
HZ = 1270
top = ""
body = (peak(760, HZ+80, 720, 460, "#b4aea0", 5) + field(HZ+80, HZ+200, "#a8ac74", "#848a54", 4) + greek_temple(260, HZ+190, 0.85, "#e4dac4", 6) + ridge(HZ+190, 12, "#b8aa7c", 61) + furrows(640, HZ+300, H+20, "#8e7a50") + yoke(540, HZ+480, 1.45, "#7a5432"))
svg = scene(6, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#b8ac7c'), (1, '#7a7048')], HZ, body, seed=327, glow=(300, HZ + -80, 620, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
