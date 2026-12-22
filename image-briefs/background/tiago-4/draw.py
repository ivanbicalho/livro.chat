# Draws the Tiago 4 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


def camel(x, y, s, col="#3a2e26", kneel=False):
    if kneel:
        return (f'<path d="M{x-40*s} {y} C{x-44*s} {y-20*s} {x-30*s} {y-34*s} {x-10*s} {y-40*s} C{x} {y-56*s} {x+20*s} {y-50*s} {x+28*s} {y-34*s} '
                f'C{x+36*s} {y-36*s} {x+40*s} {y-50*s} {x+44*s} {y-62*s} L{x+56*s} {y-64*s} L{x+58*s} {y-56*s} C{x+52*s} {y-50*s} {x+50*s} {y-30*s} {x+44*s} {y} Z" fill="{col}"/>')
    return (f'<path d="M{x-40*s} {y-40*s} C{x-36*s} {y-70*s} {x-10*s} {y-80*s} {x} {y-64*s} C{x+10*s} {y-80*s} {x+30*s} {y-70*s} {x+34*s} {y-50*s} '
            f'C{x+44*s} {y-56*s} {x+48*s} {y-80*s} {x+54*s} {y-92*s} L{x+68*s} {y-94*s} L{x+68*s} {y-86*s} C{x+60*s} {y-80*s} {x+58*s} {y-56*s} {x+50*s} {y-40*s} '
            f'C{x+44*s} {y-34*s} {x+34*s} {y-32*s} {x+26*s} {y-32*s} L{x+28*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-22*s} {y-30*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-34*s} Z" fill="{col}"/>')


def caravan(x0, y, n, s=1.0, gap=150, col="#5a4634"):
    """Line of loaded camels and donkeys, far away."""
    return "".join(camel(x0 + i * gap, y + (i % 2) * 6, s, col) if i % 2 == 0 else quad(x0 + i * gap, y + 4, s * 0.8, col, "donkey", load="#a88a5e") for i in range(n))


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


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


def coin_bag(x, y, s=1.0, col="#a88458"):
    """Tied leather purse with a few coins beside it."""
    o = "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{19*s}" ry="{8*s}" fill="{c}" stroke="#8a6a2a" stroke-width="{2*s}"/>' for dx, dy, c in ((92, 0, "#d8b04c"), (128, 4, "#c8c4b8"), (108, -11, "#e0bc5c"), (-88, 2, "#d8b04c")))
    return o + f'<g transform="translate({x} {y}) scale({s})"><path d="M-22 -104 C-90 -70 -78 6 -40 8 H40 C78 6 90 -70 22 -104 Z" fill="{col}"/><path d="M-20 -104 L-40 -138 Q0 -122 40 -138 L20 -104 Z" fill="{shade_hex(col, 0.86)}"/><path d="M-24 -104 H24" stroke="#5a3e26" stroke-width="9" stroke-linecap="round"/></g>'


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


def milestone(x, y, s=1.0, col="#c4b8a0"):
    """Blank Roman milestone."""
    return f'<g transform="translate({x} {y}) scale({s})"><rect x="-52" y="-34" width="104" height="38" fill="{shade_hex(col, 0.82)}"/><path d="M-36 -30 V-230 Q0 -252 36 -230 V-30 Z" fill="{col}"/><path d="M10 -30 V-242 Q28 -238 36 -230 V-30 Z" fill="#000" opacity="0.12"/></g>'


def quad(x, y, s, col, kind="cow", load=None):
    """Cow or donkey silhouette, facing right; `load` draws two sacks."""
    if kind == "cow":
        body = f'<path d="M{x-36*s} {y-40*s} C{x-38*s} {y-58*s} {x+24*s} {y-60*s} {x+30*s} {y-46*s} L{x+46*s} {y-50*s} L{x+50*s} {y-36*s} L{x+34*s} {y-30*s} L{x+30*s} {y-24*s} L{x+28*s} {y} L{x+22*s} {y} L{x+20*s} {y-22*s} L{x-24*s} {y-22*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-26*s} Z" fill="{col}"/>'
        body += f'<path d="M{x+40*s} {y-50*s} l-4 {-8*s} M{x+46*s} {y-50*s} l4 {-8*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>'
    else:
        body = f'<path d="M{x-28*s} {y-34*s} C{x-30*s} {y-46*s} {x+16*s} {y-48*s} {x+20*s} {y-38*s} L{x+34*s} {y-56*s} L{x+42*s} {y-52*s} L{x+40*s} {y-42*s} L{x+26*s} {y-28*s} L{x+24*s} {y} L{x+19*s} {y} L{x+16*s} {y-20*s} L{x-18*s} {y-20*s} L{x-20*s} {y} L{x-25*s} {y} L{x-27*s} {y-22*s} Z" fill="{col}"/>'
        body += f'<path d="M{x+36*s} {y-56*s} l-2 {-12*s} M{x+40*s} {y-54*s} l2 {-12*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>'
    if load:
        body += f'<ellipse cx="{x-12*s}" cy="{y-40*s}" rx="{13*s}" ry="{11*s}" fill="{load}"/><ellipse cx="{x+8*s}" cy="{y-40*s}" rx="{13*s}" ry="{11*s}" fill="{shade_hex(load,0.9)}"/>'
    return body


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


random.seed(45304)
HZ = 1270
top = ""
body = (hills(HZ-60, ("#c0c8cc", "#b8bfbc"), 37) + city(640, HZ+90, 380, 120, "#b8ac98", "#8c8272", 9) + ridge(HZ+90, 20, "#b4b098", 61) + "".join(cloud(x, HZ+y, s, "#fbf8f0", o) for x, y, s, o in ((180, 60, 2.2, 0.75), (520, 110, 2.0, 0.7), (900, 130, 2.4, 0.65))) + road(780, HZ+130, 420, H+20, 20, 360, "#dccfae") + caravan(300, HZ+290, 4, 0.75, 150, "#74624e") + milestone(900, HZ+500, 1.0) + coin_bag(200, HZ+580, 1.1) + bowl(830, HZ+600, 1.0, "#a8643a", "#b4ccd0"))
svg = scene(4, [(0, '#a4b4c4'), (0.4, '#d4d4d0'), (0.68, '#f4e8cc')], [(0, '#b4aa88'), (1, '#787058')], HZ, body, seed=439, glow=(620, HZ + -40, 640, '#fffae4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
