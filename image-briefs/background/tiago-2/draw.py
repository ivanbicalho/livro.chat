# Draws the Tiago 2 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def arch_window(x, y, w, h, light="#dce4e8", frame="#8a7458"):
    """Tall arched opening with light behind it."""
    return (f'<path d="M{x-w/2-16} {y} V{y-h*0.72} Q{x} {y-h*1.2} {x+w/2+16} {y-h*0.72} V{y} Z" fill="{frame}"/><path d="M{x-w/2} {y-10} V{y-h*0.7} Q{x} {y-h*1.1} {x+w/2} {y-h*0.7} V{y-10} Z" fill="{light}"/>')


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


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


def couch(x, y, s=1.0, col="#c89c44", cloth="#7e3a5a"):
    """Banquet couch."""
    return (f'<path d="M{x-190*s} {y} V{y-130*s} C{x-190*s} {y-180*s} {x-140*s} {y-180*s} {x-136*s} {y-130*s} V{y-90*s} H{x+190*s} V{y} H{x+168*s} V{y-34*s} H{x-168*s} V{y} Z" fill="{col}"/>'
            f'<rect x="{x-140*s}" y="{y-116*s}" width="{328*s}" height="{44*s}" rx="{18*s}" fill="{cloth}"/><ellipse cx="{x-104*s}" cy="{y-128*s}" rx="{44*s}" ry="{24*s}" fill="{shade_hex(cloth, 1.35)}"/>')


def folded_cloth(x, y, s=1.0, cols=("#5a4a40", "#6e5a4a", "#80695a"), needle=False):
    """Stack of folded heavy cloth, optionally with a needle and thread on top."""
    o = "".join(f'<rect x="{x-(120-k*6)*s}" y="{y-(k+1)*38*s}" width="{(240-k*12)*s}" height="{36*s}" rx="{15*s}" fill="{c}"/><path d="M{x-(108-k*6)*s} {y-(k*38+19)*s} H{x+(96-k*6)*s}" stroke="#000" stroke-width="{3*s}" opacity="0.2"/>' for k, c in enumerate(cols))
    if needle:
        t = y - len(cols) * 38 * s
        o += f'<path d="M{x-60*s} {t-4*s} L{x+40*s} {t-26*s}" stroke="#d0d2d0" stroke-width="{5*s}" stroke-linecap="round"/><path d="M{x+38*s} {t-26*s} C{x+90*s} {t-60*s} {x+110*s} {t+10*s} {x+138*s} {t+40*s} S{x+150*s} {y-30*s} {x+190*s} {y-6*s}" stroke="#e8dcc0" stroke-width="{3*s}" fill="none"/>'
    return o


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


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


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


random.seed(45302)
HZ = 1270
top = ""
body = (interior("#d0b894", "#b89c78", HZ+230, "#8c7052") + arch_window(260, HZ+20, 200, 330, "#e4e8dc", "#a88e6c") + arch_window(820, HZ+20, 200, 330, "#e4e8dc", "#a88e6c") + f'<rect x="0" y="{HZ+150}" width="1080" height="34" fill="#c4b090"/><rect x="0" y="{HZ+184}" width="1080" height="60" fill="#a8947a"/>' + couch(290, HZ+320, 1.15) + f'<ellipse cx="800" cy="{HZ+335}" rx="130" ry="26" fill="#94805e"/>' + scale_big(800, HZ+330, 1.0, "#a8823e", 0) + coin_bag(200, HZ+580, 1.0) + folded_cloth(460, HZ+600, 0.9, ("#74507a", "#8a5c84", "#a87894")) + bowl(720, HZ+590, 1.0) + loaves(900, HZ+596, 2, 1.1))
svg = scene(2, [(0, '#8c745c'), (0.4, '#b09474'), (0.7, '#ccb08a')], [(0, '#b89a74'), (1, '#785e44')], HZ, body, seed=437, glow=(300, HZ + -160, 620, '#f8dca8'), top=top, far=None, near=None, ground_op=0.08)
(Path(__file__).parent / 'image.svg').write_text(svg)
