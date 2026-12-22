# Draws the 2 Coríntios 8 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


def coin_bag(x, y, s=1.0, col="#a88458"):
    """Tied leather purse with a few coins beside it."""
    o = "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{19*s}" ry="{8*s}" fill="{c}" stroke="#8a6a2a" stroke-width="{2*s}"/>' for dx, dy, c in ((92, 0, "#d8b04c"), (128, 4, "#c8c4b8"), (108, -11, "#e0bc5c"), (-88, 2, "#d8b04c")))
    return o + f'<g transform="translate({x} {y}) scale({s})"><path d="M-22 -104 C-90 -70 -78 6 -40 8 H40 C78 6 90 -70 22 -104 Z" fill="{col}"/><path d="M-20 -104 L-40 -138 Q0 -122 40 -138 L20 -104 Z" fill="{shade_hex(col, 0.86)}"/><path d="M-24 -104 H24" stroke="#5a3e26" stroke-width="9" stroke-linecap="round"/></g>'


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


def scale_big(x, y, s=1.0, col="#a8823e", tilt=8):
    o = f'<path d="M{x-10*s} {y} V{y-330*s} H{x+10*s} V{y} Z" fill="{col}"/><rect x="{x-70*s}" y="{y-16*s}" width="{140*s}" height="{18*s}" rx="{6*s}" fill="{shade_hex(col,0.8)}"/><g transform="rotate({tilt} {x} {y-330*s})"><path d="M{x-170*s} {y-330*s} H{x+170*s}" stroke="{col}" stroke-width="{14*s}" stroke-linecap="round"/></g><circle cx="{x}" cy="{y-330*s}" r="{15*s}" fill="{shade_hex(col,1.2)}"/>'
    dy = 170 * math.sin(math.radians(tilt))
    for sg in (-1, 1):
        px, py = x + sg * 168 * s, y - (330 - sg * dy) * s
        o += f'<path d="M{px} {py} L{px-54*s} {py+130*s} M{px} {py} L{px+54*s} {py+130*s}" stroke="{shade_hex(col,0.8)}" stroke-width="{4*s}"/><path d="M{px-62*s} {py+130*s} H{px+62*s} C{px+50*s} {py+168*s} {px-50*s} {py+168*s} {px-62*s} {py+130*s} Z" fill="{col}"/>'
    return o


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


def window(x, y, w, h, sky=("#f8dca8", "#f4c088")):
    return (f'<linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
            f'<rect x="{x-w/2-26}" y="{y-26}" width="{w+52}" height="{h+52}" fill="#8a7450"/><rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" fill="url(#win)"/>'
            f'<path d="M{x-w/2} {y+h} C{x-w/4} {y+h-60} {x} {y+h-36} {x+w/4} {y+h-70} L{x+w/2} {y+h-40} V{y+h} Z" fill="#a88a70" opacity="0.8"/>')


random.seed(7308)
HZ = 1270
top = ""
body = (interior("#cbb292", "#a88c6c", HZ+210, "#84694a") + window(760, HZ-60, 300, 300, ("#c4d8dc", "#f0e4bc")) + board(HZ+430, 60, 1020, "#7a5636", 190) + scale_big(330, HZ+400, 0.95, "#a8823e", 0) + coin_bag(680, HZ+410, 1.05) + coin_bag(900, HZ+412, 0.8, "#96744c"))
svg = scene(8, [(0, '#7c6450'), (0.4, '#a08464'), (0.7, '#c0a078')], [(0, '#a8886a'), (1, '#6e543c')], HZ, body, seed=329, glow=(720, HZ + -160, 620, '#f8d8a0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
