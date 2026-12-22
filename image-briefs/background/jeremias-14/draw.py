# Draws the Jeremias 14 background (brief.md in this folder) as SVG.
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


def crack(x0, x1, y, col="#120c0a"):
    rnd = random.Random(16)
    pts_top = []; pts_bot = []
    n = 12
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; w = 40 * math.sin(math.pi * i / n) + 4
        yy = y + rnd.uniform(-20, 20)
        pts_top.append(f"{x:.0f},{yy - w/2:.0f}"); pts_bot.append(f"{x:.0f},{yy + w/2:.0f}")
    return f'<polygon points="{" ".join(pts_top + pts_bot[::-1])}" fill="{col}"/>'


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


def gazelle(x, y, s=1.0, col="#a87a4a"):
    return (f'<path d="M{x-30*s} {y-40*s} C{x-30*s} {y-52*s} {x+20*s} {y-54*s} {x+24*s} {y-44*s} L{x+34*s} {y-70*s} L{x+42*s} {y-66*s} L{x+32*s} {y-38*s} L{x+26*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-20*s} {y-30*s} L{x-24*s} {y} L{x-28*s} {y} Z" fill="{col}"/>'
            f'<path d="M{x+36*s} {y-70*s} q-4 {-20*s} 4 {-30*s} M{x+40*s} {y-68*s} q2 {-20*s} 10 {-28*s}" stroke="#3a2a1a" stroke-width="{2.5*s:.1f}" fill="none"/>')


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def pool(x, y, w, h, water="#7aa0a4", rim="#c8bea6"):
    """Stone-lined pool or press vat seen in perspective; x, y is the centre."""
    a, b = w / 2, h / 2
    def quad_(ax, bx, t, bt, c): return f'<path d="M{x - ax:.0f} {y + t:.0f} H{x + ax:.0f} L{x + bx:.0f} {y + bt:.0f} H{x - bx:.0f} Z" fill="{c}"/>'
    return (quad_(a * 0.86, a * 1.08, -b * 1.2, b * 1.25, rim) + f'<path d="M{x - a * 1.08:.0f} {y + b * 1.25:.0f} H{x + a * 1.08:.0f} v{h * 0.16:.0f} H{x - a * 1.08:.0f} Z" fill="{shade_hex(rim, 0.78)}"/>'
            + quad_(a * 0.78, a * 0.94, -b * 0.92, b * 0.92, shade_hex(water, 0.6)) + quad_(a * 0.8, a * 0.94, -b * 0.6, b * 0.92, water)
            + "".join(f'<path d="M{x + dx * a:.0f} {y + dy * b:.0f} h{a * 0.3:.0f}" stroke="#fff" stroke-width="3" opacity="0.25"/>' for dx, dy in ((-0.6, -0.1), (0.1, 0.2), (-0.3, 0.55), (0.3, -0.35))))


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


random.seed(24014)
HZ = 1240
top = ''
body = crack(-20, 700, HZ+300) + crack(200, 1100, HZ+430) + crack(-20, 560, HZ+620) + pool(820, HZ+540, 380, 120, '#a08860', '#b8a07a') + jar(560, HZ+600, 1.5) + gazelle(240, HZ+440, 2.3) + dry_grass(20, HZ+250, 60, 30, '#a08c50')
svg = scene(14, [(0, '#b7c0bd'), (0.45, '#e8deaf'), (0.7, '#f7edc0')], [(0, '#d5bd7a'), (1, '#9c8149')], HZ, body, seed=24014, glow=(260, HZ - 200, 560, '#fff8d8'), top=top, far=('#c5ad82', 44), near=('#b59b66', 24), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
