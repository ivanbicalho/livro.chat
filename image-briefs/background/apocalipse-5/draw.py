# Draws the Apocalipse 5 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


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


def gold_dish(x, y, s=1.0, col="#d2a444", fill="#7a2c24"):
    """Wide golden bowl on a low foot."""
    return f'<path d="M{x-22*s} {y-14*s} H{x+22*s} L{x+32*s} {y} H{x-32*s} Z" fill="{shade_hex(col, 0.8)}"/><path d="M{x-72*s} {y-66*s} H{x+72*s} C{x+62*s} {y-22*s} {x+30*s} {y-10*s} {x} {y-10*s} C{x-30*s} {y-10*s} {x-62*s} {y-22*s} {x-72*s} {y-66*s} Z" fill="{col}"/><ellipse cx="{x}" cy="{y-66*s}" rx="{72*s}" ry="{13*s}" fill="{fill}" stroke="{shade_hex(col, 1.25)}" stroke-width="{5*s}"/>'


def light_rays(x, y, n, ln, spread=1.0, col="#fff6dc", op=0.16):
    """Wide soft rays fanning down from (x, y)."""
    o = f'<radialGradient id="ray" cx="{x}" cy="{y}" r="{ln}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{col}" stop-opacity="{op*2}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
    for i in range(n):
        a = math.radians(90 + (i - (n - 1) / 2) * spread * 90 / n); d = math.radians(spread * 22 / n)
        o += f'<path d="M{x} {y} L{x+ln*math.cos(a-d):.0f} {y+ln*math.sin(a-d):.0f} L{x+ln*math.cos(a+d):.0f} {y+ln*math.sin(a+d):.0f} Z" fill="url(#ray)" filter="url(#b8)"/>'
    return o


def lyre_big(x, y, s=1.0, col="#9a6434", strings=7):
    """Kinnor: sound box, two curved arms, a yoke and strings."""
    o = f'<path d="M{x-58*s} {y-60*s} C{x-110*s} {y-150*s} {x-70*s} {y-220*s} {x-96*s} {y-290*s} M{x+58*s} {y-60*s} C{x+110*s} {y-150*s} {x+70*s} {y-220*s} {x+96*s} {y-270*s}" stroke="{col}" stroke-width="{16*s}" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M{x-112*s} {y-286*s} L{x+112*s} {y-268*s}" stroke="{shade_hex(col,0.8)}" stroke-width="{15*s}" stroke-linecap="round"/>'
    o += "".join(f'<path d="M{x+(i-(strings-1)/2)*9*s:.0f} {y-40*s} L{x+(i-(strings-1)/2)*20*s:.0f} {y-278*s}" stroke="#f0e2bc" stroke-width="{2.6*s:.1f}" opacity="0.9"/>' for i in range(strings))
    return o + f'<path d="M{x-74*s} {y-84*s} L{x+74*s} {y-84*s} C{x+84*s} {y-30*s} {x+60*s} {y} {x} {y} C{x-60*s} {y} {x-84*s} {y-30*s} {x-74*s} {y-84*s} Z" fill="{col}"/><path d="M{x-40*s} {y-50*s} H{x+40*s}" stroke="{shade_hex(col,0.65)}" stroke-width="{8*s}"/>'


def plume(x, y, h, w, col="#6e625e", op=0.4, seed=1, lean=60):
    """Rising smoke that widens and fades with height."""
    rnd = random.Random(seed)
    o = ""
    for i in range(22):
        t = i / 21
        r = w * (0.22 + 0.9 * t)
        o += f'<circle cx="{x + lean * t ** 1.4 + rnd.uniform(-0.3, 0.3) * r + 14 * math.sin(i * 0.8):.0f}" cy="{y - h * t:.0f}" r="{r:.0f}" fill="{col}" opacity="{op * (1 - t) ** 1.2:.2f}" filter="url(#b8)"/>'
    return o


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


def sealed_scroll(x, y, s=1.0, seals=7):
    """Rolled scroll closed with a row of red seals."""
    o = f'<rect x="{x-130*s}" y="{y-34*s}" width="{260*s}" height="{68*s}" rx="{26*s}" fill="#ead9ae"/><rect x="{x-126*s}" y="{y-30*s}" width="{252*s}" height="{18*s}" rx="{9*s}" fill="#fff" opacity="0.3"/><ellipse cx="{x+130*s}" cy="{y}" rx="{13*s}" ry="{34*s}" fill="#c6aa6c"/>'
    return o + "".join(f'<path d="M{x+(-99+i*33)*s} {y-34*s} V{y+34*s}" stroke="#8a6438" stroke-width="{5*s}"/><circle cx="{x+(-99+i*33)*s}" cy="{y+4*s}" r="{12*s}" fill="#a23c36"/>' for i in range(seals))


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def sun(x, y, r, col="#fff0c4", op=0.9):
    """Low sun with a soft edgeless halo."""
    return glow_at(x, y, r * 4.5, r * 4.5, col, 0.5) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="{op}"/>'


def white_lamb(x, y, s=1.0):
    """White lamb standing, facing right."""
    return ("".join(f'<rect x="{x+dx*s}" y="{y-26*s}" width="{6*s}" height="{26*s}" fill="#d8ccb8"/>' for dx in (-28, -16, 10, 22)) + "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{14*s}" fill="#fffcf4"/>' for dx, dy in ((-30, -40), (-12, -46), (6, -44), (22, -38), (-22, -28), (0, -30), (18, -26)))
            + f'<path d="M{x+28*s} {y-52*s} C{x+30*s} {y-66*s} {x+50*s} {y-66*s} {x+54*s} {y-54*s} L{x+62*s} {y-44*s} C{x+60*s} {y-36*s} {x+46*s} {y-36*s} {x+38*s} {y-38*s} Z" fill="#f4e8d4"/><path d="M{x+36*s} {y-60*s} L{x+22*s} {y-56*s} L{x+34*s} {y-50*s} Z" fill="#e4d2ba"/><circle cx="{x+48*s}" cy="{y-54*s}" r="{2.4*s}" fill="#3a2a20"/>')


random.seed(63105)
HZ = 1250
top = ''
body = (light_rays(540, HZ-60, 9, 900, 1.2, "#fff4d0", 0.1)[:0] + ridge(HZ+60, 50, "#cbb890", 77) + sun(540, HZ-10, 110, "#fff4cc", 0.8) + f'<path d="M160 {HZ+230} C330 {HZ+70} 440 {HZ+30} 540 {HZ+30} C640 {HZ+30} 760 {HZ+70} 940 {HZ+230} Z" fill="#b8a478"/>' + white_lamb(530, HZ+36, 1.7) + ridge(HZ+220, 14, "#ac966c", 79) + f'<rect x="250" y="{HZ+500}" width="580" height="46" rx="6" fill="#efe6d2"/><rect x="290" y="{HZ+546}" width="500" height="160" fill="#d6c9ae"/>' + sealed_scroll(540, HZ+464, 1.1) + lyre_big(130, HZ+610, 0.95) + gold_dish(950, HZ+610, 1.1, fill="#e8dcc0") + plume(950, HZ+530, 300, 34, "#fbf4e4", 0.4, 2, 30))
svg = scene(5, [(0, "#3c3c68"), (0.42, "#9c8cac"), (0.67, "#fce0a8")], [(0, "#c8b48c"), (1, "#806c50")], HZ, body, seed=405, glow=(540, HZ-20, 760, "#fff2c8"), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / "image.svg").write_text(svg)
