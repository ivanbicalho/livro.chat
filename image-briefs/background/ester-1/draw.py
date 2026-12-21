# Draws the Ester 1 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920


def cypress(x,y,h,w,col,hi):
    # tall narrow flame-shaped tree, edge broken by small bumps
    pts=[]
    n=28
    for i in range(n+1):
        t=i/n; yy=y-h*t
        ww=w*math.sin(math.pi*min(1,t*1.05+0.02))**0.7*(1-t*0.35)
        pts.append((x-ww*random.uniform(0.85,1.05),yy))
    right=[]
    for i in range(n,-1,-1):
        t=i/n; yy=y-h*t
        ww=w*math.sin(math.pi*min(1,t*1.05+0.02))**0.7*(1-t*0.35)
        right.append((x+ww*random.uniform(0.85,1.05),yy))
    d="M"+" L".join(f"{a:.0f} {b:.0f}" for a,b in pts+right)+" Z"
    return f'<path d="{d}" fill="{col}"/><path d="{d}" fill="{hi}" filter="url(#foliage)" opacity="0.5"/>'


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


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def persian_column(x, hz, w=80, col="#cfc4ae", bull=True):
    """Fluted column of an Achaemenid audience hall, with a double-animal capital."""
    o = f'<rect x="{x-w/2}" y="0" width="{w}" height="{hz+110}" fill="{col}"/>' + "".join(f'<path d="M{x-w/2+w*k/7:.0f} 0 V{hz+100}" stroke="#000" stroke-width="4" opacity="0.1"/>' for k in range(1, 7))
    o += f'<path d="M{x-w*0.5} {hz+80} C{x-w*0.9} {hz+100} {x-w*0.95} {hz+130} {x-w*0.95} {hz+150} H{x+w*0.95} C{x+w*0.95} {hz+130} {x+w*0.9} {hz+100} {x+w*0.5} {hz+80} Z" fill="{shade_hex(col, 0.86)}"/>'
    if bull:
        c = shade_hex(col, 0.84)
        for g in (-1, 1):
            o += f'<path d="M{x} 210 H{x+g*w*0.8} C{x+g*w*1.5} 206 {x+g*w*1.6} 160 {x+g*w*1.3} 130 L{x+g*w*1.75} 116 L{x+g*w*1.7} 84 L{x+g*w*1.2} 70 L{x+g*w*1.05} 30 L{x+g*w*0.95} 76 L{x+g*w*0.7} 130 H{x} Z" fill="{c}"/>'
        o += f'<rect x="{x-w*0.62}" y="210" width="{w*1.24}" height="34" fill="{shade_hex(col, 0.78)}"/>'
    return o


def drape(x0, x1, y, sag, col):
    """Hanging cloth between two points (palace hangings)."""
    return f'<path d="M{x0} {y} C{x0+(x1-x0)*0.3} {y+sag} {x0+(x1-x0)*0.7} {y+sag} {x1} {y} V{y-60} H{x0} Z" fill="{col}"/>' + "".join(f'<path d="M{x0+(x1-x0)*k/8:.0f} {y-60} V{y+sag*0.7*(1-((k-4)/4)**2):.0f}" stroke="#000" stroke-width="4" opacity="0.1"/>' for k in range(1, 8))


def hangings(y=0, cols=("#e8e4d8", "#6c92b4", "#e8e4d8", "#7e5a86"), n=4, sag=190):
    """White, blue and purple cloths looped along the top of a court."""
    w = 1120 / n
    return "".join(drape(-20 + i * w, -20 + (i + 1) * w, y + 60, sag, cols[i % len(cols)]) for i in range(n)) + "".join(f'<circle cx="{-20+i*w:.0f}" cy="{y+56}" r="17" fill="none" stroke="#c8ccd0" stroke-width="8"/>' for i in range(n + 1))


def goblet(x, y, s=1.0, col="#c89c44", wine="#6a2436"):
    return (f'<path d="M{x-40*s} {y-108*s} H{x+40*s} C{x+38*s} {y-48*s} {x+20*s} {y-36*s} {x+6*s} {y-34*s} V{y-12*s} H{x+28*s} V{y} H{x-28*s} V{y-12*s} H{x-6*s} V{y-34*s} C{x-20*s} {y-36*s} {x-38*s} {y-48*s} {x-40*s} {y-108*s} Z" fill="{col}"/>'
            f'<ellipse cx="{x}" cy="{y-107*s}" rx="{40*s}" ry="{9*s}" fill="{wine}"/>')


def couch(x, y, s=1.0, col="#c89c44", cloth="#7e3a5a"):
    """Banquet couch."""
    return (f'<path d="M{x-190*s} {y} V{y-130*s} C{x-190*s} {y-180*s} {x-140*s} {y-180*s} {x-136*s} {y-130*s} V{y-90*s} H{x+190*s} V{y} H{x+168*s} V{y-34*s} H{x-168*s} V{y} Z" fill="{col}"/>'
            f'<rect x="{x-140*s}" y="{y-116*s}" width="{328*s}" height="{44*s}" rx="{18*s}" fill="{cloth}"/><ellipse cx="{x-104*s}" cy="{y-128*s}" rx="{44*s}" ry="{24*s}" fill="{shade_hex(cloth, 1.35)}"/>')


random.seed(741)
HZ = 1270
body = "".join(cypress(x, HZ+60, h, 60, "#5a7258", "#7a9070") for x, h in ((300, 330), (430, 280), (650, 280), (780, 330))) + persian_column(70, HZ, 90, "#e2dccc", bull=False) + persian_column(1010, HZ, 90, "#e2dccc", bull=False) + hangings(0)
body += "".join(f'<path d="M{x-60} {HZ+y} L{x} {HZ+y-26} L{x+60} {HZ+y} L{x} {HZ+y+26} Z" fill="{c}" opacity="0.5"/>' for y in (200, 300, 420, 550) for x, c in zip(range(0, 1100, 180), ("#8a5a64", "#e8e2d2", "#5a7a80", "#e8e2d2", "#8a5a64", "#e8e2d2", "#5a7a80")))
body += couch(240, HZ+370, 1.05) + couch(850, HZ+370, 1.05, "#c8ccd0", "#4e7296") + goblet(500, HZ+560, 1.0) + goblet(620, HZ+590, 1.15, "#d0a84e") + goblet(740, HZ+550, 0.9, "#b8904a") + jar(360, HZ+560, 1.3, "#c89c44")
svg = scene(1, [(0, "#9cb8c8"), (0.45, "#e0e0d0"), (0.7, "#f8e6bc")], [(0, "#cbb99a"), (1, "#a08c72")], HZ, body, glow=(540, HZ-200, 640, "#fff0c4"), seed=741, far=("#94a48c", 30), near=None, ground_op=0.1)
(Path(__file__).parent / 'image.svg').write_text(svg)
