# Draws the Ezequiel 15 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def cedar(x, y, h, w, col="#3e5440", trunk="#4e3c2c", seed=1):
    """Cedar of Lebanon: flat, layered branches."""
    rnd = random.Random(seed)
    s = f'<path d="M{x-w*0.05} {y} L{x-w*0.02} {y-h} L{x+w*0.02} {y-h} L{x+w*0.05} {y} Z" fill="{trunk}"/>'
    g = ""
    for i in range(8):
        t = i / 7
        yy = y - h * (0.32 + 0.66 * t); ww = w * (0.5 - 0.36 * t) * rnd.uniform(0.85, 1.1); dx = rnd.uniform(-0.06, 0.06) * w
        g += f'<ellipse cx="{x+dx:.0f}" cy="{yy:.0f}" rx="{ww:.0f}" ry="{h*0.042:.0f}" fill="{shade_hex(col, rnd.uniform(0.85, 1.2))}"/>'
    return s + f'<g filter="url(#leaf)">{g}</g>'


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


def flames(x, y, s=1.0, seed=3):
    rnd = random.Random(seed)
    o = ""
    for dx, c in ((-50, "#e07a30"), (46, "#e07a30"), (-20, "#f4a444"), (20, "#f0943a"), (0, "#ffe09a")):
        h = (120 + rnd.uniform(0, 70)) * s
        o += f'<path d="M{x+dx*s} {y} C{x+dx*s-34*s} {y-h*0.35:.0f} {x+dx*s-6*s} {y-h*0.6:.0f} {x+dx*s+4*s} {y-h:.0f} C{x+dx*s+30*s} {y-h*0.6:.0f} {x+dx*s+32*s} {y-h*0.3:.0f} {x+dx*s} {y} Z" fill="{c}" opacity="0.85"/>'
    return f'<g filter="url(#b3)">{o}</g>'


def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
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


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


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


random.seed(26015)
HZ = 1240
top = ''
body = cedar(80, HZ+180, 420, 260, '#3a3a34') + vine(260, HZ+470, 2.3, '#6a5a3a', '#4a2e34') + logs(760, HZ+530, 1.7, '#4e382c') + flames(760, HZ+510, 1.9) + smoke(760, HZ+320, 520, 40)
svg = scene(15, [(0, '#3d2f32'), (0.45, '#7f5c4e'), (0.7, '#c79d63')], [(0, '#5b4c3c'), (1, '#2d251f')], HZ, body, seed=26015, glow=(260, HZ - 200, 560, '#f4bd7b'), top=top, far=('#584242', 44), near=('#463537', 24), ground_op=0.3)
(Path(__file__).parent / 'image.svg').write_text(svg)
