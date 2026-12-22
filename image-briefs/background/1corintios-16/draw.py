# Draws the 1 Coríntios 16 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def arch_window(x, y, w, h, light="#dce4e8", frame="#8a7458"):
    """Tall arched opening with light behind it."""
    return (f'<path d="M{x-w/2-16} {y} V{y-h*0.72} Q{x} {y-h*1.2} {x+w/2+16} {y-h*0.72} V{y} Z" fill="{frame}"/><path d="M{x-w/2} {y-10} V{y-h*0.7} Q{x} {y-h*1.1} {x+w/2} {y-h*0.7} V{y-10} Z" fill="{light}"/>')



def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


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


def letter(x, y, s=1.0, col="#e6d6ae", seal="#9a3a34", ang=0):
    """Folded sealed letter."""
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-90*s}" y="{y-56*s}" width="{180*s}" height="{112*s}" rx="{8*s}" fill="{col}"/><path d="M{x-90*s} {y-16*s} H{x+90*s} M{x-90*s} {y+22*s} H{x+90*s}" stroke="#000" stroke-width="{3*s}" opacity="0.12"/>'
            f'<path d="M{x} {y-56*s} V{y+56*s}" stroke="#7a5a34" stroke-width="{8*s}"/><circle cx="{x}" cy="{y}" r="{22*s}" fill="{seal}"/><circle cx="{x}" cy="{y}" r="{12*s}" fill="{shade_hex(seal, 1.25)}"/></g>')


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


def roman_ship(x, y, s=1.0, tilt=0, hull="#5e4432", sail="#e0d4b8", furled=False, broken=False):
    """Alexandrian grain ship: deep hull, curved stern with a swan's neck, one square sail."""
    o = f'<g transform="translate({x} {y}) rotate({tilt}) scale({s})">'
    o += '<path d="M10 -70 V-420" stroke="#4a3628" stroke-width="14"/>' if not broken else '<path d="M10 -70 L70 -260" stroke="#4a3628" stroke-width="14"/><path d="M60 -230 l90 60 M66 -250 l-40 70" stroke="#4a3628" stroke-width="6"/>'
    if not broken:
        o += '<path d="M-150 -390 H170" stroke="#4a3628" stroke-width="10"/>'
        if furled:
            o += "".join(f'<ellipse cx="{-120+i*52}" cy="-374" rx="30" ry="15" fill="{sail}"/>' for i in range(6))
        else:
            o += f'<path d="M-146 -384 H166 C190 -300 186 -200 158 -130 C60 -104 -40 -104 -136 -130 C-108 -210 -112 -300 -146 -384 Z" fill="{sail}"/>' + "".join(f'<path d="M{-90+i*52} -384 C{-66+i*52} -300 {-68+i*50} -200 {-84+i*50} -118" stroke="#000" stroke-width="3" fill="none" opacity="0.12"/>' for i in range(5))
        o += '<path d="M10 -420 L-210 -96 M10 -420 L230 -100" stroke="#4a3628" stroke-width="3" opacity="0.7"/>'
    o += f'<path d="M-262 -150 C-240 -150 -236 -120 -214 -84 C-120 -58 120 -58 226 -96 L252 -130 C246 -50 200 14 140 24 H-130 C-200 14 -236 -50 -246 -110 C-250 -130 -270 -130 -262 -150 Z" fill="{hull}"/>'
    o += '<path d="M-224 -52 C-120 -28 120 -28 226 -62 M-206 -22 C-100 0 110 0 206 -32" stroke="#000" stroke-width="4" fill="none" opacity="0.2"/><path d="M-196 -100 L-236 30" stroke="#3e2c20" stroke-width="13"/>'
    if broken:
        o += '<path d="M140 24 L96 -20 L130 -44 L88 -74 L226 -96 L252 -130 L300 40 Z" fill="#6a94a0" opacity="0.92"/>'
    return o + '</g>'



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


def spoils(x, y, s=1.0):
    out = ""
    for i in range(14):
        xx = x + (i % 7 - 3) * 34 * s; yy = y - (i // 7) * 22 * s
        out += f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{14*s:.0f}" fill="none" stroke="#e0b848" stroke-width="{5*s:.1f}"/>'
    out += f'<ellipse cx="{x}" cy="{y+16*s}" rx="{150*s}" ry="{22*s}" fill="#8a6a3a"/>'
    return out


random.seed(7261)
HZ = 1270
top = ""
body = ""

body += interior("#d8bc98", "#b8987a", HZ+250, "#967858") + arch_window(540, HZ+250, 520, 660, "#c4dce4", "#a88a68") + f'<rect x="280" y="{HZ+20}" width="520" height="180" fill="#84acbc"/><path d="M300 {HZ+60} h150 M560 {HZ+90} h200 M330 {HZ+130} h180" stroke="#eaf2f2" stroke-width="4" opacity="0.6"/><rect x="280" y="{HZ+190}" width="520" height="50" fill="#d8c8a4"/>' + roman_ship(560, HZ+100, 0.5, 0, "#64493a", "#ece0c4") + board(HZ+450, 90, 990, "#7a5636", 180) + spoils(300, HZ+410, 1.0) + letter(590, HZ+400, 1.0, "#ecdfba", "#9a3a34", -6) + jar(850, HZ+398, 1.1)
svg = scene(16, [(0, '#7c6450'), (0.4, '#a08464'), (0.7, '#c0a078')], [(0, '#b8987a'), (1, '#826850')], HZ, body, seed=282, glow=(540, HZ -160, 640, '#f8d8a0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
