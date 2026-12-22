# Draws the Jeremias 31 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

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


def flowers(x0, x1, y0, y1, n, cols=("#b8483e", "#d87a5a", "#e8d8c0"), seed=6, s=1.0):
    """Field anemones scattered in the grass."""
    rnd = random.Random(seed); o = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); c = rnd.choice(cols); k = s * (0.6 + 0.8 * (y - y0) / max(1, y1 - y0))
        o += f'<path d="M{x:.0f} {y:.0f} v{26*k:.0f}" stroke="#5a7044" stroke-width="{3*k:.1f}"/>' + "".join(f'<circle cx="{x+7*k*math.cos(a):.0f}" cy="{y+7*k*math.sin(a):.0f}" r="{6*k:.1f}" fill="{c}"/>' for a in (0, 1.26, 2.5, 3.77, 5)) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{4*k:.1f}" fill="#2a1e1c"/>'
    return o


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def sheaf(x, y, s=1.0, col="#d8b464"):
    """Bound sheaf standing on its stalks, ears spread on top."""
    rnd = random.Random(int(x) + int(y)); o = f'<ellipse cx="{x}" cy="{y}" rx="{52*s}" ry="{9*s}" fill="#000" opacity="0.14"/>'
    for i in range(23):
        k = (i - 11) / 11; c = shade_hex(col, rnd.uniform(0.78, 1.12)); tx = x + k * 64 * s; ty = y - (176 - 34 * k * k) * s
        o += f'<path d="M{x+k*42*s:.0f} {y-abs(k)*4*s:.0f} Q{x+k*8*s:.0f} {y-84*s:.0f} {tx:.0f} {ty:.0f}" stroke="{c}" stroke-width="{5*s:.1f}" fill="none"/><ellipse cx="{tx+k*5*s:.0f}" cy="{ty-10*s:.0f}" rx="{6.5*s:.1f}" ry="{20*s:.1f}" fill="{c}" transform="rotate({k*28:.0f} {tx:.0f} {ty:.0f})"/>'
    return o + f'<path d="M{x-25*s} {y-80*s} Q{x} {y-70*s} {x+25*s} {y-80*s}" stroke="#8a6a2a" stroke-width="{11*s:.1f}" fill="none" stroke-linecap="round"/>'


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def stream(x0, x1, y, col="#8ab0bc"):
    return (f'<path d="M{x0} {y} C{(x0+x1)/2} {y-30} {(x0+x1)/2} {y+30} {x1} {y} L{x1} {y+50} C{(x0+x1)/2} {y+80} {(x0+x1)/2} {y+20} {x0} {y+50} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x0+i*60} {y+25} q20 -6 40 0" stroke="#e8f2f4" stroke-width="2" fill="none" opacity="0.5"/>' for i in range(int((x1-x0)/60))))


def tambourine(x, y, s=1.0, col="#b87a44"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{64*s}" fill="{col}"/><ellipse cx="{x}" cy="{y}" rx="{57*s}" ry="{51*s}" fill="#ecdcb8"/>'
            + "".join(f'<circle cx="{x+64*s*math.cos(a):.0f}" cy="{y+58*s*math.sin(a):.0f}" r="{8*s}" fill="#d8b45a"/>' for a in (0.3, 1.3, 2.4, 3.5, 4.5, 5.5)))


def vine(x, y, s, leaf="#3e5a2e", grape="#5a3a5a", trunk="#4a3a2a", seed=6, arms=3):
    rnd = random.Random(seed)
    o = f'<path d="M{x} {y} C{x-10*s} {y-60*s} {x+14*s} {y-120*s} {x} {y-170*s}" stroke="{trunk}" stroke-width="{10*s:.1f}" fill="none" stroke-linecap="round"/>'
    for k in range(arms):
        a = -1 if k % 2 else 1
        yy = y - 170 * s + k * 20 * s
        ex = x + a * rnd.uniform(110, 170) * s; ey = yy - rnd.uniform(30, 70) * s
        o += f'<path d="M{x} {yy:.0f} Q{(x+ex)/2:.0f} {ey-40*s:.0f} {ex:.0f} {ey:.0f}" stroke="{trunk}" stroke-width="{5*s:.1f}" fill="none"/>'
        for t in (0.3, 0.55, 0.8, 1.0):
            px = x + (ex - x) * t; py = yy + (ey - yy) * t - 30 * s * math.sin(t * math.pi)
            o += f'<g filter="url(#leaf)"><circle cx="{px:.0f}" cy="{py:.0f}" r="{22*s:.0f}" fill="{leaf}"/><circle cx="{px+14*s:.0f}" cy="{py-8*s:.0f}" r="{16*s:.0f}" fill="{shade_hex(leaf,1.15)}"/></g>'
            if t in (0.55, 1.0):
                for gi in range(7):
                    o += f'<circle cx="{px + (gi%3-1)*7*s:.0f}" cy="{py + 18*s + (gi//3)*9*s:.0f}" r="{5*s:.1f}" fill="{grape}"/>'
    return o


random.seed(24031)
HZ = 1240
top = ''
body = hills(HZ+50, ['#b8b070','#a89c60'], 31, 110) + vine(150, HZ+390, 2.2) + vine(950, HZ+370, 2.0, seed=31) + stream(0, W, HZ+430) + tambourine(330, HZ+580, 2.0) + sheaf(780, HZ+610, 1.4) + flowers(450, 720, HZ+520, HZ+650, 22, s=1.5)
svg = scene(31, [(0, '#c69f6e'), (0.45, '#efcc91'), (0.7, '#fde8be')], [(0, '#c2965e'), (1, '#7e5936')], HZ, body, seed=24031, glow=(260, HZ - 200, 560, '#fff3d4'), top=top, far=('#c59f77', 44), near=('#b18b5f', 24), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
