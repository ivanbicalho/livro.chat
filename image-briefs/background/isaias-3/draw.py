# Draws the Isaías 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def broken_wall(x0, x1, y, h, col="#8a7e6e", seed=3):
    """City wall with gaps and a ragged top."""
    r = random.Random(seed)
    o = ""
    x = x0
    while x < x1:
        w = r.randint(70, 130)
        hh = h * r.choice((1, 0.9, 0.75, 0.4, 0.2))
        o += wall_path(x, min(x + w, x1), y, hh, shade_hex(col, r.uniform(0.93, 1.05)), seed=r.randint(1, 999))
        x += w
    return o + stones((x0 + x1) / 2, y + 26, (x1 - x0) * 0.9, 46, int((x1 - x0) / 14), [shade_hex(col, f) for f in (0.85, 1.0, 1.12)], seed)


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


def garment(x, y, w, h, col="#e4dcc8"):
    return (f'<path d="M{x-w/2-40} {y-h-10} L{x+w/2+40} {y-h-10}" stroke="#4a3a2a" stroke-width="4"/>'
            f'<path d="M{x-w/2} {y-h} L{x+w/2} {y-h} L{x+w/2-10} {y} L{x-w/2+10} {y} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x-w/2+i*w/6:.0f} {y-h} V{y}" stroke="#000" stroke-width="2" opacity="0.1"/>' for i in range(1, 6)))


def gems(x, y, n=14, spread=150, seed=4):
    r = random.Random(seed)
    return "".join(f'<path d="M{(px:=x+r.uniform(-spread,spread)):.0f} {(py:=y+r.uniform(-16,16)):.0f} l{(k:=r.uniform(9,16)):.0f} {-k*0.8:.0f} l{k:.0f} {k*0.8:.0f} l{-k:.0f} {k*1.1:.0f} Z" fill="{r.choice(["#a8444a","#3e7a68","#3e5a9a","#c89a3e","#7a4a86","#e8e0cc"])}"/>' for _ in range(n))


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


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


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


random.seed(23003)
HZ = 1240
top = ''
body = broken_wall(-20, 460, HZ+300, 320, '#8a705c', 5) + big_gate(900, HZ+300, 340, 420, '#a08468', '#5a3a28') + garment(260, HZ+400, 200, 170, '#8a4a5a') + gems(620, HZ+560, 18, 260, 5) + jar(850, HZ+560, 1.2, '#c0a070')
svg = scene(3, [(0, '#6c627a'), (0.45, '#b7907f'), (0.7, '#e7c687')], [(0, '#826f58'), (1, '#493d2c')], HZ, body, seed=23003, glow=(260, HZ - 200, 560, '#f8de9f'), top=top, far=('#77636f', 44), near=('#655555', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
