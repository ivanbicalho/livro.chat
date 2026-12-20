# Draws the 1 Crônicas 16 background (brief.md in this folder) as SVG.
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


def tent(x, y, w, h, color="#2e2622", lit=None, stripe="#4a3e34"):
    """Black goat-hair tent with a sagging roof; `lit` colours the open front."""
    s = (f'<path d="M{x-w/2} {y} L{x-w*0.46} {y-h*0.8} C{x-w*0.25} {y-h*1.02} {x-w*0.1} {y-h*0.85} {x} {y-h} '
         f'C{x+w*0.1} {y-h*0.85} {x+w*0.25} {y-h*1.02} {x+w*0.46} {y-h*0.8} L{x+w/2} {y} Z" fill="{color}"/>')
    s += f'<path d="M{x-w*0.46} {y-h*0.55} L{x+w*0.46} {y-h*0.55}" stroke="{stripe}" stroke-width="{max(1,h*0.06):.1f}" opacity="0.6"/>'
    if lit:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="{lit}"/>'
    else:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="#000" opacity="0.4"/>'
    return s


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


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


def ark(x, y, s=1.0):
    gold, dark = "#c8a04a", "#8a6a2a"
    out = f'<rect x="{x-110*s}" y="{y-80*s}" width="{220*s}" height="{80*s}" fill="{gold}"/>'
    out += f'<rect x="{x-118*s}" y="{y-92*s}" width="{236*s}" height="{14*s}" fill="#d8b860"/>'
    out += f'<path d="M{x-160*s} {y-30*s} H{x+160*s}" stroke="{dark}" stroke-width="{8*s}" stroke-linecap="round"/>'
    for sg in (-1, 1):  # cherub wings in silhouette, no faces
        out += f'<path d="M{x+sg*70*s} {y-92*s} C{x+sg*60*s} {y-150*s} {x+sg*20*s} {y-180*s} {x+sg*6*s} {y-150*s} C{x+sg*30*s} {y-140*s} {x+sg*40*s} {y-110*s} {x+sg*40*s} {y-92*s} Z" fill="#d8b860"/>'
    out += f'<circle cx="{x}" cy="{y-120*s}" r="{220*s}" fill="#ffe0a0" opacity="0.25" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return out


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def lyre_big(x, y, s=1.0, col="#9a6434", strings=7):
    """Kinnor: sound box, two curved arms, a yoke and strings."""
    o = f'<path d="M{x-58*s} {y-60*s} C{x-110*s} {y-150*s} {x-70*s} {y-220*s} {x-96*s} {y-290*s} M{x+58*s} {y-60*s} C{x+110*s} {y-150*s} {x+70*s} {y-220*s} {x+96*s} {y-270*s}" stroke="{col}" stroke-width="{16*s}" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M{x-112*s} {y-286*s} L{x+112*s} {y-268*s}" stroke="{shade_hex(col,0.8)}" stroke-width="{15*s}" stroke-linecap="round"/>'
    o += "".join(f'<path d="M{x+(i-(strings-1)/2)*9*s:.0f} {y-40*s} L{x+(i-(strings-1)/2)*20*s:.0f} {y-278*s}" stroke="#f0e2bc" stroke-width="{2.6*s:.1f}" opacity="0.9"/>' for i in range(strings))
    return o + f'<path d="M{x-74*s} {y-84*s} L{x+74*s} {y-84*s} C{x+84*s} {y-30*s} {x+60*s} {y} {x} {y} C{x-60*s} {y} {x-84*s} {y-30*s} {x-74*s} {y-84*s} Z" fill="{col}"/><path d="M{x-40*s} {y-50*s} H{x+40*s}" stroke="{shade_hex(col,0.65)}" stroke-width="{8*s}"/>'


def cymbals(x, y, s=1.0, col="#c89a48"):
    return "".join(f'<ellipse cx="{x+dx*s}" cy="{y-26*s}" rx="{50*s}" ry="{20*s}" fill="{c}" transform="rotate({a} {x+dx*s} {y-26*s})"/><ellipse cx="{x+dx*s}" cy="{y-32*s}" rx="{17*s}" ry="{10*s}" fill="#f0d494" transform="rotate({a} {x+dx*s} {y-26*s})"/>' for dx, a, c in ((-46, -12, col), (46, 14, shade_hex(col, 0.88))))


random.seed(516)
HZ=1260
body = stars(60, 40, 620, 16) + glow_at(540, HZ+120, 520, 420, "#ffdc98", 0.6) + tent(540, HZ+250, 640, 400, color="#d8c8a8", lit="#ffe4a4", stripe="#8a6a8a")
body += f'<path d="M508 {HZ+250} L524 {HZ+110} H556 L572 {HZ+250} Z" fill="#fff0c4"/>' + ark(540, HZ+246, 0.34)
body += lyre_big(210, HZ+580, 1.1) + lyre_big(880, HZ+560, 0.95, "#86542c") + cymbals(400, HZ+610, 1.1) + loaves(640, HZ+600, 4, 1.4)
svg = scene(16, [(0, "#3e4668"), (0.45, "#8a86a4"), (0.7, "#e0b89c")], [(0, "#9a8672"), (1, "#5e5044")], HZ, body, seed=66, far=("#7c7a94", 36), near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
