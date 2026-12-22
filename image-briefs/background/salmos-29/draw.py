# Draws the Salmos 29 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def cedar(x, y, h, w, col="#3e5440", trunk="#4e3c2c", seed=1):
    """Cedar of Lebanon: flat, layered branches."""
    rnd = random.Random(seed)
    s = f'<path d="M{x-w*0.05} {y} L{x-w*0.02} {y-h} L{x+w*0.02} {y-h} L{x+w*0.05} {y} Z" fill="{trunk}"/>'
    g = ""
    for i in range(8):
        t = i / 7
        yy = y - h * (0.32 + 0.66 * t); ww = w * (0.5 - 0.36 * t) * rnd.uniform(0.85, 1.1); dx = rnd.uniform(-0.06, 0.06) * w
        g += f'<ellipse cx="{x+dx:.0f}" cy="{yy:.0f}" rx="{ww:.0f}" ry="{h*0.042:.0f}" fill="{shade_hex(col, rnd.uniform(0.85, 1.2))}"/>'
    return s + f'<g filter="url(#leaf)">{g}</g>'


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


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


def lightning(x, y, ln, seed=1, col="#fff6d8"):
    rnd = random.Random(seed)
    pts = [(x, y)]
    for _ in range(7):
        x += rnd.uniform(-40, 40); y += ln / 7; pts.append((x, y))
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
    return f'<path d="{d}" stroke="{col}" stroke-width="10" fill="none" opacity="0.3" filter="url(#b8)"/><path d="{d}" stroke="{col}" stroke-width="3" fill="none" opacity="0.8"/>'


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


def rain(x0, x1, y0, y1, n, col="#e8eef4", slant=-20, seed=2, op=0.35, ln=30):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0,x1):.0f} {rnd.uniform(y0,y1):.0f} l{slant*ln/30:.0f} {ln}" stroke="{col}" stroke-width="2" opacity="{op}"/>' for _ in range(n))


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


def sprout_stump(x, y, s=1.0):
    """A felled tree whose stump sprouts again."""
    o = f'<path d="M{x-90*s} {y} C{x-60*s} {y-30*s} {x-62*s} {y-90*s} {x-58*s} {y-120*s} H{x+58*s} C{x+62*s} {y-90*s} {x+60*s} {y-30*s} {x+96*s} {y} Z" fill="#6e5238"/><ellipse cx="{x}" cy="{y-120*s}" rx="{58*s}" ry="{17*s}" fill="#c8a478"/><ellipse cx="{x}" cy="{y-120*s}" rx="{34*s}" ry="{10*s}" fill="none" stroke="#9a7650" stroke-width="{4*s}"/>'
    for dx, h, a in ((-54, 120, -18), (-20, 170, -4), (30, 140, 8), (62, 100, 22)):
        o += f'<g transform="rotate({a} {x+dx*s} {y-110*s})"><path d="M{x+dx*s} {y-104*s} v{-h*s}" stroke="#6e8a48" stroke-width="{7*s}"/>' + "".join(f'<ellipse cx="{x+(dx+(13 if k%2 else -13))*s}" cy="{y-(130+k*24)*s}" rx="{15*s}" ry="{7*s}" fill="#86a858" transform="rotate({-30 if k%2 else 30} {x+(dx+(13 if k%2 else -13))*s} {y-(130+k*24)*s})"/>' for k in range(int(h/26))) + "</g>"
    return o


def waves(y0, y1, col, hl="#dfeaea", amp=16, n=6, seed=4):
    """Rows of sea waves, closer together towards the horizon."""
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for i in range(n):
        t = (i + 0.4) / n
        y = y0 + (y1 - y0) * t ** 1.5; a = amp * (0.3 + t); l = 60 + 150 * t; x = -l * rnd.random() - 40
        d = f"M{x:.0f} {y:.0f}"
        while x < W + 60:
            d += f" q{l*0.5:.0f} {-a*1.8:.0f} {l:.0f} 0"; x += l
        s += f'<path d="{d} V{y1} H-60 Z" fill="{shade_hex(col, 1 - 0.07 * (i % 2) - 0.03 * i)}"/><path d="{d}" stroke="{hl}" stroke-width="{1.5+3*t:.1f}" fill="none" opacity="0.4"/>'
    return s


random.seed(2029)
HZ = 1240
top = lightning(520, 150, 700, 4) + cloud(300, 200, 3, '#46525c', 0.7)
body = peak(600, HZ+50, 700, 380, "#5c6a74", 6, "#dfe6ea") + cedar(140, HZ+300, 620, 360) + cedar(950, HZ+280, 560, 330, seed=4) + sprout_stump(520, HZ+330, 0.01) + f'<path d="M440 {HZ+330} L456 {HZ+190} L486 {HZ+230} L506 {HZ+170} L526 {HZ+250} L560 {HZ+330} Z" fill="#6a4e36"/><g transform="rotate(74 540 {HZ+300})">' + cedar(540, HZ+300, 420, 220, "#34483a", seed=7) + '</g>'
body += waves(HZ+430, H+40, "#46606c", seed=29) + rain(-40, 1120, 60, 1400, 80)
svg = scene(29, [(0, '#2e3640'), (0.45, '#566470'), (0.7, '#8c9494')], [(0, '#5a5c54'), (1, '#2e3230')], HZ, body, seed=2029, glow=None, top=top, far=('#4c565e', 50), near=('#4a504e', 24), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
