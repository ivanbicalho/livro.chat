# Draws the Colossenses 4 background (brief.md in this folder) as SVG.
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


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def letter(x, y, s=1.0, col="#e6d6ae", seal="#9a3a34", ang=0):
    """Folded sealed letter."""
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-90*s}" y="{y-56*s}" width="{180*s}" height="{112*s}" rx="{8*s}" fill="{col}"/><path d="M{x-90*s} {y-16*s} H{x+90*s} M{x-90*s} {y+22*s} H{x+90*s}" stroke="#000" stroke-width="{3*s}" opacity="0.12"/>'
            f'<path d="M{x} {y-56*s} V{y+56*s}" stroke="#7a5a34" stroke-width="{8*s}"/><circle cx="{x}" cy="{y}" r="{22*s}" fill="{seal}"/><circle cx="{x}" cy="{y}" r="{12*s}" fill="{shade_hex(seal, 1.25)}"/></g>')


def open_door(x, y, w, h, light="#ffe2a4", wood="#7a5636", frame="#c8b28c"):
    """House doorway with the door swung open and light inside."""
    return (f'<rect x="{x-w/2-24}" y="{y-h-30}" width="{w+48}" height="{h+30}" fill="{frame}"/><rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{light}"/><path d="M{x+w/2} {y-h} L{x+w*1.02} {y-h-26} V{y+34} L{x+w/2} {y} Z" fill="{wood}"/>'
            + "".join(f'<path d="M{x+w*(0.5+0.52*t):.0f} {y-h-26*t:.0f} V{y+34*t:.0f}" stroke="#000" stroke-width="4" opacity="0.18"/>' for t in (0.25, 0.5, 0.75)) + f'<circle cx="{x+w*0.93:.0f}" cy="{y-h*0.45:.0f}" r="9" fill="#3a2a1e"/>')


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


def road(x0, y0, x1, y1, w0, w1, col="#d0bc94"):
    m = (x0 + x1) / 2 + 120
    return f'<path d="M{x0-w0/2} {y0} C{m-w0*0.4} {y0+(y1-y0)*0.4} {m-w1*0.5} {y0+(y1-y0)*0.6} {x1-w1/2} {y1} L{x1+w1/2} {y1} C{m+w1*0.6} {y0+(y1-y0)*0.6} {m+w0*0.5} {y0+(y1-y0)*0.4} {x0+w0/2} {y0} Z" fill="{col}" opacity="0.8" filter="url(#b3)"/>'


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


def staff_bag(x, y, s=1.0):
    """Walking staff leaning with a travel bag at its foot."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M70 0 L-6 -330" stroke="#6e4c30" stroke-width="13" stroke-linecap="round"/><path d="M-70 -86 C-60 -190 60 -190 74 -86" stroke="#6a4a30" stroke-width="9" fill="none"/>'
            f'<path d="M-92 0 C-104 -60 -90 -100 -66 -100 H66 C92 -100 104 -60 92 0 Z" fill="#a07a50"/><path d="M-84 -92 H84 L70 -36 Q0 -14 -70 -36 Z" fill="#8a6440"/><circle cx="0" cy="-28" r="8" fill="#d0b070"/></g>')


random.seed(7704)
HZ = 1270
top = ""
body = (hills(HZ, ("#9484a0","#968494"), 9) + ridge(HZ+110, 14, "#a08c84", 60) + f'<rect x="430" y="{HZ-150}" width="700" height="570" fill="#c4a88c"/><rect x="410" y="{HZ-178}" width="740" height="36" fill="#a88c72"/>' + "".join(f'<circle cx="{x}" cy="{HZ-122}" r="12" fill="#7a5a44"/>' for x in range(470, 1080, 76)) + f'<rect x="910" y="{HZ+20}" width="100" height="110" fill="#ffd890"/><path d="M960 {HZ+20} v110 M910 {HZ+75} h100" stroke="#7a5a40" stroke-width="8"/>' + open_door(640, HZ+420, 190, 380, "#ffdf9c", "#7e583a", "#dcc2a0") + f'<path d="M545 {HZ+420} H735 L620 {H+20} H160 Z" fill="#ffdf9c" opacity="0.26" filter="url(#b20)"/>' + road(180, HZ+420, 250, HZ+110, 170, 20, "#c8ac90") + f'<rect x="850" y="{HZ+450}" width="230" height="26" fill="#8a6646"/><path d="M880 {HZ+476} V{HZ+560} M1050 {HZ+476} V{HZ+560}" stroke="#6a4a32" stroke-width="20"/>' + letter(920, HZ+418, 0.6, "#ecdfba", "#9a3a34", -4) + letter(1026, HZ+418, 0.55, "#e4d4ac", "#9a3a34", 5) + staff_bag(190, HZ+590, 0.9))
svg = scene(4, [(0, '#6c6a8c'), (0.4, '#b48c98'), (0.68, '#eeb890')], [(0, '#a48874'), (1, '#64524a')], HZ, body, seed=725, glow=(300, HZ + -20, 640, '#ffdca4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
