# Draws the Miqueias 2 background (brief.md in this folder) as SVG.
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


def flock(cx, cy, w, h, n, s=1.0, seed=2, col="#ece6d8"):
    """Grazing sheep, bigger towards the front."""
    rnd = random.Random(seed)
    pts = sorted(((cx + rnd.uniform(-w, w) / 2, cy + rnd.uniform(-h, h) / 2) for _ in range(n)), key=lambda p: p[1])
    o = ""
    for x, y in pts:
        k = s * (0.8 + 0.5 * (y - cy + h / 2) / h)
        d = rnd.choice((-1, 1))
        o += (f'<g transform="translate({x:.0f} {y:.0f}) scale({k*d:.2f} {k:.2f})"><path d="M-22 14 V34 M-10 16 V36 M14 16 V36 M24 14 V34" stroke="#4a3e34" stroke-width="6"/>'
              f'<ellipse rx="38" ry="24" fill="{col}"/><circle cx="-24" cy="-10" r="14" fill="{col}"/><circle cx="0" cy="-16" r="16" fill="{col}"/><circle cx="22" cy="-10" r="14" fill="{col}"/>'
              f'<path d="M34 -8 Q58 -10 60 8 Q56 20 44 14 Q34 8 34 -8 Z" fill="#5a4a3e"/><path d="M36 -8 l-10 6" stroke="#5a4a3e" stroke-width="6" stroke-linecap="round"/></g>')
    return o


def fold(x, y, w, h, col="#8a8070"):
    return "".join(f'<ellipse cx="{x - w/2 + i*w/14:.0f}" cy="{y - (i%2)*6}" rx="{w/24:.0f}" ry="{h/2:.0f}" fill="{shade_hex(col, 0.9 + (i%3)*0.08)}"/>' for i in range(15))


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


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


random.seed(33002)
HZ = 1240
strips = "".join(f'<polygon points="{a},{HZ+110} {b},{HZ+110} {540+(b-540)*2.1:.0f},{HZ+400} {540+(a-540)*2.1:.0f},{HZ+400}" fill="{c}"/>' for a, b, c in ((-60, 160, '#a89a5c'), (160, 380, '#8e8c56'), (380, 600, '#b4a266'), (600, 820, '#8a8a58'), (820, 1140, '#a6965a')))
marks = "".join(f'<path d="M{x-w} {y} L{x-w*0.8:.0f} {y-h*0.85:.0f} Q{x} {y-h*1.15:.0f} {x+w*0.8:.0f} {y-h*0.8:.0f} L{x+w} {y} Z" fill="#c8bda6"/><path d="M{x+w*0.2:.0f} {y} V{y-h:.0f} L{x+w*0.8:.0f} {y-h*0.8:.0f} L{x+w} {y} Z" fill="#000" opacity="0.12"/>' for x, y, w, h in ((180, HZ + 160, 12, 44), (386, HZ + 180, 13, 48), (606, HZ + 180, 13, 48), (850, HZ + 165, 12, 44), (40, HZ + 330, 22, 84), (330, HZ + 350, 22, 84), (720, HZ + 350, 22, 84), (1030, HZ + 330, 22, 84)))
homes = house(110, HZ + 106, 130, 92, '#b89a78') + house(230, HZ + 104, 96, 70, '#a98b6a') + house(900, HZ + 106, 150, 100, '#b49674') + house(1020, HZ + 104, 100, 74, '#a4876a')
fold = f'<ellipse cx="540" cy="{HZ+540}" rx="360" ry="96" fill="#8a7a58"/>' + stones(540, HZ + 462, 640, 30, 40, ['#a89a84', '#94866f', '#b8aa92'], 4) + flock(540, HZ + 530, 520, 80, 15, 1.0, 5) + stones(270, HZ + 610, 330, 56, 36, ['#a89a84', '#94866f', '#b8aa92'], 6) + stones(810, HZ + 610, 330, 56, 36, ['#a89a84', '#94866f', '#b8aa92'], 9)
body = strips + homes + marks + ridge(HZ + 410, 14, '#7e7850', 55) + fold
svg = scene(2, [(0, '#8fa0ac'), (0.42, '#c2c6c0'), (0.7, '#ead9b8')], [(0, '#9a8f58'), (1, '#6a6440')], HZ, body, seed=42, glow=(240, HZ - 160, 560, '#fbeccb'), top='', far=('#a2a698', 46), near=('#90956f', 26), ground_op=0.15)
(Path(__file__).parent / 'image.svg').write_text(svg)
