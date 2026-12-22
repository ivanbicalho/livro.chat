# Draws the 1 Pedro 5 background (brief.md in this folder) as SVG.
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


def flock(cx, cy, w, h, n, s=1.0, seed=2, col="#ece6d8"):
    """Grazing sheep, bigger towards the front."""
    rnd = random.Random(seed)
    pts = sorted(((cx + rnd.uniform(-w, w) / 2, cy + rnd.uniform(-h, h) / 2) for _ in range(n)), key=lambda p: p[1])
    o = ""
    for x, y in pts:
        k = s * (0.8 + 0.5 * (y - cy + h / 2) / h)
        d = rnd.choice((-1, 1))
        o += (f'<g transform="translate({x:.0f} {y:.0f}) scale({k*d:.2f} {k:.2f})"><path d="M-22 14 V34 M-10 16 V36 M14 16 V36 M24 14 V34" stroke="#4a3e34" stroke-width="6"/>'
              f'<ellipse rx="38" ry="24" fill="{col}"/><circle cx="-24" cy="-10" r="14" fill="{col}"/><circle cx="0" cy="-16" r="16" fill="{col}"/><circle cx="22" cy="-10" r="14" fill="{col}"/>'
              f'<path d="M34 -8 Q58 -10 60 8 Q56 20 44 14 Q34 8 34 -8 Z" fill="#5a4a3e"/><path d="M36 -8 l-10 6" stroke="#5a4a3e" stroke-width="6" stroke-linecap="round"/></g>')
    return o


def fold(x, y, w, h, col="#8a8070"):
    return "".join(f'<ellipse cx="{x - w/2 + i*w/14:.0f}" cy="{y - (i%2)*6}" rx="{w/24:.0f}" ry="{h/2:.0f}" fill="{shade_hex(col, 0.9 + (i%3)*0.08)}"/>' for i in range(15))


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def laurel_wreath(x, y, s=1.0, col="#7c9450"):
    """Victor's wreath, open at the top."""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M-36 -108 A114 114 0 1 0 36 -108" stroke="#6a5a34" stroke-width="8" fill="none"/>'
    for i in range(13):
        a = math.radians(-60 + i * 25)
        px, py = 114 * math.cos(a), 114 * math.sin(a)
        for k, c in ((20, col), (-20, shade_hex(col, 0.82))):
            o += f'<ellipse cx="{px*(1+k/200):.0f}" cy="{py*(1+k/200):.0f}" rx="30" ry="11" transform="rotate({math.degrees(a)+90+k*1.4:.0f} {px*(1+k/200):.0f} {py*(1+k/200):.0f})" fill="{c}"/>'
    return o + '</g>'


def lion(x, y, s=1.0, col="#b08a50", mane="#7a5a30"):
    return (f'<path d="M{x-60*s} {y-60*s} C{x-50*s} {y-80*s} {x+20*s} {y-82*s} {x+36*s} {y-70*s} L{x+40*s} {y} L{x+26*s} {y} L{x+20*s} {y-34*s} L{x-34*s} {y-34*s} L{x-40*s} {y} L{x-54*s} {y} Z" fill="{col}"/>'
            f'<circle cx="{x+46*s}" cy="{y-78*s}" r="{30*s}" fill="{mane}"/><ellipse cx="{x+56*s}" cy="{y-76*s}" rx="{18*s}" ry="{17*s}" fill="{col}"/>'
            f'<path d="M{x-60*s} {y-58*s} C{x-90*s} {y-50*s} {x-84*s} {y-20*s} {x-96*s} {y-14*s}" stroke="{col}" stroke-width="{6*s}" fill="none"/><circle cx="{x-97*s}" cy="{y-13*s}" r="{7*s}" fill="{mane}"/>')


def olive(x, y, h, w, seed, cols=("#7a8668", "#6a7658", "#5a6648", "#4a5638"), trunk="#5a4a3a"):
    return broadleaf(x, y, h, w, list(cols), trunk, seed, kind="olive")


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


def staff_bag(x, y, s=1.0):
    """Walking staff leaning with a travel bag at its foot."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M70 0 L-6 -330" stroke="#6e4c30" stroke-width="13" stroke-linecap="round"/><path d="M-70 -86 C-60 -190 60 -190 74 -86" stroke="#6a4a30" stroke-width="9" fill="none"/>'
            f'<path d="M-92 0 C-104 -60 -90 -100 -66 -100 H66 C92 -100 104 -60 92 0 Z" fill="#a07a50"/><path d="M-84 -92 H84 L70 -36 Q0 -14 -70 -36 Z" fill="#8a6440"/><circle cx="0" cy="-28" r="8" fill="#d0b070"/></g>')


random.seed(45405)
HZ = 1270
top = ""
body = (hills(HZ, ("#b4b0b8", "#b0aa94", "#a8a47c"), 67) + ridge(HZ+200, 16, "#a8a276", 61) + rock(960, HZ+230, 380, 220, "#a08c70") + lion(900, HZ+50, 0.95, "#a88a58", "#7e6240") + fold(330, HZ+380, 520, 90) + flock(330, HZ+330, 380, 60, 7, 0.95, 3) + olive(90, HZ+330, 380, 300, 4) + rock(720, HZ+670, 400, 180, "#9a8c74") + laurel_wreath(720, HZ+470, 0.95) + staff_bag(280, HZ+610, 0.95))
svg = scene(5, [(0, '#9cacc4'), (0.4, '#e4c8bc'), (0.68, '#fce0a8')], [(0, '#a8a472'), (1, '#6c6a48')], HZ, body, seed=540, glow=(300, HZ + -80, 640, '#fff0c0'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
