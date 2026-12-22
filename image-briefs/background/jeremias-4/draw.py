# Draws the Jeremias 4 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def banner(x, y, h, col, s=1.0):
    return (f'<path d="M{x} {y} V{y-h}" stroke="#4a3a2a" stroke-width="{6*s:.1f}"/>'
            f'<path d="M{x} {y-h} L{x+70*s} {y-h+14*s} L{x+60*s} {y-h+40*s} L{x} {y-h+50*s} Z" fill="{col}" opacity="0.9"/>')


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


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


def funnel(x, y0, y1, w0, w1, col="#b0a08a", op=0.55, seed=3):
    """Soft whirlwind: narrow foot (w0) at y0, wide mouth (w1) at y1, with curved bands."""
    r = random.Random(seed); n = 16; L = []; R = []
    f = lambda t: (y0 + (y1 - y0) * t, w0 + (w1 - w0) * t ** 1.5, x + math.sin(t * 5) * w1 * 0.16)
    for i in range(n + 1):
        y, w, c = f(i / n); L.append((c - w * r.uniform(0.92, 1.08), y)); R.append((c + w * r.uniform(0.92, 1.08), y))
    p = " ".join(f"L{a:.0f} {b:.0f}" for a, b in L[1:] + R[::-1])
    o = f'<path d="M{L[0][0]:.0f} {L[0][1]:.0f} {p} Z" fill="{col}" opacity="{op}" filter="url(#b20)"/><path d="M{L[0][0]:.0f} {L[0][1]:.0f} {p} Z" fill="{col}" opacity="{op*0.5:.2f}" filter="url(#b8)"/>'
    for i in range(1, 15):
        y, w, c = f(i / 15 + 0.02)
        a, b = r.uniform(0.75, 0.98), r.uniform(0.5, 0.95)
        o += f'<path d="M{c-w*a:.0f} {y:.0f} C{c-w*0.4:.0f} {y+w*0.34:.0f} {c+w*0.4:.0f} {y+w*0.3:.0f} {c+w*b:.0f} {y-w*0.06:.0f}" stroke="{shade_hex(col, 1.25 if i % 2 else 0.8)}" stroke-width="{5+w*0.07:.0f}" fill="none" opacity="0.4" stroke-linecap="round" filter="url(#b8)"/>'
    return o


def horn(x, y, s=1.0, col="#d8c49a"):
    return (f'<path d="M{x} {y} C{x+40*s} {y-10*s} {x+90*s} {y-40*s} {x+110*s} {y-100*s} L{x+128*s} {y-96*s} C{x+110*s} {y-30*s} {x+50*s} {y+14*s} {x} {y+18*s} Z" fill="{col}"/>'
            f'<path d="M{x+20*s} {y+4*s} l{8*s} {12*s} M{x+50*s} {y-8*s} l{8*s} {12*s} M{x+80*s} {y-30*s} l{10*s} {10*s}" stroke="{shade_hex(col,0.7)}" stroke-width="{3*s:.1f}"/>')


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


random.seed(24004)
HZ = 1240
top = ''
body = peak(230, HZ+90, 700, 300, '#5e6266', 4) + funnel(830, -60, HZ+260, 420, 50, '#a89c88', 0.5) + banner(170, HZ+230, 330, '#8a4038', 1.2) + horn(480, HZ+580, 2.0) + dry_grass(620, HZ+560, 70, 40, '#8a8060')
svg = scene(4, [(0, '#515761'), (0.45, '#7f8387'), (0.7, '#b1ada1')], [(0, '#756d5d'), (1, '#413d33')], HZ, body, seed=24004, glow=None, top=top, far=('#64696e', 44), near=('#585752', 24), ground_op=0.28)
(Path(__file__).parent / 'image.svg').write_text(svg)
