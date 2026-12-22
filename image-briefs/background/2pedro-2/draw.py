# Draws the 2 Pedro 2 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def crack(x0, x1, y, col="#120c0a"):
    rnd = random.Random(16)
    pts_top = []; pts_bot = []
    n = 12
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; w = 40 * math.sin(math.pi * i / n) + 4
        yy = y + rnd.uniform(-20, 20)
        pts_top.append(f"{x:.0f},{yy - w/2:.0f}"); pts_bot.append(f"{x:.0f},{yy + w/2:.0f}")
    return f'<polygon points="{" ".join(pts_top + pts_bot[::-1])}" fill="{col}"/>'


def donkey(x, y, s, col):
    """Young donkey standing, facing right."""
    d = shade_hex(col, 0.72)
    o = "".join(f'<path d="M{a} -100 L{a+2} 0 H{a+22} L{a+26} -100 Z" fill="{c}"/>' for a, c in ((-70, d), (44, d), (-94, col), (64, col)))
    o += f'<path d="M-104 -170 C-60 -186 40 -182 84 -176 L122 -246 C130 -262 152 -266 164 -254 L206 -206 C210 -194 200 -184 186 -186 L150 -198 L112 -108 C60 -86 -60 -84 -100 -98 C-116 -120 -116 -150 -104 -170 Z" fill="{col}"/>'
    o += f'<path d="M136 -254 C120 -290 118 -318 126 -334 C142 -318 150 -290 152 -260 Z M150 -256 C150 -290 158 -314 172 -326 C178 -304 174 -278 164 -252 Z" fill="{col}"/><path d="M84 -178 L126 -252" stroke="{d}" stroke-width="13"/><path d="M188 -190 q18 0 16 -14 l-14 -14 Z" fill="#e4dccc"/><circle cx="162" cy="-234" r="5" fill="#241a14"/><path d="M-104 -164 C-130 -140 -124 -100 -122 -76" stroke="{d}" stroke-width="8" fill="none"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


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


def road(x0, y0, x1, y1, w0, w1, col="#d0bc94"):
    m = (x0 + x1) / 2 + 120
    return f'<path d="M{x0-w0/2} {y0} C{m-w0*0.4} {y0+(y1-y0)*0.4} {m-w1*0.5} {y0+(y1-y0)*0.6} {x1-w1/2} {y1} L{x1+w1/2} {y1} C{m+w1*0.6} {y0+(y1-y0)*0.6} {m+w0*0.5} {y0+(y1-y0)*0.4} {x0+w0/2} {y0} Z" fill="{col}" opacity="0.8" filter="url(#b3)"/>'


def ruins(x, y, s=1.0, col="#8a8070"):
    return "".join(f'<rect x="{x+dx*s}" y="{y-h*s}" width="{30*s}" height="{h*s}" fill="{col}"/>' for dx, h in ((0, 80), (40, 40), (80, 110), (130, 30), (170, 60))) + f'<rect x="{x-20*s}" y="{y-8*s}" width="{240*s}" height="{8*s}" fill="{col}"/>'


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


def stones(cx, cy, w, h, n, colors, seed):
    """A low heap of rough stones (altar, well rim)."""
    rnd = random.Random(seed)
    s = ""
    rows = max(1, int(h / 18))
    for r in range(rows):
        yy = cy - r * h / rows
        ww = w * (1 - r * 0.12)
        k = max(2, int(n / rows))
        for i in range(k):
            xx = cx - ww / 2 + (i + 0.5) * ww / k + rnd.uniform(-4, 4)
            rx = ww / k * 0.55; ry = h / rows * 0.6
            s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rnd.choice(colors)}"/>'
    return s


def thistle(x, y, s=1.0):
    o = f'<path d="M{x} {y} C{x-10*s} {y-120*s} {x+10*s} {y-200*s} {x} {y-300*s} M{x} {y-130*s} C{x+40*s} {y-170*s} {x+60*s} {y-200*s} {x+64*s} {y-240*s}" stroke="#6a7a4a" stroke-width="{9*s}" fill="none"/>'
    for hx, hy, k in ((0, -310, 1), (66, -250, 0.7)):
        cx, cy = x + hx * s, y + hy * s
        o += "".join(f'<path d="M{cx:.0f} {cy:.0f} L{cx+math.sin(math.radians(a))*62*s*k:.0f} {cy-math.cos(math.radians(a))*62*s*k:.0f}" stroke="#9a6a9a" stroke-width="{7*s*k:.0f}" stroke-linecap="round"/>' for a in range(-60, 61, 12))
        o += f'<ellipse cx="{cx}" cy="{cy+12*s*k}" rx="{30*s*k}" ry="{30*s*k}" fill="#7a8a56"/>'
    for yy, d in ((-60, 1), (-90, -1), (-160, 1), (-190, -1)):
        o += f'<path d="M{x} {y+yy*s} l{d*36*s} {-30*s} l{d*4*s} {14*s} l{d*36*s} {-20*s} l{-d*14*s} {26*s} l{d*26*s} {4*s} Z" fill="#7a8a56"/>'
    return o


def well(x, y, w, cols=("#8a8070", "#9a907e", "#7a7062"), lid=None, seed=3):
    s = f'<ellipse cx="{x}" cy="{y}" rx="{w*0.62}" ry="{w*0.2}" fill="#000" opacity="0.18" filter="url(#b8)"/>'
    s += stones(x, y, w, w * 0.22, 14, list(cols), seed)
    s += f'<ellipse cx="{x}" cy="{y-w*0.2:.0f}" rx="{w*0.32:.0f}" ry="{w*0.08:.0f}" fill="#1a1410"/>'
    if lid:
        s += f'<ellipse cx="{x}" cy="{y-w*0.22:.0f}" rx="{w*0.4:.0f}" ry="{w*0.11:.0f}" fill="{lid}"/><ellipse cx="{x}" cy="{y-w*0.26:.0f}" rx="{w*0.36:.0f}" ry="{w*0.07:.0f}" fill="{shade_hex(lid,1.12)}"/>'
    return s


random.seed(45502)
HZ = 1270
top = cloud(240, 420, 2.4, "#767e86", 0.5) + cloud(820, 560, 2.6, "#7e868c", 0.45)
body = (hills(HZ, ("#9a9a9c", "#a09886"), 73) + f'<path d="M-20 {HZ+110} H620 V{HZ+150} H-20 Z" fill="#8c9494" opacity="0.8"/>' + ruins(120, HZ+100, 1.0, "#7a6e64") + ruins(330, HZ+104, 0.8, "#7a6e64") + plume(200, HZ+70, 460, 120, "#6e6664", 0.35, 2, 70) + plume(380, HZ+74, 400, 100, "#6e6664", 0.3, 4, 60) + ridge(HZ+140, 16, "#ac9a7c", 61) + road(860, HZ+140, 620, H+20, 20, 280, "#cfc0a0") + donkey(850, HZ+370, 0.9, "#7c7064") + well(260, HZ+540, 330, ("#94897a", "#a09686", "#847a6c")) + crack(80, 560, HZ+610, "#5e5040") + dry_grass(420, HZ+560, 40, 14, "#94845c", 11) + thistle(980, HZ+620, 0.8))
svg = scene(2, [(0, '#5e6874'), (0.4, '#8a9298'), (0.68, '#c8c0ae')], [(0, '#b09c7c'), (1, '#6e604c')], HZ, body, seed=637, glow=(300, HZ + -20, 520, '#f4d8b0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
