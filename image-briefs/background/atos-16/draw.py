# Draws the Atos 16 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def chain(x, y, s=1.0, n=6, col="#6e6e72"):
    """Fallen iron chain with open shackles."""
    o = "".join(f'<ellipse cx="{x+i*34*s}" cy="{y+math.sin(i*1.3)*12*s:.0f}" rx="{22*s}" ry="{(12 if i%2 else 7)*s}" fill="none" stroke="{shade_hex(col, 1 if i%2 else 0.75)}" stroke-width="{7*s}"/>' for i in range(n))
    return o + "".join(f'<path d="M{xx-26*s} {y-8*s} a{30*s} {30*s} 0 1 1 {8*s} {30*s}" stroke="{col}" stroke-width="{13*s}" fill="none"/>' for xx in (x - 40 * s, x + (n * 34 + 20) * s))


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


def garment(x, y, w, h, col="#e4dcc8"):
    return (f'<path d="M{x-w/2-40} {y-h-10} L{x+w/2+40} {y-h-10}" stroke="#4a3a2a" stroke-width="4"/>'
            f'<path d="M{x-w/2} {y-h} L{x+w/2} {y-h} L{x+w/2-10} {y} L{x-w/2+10} {y} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x-w/2+i*w/6:.0f} {y-h} V{y}" stroke="#000" stroke-width="2" opacity="0.1"/>' for i in range(1, 6)))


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


def river(y0, y1, top="#9aa8b0", bottom="#6a7a84", seed=5):
    rnd = random.Random(seed)
    s = f'<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    s += f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#riv)"/>'
    for _ in range(28):
        yy = rnd.uniform(y0 + 6, y1 - 6); xx = rnd.uniform(0, W); ll = rnd.uniform(30, 140)
        s += f'<path d="M{xx:.0f} {yy:.0f} h{ll:.0f}" stroke="#eef2f0" stroke-width="2" opacity="{rnd.uniform(0.15,0.4):.2f}"/>'
    return s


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


def willow(x, y, h, w, col="#7c8c5a", trunk="#5a4a38", seed=5):
    """Euphrates poplar / willow with hanging branches."""
    rnd = random.Random(seed)
    s = f'<path d="M{x-h*0.04} {y} C{x-h*0.02} {y-h*0.3} {x-h*0.05} {y-h*0.5} {x} {y-h*0.72} L{x+h*0.03} {y-h*0.72} C{x+h*0.02} {y-h*0.4} {x+h*0.04} {y-h*0.2} {x+h*0.06} {y} Z" fill="{trunk}"/>'
    s += f'<ellipse cx="{x}" cy="{y-h*0.78}" rx="{w*0.42}" ry="{h*0.2}" fill="{col}" filter="url(#leaf)"/>'
    for _ in range(70):
        px = x + rnd.uniform(-w * 0.46, w * 0.46); k = (px - x) / (w * 0.5); py = y - h * (0.94 - 0.2 * k * k); ln = h * rnd.uniform(0.3, 0.62)
        s += f'<path d="M{px:.0f} {py:.0f} q{k*30:.0f} {ln*0.3:.0f} {k*36+rnd.uniform(-8,8):.0f} {ln:.0f}" stroke="{shade_hex(col, rnd.uniform(0.75, 1.25))}" stroke-width="5" fill="none" opacity="0.8"/>'
    return s


random.seed(3089)
HZ = 1270
top = ""
body = ""

body += hills(HZ, ("#a8b0ac","#a4ac90"), 9) + city(120, HZ+90, 420, 56, "#dcccac", "#7a6850", 9, True, None, 3, 9) + greek_temple(640, HZ+90, 0.4, "#ece4d2") + river(HZ+100, HZ+290, "#a8c4cc", "#80a4ac", 7) + ridge(HZ+300, 12, "#a0a878", 61) + garment(330, HZ+590, 260, 210, "#7a3a6e") + garment(620, HZ+610, 200, 190, "#94507e") + willow(940, HZ+430, 460, 340) + chain(780, H-40, 1.0, 5, "#7a7672")
svg = scene(16, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#a0a878'), (1, '#6c7448')], HZ, body, seed=98, glow=(700, HZ -60, 620, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
