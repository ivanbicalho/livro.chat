# Draws the Salmos 11 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bow_arrows(x, y, s=1.0):
    o = f'<path d="M{x-200*s} {y} C{x-110*s} {y-120*s} {x+110*s} {y-120*s} {x+200*s} {y}" stroke="#6a4426" stroke-width="{15*s}" fill="none" stroke-linecap="round"/><path d="M{x-200*s} {y} H{x+200*s}" stroke="#e8dcc0" stroke-width="{4*s}"/>'
    for i in range(3):
        yy = y + (40 + i * 30) * s
        o += f'<path d="M{x-150*s} {yy} H{x+140*s}" stroke="#8a6238" stroke-width="{7*s}"/><path d="M{x+138*s} {yy-12*s} l{34*s} {12*s} l{-34*s} {12*s} Z" fill="#8a9098"/><path d="M{x-150*s} {yy} l{-26*s} {-12*s} M{x-136*s} {yy} l{-26*s} {-12*s} M{x-150*s} {yy} l{-26*s} {12*s} M{x-136*s} {yy} l{-26*s} {12*s}" stroke="#d8c8a8" stroke-width="{4*s}"/>'
    return o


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


def dove(x, y, s=1.0, col="#b8b4ac"):
    return (f'<ellipse cx="{x}" cy="{y-16*s}" rx="{26*s}" ry="{15*s}" fill="{col}"/><circle cx="{x+22*s}" cy="{y-30*s}" r="{9*s}" fill="{col}"/>'
            f'<path d="M{x+30*s} {y-30*s} l{7*s} {2*s} l{-7*s} {2*s} Z" fill="#8a6a4a"/><path d="M{x-24*s} {y-18*s} l{-22*s} {-6*s} l{4*s} {12*s} Z" fill="{shade_hex(col,0.8)}"/>'
            f'<path d="M{x-8*s} {y-24*s} C{x} {y-34*s} {x+12*s} {y-28*s} {x+14*s} {y-18*s}" stroke="{shade_hex(col,0.75)}" stroke-width="{2*s:.1f}" fill="none"/>')


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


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


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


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


random.seed(2011)
HZ = 1240
top = dove(640, 620, 1.7, '#e8dccc')
body = peak(260, HZ+80, 560, 520, "#5c4c60", 4) + new_temple(850, HZ+110, 0.35) + bow_arrows(560, HZ+530, 1.5) + dry_grass(300, HZ+600, 90, 70, "#3e343a", 5)
svg = scene(11, [(0, '#3e4468'), (0.42, '#8a6c86'), (0.66, '#e0a480')], [(0, '#6e5e58'), (1, '#3a3238')], HZ, body, seed=2011, glow=(int(640), HZ + (-60), 560, '#ffc890'), top=top, far=('#6c5a72', 46), near=('#5c5058', 24), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
