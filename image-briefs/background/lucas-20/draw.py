# Draws the Lucas 20 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def city_wall(x0, x1, y, h, col="#c0ae8a"):
    """Finished wall with battlements."""
    return wall_path(x0, x1, y, h, col, seed=4) + "".join(f'<rect x="{x}" y="{y-h-22}" width="30" height="23" fill="{col}"/>' for x in range(int(x0), int(x1) - 20, 54))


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


def new_temple(x, y, s=1.0, col="#d8ccb0", dark="#7a6848", done=1.0):
    """The plainer second Temple: a broad stone front with timber courses; done<1 leaves the top unbuilt."""
    h = 300 * s * done
    o = f'<rect x="{x-200*s}" y="{y-h*0.55}" width="{400*s}" height="{h*0.55}" fill="{shade_hex(col, 0.85)}"/><rect x="{x-130*s}" y="{y-h}" width="{260*s}" height="{h}" fill="{col}"/>'
    n = int(h / (30 * s))
    o += "".join(f'<path d="M{x-130*s} {y-k*30*s} H{x+130*s}" stroke="{"#8a6036" if k % 4 == 0 else dark}" stroke-width="{7*s if k % 4 == 0 else 2}" opacity="{0.8 if k % 4 == 0 else 0.35}"/>' for k in range(1, n + 1))
    if done >= 1:
        o += f'<rect x="{x-142*s}" y="{y-h-16*s}" width="{284*s}" height="{20*s}" fill="{shade_hex(col, 0.8)}"/>'
    else:
        o += "".join(f'<rect x="{x+dx*s}" y="{y-h-26*s}" width="{44*s}" height="{27*s}" fill="{shade_hex(col, f)}"/>' for dx, f in ((-130, 0.95), (-84, 1.03), (40, 0.98)))
    o += f'<rect x="{x-46*s}" y="{y-150*s*min(1, done*1.4)}" width="{92*s}" height="{150*s*min(1, done*1.4)}" fill="{shade_hex(dark, 0.6)}"/>'
    return o + "".join(f'<rect x="{x-(210+k*24)*s}" y="{y+k*13*s}" width="{(420+k*48)*s}" height="{14*s}" fill="{shade_hex(col, 0.92-k*0.06)}"/>' for k in range(3))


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


def stones(cx, cy, w, h, n, colors, seed):
    """A low heap of rough stones (altar, well rim)."""
    rnd = random.Random(seed)
    s = ""
    rows = max(1, int(h / 18))
    for r in range(rows):
        yy = cy - r * h / rows
        ww = w * (1 - r * 0.12)
        k = max(2, int(n / rows))
        for i in range(k):
            xx = cx - ww / 2 + (i + 0.5) * ww / k + rnd.uniform(-4, 4)
            rx = ww / k * 0.55; ry = h / rows * 0.6
            s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rnd.choice(colors)}"/>'
    return s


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


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


random.seed(3772)
HZ = 1270
top = ""
body = ""

body += city_wall(-20, 1100, HZ+140, 170, "#d0bc94") + new_temple(340, HZ-30, 0.55, "#efe2c4", "#a48e66") + ridge(HZ+140, 6, "#cab48a", 61) + vine(940, HZ+430, 2.0, "#76884a", "#6a4a72", "#5e4a36", 6) + f'<path d="M330 {HZ+440} L700 {HZ+440} L760 {HZ+400} L400 {HZ+400} Z" fill="#e8dabc"/><rect x="330" y="{HZ+440}" width="370" height="170" fill="#d4c29c"/><path d="M700 {HZ+440} L760 {HZ+400} V{HZ+565} L700 {HZ+610} Z" fill="#b49e78"/><ellipse cx="540" cy="{HZ+420}" rx="30" ry="12" fill="#c8ccd0" stroke="#84888c" stroke-width="3"/>' + stones(180, HZ+590, 180, 40, 7, ["#b4a486","#a49476","#c4b496"], 5)
svg = scene(20, [(0, '#a8a4a8'), (0.4, '#dcc4a4'), (0.68, '#f8d898')], [(0, '#cab48a'), (1, '#98805a')], HZ, body, seed=781, glow=(760, HZ -80, 620, '#fff0c4'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
