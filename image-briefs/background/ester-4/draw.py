# Draws the Ester 4 background (brief.md in this folder) as SVG.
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


def stairs(x, y, w, n, step=24, col="#d8ceb8", edge="#b4aa94"):
    o = ""
    for i in range(n):
        ww = w - i * 40
        o += f'<rect x="{x-ww/2}" y="{y-i*step}" width="{ww}" height="{step}" fill="{shade_hex(col, 1 - i*0.02)}"/><path d="M{x-ww/2} {y-i*step} h{ww}" stroke="{edge}" stroke-width="3"/>'
    return o


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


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


random.seed(744)
HZ = 1250
body = "".join(cloud(x, y, s, "#ccd0d4", 0.35) for x, y, s in ((220, 260, 2.0), (840, 180, 2.1))) + beam(540, 0, HZ+200, 60, 420, "#f8ecd0", 0.4) + wall_path(-40, 1120, HZ+190, 230, "#9c9a96", seed=744) + f'<rect x="-40" y="{HZ+30}" width="1160" height="40" fill="#5a7488" opacity="0.7"/>' + big_gate(540, HZ+192, 440, 430, "#aaa69c", "#5a4636", opened=False)
body += stairs(540, HZ+210, 480, 4, 28, "#b0aca2", "#8c887e")
body += f'<path d="M250 {HZ+540} C290 {HZ+450} 420 {HZ+430} 520 {HZ+456} C620 {HZ+440} 720 {HZ+480} 750 {HZ+550} C620 {HZ+590} 380 {HZ+590} 250 {HZ+540} Z" fill="#5e5042"/>' + "".join(f'<path d="M{x} {HZ+470} l{(x-500)*0.12:.0f} 90" stroke="#3e342a" stroke-width="4" opacity="0.5"/>' for x in range(310, 720, 26))
body += "".join(f'<ellipse cx="{random.gauss(800,80):.0f}" cy="{random.gauss(HZ+580,16):.0f}" rx="{random.uniform(5,16):.0f}" ry="{random.uniform(3,7):.0f}" fill="{random.choice(("#8a8884","#b4b2ae","#6e6c6a"))}" opacity="0.8"/>' for _ in range(90)) + bowl(180, HZ+610, 1.2, "#8a5e42", "#5e4030")
svg = scene(4, [(0, "#6e7888"), (0.45, "#a0a6ac"), (0.7, "#d4cec0")], [(0, "#a09886"), (1, "#66605a")], HZ, body, seed=744, far=("#8a929a", 30), near=None, ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
