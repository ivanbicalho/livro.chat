# Draws the Romanos 13 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bronze_pillar(x, y, h, w, col="#a8743a"):
    o = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x+w*0.14}" y="{y-h}" width="{w*0.3}" height="{h}" fill="#000" opacity="0.14"/><rect x="{x-w*0.36}" y="{y-h}" width="{w*0.14}" height="{h}" fill="#fff0c8" opacity="0.25"/>'
    o += f'<rect x="{x-w*0.7}" y="{y-w*0.4}" width="{w*1.4}" height="{w*0.4}" fill="{shade_hex(col,0.8)}"/>'
    o += f'<path d="M{x-w*0.5} {y-h} C{x-w*1.1} {y-h-w*0.5} {x-w*1.1} {y-h-w*1.3} {x-w*0.7} {y-h-w*1.7} L{x+w*0.7} {y-h-w*1.7} C{x+w*1.1} {y-h-w*1.3} {x+w*1.1} {y-h-w*0.5} {x+w*0.5} {y-h} Z" fill="{shade_hex(col,1.12)}"/>'
    o += "".join(f'<circle cx="{x-w*0.8+i*w*0.4:.1f}" cy="{y-h-w*0.25:.1f}" r="{w*0.17:.1f}" fill="{shade_hex(col,0.72)}"/>' for i in range(5))
    return o


def city(x, y, w, h, wall="#8a7a64", dark="#4a3e34", seed=1, gate=True, lit=None, towers=4, houses=10):
    """A walled town: battered wall with towers, flat-roofed houses above, an optional gate."""
    rnd = random.Random(seed)
    s = ""
    for i in range(houses):
        hx = x + rnd.uniform(0.05, 0.85) * w; hw = rnd.uniform(0.06, 0.13) * w; hh = rnd.uniform(0.5, 1.1) * h
        s += f'<rect x="{hx:.0f}" y="{y-h-hh:.0f}" width="{hw:.0f}" height="{hh+4:.0f}" fill="{shade_hex(wall, rnd.uniform(0.8, 1.05))}"/>'
        if lit and rnd.random() < 0.3:
            s += f'<rect x="{hx+hw*0.4:.0f}" y="{y-h-hh*0.7:.0f}" width="{max(3,hw*0.15):.0f}" height="{max(4,hh*0.2):.0f}" fill="{lit}"/>'
    s += f'<path d="M{x} {y} L{x+8} {y-h} L{x+w-8} {y-h} L{x+w} {y} Z" fill="{wall}"/>'
    for i in range(towers):
        tx = x + (i + 0.5) * w / towers - w * 0.04
        s += f'<rect x="{tx:.0f}" y="{y-h*1.35:.0f}" width="{w*0.08:.0f}" height="{h*1.35:.0f}" fill="{shade_hex(wall, 0.92)}"/>'
    if gate:
        gx = x + w * 0.5
        s += f'<path d="M{gx-w*0.04:.0f} {y} L{gx-w*0.04:.0f} {y-h*0.55:.0f} Q{gx:.0f} {y-h*0.8:.0f} {gx+w*0.04:.0f} {y-h*0.55:.0f} L{gx+w*0.04:.0f} {y} Z" fill="{dark}"/>'
    s += f'<path d="M{x} {y} L{x+w} {y}" stroke="{dark}" stroke-width="3" opacity="0.4"/>'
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



def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def houses(y, col, seed):
    rnd = random.Random(seed); o = ""
    for x in range(-20, 1090, 62):
        hh = rnd.uniform(50, 130)
        o += f'<rect x="{x}" y="{y-hh:.0f}" width="70" height="{hh+60:.0f}" fill="{shade_hex(col, rnd.uniform(0.94, 1.06))}"/><rect x="{x+26}" y="{y-hh+22:.0f}" width="12" height="18" fill="#5a4436" opacity="0.4"/>'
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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def spoils(x, y, s=1.0):
    out = ""
    for i in range(14):
        xx = x + (i % 7 - 3) * 34 * s; yy = y - (i // 7) * 22 * s
        out += f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{14*s:.0f}" fill="none" stroke="#e0b848" stroke-width="{5*s:.1f}"/>'
    out += f'<ellipse cx="{x}" cy="{y+16*s}" rx="{150*s}" ry="{22*s}" fill="#8a6a3a"/>'
    return out


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def sword(x, y, s=1.0, ang=0, col="#a8b0b6"):
    """Straight iron sword, point down at (x, y)."""
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M0 0 L-13 -40 V-250 H13 V-40 Z" fill="{col}"/><path d="M0 0 V-250 H13 V-40 Z" fill="#000" opacity="0.15"/>'
            f'<rect x="-46" y="-266" width="92" height="18" rx="6" fill="#8a6a34"/><rect x="-9" y="-330" width="18" height="66" fill="#5a3e28"/><circle cx="0" cy="-336" r="14" fill="#8a6a34"/></g>')


random.seed(5382)
HZ = 1270
top = ""
body = ""
top = stars(26, 40, 420, 31)
body += hills(HZ, ("#9a8ca0","#a0909a"), 9) + city(20, HZ+90, 1040, 60, "#a8948c", "#5a4a4a", 8, False, None, 3, 18) + greek_temple(540, HZ+150, 0.95, "#dccabc", 8) + bronze_pillar(120, HZ+190, 380, 44, "#cbb8a8") + bronze_pillar(960, HZ+190, 380, 44, "#cbb8a8") + f'<rect x="-20" y="{HZ+150}" width="1120" height="700" fill="#b4a498"/><path d="M-20 {HZ+240} H1100 M-20 {HZ+360} H1100 M-20 {HZ+520} H1100 M400 {HZ+150} L180 {H} M540 {HZ+150} V{H} M680 {HZ+150} L900 {H}" stroke="#000" stroke-width="4" opacity="0.08"/>' + spoils(330, HZ+540, 1.0) + f'<g transform="rotate(68 780 {HZ+520})">' + sword(780, HZ+640, 1.0) + '</g>'
svg = scene(13, [(0, '#6c6a8c'), (0.4, '#b48c98'), (0.68, '#eeb890')], [(0, '#a89a90'), (1, '#6e645e')], HZ, body, seed=397, glow=(540, HZ +0, 700, '#ffdca4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
