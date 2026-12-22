# Draws the Efésios 6 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def banded_armour(x, y, s=1.0, col="#a4a8aa"):
    """Banded iron cuirass on a stand, with leather belt."""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -40 V130 M-70 130 H70" stroke="#6a4a2e" stroke-width="20"/><path d="M-40 -322 L-128 -296 C-160 -270 -164 -226 -152 -196 L-104 -210 L-104 -40 Q0 -16 104 -40 L104 -210 L152 -196 C164 -226 160 -270 128 -296 L40 -322 Q0 -290 -40 -322 Z" fill="{col}"/>'
    o += "".join(f'<path d="M-104 {-200+k*36} Q0 {-176+k*36} 104 {-200+k*36}" stroke="#000" stroke-width="5" fill="none" opacity="0.25"/>' for k in range(5))
    o += "".join(f'<path d="M{k*128} -296 q{k*14} 40 {k*2} 92 M{k*96} -308 q{k*12} 46 {k*4} 98" stroke="#000" stroke-width="5" fill="none" opacity="0.22"/>' for k in (-1, 1))
    o += '<path d="M0 -300 V-26" stroke="#000" stroke-width="5" opacity="0.25"/><path d="M-106 -72 Q0 -46 106 -72 V-44 Q0 -18 -106 -44 Z" fill="#7a5030"/><rect x="-20" y="-62" width="40" height="36" rx="5" fill="#c8a050"/>'
    return o + "".join(f'<path d="M{k*24-9} -34 h18 v82 l-9 12 l-9 -12 Z" fill="#7a5030"/><circle cx="{k*24}" cy="0" r="5" fill="#c8a050"/><circle cx="{k*24}" cy="28" r="5" fill="#c8a050"/>' for k in (-1, 0, 1)) + '</g>'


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


def helmet(x, y, s=1.0, col="#a8acae", crest="#9a4238"):
    """Roman helmet seen from the front side, with cheek guards and a crest."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-74 -150 C-60 -224 60 -224 74 -150 L58 -146 C40 -196 -40 -196 -58 -146 Z" fill="{crest}"/><path d="M-84 -60 C-92 -190 92 -190 84 -60 Z" fill="{col}"/><path d="M20 -157 C70 -146 88 -110 84 -60 H44 C50 -100 44 -136 20 -157 Z" fill="#000" opacity="0.14"/>'
            f'<path d="M-104 -66 H104 L112 -44 H-112 Z" fill="{shade_hex(col, 0.8)}"/><path d="M-82 -44 H-40 L-30 6 L-52 26 C-80 10 -84 -20 -82 -44 Z M82 -44 H40 L30 6 L52 26 C80 10 84 -20 82 -44 Z" fill="{shade_hex(col, 0.92)}"/><path d="M-50 -92 Q-26 -112 -6 -92 M50 -92 Q26 -112 6 -92" stroke="{shade_hex(col, 0.7)}" stroke-width="7" fill="none"/></g>')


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


def sandals(x, y, s=1.0, col="#8a6440"):
    return f'<g transform="translate({x} {y}) scale({s})"><g fill="{col}"><ellipse cx="-70" cy="0" rx="66" ry="23"/><ellipse cx="82" cy="18" rx="66" ry="23"/></g><path d="M-104 -8 Q-70 -50 -34 -8 M-120 -6 Q-104 -34 -92 -14 M48 10 Q82 -32 118 10 M32 12 Q48 -16 60 4" stroke="{shade_hex(col, 0.62)}" stroke-width="10" fill="none"/></g>'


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


def scutum(x, y, s=1.0, ang=0, col="#94403a"):
    """Curved rectangular Roman shield with a round boss, no emblem."""
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M-110 -340 Q0 -364 110 -340 V0 Q0 24 -110 0 Z" fill="{col}" stroke="#c8a050" stroke-width="12"/><path d="M48 -352 Q90 -346 110 -340 V0 Q90 6 48 12 Z" fill="#000" opacity="0.14"/>'
            f'<path d="M0 -344 V8 M-104 -168 H104" stroke="#c8a050" stroke-width="7" opacity="0.6"/><circle cx="0" cy="-168" r="38" fill="#c8a050"/><circle cx="0" cy="-168" r="22" fill="#e0c078"/></g>')


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def sword(x, y, s=1.0, ang=0, col="#a8b0b6"):
    """Straight iron sword, point down at (x, y)."""
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M0 0 L-13 -40 V-250 H13 V-40 Z" fill="{col}"/><path d="M0 0 V-250 H13 V-40 Z" fill="#000" opacity="0.15"/>'
            f'<rect x="-46" y="-266" width="92" height="18" rx="6" fill="#8a6a34"/><rect x="-9" y="-330" width="18" height="66" fill="#5a3e28"/><circle cx="0" cy="-336" r="14" fill="#8a6a34"/></g>')


random.seed(7506)
HZ = 1270
top = ""
body = (interior("#c0a78a", "#a0866a", HZ+230, "#7c644a") + glow_at(540, HZ+120, 480, 420, "#ffe8b8", 0.4) + banded_armour(540, HZ+440, 1.35) + helmet(540, HZ+4, 1.0) + scutum(205, HZ+520, 1.25, -4) + f'<g transform="translate(870 {HZ+560})">' + sword(0, 0, 1.45, 9) + '</g>' + sandals(560, HZ+610, 1.0))
svg = scene(6, [(0, '#7c6450'), (0.4, '#a08464'), (0.7, '#c0a078')], [(0, '#a08468'), (1, '#64503c')], HZ, body, seed=527, glow=(540, HZ + -160, 640, '#f8d8a0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
