# Draws the Isaías 34 background (brief.md in this folder) as SVG.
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


def owl(x, y, s=1.0, col="#7a6650"):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-30 0 C-44 -60 -34 -112 0 -112 C34 -112 44 -60 30 0 Z" fill="{col}"/><path d="M-30 -96 L-26 -124 L-8 -108 M30 -96 L26 -124 L8 -108" fill="{col}"/><circle cx="-12" cy="-84" r="11" fill="#e8c878"/><circle cx="12" cy="-84" r="11" fill="#e8c878"/><circle cx="-12" cy="-84" r="5" fill="#1a1410"/><circle cx="12" cy="-84" r="5" fill="#1a1410"/><path d="M-4 -74 L4 -74 L0 -62 Z" fill="#4a3a28"/><path d="M-18 -44 q18 14 36 0 M-20 -28 q20 14 40 0" stroke="#000" stroke-width="3" opacity="0.25" fill="none"/></g>'


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


def pylon(x, y, w, h, col="#b8a07a", dark="#8a7656"):
    tw = w * 0.42
    s = ""
    for xx in (x - w/2, x + w/2 - tw):
        s += f'<path d="M{xx} {y} L{xx+tw*0.08} {y-h} L{xx+tw*0.92} {y-h} L{xx+tw} {y} Z" fill="{col}"/>'
        s += f'<path d="M{xx+tw*0.08} {y-h} L{xx+tw*0.92} {y-h}" stroke="{dark}" stroke-width="8"/>'
    s += f'<rect x="{x-w*0.08}" y="{y-h*0.62}" width="{w*0.16}" height="{h*0.62}" fill="{dark}"/>'
    s += f'<rect x="{x-w*0.05}" y="{y-h*0.45}" width="{w*0.1}" height="{h*0.45}" fill="#2a2218"/>'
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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


def thorn_bush(cx,cy,w,h,color):
    s=""
    for _ in range(26):
        x0=cx+random.uniform(-w*0.2,w*0.2); y0=cy
        a=math.radians(random.uniform(-160,-20)); L=random.uniform(h*0.4,h)
        x1=x0+math.cos(a)*L; y1=y0+math.sin(a)*L
        s+=f'<path d="M{x0:.0f} {y0:.0f} Q{(x0+x1)/2+random.uniform(-30,30):.0f} {(y0+y1)/2:.0f} {x1:.0f} {y1:.0f}" stroke="{color}" stroke-width="{random.uniform(2,4):.1f}" fill="none"/>'
        for k in range(1,6):
            t=k/6; px=x0+(x1-x0)*t; py=y0+(y1-y0)*t; sd=random.choice((1,-1))
            s+=f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px+sd*12:.0f}" y2="{py-10:.0f}" stroke="{color}" stroke-width="1.8"/>'
    return s


random.seed(23034)
HZ = 1240
top = ''
body = peak(300, HZ+110, 720, 380, '#6a3e38', 34) + pylon(850, HZ+330, 360, 380, '#6e4e40', '#3e2a24') + smoke(420, HZ-60, 700, 44) + thorn_bush(780, HZ+510, 420, 220, '#4a3a2a') + owl(220, HZ+520, 2.2, '#8a705a')
svg = scene(34, [(0, '#44343d'), (0.45, '#895256'), (0.7, '#cc816b')], [(0, '#644741'), (1, '#352524')], HZ, body, seed=23034, glow=(820, HZ - 200, 560, '#f7a97f'), top=top, far=('#60474f', 44), near=('#4e3b44', 24), ground_op=0.3)
(Path(__file__).parent / 'image.svg').write_text(svg)
