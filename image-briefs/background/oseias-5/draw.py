# Draws the Oseias 5 background (brief.md in this folder) as SVG.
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


def fish(x, y, s=1.0, col="#7a8a94"):
    return f'<ellipse cx="{x}" cy="{y}" rx="{24*s}" ry="{9*s}" fill="{col}" opacity="0.7"/><path d="M{x-22*s} {y} l{-14*s} {-9*s} l0 {18*s} Z" fill="{col}" opacity="0.7"/>'


def horn(x, y, s=1.0, col="#d8c49a"):
    return (f'<path d="M{x} {y} C{x+40*s} {y-10*s} {x+90*s} {y-40*s} {x+110*s} {y-100*s} L{x+128*s} {y-96*s} C{x+110*s} {y-30*s} {x+50*s} {y+14*s} {x} {y+18*s} Z" fill="{col}"/>'
            f'<path d="M{x+20*s} {y+4*s} l{8*s} {12*s} M{x+50*s} {y-8*s} l{8*s} {12*s} M{x+80*s} {y-30*s} l{10*s} {10*s}" stroke="{shade_hex(col,0.7)}" stroke-width="{3*s:.1f}"/>')


def lion(x, y, s=1.0, col="#b08a50", mane="#7a5a30"):
    return (f'<path d="M{x-60*s} {y-60*s} C{x-50*s} {y-80*s} {x+20*s} {y-82*s} {x+36*s} {y-70*s} L{x+40*s} {y} L{x+26*s} {y} L{x+20*s} {y-34*s} L{x-34*s} {y-34*s} L{x-40*s} {y} L{x-54*s} {y} Z" fill="{col}"/>'
            f'<circle cx="{x+46*s}" cy="{y-78*s}" r="{30*s}" fill="{mane}"/><ellipse cx="{x+56*s}" cy="{y-76*s}" rx="{18*s}" ry="{17*s}" fill="{col}"/>'
            f'<path d="M{x-60*s} {y-58*s} C{x-90*s} {y-50*s} {x-84*s} {y-20*s} {x-96*s} {y-14*s}" stroke="{col}" stroke-width="{6*s}" fill="none"/><circle cx="{x-97*s}" cy="{y-13*s}" r="{7*s}" fill="{mane}"/>')


def net(x, y, w, h, col="#8a7a5a", fish="#b8c0c4"):
    o = f'<path d="M{x} {y} C{x+w*0.3} {y+h} {x+w*0.7} {y+h} {x+w} {y}" fill="#3a3a3a" opacity="0.3"/>'
    for i in range(0, int(w), 18):
        o += f'<path d="M{x+i} {y} L{x+i+w*0.08} {y+h*0.9}" stroke="{col}" stroke-width="2" opacity="0.7"/>'
    for i in range(14):
        o += f'<ellipse cx="{x+w*0.15+i*w*0.05}" cy="{y+h*0.45+(i%3)*10}" rx="16" ry="5" fill="{fish}" transform="rotate({(i*37)%40-20} {x+w*0.15+i*w*0.05} {y+h*0.45})"/>'
    return o


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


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


random.seed(28005)
HZ = 1240
top = ''
body = peak(760, HZ+90, 680, 330, '#5e6468', 5) + rock(300, HZ+270, 420, 200, '#6e685e') + lion(290, HZ+90, 1.9, '#a88c5c', '#6e5232') + net(620, HZ+230, 380, 220, '#a89a78') + horn(420, HZ+560, 2.2)
svg = scene(5, [(0, '#5a616d'), (0.45, '#8a8d91'), (0.7, '#bab7ad')], [(0, '#817866'), (1, '#4d483c')], HZ, body, seed=28005, glow=None, top=top, far=('#6e7379', 44), near=('#63625c', 24), ground_op=0.28)
(Path(__file__).parent / 'image.svg').write_text(svg)
