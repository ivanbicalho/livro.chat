# Draws the Ezequiel 32 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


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


def fish(x, y, s=1.0, col="#7a8a94"):
    return f'<ellipse cx="{x}" cy="{y}" rx="{24*s}" ry="{9*s}" fill="{col}" opacity="0.7"/><path d="M{x-22*s} {y} l{-14*s} {-9*s} l0 {18*s} Z" fill="{col}" opacity="0.7"/>'


def moon(x, y, r, col="#f4f0e0"):
    return (f'<circle cx="{x}" cy="{y}" r="{r*3}" fill="{col}" opacity="0.12" filter="url(#b20)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><circle cx="{x+r*0.3}" cy="{y-r*0.2}" r="{r*0.18}" fill="#000" opacity="0.06"/>')


def net(x, y, w, h, col="#8a7a5a", fish="#b8c0c4"):
    o = f'<path d="M{x} {y} C{x+w*0.3} {y+h} {x+w*0.7} {y+h} {x+w} {y}" fill="#3a3a3a" opacity="0.3"/>'
    for i in range(0, int(w), 18):
        o += f'<path d="M{x+i} {y} L{x+i+w*0.08} {y+h*0.9}" stroke="{col}" stroke-width="2" opacity="0.7"/>'
    for i in range(14):
        o += f'<ellipse cx="{x+w*0.15+i*w*0.05}" cy="{y+h*0.45+(i%3)*10}" rx="16" ry="5" fill="{fish}" transform="rotate({(i*37)%40-20} {x+w*0.15+i*w*0.05} {y+h*0.45})"/>'
    return o


def papyrus(x0, x1, y, h, n, col="#5a6a34", head="#7a8a44", seed=9):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.6, 1.1); lean = rnd.uniform(-30, 30)
        tx, ty = x + lean, y - hh
        out += f'<path d="M{x:.0f} {y} Q{x+lean*0.3:.0f} {y-hh*0.6:.0f} {tx:.0f} {ty:.0f}" stroke="{col}" stroke-width="4" fill="none"/>'
        out += "".join(f'<path d="M{tx:.0f} {ty:.0f} l{28*math.cos(math.radians(a)):.0f} {28*math.sin(math.radians(a)):.0f}" stroke="{head}" stroke-width="2.5"/>' for a in range(-170, -5, 14))
    return out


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


def river(y0, y1, top="#9aa8b0", bottom="#6a7a84", seed=5):
    rnd = random.Random(seed)
    s = f'<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    s += f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#riv)"/>'
    for _ in range(28):
        yy = rnd.uniform(y0 + 6, y1 - 6); xx = rnd.uniform(0, W); ll = rnd.uniform(30, 140)
        s += f'<path d="M{xx:.0f} {yy:.0f} h{ll:.0f}" stroke="#eef2f0" stroke-width="2" opacity="{rnd.uniform(0.15,0.4):.2f}"/>'
    return s


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def tomb(x, y, w, h, rock="#9a8e7a", open_=True, stone="#8a8070"):
    o = f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="{rock}"/>'
    o += f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="#000" filter="url(#ground)" opacity="0.3"/>'
    r = h * 0.42
    o += f'<path d="M{x-r*0.8} {y} L{x-r*0.8} {y-r*0.9} C{x-r*0.8} {y-r*1.7} {x+r*0.8} {y-r*1.7} {x+r*0.8} {y-r*0.9} L{x+r*0.8} {y} Z" fill="#1e1814"/>'
    if open_:
        sx = x + r * 1.9
        o += f'<circle cx="{sx}" cy="{y-r*1.05}" r="{r*1.05}" fill="{stone}"/><circle cx="{sx}" cy="{y-r*1.05}" r="{r*0.8}" fill="none" stroke="#000" stroke-width="4" opacity="0.12"/>'
    return o


random.seed(26032)
HZ = 1240
top = moon(720, 380, 70, '#a8a89c') + cloud(690, 400, 2.2, '#2a3044', 0.85) + cloud(320, 620, 2.6, '#262c40', 0.8)
body = river(HZ+60, HZ+430, '#4a546e', '#2e364c', 32) + net(110, HZ+250, 440, 300) + tomb(860, HZ+560, 320, 260, '#4e5060', True, '#3e4050') + papyrus(620, 760, HZ+560, 300, 7, '#3e4a3a', '#54604a')
svg = scene(32, [(0, '#172438'), (0.45, '#32455e'), (0.7, '#647182')], [(0, '#43444b'), (1, '#1f2025')], HZ, body, seed=26032, glow=(260, HZ - 200, 560, '#bed2f1'), top=top, far=('#323f51', 44), near=('#293343', 24), ground_op=0.25)
(Path(__file__).parent / 'image.svg').write_text(svg)
