# Draws the Atos 22 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def beam(x, y0, y1, w0, w1, col="#d8e4ff", op=0.3):
    """Soft shaft of light that fades towards the top."""
    i = f"bm{int(x)}_{int(y1)}"
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="1" stop-color="{col}" stop-opacity="{op}"/></linearGradient>'
            f'<path d="M{x-w0/2} {y0} L{x+w0/2} {y0} L{x+w1/2} {y1} L{x-w1/2} {y1} Z" fill="url(#{i})" filter="url(#b20)"/>')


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


def chain(x, y, s=1.0, n=6, col="#6e6e72"):
    """Fallen iron chain with open shackles."""
    o = "".join(f'<ellipse cx="{x+i*34*s}" cy="{y+math.sin(i*1.3)*12*s:.0f}" rx="{22*s}" ry="{(12 if i%2 else 7)*s}" fill="none" stroke="{shade_hex(col, 1 if i%2 else 0.75)}" stroke-width="{7*s}"/>' for i in range(n))
    return o + "".join(f'<path d="M{xx-26*s} {y-8*s} a{30*s} {30*s} 0 1 1 {8*s} {30*s}" stroke="{col}" stroke-width="{13*s}" fill="none"/>' for xx in (x - 40 * s, x + (n * 34 + 20) * s))


def city_wall(x0, x1, y, h, col="#c0ae8a"):
    """Finished wall with battlements."""
    return wall_path(x0, x1, y, h, col, seed=4) + "".join(f'<rect x="{x}" y="{y-h-22}" width="30" height="23" fill="{col}"/>' for x in range(int(x0), int(x1) - 20, 54))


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


def stairs(x, y, w, n, step=24, col="#d8ceb8", edge="#b4aa94"):
    o = ""
    for i in range(n):
        ww = w - i * 40
        o += f'<rect x="{x-ww/2}" y="{y-i*step}" width="{ww}" height="{step}" fill="{shade_hex(col, 1 - i*0.02)}"/><path d="M{x-ww/2} {y-i*step} h{ww}" stroke="{edge}" stroke-width="3"/>'
    return o


def stones(cx, cy, w, h, n, colors, seed):
    """A low heap of rough stones (altar, well rim)."""
    rnd = random.Random(seed)
    s = ""
    rows = max(1, int(h / 18))
    for r in range(rows):
        yy = cy - r * h / rows
        ww = w * (1 - r * 0.12)
        k = max(2, int(n / rows))
        for i in range(k):
            xx = cx - ww / 2 + (i + 0.5) * ww / k + rnd.uniform(-4, 4)
            rx = ww / k * 0.55; ry = h / rows * 0.6
            s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rnd.choice(colors)}"/>'
    return s


def tower(x, y, w, h, col="#a89a80"):
    return (f'<path d="M{x-w/2} {y} L{x-w*0.42} {y-h} L{x+w*0.42} {y-h} L{x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.46} {y-h} h{w*0.92} v{-14} h{-w*0.92} Z" fill="{shade_hex(col,0.9)}"/>'
            f'<rect x="{x-8}" y="{y-h*0.6}" width="16" height="26" fill="#2a2018"/>' + stones(x, y, w, h * 0.6, 20, [col, shade_hex(col, 0.9), shade_hex(col, 1.05)], int(x)))


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


random.seed(3095)
HZ = 1270
top = ""
body = ""
top = beam(540, 0, 1500, 60, 420, "#fff8dc", 0.45)
body += city_wall(-40, 1120, HZ+180, 260, "#c8baa0") + tower(110, HZ+200, 230, 480, "#b8aa90") + tower(970, HZ+200, 230, 480, "#b8aa90") + big_gate(540, HZ+180, 170, 190, "#c0b298", "#6a4e36") + stairs(540, HZ+180, 440, 11, 28, "#dccfb4", "#a89a7c") + chain(690, HZ+590, 1.3, 7, "#7a7672")
svg = scene(22, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#c4b494'), (1, '#8c7c60')], HZ, body, seed=104, glow=(540, HZ -600, 560, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
