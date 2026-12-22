# Draws the Eclesiastes 7 background (brief.md in this folder) as SVG.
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


def flames(x, y, s=1.0, seed=3):
    rnd = random.Random(seed)
    o = ""
    for dx, c in ((-50, "#e07a30"), (46, "#e07a30"), (-20, "#f4a444"), (20, "#f0943a"), (0, "#ffe09a")):
        h = (120 + rnd.uniform(0, 70)) * s
        o += f'<path d="M{x+dx*s} {y} C{x+dx*s-34*s} {y-h*0.35:.0f} {x+dx*s-6*s} {y-h*0.6:.0f} {x+dx*s+4*s} {y-h:.0f} C{x+dx*s+30*s} {y-h*0.6:.0f} {x+dx*s+32*s} {y-h*0.3:.0f} {x+dx*s} {y} Z" fill="{c}" opacity="0.85"/>'
    return f'<g filter="url(#b3)">{o}</g>'


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def net(x, y, w, h, col="#8a7a5a", fish="#b8c0c4"):
    o = f'<path d="M{x} {y} C{x+w*0.3} {y+h} {x+w*0.7} {y+h} {x+w} {y}" fill="#3a3a3a" opacity="0.3"/>'
    for i in range(0, int(w), 18):
        o += f'<path d="M{x+i} {y} L{x+i+w*0.08} {y+h*0.9}" stroke="{col}" stroke-width="2" opacity="0.7"/>'
    for i in range(14):
        o += f'<ellipse cx="{x+w*0.15+i*w*0.05}" cy="{y+h*0.45+(i%3)*10}" rx="16" ry="5" fill="{fish}" transform="rotate({(i*37)%40-20} {x+w*0.15+i*w*0.05} {y+h*0.45})"/>'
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


def willow(x, y, h, w, col="#7c8c5a", trunk="#5a4a38", seed=5):
    """Euphrates poplar / willow with hanging branches."""
    rnd = random.Random(seed)
    s = f'<path d="M{x-h*0.04} {y} C{x-h*0.02} {y-h*0.3} {x-h*0.05} {y-h*0.5} {x} {y-h*0.72} L{x+h*0.03} {y-h*0.72} C{x+h*0.02} {y-h*0.4} {x+h*0.04} {y-h*0.2} {x+h*0.06} {y} Z" fill="{trunk}"/>'
    s += f'<ellipse cx="{x}" cy="{y-h*0.78}" rx="{w*0.42}" ry="{h*0.2}" fill="{col}" filter="url(#leaf)"/>'
    for _ in range(70):
        px = x + rnd.uniform(-w * 0.46, w * 0.46); k = (px - x) / (w * 0.5); py = y - h * (0.94 - 0.2 * k * k); ln = h * rnd.uniform(0.3, 0.62)
        s += f'<path d="M{px:.0f} {py:.0f} q{k*30:.0f} {ln*0.3:.0f} {k*36+rnd.uniform(-8,8):.0f} {ln:.0f}" stroke="{shade_hex(col, rnd.uniform(0.75, 1.25))}" stroke-width="5" fill="none" opacity="0.8"/>'
    return s


random.seed(4007)
HZ = 1240
top = ''
body = house(230, HZ+200, 400, 320, "#a89c88", "#3e362e") + willow(880, HZ+260, 480, 400) + flames(430, HZ+560, 0.9) + flames(540, HZ+570, 1.2) + flames(650, HZ+560, 0.9) + glow_at(540, HZ+490, 330, 200, "#ff9a4a", 0.4) + thorn_bush(540, HZ+580, 460, 130, "#4a3a28") + f'<path d="M400 {HZ+270} C370 {HZ+380} 450 {HZ+440} 540 {HZ+440} C630 {HZ+440} 710 {HZ+380} 680 {HZ+270} Z" fill="#4a3c34"/><ellipse cx="540" cy="{HZ+270}" rx="140" ry="28" fill="#2c2420"/><path d="M400 {HZ+280} q-46 20 -20 60 M680 {HZ+280} q46 20 20 60" stroke="#4a3c34" stroke-width="14" fill="none"/>' + smoke(540, HZ+240, 380, 14) + jar(170, HZ+570, 1.3, "#d8ceb4") + net(860, HZ+530, 190, 110)
svg = scene(7, [(0, '#7a848c'), (0.45, '#aab0ae'), (0.7, '#ccc8b8')], [(0, '#8a8474'), (1, '#5a5648')], HZ, body, seed=4007, glow=(int(500), HZ + (-240), 460, '#e8e4d0'), top=top, far=('#8c9090', 44), near=('#848274', 22), ground_op=0.22)
(Path(__file__).parent / 'image.svg').write_text(svg)
