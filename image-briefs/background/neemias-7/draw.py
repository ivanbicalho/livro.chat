# Draws the Neemias 7 background (brief.md in this folder) as SVG.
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


def prop_lamp(x, y):
    return (f'<circle cx="{x}" cy="{y-60}" r="160" fill="#ffc870" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            f'<path d="M{x-50} {y} C{x-50} {y-30} {x+50} {y-30} {x+56} {y-10} L{x+76} {y-16} L{x+66} {y+6} C{x+34} {y+22} {x-34} {y+22} {x-50} {y} Z" fill="#8a5a32"/>'
            f'<path d="M{x+72} {y-18} C{x+66} {y-48} {x+82} {y-64} {x+76} {y-86} C{x+96} {y-64} {x+90} {y-38} {x+72} {y-18} Z" fill="#ffd27a"/>')


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


def scroll(x, y, s=1.0, col="#e8d8b0"):
    o = f'<path d="M{x-150*s} {y-60*s} C{x-60*s} {y-76*s} {x+60*s} {y-44*s} {x+150*s} {y-60*s} L{x+150*s} {y+60*s} C{x+60*s} {y+76*s} {x-60*s} {y+44*s} {x-150*s} {y+60*s} Z" fill="{col}"/>'
    for dx in (-150, 150):
        o += f'<rect x="{x+dx*s-16*s}" y="{y-84*s}" width="{32*s}" height="{168*s}" rx="{14*s}" fill="#cdb684"/><rect x="{x+dx*s-7*s}" y="{y-108*s}" width="{14*s}" height="{216*s}" rx="{6*s}" fill="#7a5230"/>'
    return o


def big_gate(x, y, w, h, wall="#cdb88e", wood="#7a5230", opened=True):
    """City or temple gate between two towers."""
    o = "".join(f'<rect x="{x+sg*w*0.72-w*0.24}" y="{y-h*1.25}" width="{w*0.48}" height="{h*1.25}" fill="{wall}"/>' + "".join(f'<rect x="{x+sg*w*0.72-w*0.24+k*w*0.17}" y="{y-h*1.25-26}" width="{w*0.1}" height="28" fill="{wall}"/>' for k in range(3)) for sg in (-1, 1))
    o += f'<rect x="{x-w*0.5}" y="{y-h*1.05}" width="{w}" height="{h*1.05}" fill="{shade_hex(wall,0.92)}"/><path d="M{x-w*0.34} {y} V{y-h*0.62} C{x-w*0.34} {y-h*0.92} {x+w*0.34} {y-h*0.92} {x+w*0.34} {y-h*0.62} V{y} Z" fill="#3e3022"/>'
    if opened:
        o += f'<path d="M{x-w*0.28} {y} V{y-h*0.6} C{x-w*0.28} {y-h*0.84} {x+w*0.28} {y-h*0.84} {x+w*0.28} {y-h*0.6} V{y} Z" fill="#f2deb0"/>'
        o += "".join(f'<path d="M{x+sg*w*0.34} {y} V{y-h*0.7} L{x+sg*w*0.2} {y-h*0.62} V{y-h*0.04} Z" fill="{wood}"/>' for sg in (-1, 1))
    else:
        o += "".join(f'<rect x="{x+dx}" y="{y-h*0.68}" width="{w*0.3}" height="{h*0.68}" fill="{wood}"/>' + "".join(f'<rect x="{x+dx}" y="{y-h*k}" width="{w*0.3}" height="{h*0.04}" fill="#b08a44"/>' for k in (0.15, 0.36, 0.57)) for dx in (-w*0.31, w*0.01))
    return o + "".join(f'<path d="M{x-w*0.96} {y-h*k} H{x+w*0.96}" stroke="#000" stroke-width="2" opacity="0.1"/>' for k in (0.2, 0.4, 0.6, 0.8, 1.0))


def city_wall(x0, x1, y, h, col="#c0ae8a"):
    """Finished wall with battlements."""
    return wall_path(x0, x1, y, h, col, seed=4) + "".join(f'<rect x="{x}" y="{y-h-22}" width="30" height="23" fill="{col}"/>' for x in range(int(x0), int(x1) - 20, 54))


def spear_lean(x, y, h, lean=40, col="#6a4a2c"):
    return f'<path d="M{x} {y} L{x+lean} {y-h}" stroke="{col}" stroke-width="9"/><path d="M{x+lean} {y-h-50} l-14 54 h28 Z" fill="#a4acb2"/>'


random.seed(727)
HZ = 1250
body = f'<circle cx="540" cy="{HZ-330}" r="76" fill="#fff2cc" opacity="0.95"/>' + city_wall(-40, 1120, HZ+230, 230, "#cdbd9a") + big_gate(540, HZ+232, 460, 430, "#d8c8a4", "#7e5634", opened=False) + f'<rect x="436" y="{HZ+70}" width="208" height="24" rx="6" fill="#5c5a58"/>'
body += f'<rect x="220" y="{HZ+450}" width="640" height="52" fill="#c4b290"/><rect x="270" y="{HZ+502}" width="60" height="90" fill="#a89674"/><rect x="750" y="{HZ+502}" width="60" height="90" fill="#a89674"/>' + scroll(520, HZ+380, 1.1) + prop_lamp(760, HZ+440) + spear_lean(60, HZ+470, 420, 20) + spear_lean(1000, HZ+470, 420, -20)
svg = scene(7, [(0, "#a0b4c8"), (0.42, "#e4e0d0"), (0.68, "#fae4b0")], [(0, "#c0aa80"), (1, "#8a7650")], HZ, body, glow=(540, HZ-330, 640, "#fff0c4"), seed=727, far=("#a8acac", 30), near=None, ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
