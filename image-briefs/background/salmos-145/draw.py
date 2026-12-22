# Draws the Salmos 145 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def birds(cx, cy, rx, ry, n, col="#5a4a3a", seed=4, s=1.0):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = cx + rnd.uniform(-rx, rx); y = cy + rnd.uniform(-ry, ry); k = rnd.uniform(0.6, 1.3) * s
        out += f'<path d="M{x-14*k:.0f} {y:.0f} q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0 q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0" stroke="{col}" stroke-width="{2.5*k:.1f}" fill="none"/>'
    return out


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


def camel(x, y, s, col="#3a2e26", kneel=False):
    if kneel:
        return (f'<path d="M{x-40*s} {y} C{x-44*s} {y-20*s} {x-30*s} {y-34*s} {x-10*s} {y-40*s} C{x} {y-56*s} {x+20*s} {y-50*s} {x+28*s} {y-34*s} '
                f'C{x+36*s} {y-36*s} {x+40*s} {y-50*s} {x+44*s} {y-62*s} L{x+56*s} {y-64*s} L{x+58*s} {y-56*s} C{x+52*s} {y-50*s} {x+50*s} {y-30*s} {x+44*s} {y} Z" fill="{col}"/>')
    return (f'<path d="M{x-40*s} {y-40*s} C{x-36*s} {y-70*s} {x-10*s} {y-80*s} {x} {y-64*s} C{x+10*s} {y-80*s} {x+30*s} {y-70*s} {x+34*s} {y-50*s} '
            f'C{x+44*s} {y-56*s} {x+48*s} {y-80*s} {x+54*s} {y-92*s} L{x+68*s} {y-94*s} L{x+68*s} {y-86*s} C{x+60*s} {y-80*s} {x+58*s} {y-56*s} {x+50*s} {y-40*s} '
            f'C{x+44*s} {y-34*s} {x+34*s} {y-32*s} {x+26*s} {y-32*s} L{x+28*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-22*s} {y-30*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-34*s} Z" fill="{col}"/>')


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


def gazelle(x, y, s=1.0, col="#a87a4a"):
    return (f'<path d="M{x-30*s} {y-40*s} C{x-30*s} {y-52*s} {x+20*s} {y-54*s} {x+24*s} {y-44*s} L{x+34*s} {y-70*s} L{x+42*s} {y-66*s} L{x+32*s} {y-38*s} L{x+26*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-20*s} {y-30*s} L{x-24*s} {y} L{x-28*s} {y} Z" fill="{col}"/>'
            f'<path d="M{x+36*s} {y-70*s} q-4 {-20*s} 4 {-30*s} M{x+40*s} {y-68*s} q2 {-20*s} 10 {-28*s}" stroke="#3a2a1a" stroke-width="{2.5*s:.1f}" fill="none"/>')


def goat(x, y, s=1.0, col="#2e2622"):
    return (f'<path d="M{x-40*s} {y-50*s} C{x-40*s} {y-66*s} {x+26*s} {y-68*s} {x+32*s} {y-54*s} L{x+48*s} {y-74*s} L{x+56*s} {y-66*s} L{x+50*s} {y-52*s} L{x+36*s} {y-40*s} L{x+30*s} {y} L{x+24*s} {y} L{x+22*s} {y-34*s} L{x-28*s} {y-34*s} L{x-30*s} {y} L{x-36*s} {y} L{x-40*s} {y-36*s} Z" fill="{col}"/>'
            f'<path d="M{x+48*s} {y-74*s} C{x+40*s} {y-96*s} {x+26*s} {y-100*s} {x+20*s} {y-92*s}" stroke="{col}" stroke-width="{4*s:.1f}" fill="none"/>'
            f'<path d="M{x+52*s} {y-56*s} l{-2*s} {14*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>')


def lamb(x, y, s=1.0, col="#ece6d8"):
    wool = "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{14*s}" fill="{col}"/>' for dx, dy in ((-30, -40), (-12, -46), (6, -44), (22, -38), (-22, -28), (0, -30), (18, -26)))
    return (''.join(f'<rect x="{x+dx*s}" y="{y-24*s}" width="{6*s}" height="{24*s}" fill="#5a4a3a"/>' for dx in (-28, -16, 10, 22))
            + wool + f'<ellipse cx="{x+42*s}" cy="{y-46*s}" rx="{13*s}" ry="{9*s}" fill="#3a302a"/>')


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


def sheaf(x, y, s=1.0, col="#d8b464"):
    """Bound sheaf standing on its stalks, ears spread on top."""
    rnd = random.Random(int(x) + int(y)); o = f'<ellipse cx="{x}" cy="{y}" rx="{52*s}" ry="{9*s}" fill="#000" opacity="0.14"/>'
    for i in range(23):
        k = (i - 11) / 11; c = shade_hex(col, rnd.uniform(0.78, 1.12)); tx = x + k * 64 * s; ty = y - (176 - 34 * k * k) * s
        o += f'<path d="M{x+k*42*s:.0f} {y-abs(k)*4*s:.0f} Q{x+k*8*s:.0f} {y-84*s:.0f} {tx:.0f} {ty:.0f}" stroke="{c}" stroke-width="{5*s:.1f}" fill="none"/><ellipse cx="{tx+k*5*s:.0f}" cy="{ty-10*s:.0f}" rx="{6.5*s:.1f}" ry="{20*s:.1f}" fill="{c}" transform="rotate({k*28:.0f} {tx:.0f} {ty:.0f})"/>'
    return o + f'<path d="M{x-25*s} {y-80*s} Q{x} {y-70*s} {x+25*s} {y-80*s}" stroke="#8a6a2a" stroke-width="{11*s:.1f}" fill="none" stroke-linecap="round"/>'


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


random.seed(2145)
HZ = 1240
top = birds(560, 640, 240, 90, 9, '#4e646c', 145, 1.3)
body = hills(HZ+20, ["#a4b478", "#92a666"], 145, 90) + broadleaf(150, HZ+250, 460, 380, ["#64824a", "#749456", "#54723e"], seed=7) + broadleaf(970, HZ+230, 400, 330, ["#6e8c50", "#7e9c5c", "#5e7c44"], seed=12) + f'<ellipse cx="540" cy="{HZ+400}" rx="360" ry="66" fill="#8cbcc4"/>' + gazelle(250, HZ+390, 1.8) + lamb(840, HZ+390, 1.8) + quad(660, HZ+300, 1.3, "#6a4e38") + camel(400, HZ+290, 0.8) + lamb(330, HZ+560, 2.0) + goat(760, HZ+560, 2.0) + sheaf(1000, HZ+655, 1.1)
svg = scene(145, [(0, '#86aec8'), (0.45, '#c4dada'), (0.7, '#eee8cc')], [(0, '#a8b07c'), (1, '#6e7c50')], HZ, body, seed=2145, glow=(int(720), HZ + (-420), 520, '#fff4d0'), top=top, far=('#94a4a0', 40), near=('#8a9a74', 22), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
