# Draws the Atos 10 background (brief.md in this folder) as SVG.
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


def dove(x, y, s=1.0, col="#b8b4ac"):
    return (f'<ellipse cx="{x}" cy="{y-16*s}" rx="{26*s}" ry="{15*s}" fill="{col}"/><circle cx="{x+22*s}" cy="{y-30*s}" r="{9*s}" fill="{col}"/>'
            f'<path d="M{x+30*s} {y-30*s} l{7*s} {2*s} l{-7*s} {2*s} Z" fill="#8a6a4a"/><path d="M{x-24*s} {y-18*s} l{-22*s} {-6*s} l{4*s} {12*s} Z" fill="{shade_hex(col,0.8)}"/>'
            f'<path d="M{x-8*s} {y-24*s} C{x} {y-34*s} {x+12*s} {y-28*s} {x+14*s} {y-18*s}" stroke="{shade_hex(col,0.75)}" stroke-width="{2*s:.1f}" fill="none"/>')


def great_sheet(x, y, s=1.0, col="#f0e8d6"):
    """Large sheet lowered from the sky by its four corners, with animals inside."""
    o = f'<path d="M{x-250*s} {y-210*s} L{x-60*s} {y-760*s} M{x+250*s} {y-210*s} L{x+60*s} {y-760*s} M{x-150*s} {y-250*s} L{x-30*s} {y-760*s} M{x+150*s} {y-250*s} L{x+30*s} {y-760*s}" stroke="#fff8e0" stroke-width="{4*s}" opacity="0.4"/>'
    o += f'<path d="M{x-250*s} {y-210*s} L{x-150*s} {y-250*s} Q{x} {y-150*s} {x+150*s} {y-250*s} L{x+250*s} {y-210*s} Q{x} {y-60*s} {x-250*s} {y-210*s} Z" fill="{shade_hex(col, 0.8)}"/>'
    o += quad(x-100*s, y-134*s, 1.1*s, "#8a7258") + quad(x+76*s, y-134*s, 0.9*s, "#6a5a48") + dove(x+6*s, y-262*s, 0.6*s, "#b0a490")
    return o + f'<path d="M{x-250*s} {y-210*s} Q{x-10*s} {y-70*s} {x+250*s} {y-210*s} C{x+200*s} {y-60*s} {x+110*s} {y+20*s} {x} {y+20*s} C{x-110*s} {y+20*s} {x-200*s} {y-60*s} {x-250*s} {y-210*s} Z" fill="{col}"/>' + "".join(f'<path d="M{x+k*150*s} {y-(150-30*abs(k))*s} Q{x+k*90*s} {y-50*s} {x+k*26*s} {y+10*s}" stroke="#000" stroke-width="{4*s}" fill="none" opacity="0.1"/>' for k in (-1, -0.5, 0, 0.5, 1))



def houses(y, col, seed):
    rnd = random.Random(seed); o = ""
    for x in range(-20, 1090, 62):
        hh = rnd.uniform(50, 130)
        o += f'<rect x="{x}" y="{y-hh:.0f}" width="70" height="{hh+60:.0f}" fill="{shade_hex(col, rnd.uniform(0.94, 1.06))}"/><rect x="{x+26}" y="{y-hh+22:.0f}" width="12" height="18" fill="#5a4436" opacity="0.4"/>'
    return o


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def prop_mat(x, y):
    return f'<rect x="{x-90}" y="{y}" width="180" height="40" rx="18" fill="#b89a5a"/>' + "".join(f'<path d="M{x-80+i*16} {y+4} v32" stroke="#8a6a3a" stroke-width="3"/>' for i in range(11))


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


def ship(x, y, s, col="#3a3a4a", sail="#d8d0c0"):
    return (f'<path d="M{x-40*s} {y} L{x+40*s} {y} L{x+30*s} {y+10*s} L{x-30*s} {y+10*s} Z" fill="{col}"/>'
            f'<path d="M{x} {y} V{y-50*s}" stroke="{col}" stroke-width="{2.5*s:.1f}"/><path d="M{x-24*s} {y-46*s} h{48*s} v{36*s} h{-48*s} Z" fill="{sail}"/>')


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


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


random.seed(3083)
HZ = 1270
top = ""
body = ""

body += waves(HZ, HZ+330, "#8ab0bc", "#e8f0ee", 6, 7, 5) + ship(220, HZ+60, 2.2, "#5a4636", "#ece4d0") + great_sheet(700, HZ+80, 1.0, "#f4eedc") + houses(HZ+400, "#dcc8a0", 4) + f'<rect x="-10" y="{HZ+400}" width="1100" height="420" fill="#d8c49c"/><rect x="-10" y="{HZ+380}" width="1100" height="44" fill="#e8d8b4"/>' + jar(150, HZ+480, 1.3) + prop_mat(560, HZ+570) + jar(940, HZ+520, 1.0, "#b87a4a")
svg = scene(10, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#dcc8a0'), (1, '#aa9268')], HZ, body, seed=92, glow=(300, HZ -200, 600, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
