# Draws the 2 Timóteo 2 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def big_jar(x, y, s=1.0, col="#b4744a", crack=False):
    """Large two-handled clay jar standing at (x, y); `crack` lets light out."""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M-44 -250 C-110 -235 -112 -165 -72 -170 M44 -250 C110 -235 112 -165 72 -170" stroke="{shade_hex(col, 0.8)}" stroke-width="15" fill="none"/>'
    o += f'<path d="M-40 -268 L-34 -228 C-118 -190 -112 -70 -36 0 H36 C112 -70 118 -190 34 -228 L40 -268 Z" fill="{col}"/><path d="M14 -268 L18 -228 C76 -180 70 -70 12 0 H36 C112 -70 118 -190 34 -228 L40 -268 Z" fill="#000" opacity="0.13"/><ellipse cx="0" cy="-268" rx="42" ry="11" fill="{shade_hex(col, 0.6)}"/><path d="M-88 -150 Q0 -128 88 -150" stroke="{shade_hex(col, 0.75)}" stroke-width="5" fill="none"/>'
    if crack:
        o += '<ellipse cx="0" cy="-268" rx="34" ry="8" fill="#ffe9a8"/><path d="M-30 -190 L-14 -150 L-34 -120 L-8 -84 L-18 -44 L2 -86 L-18 -118 L4 -152 L-20 -192 Z M-14 -150 L22 -128 L46 -140 L20 -118 Z" fill="#fff0b8"/>'
    return o + '</g>'


def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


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


def goblet(x, y, s=1.0, col="#c89c44", wine="#6a2436"):
    return (f'<path d="M{x-40*s} {y-108*s} H{x+40*s} C{x+38*s} {y-48*s} {x+20*s} {y-36*s} {x+6*s} {y-34*s} V{y-12*s} H{x+28*s} V{y} H{x-28*s} V{y-12*s} H{x-6*s} V{y-34*s} C{x-20*s} {y-36*s} {x-38*s} {y-48*s} {x-40*s} {y-108*s} Z" fill="{col}"/>'
            f'<ellipse cx="{x}" cy="{y-107*s}" rx="{40*s}" ry="{9*s}" fill="{wine}"/>')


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


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def laurel_wreath(x, y, s=1.0, col="#7c9450"):
    """Victor's wreath, open at the top."""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M-36 -108 A114 114 0 1 0 36 -108" stroke="#6a5a34" stroke-width="8" fill="none"/>'
    for i in range(13):
        a = math.radians(-60 + i * 25)
        px, py = 114 * math.cos(a), 114 * math.sin(a)
        for k, c in ((20, col), (-20, shade_hex(col, 0.82))):
            o += f'<ellipse cx="{px*(1+k/200):.0f}" cy="{py*(1+k/200):.0f}" rx="30" ry="11" transform="rotate({math.degrees(a)+90+k*1.4:.0f} {px*(1+k/200):.0f} {py*(1+k/200):.0f})" fill="{c}"/>'
    return o + '</g>'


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


def seed_basket(x, y, s=1.0):
    """Low basket full of grain, some spilled."""
    o = f'<path d="M{x-110*s} {y-80*s} H{x+110*s} L{x+84*s} {y} H{x-84*s} Z" fill="#9a7444"/><ellipse cx="{x}" cy="{y-82*s}" rx="{110*s}" ry="{30*s}" fill="#e0c078"/>'
    o += "".join(f'<path d="M{x-(104-k*8)*s} {y-(62-k*22)*s} H{x+(104-k*8)*s}" stroke="#6a4c2a" stroke-width="{5*s}" stroke-dasharray="{20*s} {8*s}" opacity="0.6"/>' for k in range(3))
    rnd = random.Random(8)
    return o + "".join(f'<ellipse cx="{x+rnd.uniform(-96, 96)*s:.0f}" cy="{y-82*s+rnd.uniform(-20, 18)*s:.0f}" rx="{8*s:.0f}" ry="{4*s:.0f}" fill="#b8924c"/>' for _ in range(34)) + "".join(f'<ellipse cx="{x+rnd.uniform(90, 230)*s:.0f}" cy="{y+rnd.uniform(-8, 24)*s:.0f}" rx="{8*s:.0f}" ry="{4*s:.0f}" fill="#e0c078"/>' for _ in range(16))


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


random.seed(8102)
HZ = 1270
top = ""
body = (interior("#c8ae8c", "#a88a68", HZ+230, "#826848") + f'<path d="M200 {HZ-94} V{HZ-60} M880 {HZ-94} V{HZ-60}" stroke="#5a3e28" stroke-width="20"/><rect x="120" y="{HZ-120}" width="840" height="30" fill="#7a5636"/>' + goblet(250, HZ-122, 1.15, "#d0a040") + goblet(400, HZ-122, 1.1, "#b8bcc0") + bowl(570, HZ-122, 1.1, "#8a6440", "#6a4a30") + jar(730, HZ-120, 1.15) + big_jar(870, HZ-120, 0.5, "#9a5c3c") + board(HZ+430, 60, 1020, "#7a5636", 180) + f'<g transform="translate(270 {HZ+400}) scale(1 0.34)">' + laurel_wreath(0, 0, 1.0) + '</g>' + helmet(560, HZ+392, 0.9) + seed_basket(830, HZ+424, 0.85))
svg = scene(2, [(0, '#7c6450'), (0.4, '#a08464'), (0.7, '#c0a078')], [(0, '#a88a68'), (1, '#6c543a')], HZ, body, seed=126, glow=(540, HZ + -120, 640, '#f8d8a0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
