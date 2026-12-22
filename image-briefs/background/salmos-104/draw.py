# Draws the Salmos 104 background (brief.md in this folder) as SVG.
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


def moon(x, y, r, col="#f4f0e0"):
    return (f'<circle cx="{x}" cy="{y}" r="{r*3}" fill="{col}" opacity="0.12" filter="url(#b20)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><circle cx="{x+r*0.3}" cy="{y-r*0.2}" r="{r*0.18}" fill="#000" opacity="0.06"/>')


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


def stream(x0, x1, y, col="#8ab0bc"):
    return (f'<path d="M{x0} {y} C{(x0+x1)/2} {y-30} {(x0+x1)/2} {y+30} {x1} {y} L{x1} {y+50} C{(x0+x1)/2} {y+80} {(x0+x1)/2} {y+20} {x0} {y+50} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x0+i*60} {y+25} q20 -6 40 0" stroke="#e8f2f4" stroke-width="2" fill="none" opacity="0.5"/>' for i in range(int((x1-x0)/60))))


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


def waterfall(x, y0, y1, w, col="#cfe0e2", seed=3):
    rnd = random.Random(seed)
    s = f'<path d="M{x-w/2} {y0} L{x+w/2} {y0} L{x+w*0.65} {y1} L{x-w*0.65} {y1} Z" fill="{col}" opacity="0.85"/>'
    s += "".join(f'<path d="M{x+rnd.uniform(-w/2,w/2):.0f} {y0+rnd.uniform(0,(y1-y0)*0.4):.0f} v{rnd.uniform(40,(y1-y0)*0.5):.0f}" stroke="#ffffff" stroke-width="3" opacity="0.5"/>' for _ in range(int(w / 5)))
    return s + f'<ellipse cx="{x}" cy="{y1}" rx="{w}" ry="{w*0.22}" fill="#f2f6f6" opacity="0.7" filter="url(#b8)"/>'


def nest(x, y, s=1.0, eggs=3):
    o = "".join(f'<ellipse cx="{x+(i-(eggs-1)/2)*26*s}" cy="{y-14*s}" rx="{13*s}" ry="{17*s}" fill="#e6e0d0"/>' for i in range(eggs))
    rnd = random.Random(int(x))
    o += f'<path d="M{x-66*s} {y-14*s} C{x-56*s} {y+38*s} {x+56*s} {y+38*s} {x+66*s} {y-14*s} C{x+30*s} {y+4*s} {x-30*s} {y+4*s} {x-66*s} {y-14*s} Z" fill="#7a5c3a"/>'
    return o + "".join(f'<path d="M{x+rnd.uniform(-60,20)*s:.0f} {y+rnd.uniform(-8,18)*s:.0f} q{26*s:.0f} {rnd.uniform(-10,12)*s:.0f} {50*s:.0f} {rnd.uniform(-8,4)*s:.0f}" stroke="{rnd.choice(["#5a4228","#94744a"])}" stroke-width="{3*s:.1f}" fill="none"/>' for _ in range(16))


def flowers(x0, x1, y0, y1, n, cols=("#b8483e", "#d87a5a", "#e8d8c0"), seed=6, s=1.0):
    """Field anemones scattered in the grass."""
    rnd = random.Random(seed); o = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); c = rnd.choice(cols); k = s * (0.6 + 0.8 * (y - y0) / max(1, y1 - y0))
        o += f'<path d="M{x:.0f} {y:.0f} v{26*k:.0f}" stroke="#5a7044" stroke-width="{3*k:.1f}"/>' + "".join(f'<circle cx="{x+7*k*math.cos(a):.0f}" cy="{y+7*k*math.sin(a):.0f}" r="{6*k:.1f}" fill="{c}"/>' for a in (0, 1.26, 2.5, 3.77, 5)) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{4*k:.1f}" fill="#2a1e1c"/>'
    return o


random.seed(2104)
HZ = 1240
top = birds(640, 560, 260, 90, 9, '#5a6c74', 104, 1.3) + moon(900, 260, 40)
body = waves(HZ, HZ+250, "#4c8696", seed=104, n=4) + ship(820, HZ+130, 2.2, "#4a3426") + f'<path d="M-40 {HZ-180} Q300 {HZ-160} 460 {HZ+60} Q640 {HZ+220} 1120 {HZ+230} V{H+40} H-40 Z" fill="#8ca462"/>' + waterfall(170, HZ-120, HZ+190, 70) + stream(-40, 760, HZ+300, "#8cc0c8") + broadleaf(420, HZ+440, 360, 300, ["#5e7c46", "#6e8e52", "#4e6c3a"], seed=5) + nest(430, HZ+210, 0.9) + goat(250, HZ+90, 1.4) + gazelle(720, HZ+450, 1.7) + quad(890, HZ+560, 1.6, "#6a4a34") + flowers(20, 1060, HZ+520, HZ+650, 34)
svg = scene(104, [(0, '#7296b0'), (0.45, '#b8d0d2'), (0.7, '#ece4cc')], [(0, '#4e7c8c'), (1, '#284e60')], HZ, body, seed=2104, glow=(int(620), HZ + (-160), 520, '#fff0cc'), top=top, far=None, near=None, ground_op=0.08)
(Path(__file__).parent / 'image.svg').write_text(svg)
