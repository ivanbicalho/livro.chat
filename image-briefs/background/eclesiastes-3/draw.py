# Draws the Eclesiastes 3 background (brief.md in this folder) as SVG.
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


def sheaf(x, y, s=1.0, col="#d8b464"):
    """Bound sheaf standing on its stalks, ears spread on top."""
    rnd = random.Random(int(x) + int(y)); o = f'<ellipse cx="{x}" cy="{y}" rx="{52*s}" ry="{9*s}" fill="#000" opacity="0.14"/>'
    for i in range(23):
        k = (i - 11) / 11; c = shade_hex(col, rnd.uniform(0.78, 1.12)); tx = x + k * 64 * s; ty = y - (176 - 34 * k * k) * s
        o += f'<path d="M{x+k*42*s:.0f} {y-abs(k)*4*s:.0f} Q{x+k*8*s:.0f} {y-84*s:.0f} {tx:.0f} {ty:.0f}" stroke="{c}" stroke-width="{5*s:.1f}" fill="none"/><ellipse cx="{tx+k*5*s:.0f}" cy="{ty-10*s:.0f}" rx="{6.5*s:.1f}" ry="{20*s:.1f}" fill="{c}" transform="rotate({k*28:.0f} {tx:.0f} {ty:.0f})"/>'
    return o + f'<path d="M{x-25*s} {y-80*s} Q{x} {y-70*s} {x+25*s} {y-80*s}" stroke="#8a6a2a" stroke-width="{11*s:.1f}" fill="none" stroke-linecap="round"/>'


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


def sprout(x, y, s=1.0, col="#7c9a50"):
    """Young shoot."""
    return f'<path d="M{x} {y} q{-4*s} {-30*s} 0 {-56*s}" stroke="{shade_hex(col, 0.8)}" stroke-width="{5*s}" fill="none"/>' + "".join(f'<path d="M{x} {y-h*s} q{k*30*s} {-30*s} {k*46*s} {-6*s} q{-k*22*s} {16*s} {-k*46*s} {6*s} Z" fill="{col}"/>' for h, k in ((24, 1), (32, -1), (50, 1), (54, -1)))


random.seed(4003)
HZ = 1240
top = ''
body = f'<path d="M-40 {HZ+60} H540 V{H+40} H-40 Z" fill="#8aa45c"/><path d="M540 {HZ+60} H1120 V{H+40} H540 Z" fill="#c8a458"/>' + f'<path d="M500 {HZ+330} C516 {HZ+100} 500 {HZ-40} 520 {HZ-190} L570 {HZ-190} C580 {HZ-20} 566 {HZ+130} 594 {HZ+330} Z" fill="#5a4432"/><path d="M530 {HZ-60} L330 {HZ-250} M548 {HZ-100} L760 {HZ-260} M545 {HZ-160} L450 {HZ-380} M548 {HZ-160} L650 {HZ-390}" stroke="#5a4432" stroke-width="22" stroke-linecap="round"/>' + "".join(f'<circle cx="{cx+math.cos(i*2.4)*(18+i*3.1):.0f}" cy="{HZ+cy+math.sin(i*2.4)*(18+i*3.1)*0.85:.0f}" r="{20+i%4*4}" fill="{c[i%3]}" opacity="0.9"/>' for cx,cy,c in ((310,-270,("#7a9c54","#8eb066","#eec6cc")),(440,-430,("#4e7a3c","#5e8a48","#6e9a54")),(660,-430,("#d08a3a","#c0642e","#e0a84a"))) for i in range(38)) + f'<path d="M760 {HZ-260} l70 -60 M760 {HZ-260} l90 10 M760 {HZ-260} l20 -90 M720 {HZ-230} l90 60" stroke="#5a4432" stroke-width="9" stroke-linecap="round"/>' + "".join(sprout(60+i*80, HZ+470+(i%2)*70, 1.0) for i in range(6)) + sheaf(720, HZ+460, 1.3) + sheaf(930, HZ+500, 1.5) + stones(540, HZ+600, 300, 60, 14, ["#9a9080", "#84796a", "#aca290"], 403)
svg = scene(3, [(0, '#86aec8'), (0.45, '#c4dada'), (0.7, '#eee8cc')], [(0, '#a8b07c'), (1, '#6e7c50')], HZ, body, seed=4003, glow=(int(720), HZ + (-420), 520, '#fff4d0'), top=top, far=('#94a4a0', 40), near=('#8a9a74', 22), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
