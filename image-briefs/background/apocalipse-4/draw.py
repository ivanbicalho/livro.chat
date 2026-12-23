# Draws the Apocalipse 4 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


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


def glass_sea(y0, y1, top="#b8d8dc", bottom="#6c98a8", tint=None, n=26, seed=6):
    """Still, transparent sea with long flat reflections."""
    r = random.Random(seed)
    o = f'<linearGradient id="gls" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient><rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#gls)"/>'
    for _ in range(n):
        yy = r.uniform(y0 + 8, y1); k = (yy - y0) / (y1 - y0)
        o += f'<ellipse cx="{r.uniform(0, W):.0f}" cy="{yy:.0f}" rx="{r.uniform(60, 200)*(0.5+k):.0f}" ry="{2+6*k:.1f}" fill="{r.choice(tint) if tint else "#ffffff"}" opacity="{r.uniform(0.15, 0.4):.2f}"/>'
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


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


def sky_door(x, y, w, h, light="#fffbe8", frame="#e6cc90"):
    """Open double door of light standing in the sky, among clouds."""
    r = w / 2
    return (glow_at(x, y - h * 0.5, w * 2.4, h * 1.2, "#fff2c8", 0.7) + f'<path d="M{x-r-12} {y} V{y-h+r} A{r+12} {r+12} 0 0 1 {x+r+12} {y-h+r} V{y} Z" fill="{frame}" opacity="0.9"/><path d="M{x-r} {y} V{y-h+r} A{r} {r} 0 0 1 {x+r} {y-h+r} V{y} Z" fill="{light}"/>'
            f'<path d="M{x-r} {y-h+r} L{x-r-w*0.42} {y-h+r-26} V{y+26} L{x-r} {y} Z M{x+r} {y-h+r} L{x+r+w*0.42} {y-h+r-26} V{y+26} L{x+r} {y} Z" fill="{shade_hex(frame, 0.86)}" opacity="0.9"/>')


def stand_lamp(x, y, s=1.0, col="#c8a04a"):
    """Single oil lamp on a tall golden stand."""
    return (glow_at(x, y - 226 * s, 90 * s, 90 * s, "#ffdf9a", 0.6) + f'<path d="M{x-34*s} {y} L{x-9*s} {y-24*s} H{x+9*s} L{x+34*s} {y} Z" fill="{col}"/><rect x="{x-5*s}" y="{y-196*s}" width="{10*s}" height="{176*s}" fill="{col}"/><circle cx="{x}" cy="{y-110*s}" r="{10*s}" fill="{shade_hex(col, 1.1)}"/>'
            f'<path d="M{x-32*s} {y-206*s} H{x+32*s} C{x+26*s} {y-184*s} {x-26*s} {y-184*s} {x-32*s} {y-206*s} Z" fill="{shade_hex(col, 1.12)}"/><path d="M{x} {y-206*s} C{x-15*s} {y-224*s} {x-3*s} {y-240*s} {x+1*s} {y-258*s} C{x+9*s} {y-240*s} {x+15*s} {y-224*s} {x} {y-206*s} Z" fill="#fff0b8"/>')


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


random.seed(63104)
HZ = 1250
top = stars(50, 20, 480, 4)
body = ('<g filter="url(#b3)" opacity="0.5">' + "".join(f'<path d="M{540-r} {HZ} A{r} {r} 0 0 1 {540+r} {HZ}" stroke="{c}" stroke-width="20" fill="none"/>' for r, c in ((440, "#3c9478"), (420, "#64b494"), (400, "#a4dcc0"))) + '</g>' + sky_door(540, HZ+10, 200, 330) + "".join(cloud(x, HZ+y, s, "#f4f8f4", 0.85) for x, y, s in ((180, 0, 1.6), (400, 20, 1.3), (700, 20, 1.3), (920, 0, 1.6))) + glass_sea(HZ+40, H+20) + "".join(stand_lamp(x, HZ+y, 1.0) for x, y in ((150, 440), (280, 480), (410, 505), (540, 515), (670, 505), (800, 480), (930, 440))))
svg = scene(4, [(0, "#24385c"), (0.4, "#6494a4"), (0.66, "#e8f0d8")], [(0, "#a8ccd0"), (1, "#5c8898")], HZ, body, seed=404, glow=(540, HZ-120, 700, "#f8fff0"), top=top, far=None, near=None, ground_op=0.02)
(Path(__file__).parent / "image.svg").write_text(svg)
