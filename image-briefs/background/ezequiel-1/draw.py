# Draws the Ezequiel 1 background (brief.md in this folder) as SVG.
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


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def palm(x, y, h, lean, scale=1.0, color="#2c3a22", trunk="#4a3d2a", seed=1):
    rnd = random.Random(seed)
    tx = x + lean; ty = y - h
    s = f'<path d="M{x-10*scale:.0f} {y} Q{x+lean*0.25:.0f} {y-h*0.55:.0f} {tx-5*scale:.0f} {ty:.0f} L{tx+5*scale:.0f} {ty:.0f} Q{x+lean*0.25+14*scale:.0f} {y-h*0.55:.0f} {x+10*scale:.0f} {y} Z" fill="{trunk}"/>'
    for i in range(1, 30):
        t = i / 30; px, py = qpt((x, y), (x + lean * 0.25 + 2, y - h * 0.55), (tx, ty), t)
        s += f'<path d="M{px-8*scale:.0f} {py:.0f} q{8*scale:.0f} 4 {16*scale:.0f} 0" stroke="#2e2618" stroke-width="2" fill="none" opacity="0.5"/>'
    for ang in [-170, -150, -128, -105, -80, -55, -32, -12, 8, -190, -200]:
        a = math.radians(ang + rnd.uniform(-8, 8))
        L = rnd.uniform(150, 210) * scale
        p0 = (tx, ty)
        p1 = (tx + L * 0.55 * math.cos(a), ty + L * 0.55 * math.sin(a) - 25 * scale)
        p2 = (tx + L * math.cos(a) * 1.05, ty + L * 0.25 + abs(math.cos(a)) * L * 0.25)
        s += f'<path d="M{p0[0]:.0f} {p0[1]:.0f} Q{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}" stroke="{color}" stroke-width="{3.5*scale:.1f}" fill="none"/>'
        n = 22
        for i in range(2, n):
            t = i / n; px, py = qpt(p0, p1, p2, t)
            qx, qy = qpt(p0, p1, p2, min(1, t + 0.02))
            dx, dy = qx - px, qy - py; d = math.hypot(dx, dy) or 1
            nx, ny = -dy / d, dx / d
            ll = ((1 - t) * 0.6 + 0.3) * 34 * scale
            for side in (1, -1):
                ex = px + side * nx * ll + dx / d * ll * 0.5; ey = py + side * ny * ll + abs(ll) * 0.55
                s += f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{color}" stroke-width="{2.6*scale:.1f}" stroke-linecap="round"/>'
    return s


def qpt(p0, p1, p2, t):
    return ((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1])


def reeds(x0, x1, y, h, n, col="#5a6a3a", seed=9):
    rnd = random.Random(seed)
    s = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.5, 1.1); lean = rnd.uniform(-14, 14)
        s += f'<path d="M{x:.0f} {y} q{lean/2:.0f} {-hh/2:.0f} {lean:.0f} {-hh:.0f}" stroke="{col}" stroke-width="3" fill="none"/>'
        if rnd.random() < 0.3:
            s += f'<ellipse cx="{x+lean:.0f}" cy="{y-hh:.0f}" rx="6" ry="10" fill="{col}"/>'
    return s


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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


