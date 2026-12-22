# Draws the Atos 21 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def city_wall(x0, x1, y, h, col="#c0ae8a"):
    """Finished wall with battlements."""
    return wall_path(x0, x1, y, h, col, seed=4) + "".join(f'<rect x="{x}" y="{y-h-22}" width="30" height="23" fill="{col}"/>' for x in range(int(x0), int(x1) - 20, 54))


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


def new_temple(x, y, s=1.0, col="#d8ccb0", dark="#7a6848", done=1.0):
    """The plainer second Temple: a broad stone front with timber courses; done<1 leaves the top unbuilt."""
    h = 300 * s * done
    o = f'<rect x="{x-200*s}" y="{y-h*0.55}" width="{400*s}" height="{h*0.55}" fill="{shade_hex(col, 0.85)}"/><rect x="{x-130*s}" y="{y-h}" width="{260*s}" height="{h}" fill="{col}"/>'
    n = int(h / (30 * s))
    o += "".join(f'<path d="M{x-130*s} {y-k*30*s} H{x+130*s}" stroke="{"#8a6036" if k % 4 == 0 else dark}" stroke-width="{7*s if k % 4 == 0 else 2}" opacity="{0.8 if k % 4 == 0 else 0.35}"/>' for k in range(1, n + 1))
    if done >= 1:
        o += f'<rect x="{x-142*s}" y="{y-h-16*s}" width="{284*s}" height="{20*s}" fill="{shade_hex(col, 0.8)}"/>'
    else:
        o += "".join(f'<rect x="{x+dx*s}" y="{y-h-26*s}" width="{44*s}" height="{27*s}" fill="{shade_hex(col, f)}"/>' for dx, f in ((-130, 0.95), (-84, 1.03), (40, 0.98)))
    o += f'<rect x="{x-46*s}" y="{y-150*s*min(1, done*1.4)}" width="{92*s}" height="{150*s*min(1, done*1.4)}" fill="{shade_hex(dark, 0.6)}"/>'
    return o + "".join(f'<rect x="{x-(210+k*24)*s}" y="{y+k*13*s}" width="{(420+k*48)*s}" height="{14*s}" fill="{shade_hex(col, 0.92-k*0.06)}"/>' for k in range(3))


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


def stairs(x, y, w, n, step=24, col="#d8ceb8", edge="#b4aa94"):
    o = ""
    for i in range(n):
        ww = w - i * 40
        o += f'<rect x="{x-ww/2}" y="{y-i*step}" width="{ww}" height="{step}" fill="{shade_hex(col, 1 - i*0.02)}"/><path d="M{x-ww/2} {y-i*step} h{ww}" stroke="{edge}" stroke-width="3"/>'
    return o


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


def tower(x, y, w, h, col="#a89a80"):
    return (f'<path d="M{x-w/2} {y} L{x-w*0.42} {y-h} L{x+w*0.42} {y-h} L{x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.46} {y-h} h{w*0.92} v{-14} h{-w*0.92} Z" fill="{shade_hex(col,0.9)}"/>'
            f'<rect x="{x-8}" y="{y-h*0.6}" width="16" height="26" fill="#2a2018"/>' + stones(x, y, w, h * 0.6, 20, [col, shade_hex(col, 0.9), shade_hex(col, 1.05)], int(x)))


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


random.seed(3094)
HZ = 1270
top = ""
body = ""
top = cloud(700, 480, 2.0, "#d0d4d4", 0.45)
body += new_temple(280, HZ+140, 0.95, "#dcd0b4", "#8a7858") + "".join(tower(x, HZ+150, 110, h, "#b0a48c") for x, h in ((640, 330), (960, 360))) + f'<rect x="640" y="{HZ-70}" width="330" height="230" fill="#b8ac94"/>' + stairs(800, HZ+150, 200, 8, 22, "#ccc0a6", "#94886e") + city_wall(-40, 620, HZ+190, 110, "#c4b698") + ridge(HZ+320, 6, "#bca98a", 61) + f'<path d="M250 {HZ+560} C360 {HZ+470} 520 {HZ+610} 640 {HZ+520} S820 {HZ+510} 850 {HZ+560}" stroke="#7e5230" stroke-width="30" fill="none" stroke-linecap="round"/><path d="M260 {HZ+555} C360 {HZ+474} 520 {HZ+610} 640 {HZ+520} S820 {HZ+514} 844 {HZ+552}" stroke="#d0a870" stroke-width="3" stroke-dasharray="12 9" fill="none"/><rect x="826" y="{HZ+534}" width="58" height="56" rx="8" fill="none" stroke="#b8924c" stroke-width="12"/>'
svg = scene(21, [(0, '#4e5868'), (0.4, '#74808c'), (0.68, '#a4aaa8')], [(0, '#bca98a'), (1, '#86745a')], HZ, body, seed=103, glow=(300, HZ -120, 600, '#dce0dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
