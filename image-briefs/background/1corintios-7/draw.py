# Draws the 1 Coríntios 7 background (brief.md in this folder) as SVG.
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


def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def goblet(x, y, s=1.0, col="#c89c44", wine="#6a2436"):
    return (f'<path d="M{x-40*s} {y-108*s} H{x+40*s} C{x+38*s} {y-48*s} {x+20*s} {y-36*s} {x+6*s} {y-34*s} V{y-12*s} H{x+28*s} V{y} H{x-28*s} V{y-12*s} H{x-6*s} V{y-34*s} C{x-20*s} {y-36*s} {x-38*s} {y-48*s} {x-40*s} {y-108*s} Z" fill="{col}"/>'
            f'<ellipse cx="{x}" cy="{y-107*s}" rx="{40*s}" ry="{9*s}" fill="{wine}"/>')


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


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


def vine(x, y, s, leaf="#3e5a2e", grape="#5a3a5a", trunk="#4a3a2a", seed=6, arms=3):
    rnd = random.Random(seed)
    o = f'<path d="M{x} {y} C{x-10*s} {y-60*s} {x+14*s} {y-120*s} {x} {y-170*s}" stroke="{trunk}" stroke-width="{10*s:.1f}" fill="none" stroke-linecap="round"/>'
    for k in range(arms):
        a = -1 if k % 2 else 1
        yy = y - 170 * s + k * 20 * s
        ex = x + a * rnd.uniform(110, 170) * s; ey = yy - rnd.uniform(30, 70) * s
        o += f'<path d="M{x} {yy:.0f} Q{(x+ex)/2:.0f} {ey-40*s:.0f} {ex:.0f} {ey:.0f}" stroke="{trunk}" stroke-width="{5*s:.1f}" fill="none"/>'
        for t in (0.3, 0.55, 0.8, 1.0):
            px = x + (ex - x) * t; py = yy + (ey - yy) * t - 30 * s * math.sin(t * math.pi)
            o += f'<g filter="url(#leaf)"><circle cx="{px:.0f}" cy="{py:.0f}" r="{22*s:.0f}" fill="{leaf}"/><circle cx="{px+14*s:.0f}" cy="{py-8*s:.0f}" r="{16*s:.0f}" fill="{shade_hex(leaf,1.15)}"/></g>'
            if t in (0.55, 1.0):
                for gi in range(7):
                    o += f'<circle cx="{px + (gi%3-1)*7*s:.0f}" cy="{py + 18*s + (gi//3)*9*s:.0f}" r="{5*s:.1f}" fill="{grape}"/>'
    return o


random.seed(7252)
HZ = 1270
top = ""
body = ""

body += adobe_wall(-40, HZ+170, 1160, 220, "#d4b48c", "#94724e") + house(790, HZ+180, 440, 380, "#c8a47c", "#6a4a32") + vine(170, HZ+220, 1.0) + board(HZ+430, 150, 930, "#7a5636", 190) + goblet(430, HZ+422, 1.1, "#b0803c") + goblet(570, HZ+422, 1.1, "#b0803c") + soft_lamp(770, HZ+406) + f'<g fill="none" stroke="#d0a444" stroke-width="9"><ellipse cx="280" cy="{HZ+410}" rx="27" ry="13"/><ellipse cx="318" cy="{HZ+412}" rx="27" ry="13"/></g>'
svg = scene(7, [(0, '#a8a4a8'), (0.4, '#dcc4a4'), (0.68, '#f8d898')], [(0, '#c0a07c'), (1, '#8a6c4c')], HZ, body, seed=273, glow=(300, HZ -80, 620, '#fff0c4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
