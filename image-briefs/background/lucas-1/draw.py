# Draws the Lucas 1 background (brief.md in this folder) as SVG.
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


def drape(x0, x1, y, sag, col):
    """Hanging cloth between two points (palace hangings)."""
    return f'<path d="M{x0} {y} C{x0+(x1-x0)*0.3} {y+sag} {x0+(x1-x0)*0.7} {y+sag} {x1} {y} V{y-60} H{x0} Z" fill="{col}"/>' + "".join(f'<path d="M{x0+(x1-x0)*k/8:.0f} {y-60} V{y+sag*0.7*(1-((k-4)/4)**2):.0f}" stroke="#000" stroke-width="4" opacity="0.1"/>' for k in range(1, 8))


def incense_altar(x, y, s=1.0, col="#c89a48"):
    d = shade_hex(col, 0.75)
    return (f'<path d="M{x-60*s} {y} V{y-150*s} H{x+60*s} V{y} Z" fill="{col}"/><path d="M{x+20*s} {y} V{y-150*s} H{x+60*s} V{y} Z" fill="{d}"/><rect x="{x-74*s}" y="{y-168*s}" width="{148*s}" height="{22*s}" fill="{shade_hex(col, 1.12)}"/>'
            + "".join(f'<path d="M{x+k*74*s} {y-168*s} l{k*6*s} {-34*s} l{-k*24*s} {34*s} Z" fill="{col}"/>' for k in (-1, 1)) + f'<rect x="{x-60*s}" y="{y-80*s}" width="{120*s}" height="{8*s}" fill="{d}"/><ellipse cx="{x}" cy="{y-168*s}" rx="{44*s}" ry="{9*s}" fill="#5a2a18"/><ellipse cx="{x}" cy="{y-170*s}" rx="{30*s}" ry="{6*s}" fill="#ffb060"/>')


def lampstand(x, y, s=1.0, col="#c8a04a"):
    out = f'<path d="M{x} {y} V{y-260*s}" stroke="{col}" stroke-width="{10*s}"/>'
    out += f'<path d="M{x-50*s} {y} L{x+50*s} {y} L{x+20*s} {y-30*s} L{x-20*s} {y-30*s} Z" fill="{col}"/>'
    for k in (1, 2, 3):
        r = 46 * k * s
        out += f'<path d="M{x-r} {y-260*s} C{x-r} {y-260*s+r*1.1} {x+r} {y-260*s+r*1.1} {x+r} {y-260*s}" stroke="{col}" stroke-width="{8*s}" fill="none"/>'
    for k in range(-3, 4):
        fx = x + 46 * k * s
        out += f'<circle cx="{fx}" cy="{y-275*s}" r="{30*s}" fill="#ffd890" opacity="0.4" filter="url(#b8)"/>'
        out += f'<path d="M{fx} {y-264*s} C{fx-8*s} {y-276*s} {fx} {y-290*s} {fx} {y-296*s} C{fx+8*s} {y-284*s} {fx+8*s} {y-274*s} {fx} {y-264*s} Z" fill="#ffe8a8"/>'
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


def side_column(x, hz, w=90, col="#c8b48c"):
    o = f'<rect x="{x-w/2}" y="0" width="{w}" height="{hz+120}" fill="{col}"/><rect x="{x+w*0.1}" y="0" width="{w*0.34}" height="{hz+120}" fill="#000" opacity="0.1"/><rect x="{x-w*0.75}" y="{hz+100}" width="{w*1.5}" height="40" fill="{shade_hex(col,0.85)}"/>'
    return o + f'<path d="M{x-w*0.5} 250 C{x-w*1.3} 230 {x-w*1.2} 130 {x-w*0.7} 150 M{x+w*0.5} 250 C{x+w*1.3} 230 {x+w*1.2} 130 {x+w*0.7} 150" stroke="{shade_hex(col,0.85)}" stroke-width="22" fill="none"/><rect x="{x-w*0.9}" y="90" width="{w*1.8}" height="40" fill="{shade_hex(col,0.85)}"/>'


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


random.seed(3753)
HZ = 1270
top = ""
body = ""
top = drape(0, 1080, 40, 130, "#5e2e40")
body += side_column(60, HZ+90, 110, "#b8a078") + side_column(1020, HZ+90, 110, "#b8a078") + incense_altar(540, HZ+430, 1.5) + lampstand(250, HZ+420, 1.0) + smoke(540, HZ+130, 620, 14)
svg = scene(1, [(0, '#33302f'), (0.4, '#544638'), (0.7, '#786048')], [(0, '#5e4a36'), (1, '#3a2c20')], HZ, body, seed=762, glow=(540, HZ +120, 720, '#f8c880'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
