# Draws the 1 Coríntios 8 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920


def altar(x, y, s=1.0, col="#9a6a3a", top="#b0804a", fire=True):
    out = f'<rect x="{x-80*s}" y="{y-110*s}" width="{160*s}" height="{110*s}" fill="{col}"/>'
    out += f'<path d="M{x-80*s} {y-55*s} H{x+80*s}" stroke="#6a4420" stroke-width="{6*s}"/>'
    for sg in (-1, 1):
        out += f'<path d="M{x+sg*80*s} {y-110*s} l{-sg*14*s} {-22*s} l{-sg*10*s} {22*s} Z" fill="{top}"/>'
    if fire:
        out += smoke(x, y - 115 * s, 520 * s, 30 * s)
        out += f'<path d="M{x-30*s} {y-110*s} C{x-30*s} {y-150*s} {x} {y-160*s} {x+4*s} {y-190*s} C{x+30*s} {y-150*s} {x+34*s} {y-130*s} {x+30*s} {y-110*s} Z" fill="#f0a050" opacity="0.8"/>'
    return out


def board(y, x0=110, x1=970, col="#8a6036", leg=190):
    """Wide wooden table seen slightly from above; things on it stand at height y."""
    return (f'<path d="M{x0+46} {y+30} V{y+leg} M{x1-46} {y+30} V{y+leg}" stroke="{shade_hex(col, 0.68)}" stroke-width="32"/>'
            f'<path d="M{x0+34} {y-46} H{x1-34} L{x1} {y+22} H{x0} Z" fill="{col}"/><rect x="{x0}" y="{y+22}" width="{x1-x0}" height="26" fill="{shade_hex(col, 0.78)}"/>'
            f'<path d="M{x0+30} {y-14} H{x1-30} M{x0+14} {y+8} H{x1-14}" stroke="#000" stroke-width="2" opacity="0.14"/>')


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


def greek_temple(x, y, s=1.0, col="#e0d8c4", n=6):
    """Greek temple front: steps, columns, entablature and gable."""
    w = 60 * n * s
    o = "".join(f'<rect x="{x-w/2-(3-i)*12*s:.0f}" y="{y-(i+1)*12*s:.0f}" width="{w+(3-i)*24*s:.0f}" height="{12*s+1:.0f}" fill="{shade_hex(col, 0.84+0.05*i)}"/>' for i in range(3))
    o += f'<rect x="{x-w/2+10*s:.0f}" y="{y-236*s:.0f}" width="{w-20*s:.0f}" height="{200*s:.0f}" fill="{shade_hex(col, 0.6)}"/>'
    for i in range(n):
        cx = x - w/2 + (i + 0.5) * 60 * s
        o += f'<path d="M{cx-13*s:.0f} {y-36*s:.0f} L{cx-10*s:.0f} {y-226*s:.0f} H{cx+10*s:.0f} L{cx+13*s:.0f} {y-36*s:.0f} Z" fill="{col}"/><path d="M{cx+3*s:.0f} {y-36*s:.0f} V{y-226*s:.0f} H{cx+10*s:.0f} L{cx+13*s:.0f} {y-36*s:.0f} Z" fill="#000" opacity="0.1"/><rect x="{cx-17*s:.0f}" y="{y-238*s:.0f}" width="{34*s:.0f}" height="{13*s:.0f}" fill="{col}"/>'
    o += f'<rect x="{x-w/2-8*s:.0f}" y="{y-268*s:.0f}" width="{w+16*s:.0f}" height="{32*s:.0f}" fill="{shade_hex(col, 0.94)}"/><path d="M{x-w/2-16*s:.0f} {y-268*s:.0f} L{x} {y-350*s:.0f} L{x+w/2+16*s:.0f} {y-268*s:.0f} Z" fill="{col}"/><path d="M{x-w/2+26*s:.0f} {y-275*s:.0f} L{x} {y-334*s:.0f} L{x+w/2-26*s:.0f} {y-275*s:.0f} Z" fill="{shade_hex(col, 0.82)}"/>'
    return o



def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


def olive_twig(x, y, s=1.0, ang=0, col="#74845a"):
    """Cut leafy branch lying on the ground."""
    return f'<g transform="rotate({ang} {x} {y})"><path d="M{x-120*s} {y} C{x-40*s} {y-14*s} {x+40*s} {y+10*s} {x+130*s} {y-6*s}" stroke="#6a5034" stroke-width="{7*s}" fill="none"/>' + \
        "".join(f'<ellipse cx="{x+(-100+i*24)*s}" cy="{y+g*16*s}" rx="{22*s}" ry="{8*s}" fill="{shade_hex(col, 0.88+0.08*(i%4))}" transform="rotate({g*32} {x+(-100+i*24)*s} {y+g*16*s})"/>' for i in range(10) for g in (-1, 1)) + '</g>'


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


def sky(stops, id="sky"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


random.seed(7253)
HZ = 1270
top = ""
body = ""

body += peak(300, HZ+90, 900, 380, "#b4ac98", 5) + greek_temple(770, HZ+170, 1.0, "#e4dac4", 6) + altar(350, HZ+270, 0.7, "#b8ac90", "#ccc0a4", True) + ridge(HZ+280, 10, "#c4b088", 61) + board(HZ+450, 110, 970, "#80603e", 180) + f'<ellipse cx="400" cy="{HZ+436}" rx="150" ry="28" fill="#a8643a"/><path d="M300 {HZ+430} C310 {HZ+370} 420 {HZ+350} 480 {HZ+390} C510 {HZ+410} 500 {HZ+430} 490 {HZ+434} Z" fill="#8a4e38"/><path d="M480 {HZ+396} L560 {HZ+366}" stroke="#ece0cc" stroke-width="16" stroke-linecap="round"/>' + loaves(690, HZ+440, 3, 1.6) + olive_twig(840, HZ+600, 1.0, 8)
svg = scene(8, [(0, '#86a8c4'), (0.4, '#bcd0d4'), (0.68, '#ecead0')], [(0, '#c4b088'), (1, '#8e7a56')], HZ, body, seed=274, glow=(260, HZ -80, 620, '#fff8dc'), top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / 'image.svg').write_text(svg)
