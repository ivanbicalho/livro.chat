# Draws the 1 Timóteo 4 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


def capsa(x, y, s=1.0, col="#8a5a38"):
    """Round leather case with rolled scrolls standing in it."""
    o = "".join(f'<rect x="{x+dx*s-17*s}" y="{y-(150+h)*s}" width="{34*s}" height="{(70+h)*s}" rx="{8*s}" fill="{c}"/><ellipse cx="{x+dx*s}" cy="{y-(150+h)*s}" rx="{17*s}" ry="{7*s}" fill="#c4ac7c"/><circle cx="{x+dx*s}" cy="{y-(152+h)*s}" r="{5*s}" fill="#6a4428"/>' for dx, h, c in ((-42, 34, "#e4d4ac"), (0, 54, "#ecdfba"), (42, 26, "#dcc99c")))
    return o + f'<path d="M{x-74*s} {y-112*s} V{y-6*s} Q{x} {y+16*s} {x+74*s} {y-6*s} V{y-112*s} Q{x} {y-90*s} {x-74*s} {y-112*s} Z" fill="{col}"/><path d="M{x-74*s} {y-80*s} Q{x} {y-58*s} {x+74*s} {y-80*s} M{x-74*s} {y-28*s} Q{x} {y-6*s} {x+74*s} {y-28*s}" stroke="{shade_hex(col, 0.62)}" stroke-width="{7*s}" fill="none"/><path d="M{x-72*s} {y-90*s} C{x-150*s} {y-60*s} {x-140*s} {y+6*s} {x-84*s} {y+6*s}" stroke="{shade_hex(col, 0.7)}" stroke-width="{7*s}" fill="none"/>'


def city(x, y, w, h, wall="#8a7a64", dark="#4a3e34", seed=1, gate=True, lit=None, towers=4, houses=10):
    """A walled town: battered wall with towers, flat-roofed houses above, an optional gate."""
    rnd = random.Random(seed)
    s = ""
    for i in range(houses):
        hx = x + rnd.uniform(0.05, 0.85) * w; hw = rnd.uniform(0.06, 0.13) * w; hh = rnd.uniform(0.5, 1.1) * h
        s += f'<rect x="{hx:.0f}" y="{y-h-hh:.0f}" width="{hw:.0f}" height="{hh+4:.0f}" fill="{shade_hex(wall, rnd.uniform(0.8, 1.05))}"/>'
        if lit and rnd.random() < 0.3:
            s += f'<rect x="{hx+hw*0.4:.0f}" y="{y-h-hh*0.7:.0f}" width="{max(3,hw*0.15):.0f}" height="{max(4,hh*0.2):.0f}" fill="{lit}"/>'
    s += f'<path d="M{x} {y} L{x+8} {y-h} L{x+w-8} {y-h} L{x+w} {y} Z" fill="{wall}"/>'
    for i in range(towers):
        tx = x + (i + 0.5) * w / towers - w * 0.04
        s += f'<rect x="{tx:.0f}" y="{y-h*1.35:.0f}" width="{w*0.08:.0f}" height="{h*1.35:.0f}" fill="{shade_hex(wall, 0.92)}"/>'
    if gate:
        gx = x + w * 0.5
        s += f'<path d="M{gx-w*0.04:.0f} {y} L{gx-w*0.04:.0f} {y-h*0.55:.0f} Q{gx:.0f} {y-h*0.8:.0f} {gx+w*0.04:.0f} {y-h*0.55:.0f} L{gx+w*0.04:.0f} {y} Z" fill="{dark}"/>'
    s += f'<path d="M{x} {y} L{x+w} {y}" stroke="{dark}" stroke-width="3" opacity="0.4"/>'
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


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def pergola(x0, x1, y0, y, col="#7a5a3e", seed=7):
    """Vine-covered beams overhead."""
    rnd = random.Random(seed); o = f'<path d="M{x0} {y} V{y0} M{x1} {y} V{y0}" stroke="{col}" stroke-width="24"/><path d="M{x0-60} {y0} H{x1+60}" stroke="{shade_hex(col, 0.85)}" stroke-width="22"/>'
    for _ in range(70):
        xx = rnd.uniform(x0 - 60, x1 + 60); e = min(xx - x0 + 60, x1 + 60 - xx); drop = 100 if e < 170 else 34
        o += f'<ellipse cx="{xx:.0f}" cy="{y0+rnd.uniform(-26, drop):.0f}" rx="{rnd.uniform(18, 32):.0f}" ry="{rnd.uniform(14, 22):.0f}" transform="rotate({rnd.uniform(-40, 40):.0f} {xx:.0f} {y0})" fill="{rnd.choice(("#66804c", "#7a945a", "#587044"))}"/>'
    for xx in (x0 + 66, x1 - 70, x0 + 20):
        o += "".join(f'<circle cx="{xx+(c-(3-r)/2+0.5)*20:.0f}" cy="{y0+70+r*18}" r="11" fill="#6e4a66"/>' for r in range(4) for c in range(4 - r))
    return o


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


random.seed(8004)
HZ = 1270
top = ""
body = (hills(HZ, ("#b0bcbc","#acb498"), 9) + city(300, HZ+110, 480, 44, "#d0c0a0", "#84745c", 8, False, None, 2, 12) + ridge(HZ+100, 14, "#acb080", 60) + f'<path d="M-20 {HZ+250} H1100 V{H+20} H-20 Z" fill="#c8b48c"/><path d="M-20 {HZ+250} H1100 V{HZ+280} H-20 Z" fill="#dccaa4"/>' + pergola(80, 1000, HZ-200, HZ+640) + board(HZ+450, 190, 890, "#7e5a3a", 170) + capsa(310, HZ+440, 0.95) + scroll(560, HZ+400, 0.62, "#ecdfba") + bowl(780, HZ+440, 1.2, "#a8643a", "#6a4028") + "".join(f'<circle cx="{x}" cy="{HZ+y}" r="19" fill="{q}"/>' for x, y, q in ((740, 392, "#6e4a66"), (776, 384, "#b85a40"), (814, 390, "#c89a4a"))))
svg = scene(4, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#c0ac84'), (1, '#80704e')], HZ, body, seed=28, glow=(540, HZ + -80, 640, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
