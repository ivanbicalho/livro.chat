# Draws the Lamentações 2 background (brief.md in this folder) as SVG.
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


def blocks(x, y, s=1.0, col="#d4c6a4", rows=3, n=4):
    o = ""
    for r in range(rows):
        k = n - r
        for i in range(k):
            bx = x + (i - k / 2) * 92 * s
            o += f'<rect x="{bx:.0f}" y="{y-(r+1)*50*s:.0f}" width="{88*s:.0f}" height="{47*s:.0f}" fill="{shade_hex(col, 0.9+((i+r)%3)*0.06)}"/><rect x="{bx+8*s:.0f}" y="{y-(r+1)*50*s+7*s:.0f}" width="{72*s:.0f}" height="{33*s:.0f}" fill="none" stroke="#000" stroke-width="1.5" opacity="0.12"/>'
    return o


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


def bronze_pillar(x, y, h, w, col="#a8743a"):
    o = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x+w*0.14}" y="{y-h}" width="{w*0.3}" height="{h}" fill="#000" opacity="0.14"/><rect x="{x-w*0.36}" y="{y-h}" width="{w*0.14}" height="{h}" fill="#fff0c8" opacity="0.25"/>'
    o += f'<rect x="{x-w*0.7}" y="{y-w*0.4}" width="{w*1.4}" height="{w*0.4}" fill="{shade_hex(col,0.8)}"/>'
    o += f'<path d="M{x-w*0.5} {y-h} C{x-w*1.1} {y-h-w*0.5} {x-w*1.1} {y-h-w*1.3} {x-w*0.7} {y-h-w*1.7} L{x+w*0.7} {y-h-w*1.7} C{x+w*1.1} {y-h-w*1.3} {x+w*1.1} {y-h-w*0.5} {x+w*0.5} {y-h} Z" fill="{shade_hex(col,1.12)}"/>'
    o += "".join(f'<circle cx="{x-w*0.8+i*w*0.4:.1f}" cy="{y-h-w*0.25:.1f}" r="{w*0.17:.1f}" fill="{shade_hex(col,0.72)}"/>' for i in range(5))
    return o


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


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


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


def temple(x, y, s=1.0, col="#e0d2b0", dark="#8a7450", bronze="#a8743a", pillars=True, glow=None):
    """Long-room temple seen from the front, with side chambers and two free-standing bronze pillars."""
    o = ""
    if glow:
        o += glow_at(x, y - 200 * s, 520 * s, 460 * s, glow, 0.8)
    o += f'<rect x="{x-230*s}" y="{y-170*s}" width="{460*s}" height="{170*s}" fill="{shade_hex(col,0.86)}"/>'
    o += f'<rect x="{x-150*s}" y="{y-330*s}" width="{300*s}" height="{330*s}" fill="{col}"/><rect x="{x-162*s}" y="{y-344*s}" width="{324*s}" height="{20*s}" fill="{shade_hex(col,0.8)}"/>'
    o += "".join(f'<path d="M{x-150*s} {y-k*40*s} H{x+150*s}" stroke="{dark}" stroke-width="1.5" opacity="0.3"/>' for k in range(1, 8))
    o += f'<rect x="{x-60*s}" y="{y-230*s}" width="{120*s}" height="{230*s}" fill="{shade_hex(dark,0.7)}"/><rect x="{x-48*s}" y="{y-218*s}" width="{46*s}" height="{218*s}" fill="#b08a3e"/><rect x="{x+2*s}" y="{y-218*s}" width="{46*s}" height="{218*s}" fill="#a47e36"/>'
    for k in range(3):
        o += f'<rect x="{x-(190+k*24)*s}" y="{y+k*14*s}" width="{(380+k*48)*s}" height="{15*s}" fill="{shade_hex(col,0.94-k*0.06)}"/>'
    if pillars:
        for sg in (-1, 1):
            o += bronze_pillar(x + sg * 104 * s, y, 250 * s, 30 * s, bronze)
    return o


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


random.seed(25002)
HZ = 1240
top = ''
body = temple(620, HZ+100, 0.8, '#5e4a40', '#2e2220', '#6a4a34', False) + smoke(620, HZ-150, 640, 50) + broken_wall(-20, 420, HZ+260, 300, '#54423a', 2) + broken_wall(820, 1100, HZ+270, 220, '#4e3e38', 3) + big_gate(200, HZ+430, 260, 260, '#4a3a34', '#5e4430', False) + blocks(700, HZ+560, 1.5, '#6e5a4c', 2, 4)
svg = scene(2, [(0, '#37272d'), (0.45, '#804640'), (0.7, '#d77f44')], [(0, '#583e32'), (1, '#271b17')], HZ, body, seed=25002, glow=(260, HZ - 200, 560, '#ffab68'), top=top, far=('#54383c', 44), near=('#412c33', 24), ground_op=0.3)
(Path(__file__).parent / 'image.svg').write_text(svg)
