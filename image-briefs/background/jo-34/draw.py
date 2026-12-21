# Draws the Jó 34 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def columns(x, y, n, gap, h, col="#e8e0d0", cap="#6aa0a0"):
    s = f'<rect x="{x-gap*0.4}" y="{y-h-26}" width="{gap*(n-1)+gap*0.8}" height="26" fill="{shade_hex(col,0.9)}"/>'
    for i in range(n):
        cx = x + i * gap
        s += f'<rect x="{cx-11}" y="{y-h}" width="22" height="{h}" fill="{col}"/><path d="M{cx-20} {y-h} C{cx-18} {y-h+22} {cx+18} {y-h+22} {cx+20} {y-h} Z" fill="{cap}"/>'
        s += f'<rect x="{cx+3}" y="{y-h}" width="8" height="{h}" fill="#000" opacity="0.08"/>'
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


def ruins(x, y, s=1.0, col="#8a8070"):
    return "".join(f'<rect x="{x+dx*s}" y="{y-h*s}" width="{30*s}" height="{h*s}" fill="{col}"/>' for dx, h in ((0, 80), (40, 40), (80, 110), (130, 30), (170, 60))) + f'<rect x="{x-20*s}" y="{y-8*s}" width="{240*s}" height="{8*s}" fill="{col}"/>'


def throne(x, y, s=1.0, col="#e4d8bc", gold="#c89c40", cloth="#6a3a5a"):
    o = "".join(f'<rect x="{x-(130+k*36)*s}" y="{y-(3-k)*26*s}" width="{(260+k*72)*s}" height="{27*s}" fill="{shade_hex(col,0.98-k*0.08)}"/>' for k in range(3))
    b = y - 78 * s
    o += f'<path d="M{x-80*s} {b} V{b-270*s} C{x-70*s} {b-320*s} {x+70*s} {b-320*s} {x+80*s} {b-270*s} V{b} Z" fill="{gold}"/><path d="M{x-62*s} {b-20*s} V{b-260*s} C{x-54*s} {b-296*s} {x+54*s} {b-296*s} {x+62*s} {b-260*s} V{b-20*s} Z" fill="{cloth}"/>'
    o += f'<rect x="{x-96*s}" y="{b-100*s}" width="{192*s}" height="{26*s}" fill="{shade_hex(gold,1.1)}"/><rect x="{x-96*s}" y="{b-76*s}" width="{20*s}" height="{76*s}" fill="{shade_hex(gold,0.85)}"/><rect x="{x+76*s}" y="{b-76*s}" width="{20*s}" height="{76*s}" fill="{shade_hex(gold,0.85)}"/>'
    o += f'<rect x="{x-104*s}" y="{b-160*s}" width="{26*s}" height="{64*s}" rx="6" fill="{shade_hex(gold,0.92)}"/><rect x="{x+78*s}" y="{b-160*s}" width="{26*s}" height="{64*s}" rx="6" fill="{shade_hex(gold,0.92)}"/>'
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def crown_bg(x, y, s=1.0, col="#d0a444"):
    t = " ".join(f"L{x+(-90+i*30)*s} {y-104*s} L{x+(-72+i*30)*s} {y-104*s} L{x+(-72+i*30)*s} {y-82*s} L{x+(-60+i*30)*s} {y-82*s}" for i in range(6))
    return f'<path d="M{x-84*s} {y} L{x-90*s} {y-104*s} {t} L{x+90*s} {y-104*s} L{x+84*s} {y} Z" fill="{col}"/><path d="M{x-84*s} {y-14*s} H{x+84*s}" stroke="#f0d890" stroke-width="{8*s}"/>' + "".join(f'<circle cx="{x+(-56+i*28)*s}" cy="{y-42*s}" r="{8*s}" fill="{c}"/>' for i, c in enumerate(("#3a7a84", "#8a3a4a", "#3a7a84", "#8a3a4a", "#3a7a84")))


random.seed(784)
HZ = 1240
body = glow_at(540, 380, 300, 300, "#fff6dc", 0.7) + '<circle cx="540" cy="380" r="70" fill="#fffaea" opacity="0.85"/>' + ruins(180, HZ+120, 1.1, "#b0a48e") + columns(860, HZ+130, 3, 90, 230, "#c4b8a0", "#a89a80") + f'<g transform="rotate(62 420 {HZ+520})">' + throne(420, HZ+600, 0.9, "#c0ac84", "#a8843e", "#6a4a5e") + '</g>' + f'<g transform="rotate(-22 760 {HZ+520})">' + crown_bg(760, HZ+540, 1.1) + '</g>' + f'<g transform="rotate(12 930 {HZ+610})">' + crown_bg(930, HZ+620, 0.8, "#b8b4a8") + '</g>'
svg = scene(34, [(0, "#8cb0c8"), (0.45, "#cfdcd8"), (0.7, "#f4e6c4")], [(0, "#d0b88c"), (1, "#94785a")], HZ, body, seed=784, far=("#a49e94", 34), near=None, ground_op=0.24)
(Path(__file__).parent / 'image.svg').write_text(svg)
