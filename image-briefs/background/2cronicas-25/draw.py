# Draws the 2 Crônicas 25 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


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


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def thistle(x, y, s=1.0):
    o = f'<path d="M{x} {y} C{x-10*s} {y-120*s} {x+10*s} {y-200*s} {x} {y-300*s} M{x} {y-130*s} C{x+40*s} {y-170*s} {x+60*s} {y-200*s} {x+64*s} {y-240*s}" stroke="#6a7a4a" stroke-width="{9*s}" fill="none"/>'
    for hx, hy, k in ((0, -310, 1), (66, -250, 0.7)):
        cx, cy = x + hx * s, y + hy * s
        o += "".join(f'<path d="M{cx:.0f} {cy:.0f} L{cx+math.sin(math.radians(a))*62*s*k:.0f} {cy-math.cos(math.radians(a))*62*s*k:.0f}" stroke="#9a6a9a" stroke-width="{7*s*k:.0f}" stroke-linecap="round"/>' for a in range(-60, 61, 12))
        o += f'<ellipse cx="{cx}" cy="{cy+12*s*k}" rx="{30*s*k}" ry="{30*s*k}" fill="#7a8a56"/>'
    for yy, d in ((-60, 1), (-90, -1), (-160, 1), (-190, -1)):
        o += f'<path d="M{x} {y+yy*s} l{d*36*s} {-30*s} l{d*4*s} {14*s} l{d*36*s} {-20*s} l{-d*14*s} {26*s} l{d*26*s} {4*s} Z" fill="#7a8a56"/>'
    return o


random.seed(625)
HZ=1250
body = peak(180, HZ+60, 560, 420, "#b4685a", seed=105) + peak(470, HZ+60, 480, 280, "#c07c6c", seed=106) + f'<path d="M-40 {HZ+60} C200 {HZ+40} 500 {HZ+80} 700 {HZ+60} L640 {HZ+130} H-40 Z" fill="#e8dcc8" opacity="0.7"/>'
body += cedar(850, HZ+420, 860, 560, seed=15) + thistle(350, HZ+570, 1.1) + thistle(230, HZ+600, 0.7) + thistle(460, HZ+610, 0.6)
body += f'<g transform="rotate(74 640 {HZ+560})"><path d="M610 {HZ+600} V{HZ+470} C610 {HZ+430} 670 {HZ+430} 670 {HZ+470} V{HZ+600} Z" fill="#94807a"/><circle cx="640" cy="{HZ+470}" r="7" fill="#5e4e4a"/></g>' + rock(120, HZ+640, 220, 80, "#a0685a") + dry_grass(0, H-10, 70, 80, "#94764e")
svg = scene(25, [(0, "#8080a0"), (0.42, "#cca4a0"), (0.68, "#f2c49c")], [(0, "#b8906e"), (1, "#7c5e46")], HZ, body, glow=(520, HZ-100, 560, "#ffdcb4"), seed=105, far=("#a88c90", 34), near=None, ground_op=0.17)
(Path(__file__).parent / 'image.svg').write_text(svg)
