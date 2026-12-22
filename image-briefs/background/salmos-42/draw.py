# Draws the Salmos 42 background (brief.md in this folder) as SVG.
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


def gazelle(x, y, s=1.0, col="#a87a4a"):
    return (f'<path d="M{x-30*s} {y-40*s} C{x-30*s} {y-52*s} {x+20*s} {y-54*s} {x+24*s} {y-44*s} L{x+34*s} {y-70*s} L{x+42*s} {y-66*s} L{x+32*s} {y-38*s} L{x+26*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-20*s} {y-30*s} L{x-24*s} {y} L{x-28*s} {y} Z" fill="{col}"/>'
            f'<path d="M{x+36*s} {y-70*s} q-4 {-20*s} 4 {-30*s} M{x+40*s} {y-68*s} q2 {-20*s} 10 {-28*s}" stroke="#3a2a1a" stroke-width="{2.5*s:.1f}" fill="none"/>')


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


def reeds(x0, x1, y, h, n, col="#5a6a3a", seed=9):
    rnd = random.Random(seed)
    s = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.5, 1.1); lean = rnd.uniform(-14, 14)
        s += f'<path d="M{x:.0f} {y} q{lean/2:.0f} {-hh/2:.0f} {lean:.0f} {-hh:.0f}" stroke="{col}" stroke-width="3" fill="none"/>'
        if rnd.random() < 0.3:
            s += f'<ellipse cx="{x+lean:.0f}" cy="{y-hh:.0f}" rx="6" ry="10" fill="{col}"/>'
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


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def stream(x0, x1, y, col="#8ab0bc"):
    return (f'<path d="M{x0} {y} C{(x0+x1)/2} {y-30} {(x0+x1)/2} {y+30} {x1} {y} L{x1} {y+50} C{(x0+x1)/2} {y+80} {(x0+x1)/2} {y+20} {x0} {y+50} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x0+i*60} {y+25} q20 -6 40 0" stroke="#e8f2f4" stroke-width="2" fill="none" opacity="0.5"/>' for i in range(int((x1-x0)/60))))


def waterfall(x, y0, y1, w, col="#cfe0e2", seed=3):
    rnd = random.Random(seed)
    s = f'<path d="M{x-w/2} {y0} L{x+w/2} {y0} L{x+w*0.65} {y1} L{x-w*0.65} {y1} Z" fill="{col}" opacity="0.85"/>'
    s += "".join(f'<path d="M{x+rnd.uniform(-w/2,w/2):.0f} {y0+rnd.uniform(0,(y1-y0)*0.4):.0f} v{rnd.uniform(40,(y1-y0)*0.5):.0f}" stroke="#ffffff" stroke-width="3" opacity="0.5"/>' for _ in range(int(w / 5)))
    return s + f'<ellipse cx="{x}" cy="{y1}" rx="{w}" ry="{w*0.22}" fill="#f2f6f6" opacity="0.7" filter="url(#b8)"/>'


random.seed(2042)
HZ = 1240
top = ''
body = peak(560, HZ+60, 760, 420, "#8a9ca4", 4, "#eef2f2") + rock(880, HZ+290, 420, 360, "#7e8474") + waterfall(850, HZ+60, HZ+370, 130) + stream(-40, 1120, HZ+390, "#86b2bc") + stream(-40, 1120, HZ+430, "#78a6b2") + gazelle(300, HZ+390, 3.0, "#a8743e") + reeds(20, 210, HZ+560, 150, 12) + reeds(760, 1060, HZ+620, 140, 14)
svg = scene(42, [(0, '#86aec8'), (0.45, '#c4dada'), (0.7, '#eee8cc')], [(0, '#a8b07c'), (1, '#6e7c50')], HZ, body, seed=2042, glow=(int(720), HZ + (-420), 520, '#fff4d0'), top=top, far=('#94a4a0', 40), near=('#8a9a74', 22), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
