# Draws the Ester 7 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920
NIGHT = [(0, "#121a2e"), (0.5, "#24304a"), (0.72, "#3a4864")]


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


def prop_lamp(x, y):
    return (f'<circle cx="{x}" cy="{y-60}" r="160" fill="#ffc870" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            f'<path d="M{x-50} {y} C{x-50} {y-30} {x+50} {y-30} {x+56} {y-10} L{x+76} {y-16} L{x+66} {y+6} C{x+34} {y+22} {x-34} {y+22} {x-50} {y} Z" fill="#8a5a32"/>'
            f'<path d="M{x+72} {y-18} C{x+66} {y-48} {x+82} {y-64} {x+76} {y-86} C{x+96} {y-64} {x+90} {y-38} {x+72} {y-18} Z" fill="#ffd27a"/>')


def interior(wall, floor, hz, line, tile=True):
    """Stone room: plain wall above, floor below."""
    o = f'<rect x="-10" y="-10" width="1100" height="{hz+10}" fill="{wall}"/>'
    o += f'<linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.22"/><stop offset="0.5" stop-color="#000" stop-opacity="0"/></linearGradient><rect x="-10" y="-10" width="1100" height="{hz+10}" fill="url(#wl)"/>'
    o += f'<rect x="-10" y="{hz}" width="1100" height="{H-hz+20}" fill="{floor}"/><rect x="-10" y="{hz-26}" width="1100" height="26" fill="{line}" opacity="0.5"/>'
    if tile:
        o += "".join(f'<path d="M540 {hz-300} L{k*180-540} {H+20}" stroke="{line}" stroke-width="3" opacity="0.25"/>' for k in range(13)).replace(f'M540 {hz-300}', f'M540 {hz-300}')
        o = o.replace('<path d="M540', '<path clip-path="url(#flr)" d="M540') + f'<clipPath id="flr"><rect x="0" y="{hz}" width="1080" height="{H-hz}"/></clipPath>'
        o += "".join(f'<path d="M0 {hz+d} H1080" stroke="{line}" stroke-width="3" opacity="0.25"/>' for d in (40, 100, 190, 320, 500))
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def soft_lamp(x, y):
    """Oil lamp with an edgeless glow."""
    import re
    return glow_at(x, y - 10, 260, 220, "#ffe0a0", 0.7) + re.sub(r'<(?:ellipse|circle)[^>]*(?:filter|screen)[^>]*/>', '', prop_lamp(x, y))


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


random.seed(747)
HZ = 1290
arch = f"M400 {HZ+10} V{HZ-310} C400 {HZ-450} 680 {HZ-450} 680 {HZ-310} V{HZ+10} Z"
body = interior("#8a6460", "#6e4e48", HZ, "#40282a") + f'<path d="{arch}" fill="#232c48"/>' + "".join(f'<circle cx="{random.uniform(420,660):.0f}" cy="{random.uniform(HZ-360,HZ-200):.0f}" r="2.4" fill="#fff4d4" opacity="0.8"/>' for _ in range(16)) + cypress(470, HZ+6, 230, 46, "#1c2c30", "#2c4044") + cypress(610, HZ+6, 200, 42, "#1c2c30", "#2c4044") + f'<path d="{arch}" fill="none" stroke="#a88450" stroke-width="22"/>'
body += hangings(0, ("#7a3a4a", "#5a4a72"), 4, 130) + couch(830, HZ+330, 1.2, "#b88c40", "#4a6a80") + glow_at(300, HZ+280, 440, 320, "#ffc070", 0.4)
body += f'<rect x="70" y="{HZ+390}" width="700" height="44" fill="#8a5c38"/><path d="M130 {HZ+434} V{HZ+620} M710 {HZ+434} V{HZ+620}" stroke="#6a4428" stroke-width="36"/>' + soft_lamp(180, HZ+380) + goblet(330, HZ+390, 1.0) + f'<g transform="rotate(84 520 {HZ+376})">' + goblet(520, HZ+420, 0.95) + f'</g><path d="M560 {HZ+388} C600 {HZ+380} 660 {HZ+384} 690 {HZ+392} L690 {HZ+434} C686 {HZ+470} 676 {HZ+470} 672 {HZ+436} L560 {HZ+394} Z" fill="#6a1e30"/><ellipse cx="680" cy="{HZ+600}" rx="70" ry="14" fill="#5a1a2a" opacity="0.8"/>'
svg = scene(7, NIGHT, [(0, "#6e4e48"), (1, "#40282a")], HZ, body, seed=747, far=None, near=None)
(Path(__file__).parent / 'image.svg').write_text(svg)
