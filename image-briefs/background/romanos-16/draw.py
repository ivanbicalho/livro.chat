# Draws the Romanos 16 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def cypress(x,y,h,w,col,hi):
    # tall narrow flame-shaped tree, edge broken by small bumps
    pts=[]
    n=28
    for i in range(n+1):
        t=i/n; yy=y-h*t
        ww=w*math.sin(math.pi*min(1,t*1.05+0.02))**0.7*(1-t*0.35)
        pts.append((x-ww*random.uniform(0.85,1.05),yy))
    right=[]
    for i in range(n,-1,-1):
        t=i/n; yy=y-h*t
        ww=w*math.sin(math.pi*min(1,t*1.05+0.02))**0.7*(1-t*0.35)
        right.append((x+ww*random.uniform(0.85,1.05),yy))
    d="M"+" L".join(f"{a:.0f} {b:.0f}" for a,b in pts+right)+" Z"
    return f'<path d="{d}" fill="{col}"/><path d="{d}" fill="{hi}" filter="url(#foliage)" opacity="0.5"/>'


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def houses(y, col, seed):
    rnd = random.Random(seed); o = ""
    for x in range(-20, 1090, 62):
        hh = rnd.uniform(50, 130)
        o += f'<rect x="{x}" y="{y-hh:.0f}" width="70" height="{hh+60:.0f}" fill="{shade_hex(col, rnd.uniform(0.94, 1.06))}"/><rect x="{x+26}" y="{y-hh+22:.0f}" width="12" height="18" fill="#5a4436" opacity="0.4"/>'
    return o


def letter(x, y, s=1.0, col="#e6d6ae", seal="#9a3a34", ang=0):
    """Folded sealed letter."""
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-90*s}" y="{y-56*s}" width="{180*s}" height="{112*s}" rx="{8*s}" fill="{col}"/><path d="M{x-90*s} {y-16*s} H{x+90*s} M{x-90*s} {y+22*s} H{x+90*s}" stroke="#000" stroke-width="{3*s}" opacity="0.12"/>'
            f'<path d="M{x} {y-56*s} V{y+56*s}" stroke="#7a5a34" stroke-width="{8*s}"/><circle cx="{x}" cy="{y}" r="{22*s}" fill="{seal}"/><circle cx="{x}" cy="{y}" r="{12*s}" fill="{shade_hex(seal, 1.25)}"/></g>')


def prop_lamp(x, y):
    return (f'<circle cx="{x}" cy="{y-60}" r="160" fill="#ffc870" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            f'<path d="M{x-50} {y} C{x-50} {y-30} {x+50} {y-30} {x+56} {y-10} L{x+76} {y-16} L{x+66} {y+6} C{x+34} {y+22} {x-34} {y+22} {x-50} {y} Z" fill="#8a5a32"/>'
            f'<path d="M{x+72} {y-18} C{x+66} {y-48} {x+82} {y-64} {x+76} {y-86} C{x+96} {y-64} {x+90} {y-38} {x+72} {y-18} Z" fill="#ffd27a"/>')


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


def soft_lamp(x, y):
    """Oil lamp with an edgeless glow."""
    import re
    return glow_at(x, y - 10, 260, 220, "#ffe0a0", 0.7) + re.sub(r'<(?:ellipse|circle)[^>]*(?:filter|screen)[^>]*/>', '', prop_lamp(x, y))


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def wax_tablet(x, y, s=1.0, ang=0):
    """Open wax tablet with a stylus, blank."""
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})">' + "".join(f'<rect x="{k}" y="-90" width="130" height="180" rx="6" fill="#80583a"/><rect x="{k+14}" y="-76" width="102" height="152" fill="#4a3a34"/><path d="M{k+24} -66 h40" stroke="#fff" stroke-width="4" opacity="0.14"/>' for k in (-134, 4))
            + '<path d="M-4 -50 h8 M-4 50 h8" stroke="#c8b080" stroke-width="8"/><path d="M160 80 L210 -80" stroke="#b8a068" stroke-width="9" stroke-linecap="round"/></g>')



random.seed(5385)
HZ = 1270
top = ""
body = ""
top = stars(30, 40, 500, 31)
body += hills(HZ, ("#8c80a0","#8a7a94"), 9) + city(60, HZ+110, 960, 96, "#a88a7c", "#54424a", 9, False, "#ffd890", 3, 22) + houses(HZ+190, "#b0907c", 8) + "".join(f'<rect x="{x}" y="{HZ+y}" width="16" height="24" fill="#ffd890"/>' for x, y in ((90, 210), (250, 214), (470, 206), (640, 214), (820, 208), (990, 212))) + cypress(170, HZ+330, 330, 58, "#4a5448", "#5c6656") + cypress(930, HZ+330, 370, 62, "#4a5448", "#5c6656") + f'<rect x="-20" y="{HZ+230}" width="1120" height="260" fill="#8a7470"/><rect x="-20" y="{HZ+470}" width="1120" height="40" fill="#c0a490"/><rect x="-20" y="{HZ+510}" width="1120" height="400" fill="#a08474"/>' + letter(270, HZ+440, 1.05, "#ecdfba", "#9a3a34", -4) + wax_tablet(620, HZ+400, 0.85, -3) + soft_lamp(920, HZ+458)
svg = scene(16, [(0, '#6c6a8c'), (0.4, '#b48c98'), (0.68, '#eeb890')], [(0, '#8a7470'), (1, '#54464a')], HZ, body, seed=400, glow=(640, HZ -20, 600, '#ffdca4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
