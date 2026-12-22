# Draws the Salmos 73 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def bronze_pillar(x, y, h, w, col="#a8743a"):
    o = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x+w*0.14}" y="{y-h}" width="{w*0.3}" height="{h}" fill="#000" opacity="0.14"/><rect x="{x-w*0.36}" y="{y-h}" width="{w*0.14}" height="{h}" fill="#fff0c8" opacity="0.25"/>'
    o += f'<rect x="{x-w*0.7}" y="{y-w*0.4}" width="{w*1.4}" height="{w*0.4}" fill="{shade_hex(col,0.8)}"/>'
    o += f'<path d="M{x-w*0.5} {y-h} C{x-w*1.1} {y-h-w*0.5} {x-w*1.1} {y-h-w*1.3} {x-w*0.7} {y-h-w*1.7} L{x+w*0.7} {y-h-w*1.7} C{x+w*1.1} {y-h-w*1.3} {x+w*1.1} {y-h-w*0.5} {x+w*0.5} {y-h} Z" fill="{shade_hex(col,1.12)}"/>'
    o += "".join(f'<circle cx="{x-w*0.8+i*w*0.4:.1f}" cy="{y-h-w*0.25:.1f}" r="{w*0.17:.1f}" fill="{shade_hex(col,0.72)}"/>' for i in range(5))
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


def gems(x, y, n=14, spread=150, seed=4):
    r = random.Random(seed)
    return "".join(f'<path d="M{(px:=x+r.uniform(-spread,spread)):.0f} {(py:=y+r.uniform(-16,16)):.0f} l{(k:=r.uniform(9,16)):.0f} {-k*0.8:.0f} l{k:.0f} {k*0.8:.0f} l{-k:.0f} {k*1.1:.0f} Z" fill="{r.choice(["#a8444a","#3e7a68","#3e5a9a","#c89a3e","#7a4a86","#e8e0cc"])}"/>' for _ in range(n))


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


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


def temple(x, y, s=1.0, col="#e0d2b0", dark="#8a7450", bronze="#a8743a", pillars=True, glow=None):
    """Long-room temple seen from the front, with side chambers and two free-standing bronze pillars."""
    o = ""
    if glow:
        o += glow_at(x, y - 200 * s, 520 * s, 460 * s, glow, 0.8)
    o += f'<rect x="{x-230*s}" y="{y-170*s}" width="{460*s}" height="{170*s}" fill="{shade_hex(col,0.86)}"/>'
    o += f'<rect x="{x-150*s}" y="{y-330*s}" width="{300*s}" height="{330*s}" fill="{col}"/><rect x="{x-162*s}" y="{y-344*s}" width="{324*s}" height="{20*s}" fill="{shade_hex(col,0.8)}"/>'
    o += "".join(f'<path d="M{x-150*s} {y-k*40*s} H{x+150*s}" stroke="{dark}" stroke-width="1.5" opacity="0.3"/>' for k in range(1, 8))
    o += f'<rect x="{x-60*s}" y="{y-230*s}" width="{120*s}" height="{230*s}" fill="{shade_hex(dark,0.7)}"/><rect x="{x-48*s}" y="{y-218*s}" width="{46*s}" height="{218*s}" fill="#b08a3e"/><rect x="{x+2*s}" y="{y-218*s}" width="{46*s}" height="{218*s}" fill="#a47e36"/>'
    for k in range(3):
        o += f'<rect x="{x-(190+k*24)*s}" y="{y+k*14*s}" width="{(380+k*48)*s}" height="{15*s}" fill="{shade_hex(col,0.94-k*0.06)}"/>'
    if pillars:
        for sg in (-1, 1):
            o += bronze_pillar(x + sg * 104 * s, y, 250 * s, 30 * s, bronze)
    return o


random.seed(2073)
HZ = 1240
top = ''
body = glow_at(780, HZ+60, 360, 340, "#ffdc9c", 0.7) + temple(780, HZ+180, 0.75, glow="#ffe6a8") + f'<path d="M-40 {HZ+240} L380 {HZ+290} L340 {HZ+410} L420 {HZ+520} L360 {H+40} H-40 Z" fill="#1c1622"/><path d="M380 {HZ+290} L340 {HZ+410} L420 {HZ+520} L360 {H+40} H430 L480 {HZ+520} L400 {HZ+410} L430 {HZ+300} Z" fill="#8a727a"/>' + road(780, HZ+220, 700, H+20, 110, 300, "#a08c88") + gems(560, HZ+590)
svg = scene(73, [(0, '#3e4468'), (0.42, '#8a6c86'), (0.66, '#e0a480')], [(0, '#6e5e58'), (1, '#3a3238')], HZ, body, seed=2073, glow=(int(640), HZ + (-60), 560, '#ffc890'), top=top, far=('#6c5a72', 46), near=('#5c5058', 24), ground_op=0.2)
(Path(__file__).parent / 'image.svg').write_text(svg)