random.seed(26001)
HZ = 1240
top = glow_at(540, 760, 420, 300, '#ffb860', 0.6) + cloud(540, 700, 3.0, '#e8d8c0', 0.5) + '<path d="M140 980 A400 400 0 0 1 940 980" stroke="#d8705a" stroke-width="17" fill="none" opacity="0.42"/><path d="M156 980 A384 384 0 0 1 924 980" stroke="#e0a050" stroke-width="17" fill="none" opacity="0.42"/><path d="M172 980 A368 368 0 0 1 908 980" stroke="#e4d470" stroke-width="17" fill="none" opacity="0.42"/><path d="M188 980 A352 352 0 0 1 892 980" stroke="#7ab07a" stroke-width="17" fill="none" opacity="0.42"/><path d="M204 980 A336 336 0 0 1 876 980" stroke="#6a96c0" stroke-width="17" fill="none" opacity="0.42"/><path d="M220 980 A320 320 0 0 1 860 980" stroke="#8a74b0" stroke-width="17" fill="none" opacity="0.42"/>' + '<g fill="none" stroke="#c8b45a"><circle cx="300" cy="1010" r="170" stroke-width="22"/><ellipse cx="300" cy="1010" rx="61" ry="170" stroke-width="17"/><ellipse cx="300" cy="1010" rx="170" ry="61" stroke-width="17"/></g><circle cx="470" cy="1010" r="6.1" fill="#f6ecc0"/><circle cx="457" cy="1075" r="6.1" fill="#f6ecc0"/><circle cx="420" cy="1130" r="6.1" fill="#f6ecc0"/><circle cx="365" cy="1167" r="6.1" fill="#f6ecc0"/><circle cx="300" cy="1180" r="6.1" fill="#f6ecc0"/><circle cx="235" cy="1167" r="6.1" fill="#f6ecc0"/><circle cx="180" cy="1130" r="6.1" fill="#f6ecc0"/><circle cx="143" cy="1075" r="6.1" fill="#f6ecc0"/><circle cx="130" cy="1010" r="6.1" fill="#f6ecc0"/><circle cx="143" cy="945" r="6.1" fill="#f6ecc0"/><circle cx="180" cy="890" r="6.1" fill="#f6ecc0"/><circle cx="235" cy="853" r="6.1" fill="#f6ecc0"/><circle cx="300" cy="840" r="6.1" fill="#f6ecc0"/><circle cx="365" cy="853" r="6.1" fill="#f6ecc0"/><circle cx="420" cy="890" r="6.1" fill="#f6ecc0"/><circle cx="457" cy="945" r="6.1" fill="#f6ecc0"/><g fill="none" stroke="#c8b45a"><circle cx="800" cy="1080" r="130" stroke-width="17"/><ellipse cx="800" cy="1080" rx="47" ry="130" stroke-width="13"/><ellipse cx="800" cy="1080" rx="130" ry="47" stroke-width="13"/></g><circle cx="930" cy="1080" r="4.7" fill="#f6ecc0"/><circle cx="920" cy="1130" r="4.7" fill="#f6ecc0"/><circle cx="892" cy="1172" r="4.7" fill="#f6ecc0"/><circle cx="850" cy="1200" r="4.7" fill="#f6ecc0"/><circle cx="800" cy="1210" r="4.7" fill="#f6ecc0"/><circle cx="750" cy="1200" r="4.7" fill="#f6ecc0"/><circle cx="708" cy="1172" r="4.7" fill="#f6ecc0"/><circle cx="680" cy="1130" r="4.7" fill="#f6ecc0"/><circle cx="670" cy="1080" r="4.7" fill="#f6ecc0"/><circle cx="680" cy="1030" r="4.7" fill="#f6ecc0"/><circle cx="708" cy="988" r="4.7" fill="#f6ecc0"/><circle cx="750" cy="960" r="4.7" fill="#f6ecc0"/><circle cx="800" cy="950" r="4.7" fill="#f6ecc0"/><circle cx="850" cy="960" r="4.7" fill="#f6ecc0"/><circle cx="892" cy="988" r="4.7" fill="#f6ecc0"/><circle cx="920" cy="1030" r="4.7" fill="#f6ecc0"/>'
body = river(HZ+60, HZ+430, '#7a8c98', '#4e606e', 1) + reeds(-10, 260, HZ+560, 380, 22) + palm(960, HZ+420, 520, -40, 1.3)
svg = scene(1, [(0, '#585d69'), (0.45, '#878a8e'), (0.7, '#b7b5aa')], [(0, '#7c7665'), (1, '#49453a')], HZ, body, seed=26001, glow=None, top=top, far=('#6b6f75', 44), near=('#605f59', 24), ground_op=0.28)
(Path(__file__).parent / 'image.svg').write_text(svg)
