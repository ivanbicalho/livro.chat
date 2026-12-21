# Draws the Ester 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920
NIGHT = [(0, "#121a2e"), (0.5, "#24304a"), (0.72, "#3a4864")]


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


def chest(x, y, s=1.0, col="#8a5c34", dark="#5e3c20"):
    """Wooden chest with a slot in the lid."""
    o = f'<path d="M{x-150*s} {y-150*s} L{x-110*s} {y-200*s} H{x+110*s} L{x+150*s} {y-150*s} Z" fill="{shade_hex(col,1.2)}"/><rect x="{x-150*s}" y="{y-150*s}" width="{300*s}" height="{150*s}" fill="{col}"/>'
    o += f'<rect x="{x-34*s}" y="{y-181*s}" width="{68*s}" height="{11*s}" rx="{5*s}" fill="#1e120a"/>'
    o += "".join(f'<path d="M{x-150*s} {y-dy*s} H{x+150*s}" stroke="{dark}" stroke-width="{5*s}"/>' for dy in (150, 100, 50, 2)) + "".join(f'<rect x="{x+dx*s}" y="{y-150*s}" width="{20*s}" height="{150*s}" fill="#b08a48"/>' for dx in (-120, 100))
    return o


def silver(x, y, n, spread, seed=3):
    """Pieces of weighed silver (there were no coins yet)."""
    r = random.Random(seed)
    return "".join(f'<path d="M{(a:=x+r.uniform(-spread,spread)):.0f} {(b:=y+r.uniform(-18,18)):.0f} l{r.uniform(12,24):.0f} {-r.uniform(4,12):.0f} l{r.uniform(8,16):.0f} {r.uniform(8,14):.0f} l{-r.uniform(14,24):.0f} {r.uniform(6,12):.0f} Z" fill="{r.choice(("#d4d8dc","#b4bac0","#e6e8ea"))}"/>' for _ in range(n))


def soft_lamp(x, y):
    """Oil lamp with an edgeless glow."""
    import re
    return glow_at(x, y - 10, 260, 220, "#ffe0a0", 0.7) + re.sub(r'<(?:ellipse|circle)[^>]*(?:filter|screen)[^>]*/>', '', prop_lamp(x, y))


def letter(x, y, s=1.0, col="#e6d6ae", seal="#9a3a34", ang=0):
    """Folded sealed letter."""
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-90*s}" y="{y-56*s}" width="{180*s}" height="{112*s}" rx="{8*s}" fill="{col}"/><path d="M{x-90*s} {y-16*s} H{x+90*s} M{x-90*s} {y+22*s} H{x+90*s}" stroke="#000" stroke-width="{3*s}" opacity="0.12"/>'
            f'<path d="M{x} {y-56*s} V{y+56*s}" stroke="#7a5a34" stroke-width="{8*s}"/><circle cx="{x}" cy="{y}" r="{22*s}" fill="{seal}"/><circle cx="{x}" cy="{y}" r="{12*s}" fill="{shade_hex(seal, 1.25)}"/></g>')


def signet(x, y, s=1.0, gold="#cc9f45", gem="#8a3038"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{62*s}" ry="{54*s}" fill="none" stroke="{gold}" stroke-width="{20*s}"/><rect x="{x-38*s}" y="{y-92*s}" width="{76*s}" height="{54*s}" rx="{14*s}" fill="{shade_hex(gold, 1.1)}"/><rect x="{x-25*s}" y="{y-82*s}" width="{50*s}" height="{34*s}" rx="{8*s}" fill="{gem}"/>')


def glazed_band(y, h=70, blue="#4a7a9a", gold="#c8a45a"):
    """Band of glazed bricks with rosettes (Susa)."""
    o = f'<rect x="-10" y="{y}" width="1100" height="{h}" fill="{blue}" opacity="0.75"/><rect x="-10" y="{y-14}" width="1100" height="12" fill="{gold}" opacity="0.8"/><rect x="-10" y="{y+h+2}" width="1100" height="12" fill="{gold}" opacity="0.8"/>'
    for x in range(40, 1090, 100):
        o += "".join(f'<ellipse cx="{x}" cy="{y+h/2-15}" rx="6" ry="12" fill="#ece0c0" opacity="0.8" transform="rotate({a} {x} {y+h/2})"/>' for a in range(0, 360, 45)) + f'<circle cx="{x}" cy="{y+h/2}" r="7" fill="{gold}"/>'
    return o


def dice(x, y, s=1.0, col="#d8ccb0"):
    """Cast lots: plain clay cubes (Pur)."""
    return f'<path d="M{x-40*s} {y-30*s} L{x} {y-50*s} L{x+40*s} {y-30*s} L{x} {y-10*s} Z" fill="{shade_hex(col, 1.12)}"/><path d="M{x-40*s} {y-30*s} L{x} {y-10*s} V{y+38*s} L{x-40*s} {y+16*s} Z" fill="{col}"/><path d="M{x+40*s} {y-30*s} L{x} {y-10*s} V{y+38*s} L{x+40*s} {y+16*s} Z" fill="{shade_hex(col, 0.82)}"/>'


random.seed(743)
HZ = 1300
body = interior("#5e4a54", "#54403e", HZ, "#2e2226") + glazed_band(HZ-150, 66, "#3e4e6a", "#a07e48") + glow_at(300, HZ+120, 480, 420, "#ffc070", 0.4)
body += f'<path d="M60 {HZ+280} L1020 {HZ+280} L1080 {HZ+440} L0 {HZ+440} Z" fill="#7a5438"/><rect x="0" y="{HZ+440}" width="1080" height="46" fill="#5e3e2a"/>' + soft_lamp(210, HZ+290) + signet(520, HZ+340, 1.05) + dice(700, HZ+350, 1.1) + dice(790, HZ+390, 0.95) + letter(900, HZ+330, 0.75, "#d8c69c", "#8a2e34", 7) + letter(330, HZ+395, 0.8, "#d8c69c", "#8a2e34", -9)
body += silver(540, HZ+560, 40, 330) + chest(850, HZ+610, 1.0, "#6e4a30", "#4a3020")
svg = scene(3, NIGHT, [(0, "#54403e"), (1, "#2e2226")], HZ, body, seed=743, far=None, near=None)
(Path(__file__).parent / 'image.svg').write_text(svg)
