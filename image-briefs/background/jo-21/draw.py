# Draws the Jó 21 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920


def blobs(cx,cy,r,n,color,op=1.0,flat=0.8):
    out=[]
    for _ in range(n):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.8)
        out.append(f'<circle cx="{cx+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*flat:.0f}" r="{random.uniform(r*0.3,r*0.55):.0f}" fill="{color}" opacity="{op}"/>')
    return "".join(out)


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


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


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


def olive(x, y, h, w, seed, cols=("#7a8668", "#6a7658", "#5a6648", "#4a5638"), trunk="#5a4a3a"):
    return broadleaf(x, y, h, w, list(cols), trunk, seed, kind="olive")


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def lyre_big(x, y, s=1.0, col="#9a6434", strings=7):
    """Kinnor: sound box, two curved arms, a yoke and strings."""
    o = f'<path d="M{x-58*s} {y-60*s} C{x-110*s} {y-150*s} {x-70*s} {y-220*s} {x-96*s} {y-290*s} M{x+58*s} {y-60*s} C{x+110*s} {y-150*s} {x+70*s} {y-220*s} {x+96*s} {y-270*s}" stroke="{col}" stroke-width="{16*s}" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M{x-112*s} {y-286*s} L{x+112*s} {y-268*s}" stroke="{shade_hex(col,0.8)}" stroke-width="{15*s}" stroke-linecap="round"/>'
    o += "".join(f'<path d="M{x+(i-(strings-1)/2)*9*s:.0f} {y-40*s} L{x+(i-(strings-1)/2)*20*s:.0f} {y-278*s}" stroke="#f0e2bc" stroke-width="{2.6*s:.1f}" opacity="0.9"/>' for i in range(strings))
    return o + f'<path d="M{x-74*s} {y-84*s} L{x+74*s} {y-84*s} C{x+84*s} {y-30*s} {x+60*s} {y} {x} {y} C{x-60*s} {y} {x-84*s} {y-30*s} {x-74*s} {y-84*s} Z" fill="{col}"/><path d="M{x-40*s} {y-50*s} H{x+40*s}" stroke="{shade_hex(col,0.65)}" stroke-width="{8*s}"/>'


random.seed(771)
HZ = 1230
body = house(250, HZ+100, 330, 210, "#c8b088") + olive(520, HZ+110, 220, 220, 21) + quad(650, HZ+190, 0.95, "#8a5636") + quad(830, HZ+210, 1.0, "#a47248") + mound(770, HZ+430, 130, 60, "#9a805c") + mound(970, HZ+440, 130, 60, "#9a805c") + lyre_big(260, HZ+590, 1.0) + jar(470, HZ+590, 1.3, "#d8c8a4") + bowl(620, HZ+610, 1.1, "#a86a44", "#f6f0e0")
svg = scene(21, [(0, "#8cb0c8"), (0.45, "#cfdcd8"), (0.7, "#f4e6c4")], [(0, "#b4b07c"), (1, "#7a7a50")], HZ, body, seed=771, glow=(760, HZ-160, 540, "#ffeec4"), far=("#94a08c", 34), near=None, ground_op=0.14)
(Path(__file__).parent / 'image.svg').write_text(svg)
