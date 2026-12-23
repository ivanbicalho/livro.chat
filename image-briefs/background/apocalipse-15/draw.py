# Draws the Apocalipse 15 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re

W, H = 1080, 1920

HZ = 1270


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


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


def glass_sea(y0, y1, top="#b8d8dc", bottom="#6c98a8", tint=None, n=26, seed=6):
    """Still, transparent sea with long flat reflections."""
    r = random.Random(seed)
    o = f'<linearGradient id="gls" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient><rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#gls)"/>'
    for _ in range(n):
        yy = r.uniform(y0 + 8, y1); k = (yy - y0) / (y1 - y0)
        o += f'<ellipse cx="{r.uniform(0, W):.0f}" cy="{yy:.0f}" rx="{r.uniform(60, 200)*(0.5+k):.0f}" ry="{2+6*k:.1f}" fill="{r.choice(tint) if tint else "#ffffff"}" opacity="{r.uniform(0.15, 0.4):.2f}"/>'
    return o


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def goat_tent(x, y, s=1.0):
    """The tabernacle seen from the front: linen court, golden posts and an open, shining entrance."""
    o = f'<path d="M{x-210*s} {y} V{y-190*s} L{x} {y-262*s} L{x+210*s} {y-190*s} V{y} Z" fill="#7a5a4c"/><path d="M{x-236*s} {y-178*s} L{x} {y-262*s} L{x+236*s} {y-178*s} L{x+210*s} {y-166*s} L{x} {y-240*s} L{x-210*s} {y-166*s} Z" fill="#96513f"/>'
    o += f'<rect x="{x-150*s}" y="{y-164*s}" width="{300*s}" height="{164*s}" fill="#fff6dc"/>' + "".join(f'<rect x="{x+k*75*s-7*s}" y="{y-168*s}" width="{14*s}" height="{168*s}" fill="#d8aa4c"/>' for k in (-2, -1, 1, 2))
    o += f'<path d="M{x-150*s} {y-166*s} H{x-40*s} C{x-60*s} {y-110*s} {x-110*s} {y-70*s} {x-150*s} {y-50*s} Z M{x+150*s} {y-166*s} H{x+40*s} C{x+60*s} {y-110*s} {x+110*s} {y-70*s} {x+150*s} {y-50*s} Z" fill="#5c6ea4"/>'
    for k in (-1, 1):
        a = x + 230 * s * k; o += "".join(f'<rect x="{min(a+i*62*s*k, a+(i+1)*62*s*k)}" y="{y-86*s}" width="{62*s}" height="{86*s}" fill="{"#f4eee0" if i%2 else "#e8e0ce"}"/><rect x="{a+i*62*s*k-4*s}" y="{y-96*s}" width="{8*s}" height="{96*s}" fill="#b08a48"/>' for i in range(4))
    return o + glow_at(x, y - 70 * s, 190 * s, 150 * s, "#fff4cc", 0.8)


def lyre_big(x, y, s=1.0, col="#9a6434", strings=7):
    """Kinnor: sound box, two curved arms, a yoke and strings."""
    o = f'<path d="M{x-58*s} {y-60*s} C{x-110*s} {y-150*s} {x-70*s} {y-220*s} {x-96*s} {y-290*s} M{x+58*s} {y-60*s} C{x+110*s} {y-150*s} {x+70*s} {y-220*s} {x+96*s} {y-270*s}" stroke="{col}" stroke-width="{16*s}" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M{x-112*s} {y-286*s} L{x+112*s} {y-268*s}" stroke="{shade_hex(col,0.8)}" stroke-width="{15*s}" stroke-linecap="round"/>'
    o += "".join(f'<path d="M{x+(i-(strings-1)/2)*9*s:.0f} {y-40*s} L{x+(i-(strings-1)/2)*20*s:.0f} {y-278*s}" stroke="#f0e2bc" stroke-width="{2.6*s:.1f}" opacity="0.9"/>' for i in range(strings))
    return o + f'<path d="M{x-74*s} {y-84*s} L{x+74*s} {y-84*s} C{x+84*s} {y-30*s} {x+60*s} {y} {x} {y} C{x-60*s} {y} {x-84*s} {y-30*s} {x-74*s} {y-84*s} Z" fill="{col}"/><path d="M{x-40*s} {y-50*s} H{x+40*s}" stroke="{shade_hex(col,0.65)}" stroke-width="{8*s}"/>'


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


random.seed(63115)
HZ = 1250
top = ''
body = (glow_at(540, HZ-80, 480, 380, "#fff4d4", 0.85) + goat_tent(540, HZ+34, 1.0) + "".join(cloud(x, HZ-y, s, "#fff8ea", 0.5) for x, y, s in ((540, 330, 1.6), (430, 410, 1.4), (650, 480, 1.5))) + glass_sea(HZ+30, HZ+480, "#b8d0d0", "#6c94a4", ("#ff9c50", "#ffc470", "#ffffff", "#f07a40"), 44, 9) + ridge(HZ+480, 14, "#a89078", 107) + lyre_big(190, HZ+650, 0.95) + lyre_big(870, HZ+650, 0.95, "#8a5428"))
svg = scene(15, [(0, "#34406a"), (0.42, "#8c84a4"), (0.67, "#fccc94")], [(0, "#c8a890"), (1, "#7c6458")], HZ, body, seed=415, glow=None, top=top, far=None, near=None, ground_op=0.16)
(Path(__file__).parent / "image.svg").write_text(svg)
