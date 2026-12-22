# Draws the Tito 1 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def broadleaf(x, y, h, w, colors, trunk="#4a3a2a", seed=1, kind="oak"):
    """Oak or olive: a trunk with branches and a canopy of leaf clusters."""
    rnd = random.Random(seed)
    s = ""
    tw = w * (0.09 if kind == "oak" else 0.06)
    # trunk, slightly twisted
    s += (f'<path d="M{x-tw*1.6:.0f} {y} C{x-tw:.0f} {y-h*0.25:.0f} {x-tw*0.9:.0f} {y-h*0.4:.0f} {x-tw*0.5:.0f} {y-h*0.55:.0f} '
          f'L{x+tw*0.5:.0f} {y-h*0.55:.0f} C{x+tw*0.9:.0f} {y-h*0.4:.0f} {x+tw:.0f} {y-h*0.25:.0f} {x+tw*1.8:.0f} {y} Z" fill="{trunk}"/>')
    for k in range(5):
        a = math.radians(-90 + rnd.uniform(-60, 60))
        L = h * rnd.uniform(0.25, 0.4)
        sx, sy = x, y - h * rnd.uniform(0.4, 0.55)
        s += f'<path d="M{sx:.0f} {sy:.0f} Q{sx+L*0.4*math.cos(a)+10:.0f} {sy+L*0.6*math.sin(a):.0f} {sx+L*math.cos(a):.0f} {sy+L*math.sin(a):.0f}" stroke="{trunk}" stroke-width="{tw*0.5:.0f}" fill="none" stroke-linecap="round"/>'
    # canopy
    blobs = ""
    for i in range(70 if kind == "oak" else 50):
        ang = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 1) ** 0.6
        cx = x + math.cos(ang) * r * w * 0.5
        cy = y - h * 0.68 + math.sin(ang) * r * h * 0.3
        rr = rnd.uniform(0.08, 0.16) * w * (1 if kind == "oak" else 0.7)
        col = colors[min(len(colors) - 1, int((cy - (y - h)) / (h * 0.6) * len(colors) * rnd.uniform(0.7, 1.1)))] if cy > y - h else colors[0]
        blobs += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr:.0f}" fill="{col}"/>'
    s += f'<g filter="url(#leaf)">{blobs}</g>'
    return s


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


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def letter(x, y, s=1.0, col="#e6d6ae", seal="#9a3a34", ang=0):
    """Folded sealed letter."""
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-90*s}" y="{y-56*s}" width="{180*s}" height="{112*s}" rx="{8*s}" fill="{col}"/><path d="M{x-90*s} {y-16*s} H{x+90*s} M{x-90*s} {y+22*s} H{x+90*s}" stroke="#000" stroke-width="{3*s}" opacity="0.12"/>'
            f'<path d="M{x} {y-56*s} V{y+56*s}" stroke="#7a5a34" stroke-width="{8*s}"/><circle cx="{x}" cy="{y}" r="{22*s}" fill="{seal}"/><circle cx="{x}" cy="{y}" r="{12*s}" fill="{shade_hex(seal, 1.25)}"/></g>')


def olive(x, y, h, w, seed, cols=("#7a8668", "#6a7658", "#5a6648", "#4a5638"), trunk="#5a4a3a"):
    return broadleaf(x, y, h, w, list(cols), trunk, seed, kind="olive")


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


def snow_peak(cx, y, w, h, col, seed=1, line=0.72, snow="#f2eeee"):
    """Mountain with snow above `line` (share of its height)."""
    p = peak(cx, y, w, h, col, seed); pts = re.search(r'points="([^"]+)"', p)[1]
    rnd = random.Random(seed); yy = y - h * line; z = f"M{cx-w} {y-h*1.3:.0f} H{cx+w} V{yy:.0f}"
    for i in range(24):
        z += f" L{cx+w-(i+0.5)*w/12:.0f} {yy+(rnd.uniform(10, 50) if i % 2 else -rnd.uniform(5, 30)):.0f}"
    return p + f'<clipPath id="snw"><polygon points="{pts}"/></clipPath><path clip-path="url(#snw)" d="{z} L{cx-w} {yy:.0f} Z" fill="{snow}" opacity="0.85"/>'


def staff_bag(x, y, s=1.0):
    """Walking staff leaning with a travel bag at its foot."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M70 0 L-6 -330" stroke="#6e4c30" stroke-width="13" stroke-linecap="round"/><path d="M-70 -86 C-60 -190 60 -190 74 -86" stroke="#6a4a30" stroke-width="9" fill="none"/>'
            f'<path d="M-92 0 C-104 -60 -90 -100 -66 -100 H66 C92 -100 104 -60 92 0 Z" fill="#a07a50"/><path d="M-84 -92 H84 L70 -36 Q0 -14 -70 -36 Z" fill="#8a6440"/><circle cx="0" cy="-28" r="8" fill="#d0b070"/></g>')


def waves(y0, y1, col, hl="#dfeaea", amp=16, n=6, seed=4):
    """Rows of sea waves, closer together towards the horizon."""
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for i in range(n):
        t = (i + 0.4) / n
        y = y0 + (y1 - y0) * t ** 1.5; a = amp * (0.3 + t); l = 60 + 150 * t; x = -l * rnd.random() - 40
        d = f"M{x:.0f} {y:.0f}"
        while x < W + 60:
            d += f" q{l*0.5:.0f} {-a*1.8:.0f} {l:.0f} 0"; x += l
        s += f'<path d="{d} V{y1} H-60 Z" fill="{shade_hex(col, 1 - 0.07 * (i % 2) - 0.03 * i)}"/><path d="{d}" stroke="{hl}" stroke-width="{1.5+3*t:.1f}" fill="none" opacity="0.4"/>'
    return s


random.seed(8201)
HZ = 1270
top = ""
body = (snow_peak(660, HZ+60, 900, 470, "#a8b0b4", 5, 0.78) + ridge(HZ+40, 24, "#b0b494", 60) + "".join(house(x, HZ+y, w, h, q) for x, y, w, h, q in ((560, 100, 120, 80, "#dccaa8"), (680, 90, 110, 100, "#d0bc98"), (790, 106, 130, 84, "#e0d0b0"), (910, 96, 110, 100, "#d4c09c"), (1010, 108, 120, 80, "#dccaa8"))) + waves(HZ+110, HZ+350, "#7ca4b0", "#e8f2f2", 7, 6, 5) + roman_ship(420, HZ+240, 0.6, 0, "#5e4436", "#f0e4cc") + ridge(HZ+350, 14, "#c4b48a", 61) + olive(930, HZ+560, 420, 340, 6) + staff_bag(150, HZ+590, 0.8) + letter(360, HZ+560, 0.75, "#ecdfba", "#9a3a34", -5))
svg = scene(1, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#c4b48a'), (1, '#867650')], HZ, body, seed=225, glow=(260, HZ + -80, 660, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
