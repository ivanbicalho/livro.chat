# Draws the Jeremias 23 background (brief.md in this folder) as SVG.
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


def flock(cx, cy, w, h, n, s=1.0, seed=2, col="#ece6d8"):
    """Grazing sheep, bigger towards the front."""
    rnd = random.Random(seed)
    pts = sorted(((cx + rnd.uniform(-w, w) / 2, cy + rnd.uniform(-h, h) / 2) for _ in range(n)), key=lambda p: p[1])
    o = ""
    for x, y in pts:
        k = s * (0.8 + 0.5 * (y - cy + h / 2) / h)
        d = rnd.choice((-1, 1))
        o += (f'<g transform="translate({x:.0f} {y:.0f}) scale({k*d:.2f} {k:.2f})"><path d="M-22 14 V34 M-10 16 V36 M14 16 V36 M24 14 V34" stroke="#4a3e34" stroke-width="6"/>'
              f'<ellipse rx="38" ry="24" fill="{col}"/><circle cx="-24" cy="-10" r="14" fill="{col}"/><circle cx="0" cy="-16" r="16" fill="{col}"/><circle cx="22" cy="-10" r="14" fill="{col}"/>'
              f'<path d="M34 -8 Q58 -10 60 8 Q56 20 44 14 Q34 8 34 -8 Z" fill="#5a4a3e"/><path d="M36 -8 l-10 6" stroke="#5a4a3e" stroke-width="6" stroke-linecap="round"/></g>')
    return o


def fold(x, y, w, h, col="#8a8070"):
    return "".join(f'<ellipse cx="{x - w/2 + i*w/14:.0f}" cy="{y - (i%2)*6}" rx="{w/24:.0f}" ry="{h/2:.0f}" fill="{shade_hex(col, 0.9 + (i%3)*0.08)}"/>' for i in range(15))


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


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


def sheaf(x, y, s=1.0, col="#d8b464"):
    """Bound sheaf standing on its stalks, ears spread on top."""
    rnd = random.Random(int(x) + int(y)); o = f'<ellipse cx="{x}" cy="{y}" rx="{52*s}" ry="{9*s}" fill="#000" opacity="0.14"/>'
    for i in range(23):
        k = (i - 11) / 11; c = shade_hex(col, rnd.uniform(0.78, 1.12)); tx = x + k * 64 * s; ty = y - (176 - 34 * k * k) * s
        o += f'<path d="M{x+k*42*s:.0f} {y-abs(k)*4*s:.0f} Q{x+k*8*s:.0f} {y-84*s:.0f} {tx:.0f} {ty:.0f}" stroke="{c}" stroke-width="{5*s:.1f}" fill="none"/><ellipse cx="{tx+k*5*s:.0f}" cy="{ty-10*s:.0f}" rx="{6.5*s:.1f}" ry="{20*s:.1f}" fill="{c}" transform="rotate({k*28:.0f} {tx:.0f} {ty:.0f})"/>'
    return o + f'<path d="M{x-25*s} {y-80*s} Q{x} {y-70*s} {x+25*s} {y-80*s}" stroke="#8a6a2a" stroke-width="{11*s:.1f}" fill="none" stroke-linecap="round"/>'


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def sprout_stump(x, y, s=1.0):
    """A felled tree whose stump sprouts again."""
    o = f'<path d="M{x-90*s} {y} C{x-60*s} {y-30*s} {x-62*s} {y-90*s} {x-58*s} {y-120*s} H{x+58*s} C{x+62*s} {y-90*s} {x+60*s} {y-30*s} {x+96*s} {y} Z" fill="#6e5238"/><ellipse cx="{x}" cy="{y-120*s}" rx="{58*s}" ry="{17*s}" fill="#c8a478"/><ellipse cx="{x}" cy="{y-120*s}" rx="{34*s}" ry="{10*s}" fill="none" stroke="#9a7650" stroke-width="{4*s}"/>'
    for dx, h, a in ((-54, 120, -18), (-20, 170, -4), (30, 140, 8), (62, 100, 22)):
        o += f'<g transform="rotate({a} {x+dx*s} {y-110*s})"><path d="M{x+dx*s} {y-104*s} v{-h*s}" stroke="#6e8a48" stroke-width="{7*s}"/>' + "".join(f'<ellipse cx="{x+(dx+(13 if k%2 else -13))*s}" cy="{y-(130+k*24)*s}" rx="{15*s}" ry="{7*s}" fill="#86a858" transform="rotate({-30 if k%2 else 30} {x+(dx+(13 if k%2 else -13))*s} {y-(130+k*24)*s})"/>' for k in range(int(h/26))) + "</g>"
    return o


random.seed(24023)
HZ = 1240
top = ''
body = hills(HZ+50, ['#a8b888','#98a878'], 23, 90) + fold(280, HZ+380, 480, 220, '#a0957e') + flock(290, HZ+360, 330, 60, 6, 1.2, 23) + sprout_stump(840, HZ+470, 2.1) + sheaf(560, HZ+600, 1.2)
svg = scene(23, [(0, '#90b8ba'), (0.45, '#ccdac0'), (0.7, '#f1e6c0')], [(0, '#99a967'), (1, '#57663e')], HZ, body, seed=24023, glow=(540, HZ - 200, 560, '#fef8d6'), top=top, far=('#93a98d', 44), near=('#83976c', 24), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
