# Draws the Jeremias 11 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def blobs(cx,cy,r,n,color,op=1.0,flat=0.8):
    out=[]
    for _ in range(n):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.8)
        out.append(f'<circle cx="{cx+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*flat:.0f}" r="{random.uniform(r*0.3,r*0.55):.0f}" fill="{color}" opacity="{op}"/>')
    return "".join(out)


def broadleaf(x, y, h, w, colors, trunk="#4a3a2a", seed=1, kind="oak"):
    """Oak or olive: a trunk with branches and a canopy of leaf clusters."""
    rnd = random.Random(seed)
    s = ""
    tw = w * (0.09 if kind == "oak" else 0.06)
    # trunk, slightly twisted
    s += (f'<path d="M{x-tw*1.6:.0f} {y} C{x-tw:.0f} {y-h*0.25:.0f} {x-tw*0.9:.0f} {y-h*0.4:.0f} {x-tw*0.5:.0f} {y-h*0.55:.0f} '
          f'L{x+tw*0.5:.0f} {y-h*0.55:.0f} C{x+tw*0.9:.0f} {y-h*0.4:.0f} {x+tw:.0f} {y-h*0.25:.0f} {x+tw*1.8:.0f} {y} Z" fill="{trunk}"/>')
    for k in range(5):
        a = math.radians(-90 + rnd.uniform(-60, 60))
        L = h * rnd.uniform(0.25, 0.4)
        sx, sy = x, y - h * rnd.uniform(0.4, 0.55)
        s += f'<path d="M{sx:.0f} {sy:.0f} Q{sx+L*0.4*math.cos(a)+10:.0f} {sy+L*0.6*math.sin(a):.0f} {sx+L*math.cos(a):.0f} {sy+L*math.sin(a):.0f}" stroke="{trunk}" stroke-width="{tw*0.5:.0f}" fill="none" stroke-linecap="round"/>'
    # canopy
    blobs = ""
    for i in range(70 if kind == "oak" else 50):
        ang = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 1) ** 0.6
        cx = x + math.cos(ang) * r * w * 0.5
        cy = y - h * 0.68 + math.sin(ang) * r * h * 0.3
        rr = rnd.uniform(0.08, 0.16) * w * (1 if kind == "oak" else 0.7)
        col = colors[min(len(colors) - 1, int((cy - (y - h)) / (h * 0.6) * len(colors) * rnd.uniform(0.7, 1.1)))] if cy > y - h else colors[0]
        blobs += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr:.0f}" fill="{col}"/>'
    s += f'<g filter="url(#leaf)">{blobs}</g>'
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


def flames(x, y, s=1.0, seed=3):
    rnd = random.Random(seed)
    o = ""
    for dx, c in ((-50, "#e07a30"), (46, "#e07a30"), (-20, "#f4a444"), (20, "#f0943a"), (0, "#ffe09a")):
        h = (120 + rnd.uniform(0, 70)) * s
        o += f'<path d="M{x+dx*s} {y} C{x+dx*s-34*s} {y-h*0.35:.0f} {x+dx*s-6*s} {y-h*0.6:.0f} {x+dx*s+4*s} {y-h:.0f} C{x+dx*s+30*s} {y-h*0.6:.0f} {x+dx*s+32*s} {y-h*0.3:.0f} {x+dx*s} {y} Z" fill="{c}" opacity="0.85"/>'
    return f'<g filter="url(#b3)">{o}</g>'


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def lamb(x, y, s=1.0, col="#ece6d8"):
    wool = "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{14*s}" fill="{col}"/>' for dx, dy in ((-30, -40), (-12, -46), (6, -44), (22, -38), (-22, -28), (0, -30), (18, -26)))
    return (''.join(f'<rect x="{x+dx*s}" y="{y-24*s}" width="{6*s}" height="{24*s}" fill="#5a4a3a"/>' for dx in (-28, -16, 10, 22))
            + wool + f'<ellipse cx="{x+42*s}" cy="{y-46*s}" rx="{13*s}" ry="{9*s}" fill="#3a302a"/>')


def olive(x, y, h, w, seed, cols=("#7a8668", "#6a7658", "#5a6648", "#4a5638"), trunk="#5a4a3a"):
    return broadleaf(x, y, h, w, list(cols), trunk, seed, kind="olive")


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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


random.seed(24011)
HZ = 1240
top = ''
body = olive(830, HZ+400, 640, 540, 11) + flames(900, HZ+60, 1.1) + glow_at(880, HZ-20, 260, 220, '#ff9a50', 0.45) + lamb(270, HZ+440, 2.8) + scroll(400, HZ+610, 1.0, '#cfc0a0')
svg = scene(11, [(0, '#505466'), (0.45, '#808389'), (0.7, '#b4b3a1')], [(0, '#7a755b'), (1, '#454332')], HZ, body, seed=24011, glow=None, top=top, far=('#646871', 44), near=('#5b5b52', 24), ground_op=0.28)
(Path(__file__).parent / 'image.svg').write_text(svg)
