# Draws the Oseias 2 background (brief.md in this folder) as SVG.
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


def gems(x, y, n=14, spread=150, seed=4):
    r = random.Random(seed)
    return "".join(f'<path d="M{(px:=x+r.uniform(-spread,spread)):.0f} {(py:=y+r.uniform(-16,16)):.0f} l{(k:=r.uniform(9,16)):.0f} {-k*0.8:.0f} l{k:.0f} {k*0.8:.0f} l{-k:.0f} {k*1.1:.0f} Z" fill="{r.choice(["#a8444a","#3e7a68","#3e5a9a","#c89a3e","#7a4a86","#e8e0cc"])}"/>' for _ in range(n))


def path_road(x0, y0, x1, y1, w0, w1, col="#c8b48e"):
    return (f'<path d="M{x0-w0/2} {y0} C{x0-w0/2+80} {y0-(y0-y1)*0.4} {x1-w1/2-60} {y1+(y0-y1)*0.3} {x1-w1/2} {y1} '
            f'L{x1+w1/2} {y1} C{x1+w1/2-60} {y1+(y0-y1)*0.3} {x0+w0/2+80} {y0-(y0-y1)*0.4} {x0+w0/2} {y0} Z" fill="{col}"/>')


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


def thorn_bush(cx,cy,w,h,color):
    s=""
    for _ in range(26):
        x0=cx+random.uniform(-w*0.2,w*0.2); y0=cy
        a=math.radians(random.uniform(-160,-20)); L=random.uniform(h*0.4,h)
        x1=x0+math.cos(a)*L; y1=y0+math.sin(a)*L
        s+=f'<path d="M{x0:.0f} {y0:.0f} Q{(x0+x1)/2+random.uniform(-30,30):.0f} {(y0+y1)/2:.0f} {x1:.0f} {y1:.0f}" stroke="{color}" stroke-width="{random.uniform(2,4):.1f}" fill="none"/>'
        for k in range(1,6):
            t=k/6; px=x0+(x1-x0)*t; py=y0+(y1-y0)*t; sd=random.choice((1,-1))
            s+=f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px+sd*12:.0f}" y2="{py-10:.0f}" stroke="{color}" stroke-width="1.8"/>'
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


random.seed(28002)
HZ = 1240
top = ''
body = peak(200, HZ+70, 560, 260, '#a09a80', 2) + peak(900, HZ+70, 560, 300, '#a89e84', 3) + path_road(540, HZ+70, 540, H, 40, 260) + vine(170, HZ+420, 2.2, '#5a7a3e', '#6a3e5a') + thorn_bush(930, HZ+430, 340, 230, '#6a5a40') + sheaf(300, HZ+590, 1.4) + gems(800, HZ+600, 14, 110, 2)
svg = scene(2, [(0, '#98b7b9'), (0.45, '#d0dac7'), (0.7, '#efe7cb')], [(0, '#98a672'), (1, '#5a6745')], HZ, body, seed=28002, glow=(540, HZ - 200, 560, '#fcf7dd'), top=top, far=('#99aa94', 44), near=('#879775', 24), ground_op=0.18)
(Path(__file__).parent / 'image.svg').write_text(svg)
