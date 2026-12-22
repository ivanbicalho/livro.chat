# Draws the Jonas 2 background (brief.md in this folder) as SVG.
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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def weed(x, y, h, col, seed):
    """A ribbon of seaweed swaying up from y."""
    rnd = random.Random(seed); a = rnd.uniform(26, 46) * rnd.choice((-1, 1)); w = rnd.uniform(12, 20)
    q = h / 4
    d = f'M{x} {y} q{a:.0f} {-q/2:.0f} 0 {-q:.0f} t0 {-q:.0f} t0 {-q:.0f} t0 {-q:.0f}'
    s = f'<path d="{d}" stroke="{col}" stroke-width="{w:.0f}" fill="none" stroke-linecap="round"/>'
    for i in range(1, 12):
        yy = y - h * i / 12; sg = 1 if i % 2 else -1
        s += f'<path d="M{x} {yy:.0f} q{sg*34} -14 {sg*50} -52 q{-sg*34} 10 {-sg*50} 52 Z" fill="{col}"/>'
    return s


def great_fish(x, y, s):
    """The great fish: a long rounded body, facing right."""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += '<path d="M-330 -10 C-390 -40 -430 -100 -470 -116 C-452 -60 -448 -30 -430 0 C-450 34 -458 64 -474 120 C-430 100 -388 50 -330 18 Z" fill="#27495a"/>'
    o += '<path d="M-350 4 C-240 -110 -60 -160 110 -146 C250 -134 340 -80 372 -6 C340 80 220 134 70 134 C-90 134 -240 90 -350 4 Z" fill="#2f5567"/>'
    o += '<path d="M372 -6 C340 80 220 134 70 134 C-90 134 -240 90 -350 4 C-200 56 -20 70 130 58 C240 48 330 26 372 -6 Z" fill="#557b88"/>'
    o += '<path d="M-60 -150 C-30 -206 30 -216 70 -206 C50 -186 50 -166 56 -146 Z" fill="#27495a"/><path d="M60 84 C40 140 0 176 -50 186 C-40 150 -30 120 -20 84 Z" fill="#27495a"/>'
    o += '<path d="M368 6 C330 12 286 22 246 44" stroke="#1c3846" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="252" cy="-36" r="10" fill="#b9cbc9"/><circle cx="255" cy="-36" r="6" fill="#10222c"/>'
    o += "".join(f'<path d="M{170-i*20} -46 q-24 46 0 92" stroke="#1c3846" stroke-width="5" fill="none" opacity="0.7"/>' for i in range(3))
    return o + '</g>'


random.seed(32002)
rays = "".join(f'<polygon points="{x},-20 {x+w},-20 {x+w*2.6+d},1150 {x-w*0.8+d},1150" fill="url(#ray)" style="mix-blend-mode:screen"/>' for x, w, d in ((180, 70, -120), (400, 110, -30), (640, 80, 60), (820, 60, 150)))
raydef = '<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#33575a"/><stop offset="1" stop-color="#000"/></linearGradient>'
rnd = random.Random(8)
bubbles = "".join(f'<circle cx="{rnd.uniform(850,950):.0f}" cy="{rnd.uniform(860,1290):.0f}" r="{rnd.uniform(4,13):.0f}" stroke="#d8ecea" stroke-width="2.5" fill="none" opacity="0.5"/>' for _ in range(16))
body = f'<g filter="url(#b3)">{ridge(1470, 150, "#2c5667", 21, freq=(0.006, 0.013))}</g>' + great_fish(540, 1430, 0.98) + bubbles + ridge(1690, 90, '#1e4252', 23, freq=(0.005, 0.012)) + ridge(1800, 40, '#173645', 24)
body += "".join(weed(x, 1960, h, c, i) for i, (x, h, c) in enumerate(((30, 1000, '#2f6257'), (120, 760, '#3b7262'), (215, 420, '#2f6257'), (1050, 940, '#2f6257'), (965, 640, '#3b7262'), (880, 340, '#2f6257'))))
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{common_defs(33)}{sky([(0, '#9cc9c6'), (0.25, '#6ba5aa'), (0.6, '#427a89'), (1, '#1c3f50')])}{raydef}</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{rays}
{body}
</svg>"""
(Path(__file__).parent / 'image.svg').write_text(svg)
