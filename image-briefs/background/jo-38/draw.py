# Draws the Jó 38 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920
PLEIADES = [(800, 250), (826, 232), (850, 252), (836, 276), (870, 230), (884, 262), (812, 290)]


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


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def river(y0, y1, top="#9aa8b0", bottom="#6a7a84", seed=5):
    rnd = random.Random(seed)
    s = f'<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    s += f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#riv)"/>'
    for _ in range(28):
        yy = rnd.uniform(y0 + 6, y1 - 6); xx = rnd.uniform(0, W); ll = rnd.uniform(30, 140)
        s += f'<path d="M{xx:.0f} {yy:.0f} h{ll:.0f}" stroke="#eef2f0" stroke-width="2" opacity="{rnd.uniform(0.15,0.4):.2f}"/>'
    return s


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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def constellation(pts, links, r=6, col="#fff6da"):
    return "".join(f'<path d="M{pts[a][0]} {pts[a][1]} L{pts[b][0]} {pts[b][1]}" stroke="{col}" stroke-width="1.6" opacity="0.35"/>' for a, b in links) + "".join(f'<circle cx="{x}" cy="{y}" r="{r*2.6}" fill="{col}" opacity="0.18"/><circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>' for x, y in pts)


def funnel(x, y0, y1, w0, w1, col="#b0a08a", op=0.55, seed=3):
    """Soft whirlwind: narrow foot (w0) at y0, wide mouth (w1) at y1, with curved bands."""
    r = random.Random(seed); n = 16; L = []; R = []
    f = lambda t: (y0 + (y1 - y0) * t, w0 + (w1 - w0) * t ** 1.5, x + math.sin(t * 5) * w1 * 0.16)
    for i in range(n + 1):
        y, w, c = f(i / n); L.append((c - w * r.uniform(0.92, 1.08), y)); R.append((c + w * r.uniform(0.92, 1.08), y))
    p = " ".join(f"L{a:.0f} {b:.0f}" for a, b in L[1:] + R[::-1])
    o = f'<path d="M{L[0][0]:.0f} {L[0][1]:.0f} {p} Z" fill="{col}" opacity="{op}" filter="url(#b20)"/><path d="M{L[0][0]:.0f} {L[0][1]:.0f} {p} Z" fill="{col}" opacity="{op*0.5:.2f}" filter="url(#b8)"/>'
    for i in range(1, 15):
        y, w, c = f(i / 15 + 0.02)
        a, b = r.uniform(0.75, 0.98), r.uniform(0.5, 0.95)
        o += f'<path d="M{c-w*a:.0f} {y:.0f} C{c-w*0.4:.0f} {y+w*0.34:.0f} {c+w*0.4:.0f} {y+w*0.3:.0f} {c+w*b:.0f} {y-w*0.06:.0f}" stroke="{shade_hex(col, 1.25 if i % 2 else 0.8)}" stroke-width="{5+w*0.07:.0f}" fill="none" opacity="0.4" stroke-linecap="round" filter="url(#b8)"/>'
    return o


random.seed(788)
HZ = 1270
body = stars(110, 20, 700, 788) + constellation([(x-690, y+20) for x, y in PLEIADES], [], 3.6) + glow_at(560, HZ-330, 420, 560, "#ffe8b4", 0.5) + funnel(560, HZ+60, 260, 40, 330, "#ecd8ac", 0.5) + river(HZ+30, H, "#4e7490", "#1e3a56", 788) + glow_at(560, HZ+70, 260, 50, "#ffe8b4", 0.6) + f'<path d="M60 {HZ+640} V{HZ+510} L130 {HZ+480} H330 V{HZ+610} L270 {HZ+640} Z" fill="#a89c8a"/><path d="M60 {HZ+510} L130 {HZ+480} H330 L270 {HZ+510} Z" fill="#cabda6"/><path d="M270 {HZ+510} V{HZ+640} L330 {HZ+610} V{HZ+480} Z" fill="#887c6c"/><path d="M60 {HZ+500} C260 {HZ+440} 700 {HZ+560} 1090 {HZ+470}" stroke="#e0cc98" stroke-width="6" fill="none"/>'
svg = scene(38, [(0, "#1c2648"), (0.45, "#46587e"), (0.72, "#c8a890")], [(0, "#3e5e7a"), (1, "#1e3a56")], HZ, body, seed=788, far=None, near=None, ground_op=0.03)
(Path(__file__).parent / 'image.svg').write_text(svg)
