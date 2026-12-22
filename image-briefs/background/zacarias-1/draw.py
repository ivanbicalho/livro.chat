# Draws the Zacarias 1 background (brief.md in this folder) as SVG.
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


def horse(x, y, s=1.0, col="#6a4a34", mane="#33241a", cloth=None):
    """Standing horse, facing right."""
    o = (f'<path d="M{x-90*s} {y-150*s} C{x-40*s} {y-168*s} {x+30*s} {y-160*s} {x+62*s} {y-168*s} L{x+96*s} {y-250*s} C{x+108*s} {y-272*s} {x+128*s} {y-268*s} {x+140*s} {y-252*s} L{x+178*s} {y-212*s} L{x+164*s} {y-192*s} L{x+128*s} {y-212*s} C{x+118*s} {y-180*s} {x+104*s} {y-140*s} {x+92*s} {y-104*s} '
         f'L{x+90*s} {y} H{x+72*s} L{x+62*s} {y-86*s} C{x+20*s} {y-74*s} {x-30*s} {y-74*s} {x-58*s} {y-84*s} L{x-66*s} {y} H{x-84*s} L{x-92*s} {y-90*s} C{x-108*s} {y-112*s} {x-106*s} {y-142*s} {x-90*s} {y-150*s} Z" fill="{col}"/>')
    o += f'<path d="M{x+66*s} {y-172*s} L{x+98*s} {y-256*s} L{x+112*s} {y-268*s}" stroke="{mane}" stroke-width="{15*s}" fill="none"/><path d="M{x-94*s} {y-146*s} C{x-128*s} {y-120*s} {x-122*s} {y-70*s} {x-130*s} {y-46*s}" stroke="{mane}" stroke-width="{14*s}" fill="none"/>'
    if cloth:
        o += f'<path d="M{x-44*s} {y-164*s} H{x+34*s} L{x+40*s} {y-94*s} H{x-50*s} Z" fill="{cloth}"/><path d="M{x-49*s} {y-104*s} H{x+39*s}" stroke="#d4a848" stroke-width="{9*s}"/>'
    return o


def moon(x, y, r, col="#f4f0e0"):
    return (f'<circle cx="{x}" cy="{y}" r="{r*3}" fill="{col}" opacity="0.12" filter="url(#b20)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><circle cx="{x+r*0.3}" cy="{y-r*0.2}" r="{r*0.18}" fill="#000" opacity="0.06"/>')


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


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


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


def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


random.seed(38001)
HZ = 1270
def myrtle(x, y, r, seed):
    """Myrtle bush with small white flowers."""
    rnd = random.Random(seed)
    o = f'<g filter="url(#leaf)">' + "".join(f'<circle cx="{x+rnd.uniform(-r, r):.0f}" cy="{y-rnd.uniform(0.1, 1.1)*r:.0f}" r="{rnd.uniform(0.25, 0.42)*r:.0f}" fill="{rnd.choice(("#2f4c44", "#38574c", "#284038"))}"/>' for _ in range(26)) + '</g>'
    return o + "".join(f'<circle cx="{x+rnd.uniform(-1.1, 1.1)*r:.0f}" cy="{y-rnd.uniform(0, 1.3)*r:.0f}" r="5" fill="#e8ecdc" opacity="0.8"/>' for _ in range(24))
body = f'<path d="M-40 {HZ-120} C120 {HZ-90} 260 {HZ+40} 420 {HZ+120} H660 C820 {HZ+30} 960 {HZ-100} 1120 {HZ-140} V{HZ+240} H-40 Z" fill="#33465e"/>' + ridge(HZ + 130, 14, '#2c4048', 61)
body += horse(330, HZ + 250, 0.62, '#8a4638', '#4a2420') + horse(560, HZ + 230, 0.55, '#6a4c38', '#33241a') + horse(760, HZ + 262, 0.62, '#cfd0cc', '#9a9c9c')
body += myrtle(70, HZ + 420, 170, 3) + myrtle(1010, HZ + 440, 180, 5) + myrtle(230, HZ + 330, 80, 8) + myrtle(890, HZ + 320, 80, 9)
body += rock(540, HZ + 620, 560, 100, '#56626c') + "".join(f'<path d="M{x-24} {HZ+534} C{x-22} {HZ+480} {x-4*g} {HZ+440} {x+34*g} {HZ+420} C{x+20*g} {HZ+460} {x+26} {HZ+500} {x+24} {HZ+534} Z" fill="#c4b494"/>' for x, g in ((410, -1), (495, -1), (585, 1), (670, 1)))
svg = scene(1, [(0, '#1c2848'), (0.42, '#3c4f78'), (0.68, '#8496ae')], [(0, '#2c4048'), (1, '#1c2a30')], HZ, body, seed=91, glow=(540, HZ + 20, 520, '#b8c8d4'), top=stars(80, 30, 760, 4) + moon(850, 210, 46), far=None, near=None, ground_op=0.12)
(Path(__file__).parent / 'image.svg').write_text(svg)
