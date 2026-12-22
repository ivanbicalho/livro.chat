# Draws the Lucas 18 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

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


def side_column(x, hz, w=90, col="#c8b48c"):
    o = f'<rect x="{x-w/2}" y="0" width="{w}" height="{hz+120}" fill="{col}"/><rect x="{x+w*0.1}" y="0" width="{w*0.34}" height="{hz+120}" fill="#000" opacity="0.1"/><rect x="{x-w*0.75}" y="{hz+100}" width="{w*1.5}" height="40" fill="{shade_hex(col,0.85)}"/>'
    return o + f'<path d="M{x-w*0.5} 250 C{x-w*1.3} 230 {x-w*1.2} 130 {x-w*0.7} 150 M{x+w*0.5} 250 C{x+w*1.3} 230 {x+w*1.2} 130 {x+w*0.7} 150" stroke="{shade_hex(col,0.85)}" stroke-width="22" fill="none"/><rect x="{x-w*0.9}" y="90" width="{w*1.8}" height="40" fill="{shade_hex(col,0.85)}"/>'


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def stairs(x, y, w, n, step=24, col="#d8ceb8", edge="#b4aa94"):
    o = ""
    for i in range(n):
        ww = w - i * 40
        o += f'<rect x="{x-ww/2}" y="{y-i*step}" width="{ww}" height="{step}" fill="{shade_hex(col, 1 - i*0.02)}"/><path d="M{x-ww/2} {y-i*step} h{ww}" stroke="{edge}" stroke-width="3"/>'
    return o


random.seed(3770)
HZ = 1270
top = ""
body = ""

body += new_temple(540, HZ+110, 0.75, "#efe2c4", "#a48e66") + ridge(HZ+110, 4, "#d0bc94", 61) + stairs(540, HZ+240, 620, 5, 26) + side_column(70, HZ+300, 110, "#dccaa4") + side_column(1010, HZ+300, 110, "#dccaa4") + "".join(f'<path d="M{x0} {H} L{x1} {HZ+372}" stroke="#a89670" stroke-width="3" opacity="0.5"/>' for x0, x1 in ((-60,250),(240,390),(540,540),(840,690),(1140,830)))
svg = scene(18, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#d0bc94'), (1, '#a08a62')], HZ, body, seed=779, glow=(540, HZ -120, 640, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
