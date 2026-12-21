# Draws the Jó 27 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))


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


def booth(x, y, w, h, col="#6a5a36", roof="#8a7a4a"):
    s = f'<path d="M{x-w/2} {y} L{x-w/2} {y-h} M{x+w/2} {y} L{x+w/2} {y-h} M{x} {y} L{x} {y-h}" stroke="{col}" stroke-width="5"/>'
    s += f'<path d="M{x-w/2-12} {y-h} Q{x} {y-h-h*0.25} {x+w/2+12} {y-h} L{x+w/2+6} {y-h+14} L{x-w/2-6} {y-h+14} Z" fill="{roof}"/>'
    s += "".join(f'<path d="M{x-w/2 + i*w/8:.0f} {y-h-4} l{-6+i%3*4} 22" stroke="{col}" stroke-width="2" opacity="0.7"/>' for i in range(9))
    return s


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


def garment(x, y, w, h, col="#e4dcc8"):
    return (f'<path d="M{x-w/2-40} {y-h-10} L{x+w/2+40} {y-h-10}" stroke="#4a3a2a" stroke-width="4"/>'
            f'<path d="M{x-w/2} {y-h} L{x+w/2} {y-h} L{x+w/2-10} {y} L{x-w/2+10} {y} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x-w/2+i*w/6:.0f} {y-h} V{y}" stroke="#000" stroke-width="2" opacity="0.1"/>' for i in range(1, 6)))


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


def silver(x, y, n, spread, seed=3):
    """Pieces of weighed silver (there were no coins yet)."""
    r = random.Random(seed)
    return "".join(f'<path d="M{(a:=x+r.uniform(-spread,spread)):.0f} {(b:=y+r.uniform(-18,18)):.0f} l{r.uniform(12,24):.0f} {-r.uniform(4,12):.0f} l{r.uniform(8,16):.0f} {r.uniform(8,14):.0f} l{-r.uniform(14,24):.0f} {r.uniform(6,12):.0f} Z" fill="{r.choice(("#d4d8dc","#b4bac0","#e6e8ea"))}"/>' for _ in range(n))


def olive_twig(x, y, s=1.0, ang=0, col="#74845a"):
    """Cut leafy branch lying on the ground."""
    return f'<g transform="rotate({ang} {x} {y})"><path d="M{x-120*s} {y} C{x-40*s} {y-14*s} {x+40*s} {y+10*s} {x+130*s} {y-6*s}" stroke="#6a5034" stroke-width="{7*s}" fill="none"/>' + \
        "".join(f'<ellipse cx="{x+(-100+i*24)*s}" cy="{y+g*16*s}" rx="{22*s}" ry="{8*s}" fill="{shade_hex(col, 0.88+0.08*(i%4))}" transform="rotate({g*32} {x+(-100+i*24)*s} {y+g*16*s})"/>' for i in range(10) for g in (-1, 1)) + '</g>'


def funnel(x, y0, y1, w0, w1, col="#b0a08a", op=0.55, seed=3):
    """Soft whirlwind: narrow foot (w0) at y0, wide mouth (w1) at y1, with curved bands."""
    r = random.Random(seed); n = 16; L = []; R = []
    f = lambda t: (y0 + (y1 - y0) * t, w0 + (w1 - w0) * t ** 1.5, x + math.sin(t * 5) * w1 * 0.16)
    for i in range(n + 1):
        y, w, c = f(i / n); L.append((c - w * r.uniform(0.92, 1.08), y)); R.append((c + w * r.uniform(0.92, 1.08), y))
    p = " ".join(f"L{a:.0f} {b:.0f}" for a, b in L[1:] + R[::-1])
    o = f'<path d="M{L[0][0]:.0f} {L[0][1]:.0f} {p} Z" fill="{col}" opacity="{op}" filter="url(#b20)"/><path d="M{L[0][0]:.0f} {L[0][1]:.0f} {p} Z" fill="{col}" opacity="{op*0.5:.2f}" filter="url(#b8)"/>'
    for i in range(1, 15):
        y, w, c = f(i / 15 + 0.02)
        a, b = r.uniform(0.75, 0.98), r.uniform(0.5, 0.95)
        o += f'<path d="M{c-w*a:.0f} {y:.0f} C{c-w*0.4:.0f} {y+w*0.34:.0f} {c+w*0.4:.0f} {y+w*0.3:.0f} {c+w*b:.0f} {y-w*0.06:.0f}" stroke="{shade_hex(col, 1.25 if i % 2 else 0.8)}" stroke-width="{5+w*0.07:.0f}" fill="none" opacity="0.4" stroke-linecap="round" filter="url(#b8)"/>'
    return o


random.seed(777)
HZ = 1240
body = funnel(180, HZ+60, HZ-400, 18, 120, "#a8967c", 0.6) + booth(800, HZ+190, 250, 210) + rock(420, HZ+430, 560, 220, "#9a8c7a") + olive_twig(400, HZ+225, 0.9, -20) + silver(780, HZ+560, 50, 260, 27) + garment(200, HZ+510, 180, 130, "#8a6a7a") + dry_grass(0, HZ+440, 60, 30, "#a08c58", 27)
svg = scene(27, [(0, "#8a94a0"), (0.45, "#c4bcac"), (0.7, "#ecd4a4")], [(0, "#d0b88c"), (1, "#94785a")], HZ, body, seed=777, glow=(620, HZ-160, 520, "#ffecc4"), far=("#a89a88", 34), near=None, ground_op=0.24)
(Path(__file__).parent / 'image.svg').write_text(svg)
