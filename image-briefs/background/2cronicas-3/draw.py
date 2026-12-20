# Draws the 2 Crônicas 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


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


def bronze_pillar(x, y, h, w, col="#a8743a"):
    o = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x+w*0.14}" y="{y-h}" width="{w*0.3}" height="{h}" fill="#000" opacity="0.14"/><rect x="{x-w*0.36}" y="{y-h}" width="{w*0.14}" height="{h}" fill="#fff0c8" opacity="0.25"/>'
    o += f'<rect x="{x-w*0.7}" y="{y-w*0.4}" width="{w*1.4}" height="{w*0.4}" fill="{shade_hex(col,0.8)}"/>'
    o += f'<path d="M{x-w*0.5} {y-h} C{x-w*1.1} {y-h-w*0.5} {x-w*1.1} {y-h-w*1.3} {x-w*0.7} {y-h-w*1.7} L{x+w*0.7} {y-h-w*1.7} C{x+w*1.1} {y-h-w*1.3} {x+w*1.1} {y-h-w*0.5} {x+w*0.5} {y-h} Z" fill="{shade_hex(col,1.12)}"/>'
    o += "".join(f'<circle cx="{x-w*0.8+i*w*0.4:.1f}" cy="{y-h-w*0.25:.1f}" r="{w*0.17:.1f}" fill="{shade_hex(col,0.72)}"/>' for i in range(5))
    return o


def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
    return o


def blocks(x, y, s=1.0, col="#d4c6a4", rows=3, n=4):
    o = ""
    for r in range(rows):
        k = n - r
        for i in range(k):
            bx = x + (i - k / 2) * 92 * s
            o += f'<rect x="{bx:.0f}" y="{y-(r+1)*50*s:.0f}" width="{88*s:.0f}" height="{47*s:.0f}" fill="{shade_hex(col, 0.9+((i+r)%3)*0.06)}"/><rect x="{bx+8*s:.0f}" y="{y-(r+1)*50*s+7*s:.0f}" width="{72*s:.0f}" height="{33*s:.0f}" fill="none" stroke="#000" stroke-width="1.5" opacity="0.12"/>'
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


random.seed(603)
HZ=1270
body = temple(540, HZ+230, 1.45, pillars=False) + bronze_pillar(250, HZ+260, 440, 56) + bronze_pillar(830, HZ+260, 440, 56)
body += blocks(150, HZ+560, 1.3, "#dccfae", rows=3, n=3) + logs(900, HZ+540, 1.2) + blocks(560, HZ+620, 0.8, "#d4c6a4", rows=1, n=5)
svg = scene(3, [(0, "#a0b0c4"), (0.45, "#e4dccc"), (0.7, "#f6e0b4")], [(0, "#c8b48a"), (1, "#98845e")], HZ, body, glow=(540, 820, 640, "#fff4d4"), seed=83, far=("#b4b8b4", 30), near=None, ground_op=0.12)
(Path(__file__).parent / 'image.svg').write_text(svg)
