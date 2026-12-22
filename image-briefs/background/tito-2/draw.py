# Draws the Tito 2 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def big_jar(x, y, s=1.0, col="#b4744a", crack=False):
    """Large two-handled clay jar standing at (x, y); `crack` lets light out."""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M-44 -250 C-110 -235 -112 -165 -72 -170 M44 -250 C110 -235 112 -165 72 -170" stroke="{shade_hex(col, 0.8)}" stroke-width="15" fill="none"/>'
    o += f'<path d="M-40 -268 L-34 -228 C-118 -190 -112 -70 -36 0 H36 C112 -70 118 -190 34 -228 L40 -268 Z" fill="{col}"/><path d="M14 -268 L18 -228 C76 -180 70 -70 12 0 H36 C112 -70 118 -190 34 -228 L40 -268 Z" fill="#000" opacity="0.13"/><ellipse cx="0" cy="-268" rx="42" ry="11" fill="{shade_hex(col, 0.6)}"/><path d="M-88 -150 Q0 -128 88 -150" stroke="{shade_hex(col, 0.75)}" stroke-width="5" fill="none"/>'
    if crack:
        o += '<ellipse cx="0" cy="-268" rx="34" ry="8" fill="#ffe9a8"/><path d="M-30 -190 L-14 -150 L-34 -120 L-8 -84 L-18 -44 L2 -86 L-18 -118 L4 -152 L-20 -192 Z M-14 -150 L22 -128 L46 -140 L20 -118 Z" fill="#fff0b8"/>'
    return o + '</g>'


def blob_cluster(cx,cy,r,n,color,op=1.0):
    out=[]
    for i in range(n):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.8)
        out.append(f'<circle cx="{cx+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*0.8:.0f}" r="{random.uniform(r*0.3,r*0.55):.0f}" fill="{color}" opacity="{op}"/>')
    return "".join(out)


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


def flowers(x0, x1, y0, y1, n, cols=("#b8483e", "#d87a5a", "#e8d8c0"), seed=6, s=1.0):
    """Field anemones scattered in the grass."""
    rnd = random.Random(seed); o = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); c = rnd.choice(cols); k = s * (0.6 + 0.8 * (y - y0) / max(1, y1 - y0))
        o += f'<path d="M{x:.0f} {y:.0f} v{26*k:.0f}" stroke="#5a7044" stroke-width="{3*k:.1f}"/>' + "".join(f'<circle cx="{x+7*k*math.cos(a):.0f}" cy="{y+7*k*math.sin(a):.0f}" r="{6*k:.1f}" fill="{c}"/>' for a in (0, 1.26, 2.5, 3.77, 5)) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{4*k:.1f}" fill="#2a1e1c"/>'
    return o


def folded_cloth(x, y, s=1.0, cols=("#5a4a40", "#6e5a4a", "#80695a"), needle=False):
    """Stack of folded heavy cloth, optionally with a needle and thread on top."""
    o = "".join(f'<rect x="{x-(120-k*6)*s}" y="{y-(k+1)*38*s}" width="{(240-k*12)*s}" height="{36*s}" rx="{15*s}" fill="{c}"/><path d="M{x-(108-k*6)*s} {y-(k*38+19)*s} H{x+(96-k*6)*s}" stroke="#000" stroke-width="{3*s}" opacity="0.2"/>' for k, c in enumerate(cols))
    if needle:
        t = y - len(cols) * 38 * s
        o += f'<path d="M{x-60*s} {t-4*s} L{x+40*s} {t-26*s}" stroke="#d0d2d0" stroke-width="{5*s}" stroke-linecap="round"/><path d="M{x+38*s} {t-26*s} C{x+90*s} {t-60*s} {x+110*s} {t+10*s} {x+138*s} {t+40*s} S{x+150*s} {y-30*s} {x+190*s} {y-6*s}" stroke="#e8dcc0" stroke-width="{3*s}" fill="none"/>'
    return o


def fruit_tree(x,y,h,r,dark,mid,light):
    s=f'<path d="M{x-16} {y} C{x-12} {y-h*0.5} {x-26} {y-h*0.8} {x-8} {y-h} L{x+10} {y-h} C{x+24} {y-h*0.7} {x+10} {y-h*0.4} {x+18} {y} Z" fill="#3a2e20"/>'
    cy=y-h-r*0.2
    s+=f'<g filter="url(#leafy)">{blob_cluster(x,cy,r,34,dark)}{blob_cluster(x-r*0.15,cy-r*0.15,r*0.75,20,mid,0.9)}{blob_cluster(x-r*0.3,cy-r*0.35,r*0.45,10,light,0.8)}</g>'
    for i in range(14):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.75)
        s+=f'<circle cx="{x+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*0.75:.0f}" r="7" fill="#c07a38" opacity="0.8"/>'
    return s


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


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


def sun(x, y, r, col="#fff0c4", op=0.9):
    """Low sun with a soft edgeless halo."""
    return glow_at(x, y, r * 4.5, r * 4.5, col, 0.5) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="{op}"/>'


def well(x, y, w, cols=("#8a8070", "#9a907e", "#7a7062"), lid=None, seed=3):
    s = f'<ellipse cx="{x}" cy="{y}" rx="{w*0.62}" ry="{w*0.2}" fill="#000" opacity="0.18" filter="url(#b8)"/>'
    s += stones(x, y, w, w * 0.22, 14, list(cols), seed)
    s += f'<ellipse cx="{x}" cy="{y-w*0.2:.0f}" rx="{w*0.32:.0f}" ry="{w*0.08:.0f}" fill="#1a1410"/>'
    if lid:
        s += f'<ellipse cx="{x}" cy="{y-w*0.22:.0f}" rx="{w*0.4:.0f}" ry="{w*0.11:.0f}" fill="{lid}"/><ellipse cx="{x}" cy="{y-w*0.26:.0f}" rx="{w*0.36:.0f}" ry="{w*0.07:.0f}" fill="{shade_hex(lid,1.12)}"/>'
    return s


random.seed(8202)
HZ = 1270
top = ""
body = (hills(HZ, ("#b0a8b4","#b4a898"), 9) + sun(560, HZ+14, 86) + ridge(HZ+110, 12, "#b8a884", 61) + house(130, HZ+380, 400, 420, "#d8c09c", "#ffdc98") + house(990, HZ+360, 320, 340, "#d0b690") + fruit_tree(760, HZ+400, 330, 120, "#56703e", "#6e884e", "#8aa262") + f'<path d="M-20 {HZ+390} H1100 V{H+20} H-20 Z" fill="#c8b088"/>' + big_jar(400, HZ+520, 0.75, "#b4704a") + well(620, HZ+560, 200) + folded_cloth(930, HZ+560, 0.95, ("#c8b494", "#e4d8bc", "#a0b0b4")) + flowers(0, 1080, HZ+590, H-10, 20, ("#f0e4cc", "#d87a5a", "#e8c05a"), 6, 1.0))
svg = scene(2, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#c0a884'), (1, '#80694e')], HZ, body, seed=226, glow=(560, HZ + -60, 720, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
