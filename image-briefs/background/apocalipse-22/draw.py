# Draws the Apocalipse 22 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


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


def hills(HZ, cols, seed=1, step=70, amp=40):
    """Overlapping hill lines, lighter in the distance."""
    return "".join(ridge(HZ + i * step, amp, c, seed * 5 + i, freq=(0.003 + i * 0.0007, 0.009)) for i, c in enumerate(cols))


def life_tree(x, y, h, r, seed=3):
    """Broad fruit tree with twelve golden fruits."""
    q = random.Random(seed)
    o = f'<path d="M{x-24} {y} C{x-14} {y-h*0.5:.0f} {x-46} {y-h*0.7:.0f} {x-70} {y-h*0.95:.0f} L{x-40} {y-h*0.95:.0f} L{x-4} {y-h*0.66:.0f} L{x+40} {y-h:.0f} L{x+66} {y-h*0.95:.0f} C{x+34} {y-h*0.7:.0f} {x+12} {y-h*0.45:.0f} {x+28} {y} Z" fill="#6a5238"/>'
    cy = y - h - r * 0.35
    for c, k, n, rr in (("#5c7c50", 1.0, 26, 0.36), ("#749864", 0.8, 22, 0.28), ("#94b47c", 0.6, 16, 0.2)):
        o += "".join(f'<circle cx="{x+r*k*d*math.cos(a)*1.15-r*(1-k)*0.3:.0f}" cy="{cy+r*k*d*math.sin(a)*0.72-r*(1-k)*0.4:.0f}" r="{r*rr:.0f}" fill="{c}"/>' for a, d in ((q.uniform(0, 6.28), q.uniform(0.2, 0.85)) for _ in range(n)))
    return o + "".join(f'<circle cx="{x+r*0.8*math.cos(i*0.52)*(0.5+0.5*(i%2)):.0f}" cy="{cy+r*0.5*math.sin(i*0.52)*(0.6+0.4*(i%2)):.0f}" r="13" fill="#e0a84c"/><circle cx="{x+r*0.8*math.cos(i*0.52)*(0.5+0.5*(i%2))-4:.0f}" cy="{cy+r*0.5*math.sin(i*0.52)*(0.6+0.4*(i%2))-4:.0f}" r="4" fill="#fbe2a4"/>' for i in range(12))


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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def star8(x, y, r, col="#fff4cc", op=0.95):
    """Eight-pointed star with a halo."""
    p = " ".join(f"{x+(r if k%4==0 else r*0.5 if k%2==0 else r*0.2)*math.cos(k*math.pi/8):.1f},{y+(r if k%4==0 else r*0.5 if k%2==0 else r*0.2)*math.sin(k*math.pi/8):.1f}" for k in range(16))
    return glow_at(x, y, r * 2.6, r * 2.6, col, 0.6) + f'<polygon points="{p}" fill="{col}" opacity="{op}"/>'


random.seed(63122)
HZ = 1250
top = star8(540, 400, 44, "#fffbe4")
body = (hills(HZ+10, ("#c0d0b8", "#acc498"), 52) + glow_at(560, HZ+70, 420, 300, "#fffbe0", 0.95) + ridge(HZ+130, 10, "#9cb87c", 130) + f'<path d="M530 {HZ+110} C480 {HZ+240} 420 {HZ+300} 400 {HZ+420} C380 {HZ+540} 300 {HZ+600} 220 {H+20} H880 C800 {HZ+600} 720 {HZ+540} 700 {HZ+420} C680 {HZ+300} 640 {HZ+240} 590 {HZ+110} Z" fill="#a4d4e0"/><path d="M545 {HZ+130} C510 {HZ+260} 480 {HZ+340} 470 {HZ+440} C460 {HZ+540} 420 {HZ+600} 380 {H+20} M580 {HZ+150} C600 {HZ+280} 620 {HZ+360} 630 {HZ+450} C640 {HZ+540} 680 {HZ+600} 710 {H+20}" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.5"/>' + life_tree(170, HZ+430, 330, 200, 3) + life_tree(920, HZ+430, 330, 200, 5))
svg = scene(22, [(0, "#5c84b4"), (0.42, "#c0d4e0"), (0.67, "#fff0c0")], [(0, "#a0bc80"), (1, "#5a7c4c")], HZ, body, seed=422, glow=(560, HZ-10, 740, "#fff8d8"), top=top, far=None, near=None, ground_op=0.08)
(Path(__file__).parent / "image.svg").write_text(svg)
