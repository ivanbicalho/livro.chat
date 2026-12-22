# Draws the Isaías 59 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def adobe_wall(x, y, w, h, col="#a88a64", dark="#6a5640"):
    s = f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/>'
    s += "".join(f'<path d="M{x} {y-h+i*16} h{w}" stroke="{dark}" stroke-width="1.5" opacity="0.4"/>' for i in range(1, int(h/16)))
    s += f'<path d="M{x+w*0.7} {y-h} l20 -30 l30 30 Z" fill="{col}"/>'
    return s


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


def nest(x, y, s=1.0, eggs=3):
    o = "".join(f'<ellipse cx="{x+(i-(eggs-1)/2)*26*s}" cy="{y-14*s}" rx="{13*s}" ry="{17*s}" fill="#e6e0d0"/>' for i in range(eggs))
    rnd = random.Random(int(x))
    o += f'<path d="M{x-66*s} {y-14*s} C{x-56*s} {y+38*s} {x+56*s} {y+38*s} {x+66*s} {y-14*s} C{x+30*s} {y+4*s} {x-30*s} {y+4*s} {x-66*s} {y-14*s} Z" fill="#7a5c3a"/>'
    return o + "".join(f'<path d="M{x+rnd.uniform(-60,20)*s:.0f} {y+rnd.uniform(-8,18)*s:.0f} q{26*s:.0f} {rnd.uniform(-10,12)*s:.0f} {50*s:.0f} {rnd.uniform(-8,4)*s:.0f}" stroke="{rnd.choice(["#5a4228","#94744a"])}" stroke-width="{3*s:.1f}" fill="none"/>' for _ in range(16))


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


def shield(x, y, s=1.0, col="#b08a44", rim="#7a5a26"):
    """Round shield standing on the ground."""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{10*s}" fill="#000" opacity="0.18"/><circle cx="{x}" cy="{y-66*s}" r="{62*s}" fill="{col}" stroke="{rim}" stroke-width="{8*s}"/>'
            f'<circle cx="{x}" cy="{y-66*s}" r="{38*s}" fill="none" stroke="{rim}" stroke-width="{3*s}" opacity="0.6"/><circle cx="{x}" cy="{y-66*s}" r="{16*s}" fill="{shade_hex(col,1.25)}"/>')


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def snake(x, y, s=1.0, col="#6e6a44"):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0 q50 -70 110 -10 q60 60 120 -10 q50 -60 90 -110 q20 -40 -10 -60" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M0 0 q50 -70 110 -10 q60 60 120 -10 q50 -60 90 -110" stroke="#000" stroke-width="7" stroke-dasharray="10 22" opacity="0.25" fill="none"/><ellipse cx="304" cy="-200" rx="28" ry="18" fill="{col}" transform="rotate(20 304 -200)"/><circle cx="296" cy="-205" r="4" fill="#1e1c14"/></g>'


def sword(x, y, s=1.0, ang=0, col="#a8b0b6"):
    """Straight iron sword, point down at (x, y)."""
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M0 0 L-13 -40 V-250 H13 V-40 Z" fill="{col}"/><path d="M0 0 V-250 H13 V-40 Z" fill="#000" opacity="0.15"/>'
            f'<rect x="-46" y="-266" width="92" height="18" rx="6" fill="#8a6a34"/><rect x="-9" y="-330" width="18" height="66" fill="#5a3e28"/><circle cx="0" cy="-336" r="14" fill="#8a6a34"/></g>')


def web(x, y, r, n=9, col="#e8e8e4"):
    """Spider's web hung from a corner (x, y), opening down and right."""
    a = [math.radians(4 + i * 82 / (n - 1)) for i in range(n)]
    o = "".join(f'<path d="M{x} {y} L{x+r*math.cos(t):.0f} {y+r*math.sin(t):.0f}" stroke="{col}" stroke-width="2.4" opacity="0.6"/>' for t in a)
    for k in range(1, 8):
        q = r * k / 7.6
        o += "".join(f'<path d="M{x+q*math.cos(a[i]):.0f} {y+q*math.sin(a[i]):.0f} Q{x+q*0.9*math.cos((a[i]+a[i+1])/2):.0f} {y+q*0.9*math.sin((a[i]+a[i+1])/2):.0f} {x+q*math.cos(a[i+1]):.0f} {y+q*math.sin(a[i+1]):.0f}" stroke="{col}" stroke-width="2" fill="none" opacity="0.55"/>' for i in range(n - 1))
    return o


random.seed(23059)
HZ = 1240
top = ''
body = adobe_wall(-20, HZ+330, 430, 760, '#8a8070', '#5a5246') + web(300, HZ-300, 230) + snake(560, HZ+540, 1.8) + nest(330, HZ+590, 1.5) + shield(880, HZ+500, 2.6) + sword(720, HZ+380, 1.3, 20)
svg = scene(59, [(0, '#56626d'), (0.45, '#878d90'), (0.7, '#bbb4a9')], [(0, '#827362'), (1, '#4d4438')], HZ, body, seed=23059, glow=None, top=top, far=('#6b7379', 44), near=('#625f59', 24), ground_op=0.28)
(Path(__file__).parent / 'image.svg').write_text(svg)
