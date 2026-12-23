# Draws the Apocalipse 12 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


def acacia(x, y, s=1.0, col="#4a5a34", trunk="#4a3a2a"):
    return (f'<path d="M{x} {y} L{x+4*s} {y-80*s} L{x-40*s} {y-130*s} M{x+4*s} {y-80*s} L{x+50*s} {y-126*s}" stroke="{trunk}" stroke-width="{7*s}" fill="none"/>'
            f'<ellipse cx="{x+4*s}" cy="{y-140*s}" rx="{110*s}" ry="{22*s}" fill="{col}" filter="url(#leaf)"/>')


def cliff(x0, x1, ytop, col, seed):
    rnd = random.Random(seed); pts = [f"{x0},1990"]
    for i in range(12):
        x = x0 + (x1 - x0) * i / 11; pts.append(f"{x:.0f},{ytop + rnd.uniform(-60, 60) + (abs(i-5.5)*-10):.0f}")
    pts.append(f"{x1},1990")
    bands = "".join(f'<path d="M{x0} {ytop+80+k*70} L{x1} {ytop+60+k*70}" stroke="#000" stroke-width="6" opacity="0.08"/>' for k in range(10))
    return f'<g><polygon points="{" ".join(pts)}" fill="{col}"/>{bands}</g>'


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def star8(x, y, r, col="#fff4cc", op=0.95):
    """Eight-pointed star with a halo."""
    p = " ".join(f"{x+(r if k%4==0 else r*0.5 if k%2==0 else r*0.2)*math.cos(k*math.pi/8):.1f},{y+(r if k%4==0 else r*0.5 if k%2==0 else r*0.2)*math.sin(k*math.pi/8):.1f}" for k in range(16))
    return glow_at(x, y, r * 2.6, r * 2.6, col, 0.6) + f'<polygon points="{p}" fill="{col}" opacity="{op}"/>'


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def twelve_stars(x, y, rx, ry, size=17):
    """A crown of twelve stars in an arch."""
    return "".join(star8(x + rx * math.cos(math.radians(180 + i * 180 / 11)), y + ry * math.sin(math.radians(180 + i * 180 / 11)), size, "#fff2c4", 0.9) for i in range(12))


random.seed(63112)
HZ = 1250
top = stars(90, 20, 1100, 44) + twelve_stars(540, 470, 250, 210) + f'<path d="M450 560 A90 90 0 0 0 630 560 A112 112 0 0 1 450 560 Z" fill="#f4f0dc"/>'
body = (hills(HZ-10, ("#8c8498", "#80788a", "#8c7e78"), 37, amp=60) + cliff(-60, 260, HZ+120, "#7c6c62", 4) + cliff(860, 1140, HZ+60, "#75665e", 6) + ridge(HZ+330, 22, "#94826e", 98) + f'<path d="M300 {HZ+345} C420 {HZ+400} 520 {HZ+390} 560 {HZ+470} C570 {HZ+490} 640 {HZ+500} 690 {HZ+490} C640 {HZ+440} 600 {HZ+350} 420 {HZ+325} Z" fill="#8cacc0"/>' + crack(500, 860, HZ+500, "#2c2420") + acacia(850, HZ+470, 1.0))
svg = scene(12, [(0, "#141c3a"), (0.42, "#3c4c74"), (0.67, "#a49cac")], [(0, "#9c8c7c"), (1, "#54483e")], HZ, body, seed=412, glow=(540, 560, 460, "#6c7cac"), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / "image.svg").write_text(svg)
