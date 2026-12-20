# Draws the 1 Crônicas 22 background (brief.md in this folder) as SVG.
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


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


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


def altar(x, y, s=1.0, col="#9a6a3a", top="#b0804a", fire=True):
    out = f'<rect x="{x-80*s}" y="{y-110*s}" width="{160*s}" height="{110*s}" fill="{col}"/>'
    out += f'<path d="M{x-80*s} {y-55*s} H{x+80*s}" stroke="#6a4420" stroke-width="{6*s}"/>'
    for sg in (-1, 1):
        out += f'<path d="M{x+sg*80*s} {y-110*s} l{-sg*14*s} {-22*s} l{-sg*10*s} {22*s} Z" fill="{top}"/>'
    if fire:
        out += smoke(x, y - 115 * s, 520 * s, 30 * s)
        out += f'<path d="M{x-30*s} {y-110*s} C{x-30*s} {y-150*s} {x} {y-160*s} {x+4*s} {y-190*s} C{x+30*s} {y-150*s} {x+34*s} {y-130*s} {x+30*s} {y-110*s} Z" fill="#f0a050" opacity="0.8"/>'
    return out


def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
    return o


def blocks(x, y, s=1.0, col="#d4c6a4", rows=3, n=4):
    o = ""
    for r in range(rows):
        k = n - r
        for i in range(k):
            bx = x + (i - k / 2) * 92 * s
            o += f'<rect x="{bx:.0f}" y="{y-(r+1)*50*s:.0f}" width="{88*s:.0f}" height="{47*s:.0f}" fill="{shade_hex(col, 0.9+((i+r)%3)*0.06)}"/><rect x="{bx+8*s:.0f}" y="{y-(r+1)*50*s+7*s:.0f}" width="{72*s:.0f}" height="{33*s:.0f}" fill="none" stroke="#000" stroke-width="1.5" opacity="0.12"/>'
    return o
DAY = [(0, "#a8bccc"), (0.45, "#dfe2dc"), (0.7, "#f2e8cc")]


def ingots(x, y, s=1.0, col="#d0a544", rows=3):
    o = ""
    for k in range(rows):
        for i in range(rows - k + 1):
            px = x + (i - (rows - k) / 2) * 84 * s; py = y - k * 34 * s
            o += f'<path d="M{px-40*s} {py} L{px-30*s} {py-32*s} L{px+30*s} {py-32*s} L{px+40*s} {py} Z" fill="{shade_hex(col,0.9+0.07*((i+k)%3))}"/><path d="M{px-30*s} {py-32*s} H{px+30*s}" stroke="#fff0c0" stroke-width="{3*s}" opacity="0.6"/>'
    return o


random.seed(522)
HZ=1260
body = mound(540, HZ+90, 900, 130, "#bcae8a") + altar(560, HZ+10, 0.6) + smoke(560, HZ-50, 420, 16)
body += blocks(220, HZ+260, 1.2, "#dccfae", rows=5, n=4) + blocks(880, HZ+230, 1.0, "#d4c6a4", rows=4, n=4)
body += logs(840, HZ+460, 1.6) + blocks(260, HZ+560, 1.4, "#d8caa8", rows=3, n=4)
body += ingots(600, HZ+620, 0.8, "#8a8e94", 2) + ingots(860, HZ+620, 0.9, "#a8743a", 3) + ingots(1000, HZ+640, 0.6, "#d0a544", 2)
svg = scene(22, DAY, [(0, "#c8b88e"), (1, "#988a66")], HZ, body, glow=(540, 820, 600, "#fffae6"), seed=72, far=("#b0bab8", 36), near=None, ground_op=0.14)
(Path(__file__).parent / 'image.svg').write_text(svg)
