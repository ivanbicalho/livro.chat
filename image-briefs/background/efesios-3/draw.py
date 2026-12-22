# Draws the Efésios 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def chain(x, y, s=1.0, n=6, col="#6e6e72"):
    """Fallen iron chain with open shackles."""
    o = "".join(f'<ellipse cx="{x+i*34*s}" cy="{y+math.sin(i*1.3)*12*s:.0f}" rx="{22*s}" ry="{(12 if i%2 else 7)*s}" fill="none" stroke="{shade_hex(col, 1 if i%2 else 0.75)}" stroke-width="{7*s}"/>' for i in range(n))
    return o + "".join(f'<path d="M{xx-26*s} {y-8*s} a{30*s} {30*s} 0 1 1 {8*s} {30*s}" stroke="{col}" stroke-width="{13*s}" fill="none"/>' for xx in (x - 40 * s, x + (n * 34 + 20) * s))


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def interior(wall, floor, hz, line, tile=True):
    """Stone room: plain wall above, floor below."""
    o = f'<rect x="-10" y="-10" width="1100" height="{hz+10}" fill="{wall}"/>'
    o += f'<linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.22"/><stop offset="0.5" stop-color="#000" stop-opacity="0"/></linearGradient><rect x="-10" y="-10" width="1100" height="{hz+10}" fill="url(#wl)"/>'
    o += f'<rect x="-10" y="{hz}" width="1100" height="{H-hz+20}" fill="{floor}"/><rect x="-10" y="{hz-26}" width="1100" height="26" fill="{line}" opacity="0.5"/>'
    if tile:
        o += "".join(f'<path d="M540 {hz-300} L{k*180-540} {H+20}" stroke="{line}" stroke-width="3" opacity="0.25"/>' for k in range(13)).replace(f'M540 {hz-300}', f'M540 {hz-300}')
        o = o.replace('<path d="M540', '<path clip-path="url(#flr)" d="M540') + f'<clipPath id="flr"><rect x="0" y="{hz}" width="1080" height="{H-hz}"/></clipPath>'
        o += "".join(f'<path d="M0 {hz+d} H1080" stroke="{line}" stroke-width="3" opacity="0.25"/>' for d in (40, 100, 190, 320, 500))
    return o


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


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


def scroll(x, y, s=1.0, col="#e8d8b0"):
    o = f'<path d="M{x-150*s} {y-60*s} C{x-60*s} {y-76*s} {x+60*s} {y-44*s} {x+150*s} {y-60*s} L{x+150*s} {y+60*s} C{x+60*s} {y+76*s} {x-60*s} {y+44*s} {x-150*s} {y+60*s} Z" fill="{col}"/>'
    for dx in (-150, 150):
        o += f'<rect x="{x+dx*s-16*s}" y="{y-84*s}" width="{32*s}" height="{168*s}" rx="{14*s}" fill="#cdb684"/><rect x="{x+dx*s-7*s}" y="{y-108*s}" width="{14*s}" height="{216*s}" rx="{6*s}" fill="#7a5230"/>'
    return o


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def window(x, y, w, h, sky=("#f8dca8", "#f4c088")):
    return (f'<linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
            f'<rect x="{x-w/2-26}" y="{y-26}" width="{w+52}" height="{h+52}" fill="#8a7450"/><rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" fill="url(#win)"/>'
            f'<path d="M{x-w/2} {y+h} C{x-w/4} {y+h-60} {x} {y+h-36} {x+w/4} {y+h-70} L{x+w/2} {y+h-40} V{y+h} Z" fill="#a88a70" opacity="0.8"/>')


random.seed(7503)
HZ = 1270
top = ""
body = (interior("#5e5650", "#60564c", HZ+220, "#443c36") + window(720, HZ-420, 210, 250, ("#f4dcb0", "#f8d090")) + "".join(f'<rect x="{x}" y="{HZ-424}" width="12" height="258" fill="#3a3430"/>' for x in (662, 714, 766)) + f'<path d="M620 {HZ-170} L820 {HZ-170} L640 {HZ+560} L180 {HZ+560} Z" fill="#ffe8b8" opacity="0.13" filter="url(#b20)"/>' + glow_at(420, HZ+500, 330, 130, "#ffe0a4", 0.35) + f'<circle cx="960" cy="{HZ+60}" r="24" fill="none" stroke="#8a8682" stroke-width="10"/>' + chain(730, HZ+560, 1.1, 6, "#8a8682") + scroll(360, HZ+510, 1.0, "#e4d4ac") + jar(110, HZ+500, 1.1, "#8e5c40"))
svg = scene(3, [(0, '#33302f'), (0.4, '#544638'), (0.7, '#786048')], [(0, '#5c5048'), (1, '#34302e')], HZ, body, seed=524, glow=(700, HZ + -330, 460, '#f8c880'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
