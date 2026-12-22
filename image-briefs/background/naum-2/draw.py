# Draws the Naum 2 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def assyrian_wall(x0, x1, y, h, col, step=210):
    """Mudbrick wall on a stone base, with towers and stepped crenellations."""
    def merlons(a, b, yy, w):
        return "".join(f'<path d="M{a+i*w*1.5:.0f} {yy+1} v{-w*0.5:.0f} h{w*0.25:.0f} v{-w*0.45:.0f} h{w*0.5:.0f} v{w*0.45:.0f} h{w*0.25:.0f} v{w*0.5:.0f} Z" fill="{{}}"/>' for i in range(int((b - a + w * 0.5) / (w * 1.5))))
    s = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>' + merlons(x0, x1, y - h, 22).format(*[col] * 400)
    x = x0
    while x < x1:
        t = shade_hex(col, 1.06)
        s += f'<rect x="{x}" y="{y-h*1.28:.0f}" width="84" height="{h*1.28:.0f}" fill="{t}"/><rect x="{x+58}" y="{y-h*1.28:.0f}" width="26" height="{h*1.28:.0f}" fill="#000" opacity="0.08"/>' + merlons(x + 2, x + 84, y - h * 1.28, 20).format(*[t] * 20)
        x += step
    return s + f'<rect x="{x0}" y="{y-h*0.2:.0f}" width="{x1-x0}" height="{h*0.2:.0f}" fill="{shade_hex(col, 0.84)}"/>'


def cave(x, y, w, h, rock="#9a9080"):
    return (f'<path d="M{x-w*1.6} {y} C{x-w*1.4} {y-h*1.6} {x+w*1.2} {y-h*1.9} {x+w*1.8} {y} Z" fill="{rock}"/>'
            f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.9} {x+w/2} {y-h*0.9} {x+w/2} {y} Z" fill="#1e1814"/>')


def chariot(x, y, s=1.0, col="#5a3e28", metal="#8a6a3a"):
    spokes = "".join(f'<path d="M{x} {y-50*s} L{x+48*s*math.cos(a*math.pi/4):.0f} {y-50*s+48*s*math.sin(a*math.pi/4):.0f}" stroke="{metal}" stroke-width="{5*s}"/>' for a in range(8))
    return (f'<path d="M{x-70*s} {y-62*s} L{x+60*s} {y-62*s} L{x+84*s} {y-160*s} C{x+40*s} {y-176*s} {x-10*s} {y-150*s} {x-60*s} {y-100*s} Z" fill="{col}"/>'
            f'<path d="M{x+60*s} {y-70*s} C{x+140*s} {y-60*s} {x+190*s} {y-60*s} {x+250*s} {y-20*s}" stroke="{col}" stroke-width="{10*s}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y-50*s}" r="{50*s}" fill="none" stroke="{metal}" stroke-width="{9*s}"/>{spokes}<circle cx="{x}" cy="{y-50*s}" r="{9*s}" fill="{metal}"/>')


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


def river(y0, y1, top="#9aa8b0", bottom="#6a7a84", seed=5):
    rnd = random.Random(seed)
    s = f'<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    s += f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#riv)"/>'
    for _ in range(28):
        yy = rnd.uniform(y0 + 6, y1 - 6); xx = rnd.uniform(0, W); ll = rnd.uniform(30, 140)
        s += f'<path d="M{xx:.0f} {yy:.0f} h{ll:.0f}" stroke="#eef2f0" stroke-width="2" opacity="{rnd.uniform(0.15,0.4):.2f}"/>'
    return s


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def ziggurat(x, y, w, h, col="#8a6c70"):
    o = ""
    for i in range(5):
        ww = w * (1 - i * 0.18); hh = h / 5; yy = y - i * hh
        o += f'<rect x="{x-ww/2}" y="{yy-hh}" width="{ww}" height="{hh+1}" fill="{shade_hex(col, 1 + i * 0.05)}"/><rect x="{x+ww*0.2}" y="{yy-hh}" width="{ww*0.3}" height="{hh+1}" fill="#000" opacity="0.12"/><rect x="{x-ww/2}" y="{yy-hh}" width="{ww}" height="6" fill="#fff" opacity="0.12"/>'
    return o + f'<path d="M{x-w*0.05} {y} L{x-w*0.03} {y-h*0.8} H{x+w*0.03} L{x+w*0.05} {y} Z" fill="{shade_hex(col, 0.72)}"/>'


random.seed(34002)
HZ = 1270
body = f'<g filter="url(#far)">{ziggurat(250, HZ + 40, 340, 210, "#a8806c")}</g>'
body += plume(330, HZ - 100, 420, 70, '#7e6a68', 0.4, 2) + plume(900, HZ - 60, 480, 80, '#7e6a68', 0.4, 5)
body += assyrian_wall(-30, 400, HZ + 130, 170, '#b58d6e') + assyrian_wall(740, 1120, HZ + 130, 170, '#b08869')
body += f'<path d="M399 {HZ-40} l26 40 l-10 30 l34 36 l6 64 H399 Z M741 {HZ-40} l-30 50 l14 26 l-40 40 l-4 54 H741 Z" fill="#a37c60"/>'
body += river(HZ + 128, H + 40, '#a9aea2', '#64807f', 7)
body += stones(450, HZ + 150, 120, 40, 10, ['#a37c60', '#92705a', '#b58d6e'], 3) + stones(690, HZ + 152, 110, 40, 9, ['#a37c60', '#92705a', '#b58d6e'], 5)
body += f'<path d="M-40 {HZ+400} C160 {HZ+360} 330 {HZ+430} 470 {HZ+560} C520 {HZ+610} 560 {HZ+660} 600 {H+40} H-40 Z" fill="#8e7860"/><path d="M1120 {HZ+470} C980 {HZ+440} 820 {HZ+500} 740 {H+40} H1120 Z" fill="#86705a"/>'
body += cave(170, HZ + 540, 150, 130, '#7a6856')
body += f'<g transform="rotate(16 920 {HZ+590})">{chariot(920, HZ + 590, 1.3, "#5e4432", "#93734a")}</g>'
svg = scene(2, [(0, '#a58f98'), (0.4, '#cdb0a4'), (0.68, '#ecd0a8')], [(0, '#a98a6c'), (1, '#7a6450')], HZ, body, seed=52, glow=(580, HZ - 40, 560, '#f8dcae'), top='', far=('#c0a094', 26), near=None, ground_op=0.15)
(Path(__file__).parent / 'image.svg').write_text(svg)
