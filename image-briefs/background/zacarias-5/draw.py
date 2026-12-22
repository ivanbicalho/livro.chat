# Draws the Zacarias 5 background (brief.md in this folder) as SVG.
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


def palm(x, y, h, lean, scale=1.0, color="#2c3a22", trunk="#4a3d2a", seed=1):
    rnd = random.Random(seed)
    tx = x + lean; ty = y - h
    s = f'<path d="M{x-10*scale:.0f} {y} Q{x+lean*0.25:.0f} {y-h*0.55:.0f} {tx-5*scale:.0f} {ty:.0f} L{tx+5*scale:.0f} {ty:.0f} Q{x+lean*0.25+14*scale:.0f} {y-h*0.55:.0f} {x+10*scale:.0f} {y} Z" fill="{trunk}"/>'
    for i in range(1, 30):
        t = i / 30; px, py = qpt((x, y), (x + lean * 0.25 + 2, y - h * 0.55), (tx, ty), t)
        s += f'<path d="M{px-8*scale:.0f} {py:.0f} q{8*scale:.0f} 4 {16*scale:.0f} 0" stroke="#2e2618" stroke-width="2" fill="none" opacity="0.5"/>'
    for ang in [-170, -150, -128, -105, -80, -55, -32, -12, 8, -190, -200]:
        a = math.radians(ang + rnd.uniform(-8, 8))
        L = rnd.uniform(150, 210) * scale
        p0 = (tx, ty)
        p1 = (tx + L * 0.55 * math.cos(a), ty + L * 0.55 * math.sin(a) - 25 * scale)
        p2 = (tx + L * math.cos(a) * 1.05, ty + L * 0.25 + abs(math.cos(a)) * L * 0.25)
        s += f'<path d="M{p0[0]:.0f} {p0[1]:.0f} Q{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}" stroke="{color}" stroke-width="{3.5*scale:.1f}" fill="none"/>'
        n = 22
        for i in range(2, n):
            t = i / n; px, py = qpt(p0, p1, p2, t)
            qx, qy = qpt(p0, p1, p2, min(1, t + 0.02))
            dx, dy = qx - px, qy - py; d = math.hypot(dx, dy) or 1
            nx, ny = -dy / d, dx / d
            ll = ((1 - t) * 0.6 + 0.3) * 34 * scale
            for side in (1, -1):
                ex = px + side * nx * ll + dx / d * ll * 0.5; ey = py + side * ny * ll + abs(ll) * 0.55
                s += f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{color}" stroke-width="{2.6*scale:.1f}" stroke-linecap="round"/>'
    return s


def qpt(p0, p1, p2, t):
    return ((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1])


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


def scroll(x, y, s=1.0, col="#e8d8b0"):
    o = f'<path d="M{x-150*s} {y-60*s} C{x-60*s} {y-76*s} {x+60*s} {y-44*s} {x+150*s} {y-60*s} L{x+150*s} {y+60*s} C{x+60*s} {y+76*s} {x-60*s} {y+44*s} {x-150*s} {y+60*s} Z" fill="{col}"/>'
    for dx in (-150, 150):
        o += f'<rect x="{x+dx*s-16*s}" y="{y-84*s}" width="{32*s}" height="{168*s}" rx="{14*s}" fill="#cdb684"/><rect x="{x+dx*s-7*s}" y="{y-108*s}" width="{14*s}" height="{216*s}" rx="{6*s}" fill="#7a5230"/>'
    return o


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def ziggurat(x, y, w, h, col="#8a6c70"):
    o = ""
    for i in range(5):
        ww = w * (1 - i * 0.18); hh = h / 5; yy = y - i * hh
        o += f'<rect x="{x-ww/2}" y="{yy-hh}" width="{ww}" height="{hh+1}" fill="{shade_hex(col, 1 + i * 0.05)}"/><rect x="{x+ww*0.2}" y="{yy-hh}" width="{ww*0.3}" height="{hh+1}" fill="#000" opacity="0.12"/><rect x="{x-ww/2}" y="{yy-hh}" width="{ww}" height="6" fill="#fff" opacity="0.12"/>'
    return o + f'<path d="M{x-w*0.05} {y} L{x-w*0.03} {y-h*0.8} H{x+w*0.03} L{x+w*0.05} {y} Z" fill="{shade_hex(col, 0.72)}"/>'


random.seed(38005)
HZ = 1270
def stork(x, y, s, col):
    """Stork gliding, far away."""
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0 C-40 -44 -100 -50 -150 -26 C-100 -26 -60 -8 -30 12 Z M0 0 C40 -44 100 -50 150 -26 C100 -26 60 -8 30 12 Z" fill="{col}"/><path d="M-60 18 L-20 2 C0 -8 30 -2 44 6 L96 2 L46 14 C20 24 -10 20 -60 18 Z" fill="{shade_hex(col, 0.85)}"/></g>'
body = f'<g filter="url(#far)">{ziggurat(300, HZ + 60, 420, 260, "#a08488")}</g>' + ridge(HZ + 90, 16, '#b09878', 61) + palm(90, HZ + 260, 330, -16, 0.9, '#6e744e', '#6e563e', 2) + ridge(HZ + 260, 22, '#a08868', 62)
bx, by = 800, HZ + 560
body += f'<path d="M{bx-150} {by-190} L{bx-120} {by} C{bx-60} {by+30} {bx+60} {by+30} {bx+120} {by} L{bx+150} {by-190} Z" fill="#9a7444"/>' + "".join(f'<path d="M{bx-146+k*5} {by-160+k*32} C{bx-60} {by-136+k*32} {bx+60} {by-136+k*32} {bx+146-k*5} {by-160+k*32}" stroke="#74542e" stroke-width="7" fill="none"/>' for k in range(5)) + "".join(f'<path d="M{bx-140+i*31} {by-184} L{bx-112+i*25} {by+8}" stroke="#7e5e36" stroke-width="4" opacity="0.7"/>' for i in range(10))
body += f'<ellipse cx="{bx}" cy="{by-190}" rx="152" ry="34" fill="#5e6268"/><ellipse cx="{bx}" cy="{by-202}" rx="152" ry="34" fill="#80858c"/><ellipse cx="{bx}" cy="{by-208}" rx="34" ry="10" fill="#6a6e74"/>'
top = f'<g transform="rotate(-9 470 330)" opacity="0.9">{scroll(470, 330, 1.35, "#e6d8b8")}</g>' + stork(260, 760, 0.7, '#ece6de') + stork(420, 830, 0.5, '#e4ded6')
svg = scene(5, [(0, '#8c88a4'), (0.4, '#c4b2b4'), (0.68, '#ecd2ac')], [(0, '#b09878'), (1, '#7e684c')], HZ, body, seed=95, glow=(700, HZ - 60, 600, '#fce4b8'), top=top, far=('#bca49c', 24), near=None, ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
