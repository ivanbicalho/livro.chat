# Draws the Jeremias 22 background (brief.md in this folder) as SVG.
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


def interior(wall, floor, hz, line, tile=True):
    """Stone room: plain wall above, floor below."""
    o = f'<rect x="-10" y="-10" width="1100" height="{hz+10}" fill="{wall}"/>'
    o += f'<linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.22"/><stop offset="0.5" stop-color="#000" stop-opacity="0"/></linearGradient><rect x="-10" y="-10" width="1100" height="{hz+10}" fill="url(#wl)"/>'
    o += f'<rect x="-10" y="{hz}" width="1100" height="{H-hz+20}" fill="{floor}"/><rect x="-10" y="{hz-26}" width="1100" height="26" fill="{line}" opacity="0.5"/>'
    if tile:
        o += "".join(f'<path d="M540 {hz-300} L{k*180-540} {H+20}" stroke="{line}" stroke-width="3" opacity="0.25"/>' for k in range(13)).replace(f'M540 {hz-300}', f'M540 {hz-300}')
        o = o.replace('<path d="M540', '<path clip-path="url(#flr)" d="M540') + f'<clipPath id="flr"><rect x="0" y="{hz}" width="1080" height="{H-hz}"/></clipPath>'
        o += "".join(f'<path d="M0 {hz+d} H1080" stroke="{line}" stroke-width="3" opacity="0.25"/>' for d in (40, 100, 190, 320, 500))
    return o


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


def signet(x, y, s=1.0, gold="#cc9f45", gem="#8a3038"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{62*s}" ry="{54*s}" fill="none" stroke="{gold}" stroke-width="{20*s}"/><rect x="{x-38*s}" y="{y-92*s}" width="{76*s}" height="{54*s}" rx="{14*s}" fill="{shade_hex(gold, 1.1)}"/><rect x="{x-25*s}" y="{y-82*s}" width="{50*s}" height="{34*s}" rx="{8*s}" fill="{gem}"/>')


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


def window(x, y, w, h, sky=("#f8dca8", "#f4c088")):
    return (f'<linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
            f'<rect x="{x-w/2-26}" y="{y-26}" width="{w+52}" height="{h+52}" fill="#8a7450"/><rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" fill="url(#win)"/>'
            f'<path d="M{x-w/2} {y+h} C{x-w/4} {y+h-60} {x} {y+h-36} {x+w/4} {y+h-70} L{x+w/2} {y+h-40} V{y+h} Z" fill="#a88a70" opacity="0.8"/>')


random.seed(24022)
HZ = 1240
top = ''
body = interior('#b8704e', '#c09a6a', HZ, '#8a6444') + side_column(100, HZ+90, 120, '#8a5434') + side_column(980, HZ+90, 120, '#8a5434') + window(290, 640, 170, 260) + window(620, 640, 170, 260) + throne(540, HZ+320, 1.0, '#d8b888', '#c08a3a', '#6a3048') + signet(780, HZ+560, 1.7)
svg = scene(22, [(0, '#caae7f'), (0.45, '#f0d9a5'), (0.7, '#fdf2d3')], [(0, '#c7a66e'), (1, '#8c683d')], HZ, body, seed=24022, glow=(260, HZ - 200, 560, '#fff7df'), top=top, far=('#caae87', 44), near=('#b79a6e', 24), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
