# Draws the Atos 19 background (brief.md in this folder) as SVG.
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


def greek_temple(x, y, s=1.0, col="#e0d8c4", n=6):
    """Greek temple front: steps, columns, entablature and gable."""
    w = 60 * n * s
    o = "".join(f'<rect x="{x-w/2-(3-i)*12*s:.0f}" y="{y-(i+1)*12*s:.0f}" width="{w+(3-i)*24*s:.0f}" height="{12*s+1:.0f}" fill="{shade_hex(col, 0.84+0.05*i)}"/>' for i in range(3))
    o += f'<rect x="{x-w/2+10*s:.0f}" y="{y-236*s:.0f}" width="{w-20*s:.0f}" height="{200*s:.0f}" fill="{shade_hex(col, 0.6)}"/>'
    for i in range(n):
        cx = x - w/2 + (i + 0.5) * 60 * s
        o += f'<path d="M{cx-13*s:.0f} {y-36*s:.0f} L{cx-10*s:.0f} {y-226*s:.0f} H{cx+10*s:.0f} L{cx+13*s:.0f} {y-36*s:.0f} Z" fill="{col}"/><path d="M{cx+3*s:.0f} {y-36*s:.0f} V{y-226*s:.0f} H{cx+10*s:.0f} L{cx+13*s:.0f} {y-36*s:.0f} Z" fill="#000" opacity="0.1"/><rect x="{cx-17*s:.0f}" y="{y-238*s:.0f}" width="{34*s:.0f}" height="{13*s:.0f}" fill="{col}"/>'
    o += f'<rect x="{x-w/2-8*s:.0f}" y="{y-268*s:.0f}" width="{w+16*s:.0f}" height="{32*s:.0f}" fill="{shade_hex(col, 0.94)}"/><path d="M{x-w/2-16*s:.0f} {y-268*s:.0f} L{x} {y-350*s:.0f} L{x+w/2+16*s:.0f} {y-268*s:.0f} Z" fill="{col}"/><path d="M{x-w/2+26*s:.0f} {y-275*s:.0f} L{x} {y-334*s:.0f} L{x+w/2-26*s:.0f} {y-275*s:.0f} Z" fill="{shade_hex(col, 0.82)}"/>'
    return o



def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
    return o


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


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


def silver(x, y, n, spread, seed=3):
    """Pieces of weighed silver (there were no coins yet)."""
    r = random.Random(seed)
    return "".join(f'<path d="M{(a:=x+r.uniform(-spread,spread)):.0f} {(b:=y+r.uniform(-18,18)):.0f} l{r.uniform(12,24):.0f} {-r.uniform(4,12):.0f} l{r.uniform(8,16):.0f} {r.uniform(8,14):.0f} l{-r.uniform(14,24):.0f} {r.uniform(6,12):.0f} Z" fill="{r.choice(("#d4d8dc","#b4bac0","#e6e8ea"))}"/>' for _ in range(n))


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def theatre_seats(x, y, w, h, col="#cdbf9e", rows=11):
    """Semicircular stone theatre cut in a hillside, seen from the stage."""
    o = ""
    for i in range(rows):
        t = 1 - i / rows
        rx, ry = w * (0.3 + 0.7 * t) / 2, h * (0.24 + 0.76 * t)
        o += f'<path d="M{x-rx:.0f} {y} A{rx:.0f} {ry:.0f} 0 0 1 {x+rx:.0f} {y} Z" fill="{shade_hex(col, 1.04 if i % 2 else 0.86)}"/>'
    o += "".join(f'<path d="M{x+math.cos(math.radians(a))*w*0.16:.0f} {y-math.sin(math.radians(a))*h*0.3:.0f} L{x+math.cos(math.radians(a))*w*0.49:.0f} {y-math.sin(math.radians(a))*h*0.98:.0f}" stroke="{shade_hex(col, 0.72)}" stroke-width="7"/>' for a in (22, 48, 74, 106, 132, 158))
    return o + f'<ellipse cx="{x}" cy="{y}" rx="{w*0.16:.0f}" ry="{h*0.12:.0f}" fill="{shade_hex(col, 1.12)}"/>'



random.seed(3092)
HZ = 1270
top = ""
body = ""

body += peak(520, HZ+200, 1200, 430, "#b4a884", 5) + greek_temple(950, HZ+120, 0.42, "#f0e8d4", 8) + theatre_seats(450, HZ+210, 760, 300, "#d8caa8", 11) + ridge(HZ+215, 10, "#c0a87c", 61) + glow_at(330, HZ+480, 280, 190, "#ffb060", 0.55) + logs(330, HZ+530, 0.9, "#5a4030") + flames(330, HZ+510, 1.0) + scroll(590, HZ+570, 0.45) + scroll(160, HZ+610, 0.4, "#dcc89c") + silver(820, HZ+570, 9, 90, 4)
svg = scene(19, [(0, '#a8a4a8'), (0.4, '#dcc4a4'), (0.68, '#f8d898')], [(0, '#c0a87c'), (1, '#88724c')], HZ, body, seed=101, glow=(860, HZ -60, 620, '#fff0c4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
