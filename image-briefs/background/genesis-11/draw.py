# Draws the Gênesis 11 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random

W, H = 1080, 1920


def qpt(p0, p1, p2, t):
    return ((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1])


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


def mist_band(y0, y1, opacity=0.5, id="mm"):
    """Mist kept to a horizontal band between y0 and y1."""
    a, b = y0 / H, y1 / H
    m = (a + b) / 2
    return (f'<linearGradient id="{id}g" x1="0" y1="0" x2="0" y2="1"><stop offset="{a:.3f}" stop-color="#000"/>'
            f'<stop offset="{m - (b-a)*0.2:.3f}" stop-color="#fff"/><stop offset="{m + (b-a)*0.2:.3f}" stop-color="#fff"/>'
            f'<stop offset="{b:.3f}" stop-color="#000"/></linearGradient>'
            f'<mask id="{id}"><rect width="{W}" height="{H}" fill="url(#{id}g)"/></mask>',
            f'<g mask="url(#{id})" opacity="{opacity}"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>')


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


def mound(cx, y, w, h, color, extra=""):
    """A rounded hill."""
    return f'<path d="M{cx-w} {y} C{cx-w*0.55} {y-h*0.15} {cx-w*0.45} {y-h} {cx} {y-h} C{cx+w*0.45} {y-h} {cx+w*0.55} {y-h*0.15} {cx+w} {y} Z" fill="{color}" {extra}/>'


def palm(x, y, h, lean, scale=1.0, color="#2c3a22", trunk="#4a3d2a", seed=1):
    rnd = random.Random(seed)
    tx = x + lean; ty = y - h
    s = f'<path d="M{x-10*scale:.0f} {y} Q{x+lean*0.25:.0f} {y-h*0.55:.0f} {tx-5*scale:.0f} {ty:.0f} L{tx+5*scale:.0f} {ty:.0f} Q{x+lean*0.25+14*scale:.0f} {y-h*0.55:.0f} {x+10*scale:.0f} {y} Z" fill="{trunk}"/>'
    for i in range(1, 30):
        t = i / 30; px, py = qpt((x, y), (x + lean * 0.25 + 2, y - h * 0.55), (tx, ty), t)
        s += f'<path d="M{px-8*scale:.0f} {py:.0f} q{8*scale:.0f} 4 {16*scale:.0f} 0" stroke="#2e2618" stroke-width="2" fill="none" opacity="0.5"/>'
    for ang in [-170, -150, -128, -105, -80, -55, -32, -12, 8, -190, -200]:
        a = math.radians(ang + rnd.uniform(-8, 8))
        L = rnd.uniform(150, 210) * scale
        p0 = (tx, ty)
        p1 = (tx + L * 0.55 * math.cos(a), ty + L * 0.55 * math.sin(a) - 25 * scale)
        p2 = (tx + L * math.cos(a) * 1.05, ty + L * 0.25 + abs(math.cos(a)) * L * 0.25)
        s += f'<path d="M{p0[0]:.0f} {p0[1]:.0f} Q{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}" stroke="{color}" stroke-width="{3.5*scale:.1f}" fill="none"/>'
        n = 22
        for i in range(2, n):
            t = i / n; px, py = qpt(p0, p1, p2, t)
            qx, qy = qpt(p0, p1, p2, min(1, t + 0.02))
            dx, dy = qx - px, qy - py; d = math.hypot(dx, dy) or 1
            nx, ny = -dy / d, dx / d
            ll = ((1 - t) * 0.6 + 0.3) * 34 * scale
            for side in (1, -1):
                ex = px + side * nx * ll + dx / d * ll * 0.5; ey = py + side * ny * ll + abs(ll) * 0.55
                s += f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{color}" stroke-width="{2.6*scale:.1f}" stroke-linecap="round"/>'
    return s


def broadleaf(x, y, h, w, colors, trunk="#4a3a2a", seed=1, kind="oak"):
    """Oak or olive: a trunk with branches and a canopy of leaf clusters."""
    rnd = random.Random(seed)
    s = ""
    tw = w * (0.09 if kind == "oak" else 0.06)
    # trunk, slightly twisted
    s += (f'<path d="M{x-tw*1.6:.0f} {y} C{x-tw:.0f} {y-h*0.25:.0f} {x-tw*0.9:.0f} {y-h*0.4:.0f} {x-tw*0.5:.0f} {y-h*0.55:.0f} '
          f'L{x+tw*0.5:.0f} {y-h*0.55:.0f} C{x+tw*0.9:.0f} {y-h*0.4:.0f} {x+tw:.0f} {y-h*0.25:.0f} {x+tw*1.8:.0f} {y} Z" fill="{trunk}"/>')
    for k in range(5):
        a = math.radians(-90 + rnd.uniform(-60, 60))
        L = h * rnd.uniform(0.25, 0.4)
        sx, sy = x, y - h * rnd.uniform(0.4, 0.55)
        s += f'<path d="M{sx:.0f} {sy:.0f} Q{sx+L*0.4*math.cos(a)+10:.0f} {sy+L*0.6*math.sin(a):.0f} {sx+L*math.cos(a):.0f} {sy+L*math.sin(a):.0f}" stroke="{trunk}" stroke-width="{tw*0.5:.0f}" fill="none" stroke-linecap="round"/>'
    # canopy
    blobs = ""
    for i in range(70 if kind == "oak" else 50):
        ang = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 1) ** 0.6
        cx = x + math.cos(ang) * r * w * 0.5
        cy = y - h * 0.68 + math.sin(ang) * r * h * 0.3
        rr = rnd.uniform(0.08, 0.16) * w * (1 if kind == "oak" else 0.7)
        col = colors[min(len(colors) - 1, int((cy - (y - h)) / (h * 0.6) * len(colors) * rnd.uniform(0.7, 1.1)))] if cy > y - h else colors[0]
        blobs += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rr:.0f}" fill="{col}"/>'
    s += f'<g filter="url(#leaf)">{blobs}</g>'
    return s


def tent(x, y, w, h, color="#2e2622", lit=None, stripe="#4a3e34"):
    """Black goat-hair tent with a sagging roof; `lit` colours the open front."""
    s = (f'<path d="M{x-w/2} {y} L{x-w*0.46} {y-h*0.8} C{x-w*0.25} {y-h*1.02} {x-w*0.1} {y-h*0.85} {x} {y-h} '
         f'C{x+w*0.1} {y-h*0.85} {x+w*0.25} {y-h*1.02} {x+w*0.46} {y-h*0.8} L{x+w/2} {y} Z" fill="{color}"/>')
    s += f'<path d="M{x-w*0.46} {y-h*0.55} L{x+w*0.46} {y-h*0.55}" stroke="{stripe}" stroke-width="{max(1,h*0.06):.1f}" opacity="0.6"/>'
    if lit:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="{lit}"/>'
    else:
        s += f'<path d="M{x-w*0.12} {y} L{x-w*0.08} {y-h*0.6} L{x+w*0.08} {y-h*0.6} L{x+w*0.12} {y} Z" fill="#000" opacity="0.4"/>'
    return s


def smoke(x, y, h, width=16, color_id="smoke"):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#{color_id})" stroke-width="{width}" fill="none" filter="url(#smokef)"/>'


def stones(cx, cy, w, h, n, colors, seed):
    """A low heap of rough stones (altar, well rim)."""
    rnd = random.Random(seed)
    s = ""
    rows = max(1, int(h / 18))
    for r in range(rows):
        yy = cy - r * h / rows
        ww = w * (1 - r * 0.12)
        k = max(2, int(n / rows))
        for i in range(k):
            xx = cx - ww / 2 + (i + 0.5) * ww / k + rnd.uniform(-4, 4)
            rx = ww / k * 0.55; ry = h / rows * 0.6
            s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{rnd.choice(colors)}"/>'
    return s


def sheep(cx, cy, n, spread, seed, color="#e8e2d4"):
    rnd = random.Random(seed)
    return "".join(f'<ellipse cx="{cx+rnd.uniform(-spread,spread):.0f}" cy="{cy+rnd.uniform(-spread*0.25,spread*0.25):.0f}" rx="5" ry="3" fill="{color}"/>' for _ in range(n))


random.seed(11)
HZ = 1300
# stepped brick tower, unfinished at the top, right of centre
tower = ""
tiers = [(250, 70), (205, 62), (162, 56), (122, 50), (86, 44)]
y = HZ + 6; cx = 650
for i, (hw, th) in enumerate(tiers):
    col = ("#a88a6a", "#a08262", "#98795a", "#907252", "#8a6c4e")[i]
    tower += f'<rect x="{cx-hw}" y="{y-th}" width="{hw*2}" height="{th}" fill="{col}"/>'
    tower += f'<rect x="{cx-hw}" y="{y-th}" width="{hw*2}" height="5" fill="#000" opacity="0.12"/>'
    for k in range(int(th / 12)):
        tower += f'<line x1="{cx-hw}" y1="{y-th+8+k*12}" x2="{cx+hw}" y2="{y-th+8+k*12}" stroke="#6e5640" stroke-width="1" opacity="0.25"/>'
    tower += f'<rect x="{cx+hw*0.45:.0f}" y="{y-th}" width="{hw*0.55:.0f}" height="{th}" fill="#000" opacity="0.1"/>'
    y -= th
# ramp up the front
tower += f'<path d="M{cx-30} {HZ+6} L{cx-14} {y+40} L{cx+14} {y+40} L{cx+30} {HZ+6} Z" fill="#b29474" opacity="0.8"/>'
# ragged unfinished top with scaffolding
top = y
tower += f'<path d="M{cx-70} {top} L{cx-70} {top-22} L{cx-40} {top-22} L{cx-40} {top-34} L{cx-6} {top-34} L{cx-6} {top-14} L{cx+30} {top-14} L{cx+30} {top-26} L{cx+60} {top-26} L{cx+60} {top} Z" fill="#86684a"/>'
for k in range(-80, 90, 26):
    tower += f'<line x1="{cx+k}" y1="{top+4}" x2="{cx+k}" y2="{top-70}" stroke="#5a4632" stroke-width="2.4"/>'
for yy in (top - 30, top - 58):
    tower += f'<line x1="{cx-84}" y1="{yy}" x2="{cx+74}" y2="{yy}" stroke="#5a4632" stroke-width="2"/>'
tower += f'<line x1="{cx-84}" y1="{top-4}" x2="{cx+74}" y2="{top-62}" stroke="#5a4632" stroke-width="1.6"/>'
# low city around the tower
city = ""
for i in range(34):
    x = random.uniform(240, 1060); w = random.uniform(26, 60); h = random.uniform(16, 34)
    city += f'<rect x="{x:.0f}" y="{HZ+8-h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{random.choice(["#b29a7a", "#a88e6e", "#bca484"])}"/>'
    city += f'<rect x="{x+w*0.4:.0f}" y="{HZ+8-h*0.6:.0f}" width="{w*0.16:.0f}" height="{h*0.4:.0f}" fill="#6e5a44"/>'
# kilns on the left with smoke
kilns = ""; smokes = ""
for x, yb, s in ((150, HZ + 40, 1.0), (300, HZ + 70, 1.3), (90, HZ + 110, 1.5)):
    kilns += f'<path d="M{x-30*s:.0f} {yb} C{x-30*s:.0f} {yb-40*s:.0f} {x+30*s:.0f} {yb-40*s:.0f} {x+30*s:.0f} {yb} Z" fill="#8e6a4c"/>'
    kilns += f'<ellipse cx="{x}" cy="{yb-4}" rx="{8*s:.0f}" ry="{6*s:.0f}" fill="#d08a4a" opacity="0.8"/>'
    smokes += smoke(x, yb - 36 * s, 260 * s, 22 * s)
# canal with reeds across the plain
canal = f'<path d="M-40 {HZ+260} C300 {HZ+230} 700 {HZ+300} 1120 {HZ+250} L1120 {HZ+276} C700 {HZ+330} 300 {HZ+258} -40 {HZ+290} Z" fill="#b8c0b4" opacity="0.85"/>'
reeds = ""
for i in range(160):
    x = random.uniform(-20, 1100); t = (x + 40) / 1160
    yb = HZ + 260 + math.sin(t * 3) * 20 + random.uniform(-6, 26)
    h = random.uniform(20, 46)
    reeds += f'<path d="M{x:.0f} {yb:.0f} q{random.uniform(-6,6):.0f} {-h/2:.0f} {random.uniform(-8,8):.0f} {-h:.0f}" stroke="{random.choice(["#6e7450", "#7e845a", "#5e6444"])}" stroke-width="2.4" fill="none"/>'
# stacks of fired bricks in the near lower right corner, and moulds
bricks = ""
for stack, (bx, by, cols, rows) in enumerate(((760, 1880, 7, 7), (930, 1830, 5, 9), (600, 1910, 5, 4))):
    for r in range(rows):
        for c in range(cols - (r % 2)):
            x = bx + c * 46 + (23 if r % 2 else 0); yy = by - r * 22
            bricks += f'<rect x="{x}" y="{yy}" width="44" height="20" fill="{random.choice(["#a65e3e", "#9a5436", "#b06a46", "#8e4e32"])}"/>'
            bricks += f'<rect x="{x}" y="{yy}" width="44" height="4" fill="#000" opacity="0.15"/>'
bricks += '<path d="M590 1920 L1080 1920 L1080 1700 Z" fill="#000" opacity="0"/>'
mdef, mist = mist_band(1080, 1340, 0.6)
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{common_defs(11)}
  {sky([(0, "#b8bcb8"), (0.3, "#d6d0c0"), (0.58, "#ecdcbc"), (0.68, "#eed2a8")])}
  <radialGradient id="sun" cx="380" cy="{HZ-60}" r="700" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fbe6c0" stop-opacity="0.9"/><stop offset="0.4" stop-color="#f2d2a0" stop-opacity="0.35"/><stop offset="1" stop-color="#f2d2a0" stop-opacity="0"/>
  </radialGradient>
  {sky([(0, "#c8ae86"), (0.3, "#ac9068"), (1, "#7e6648")], "plain")}
  {mdef}
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#sun)"/>
<rect width="{W}" height="{H*0.7:.0f}" filter="url(#clouds)" opacity="0.4"/>
<rect x="-40" y="{HZ}" width="1160" height="700" fill="url(#plain)"/>
<rect x="-40" y="{HZ}" width="1160" height="700" fill="#000" filter="url(#ground)" opacity="0.3"/>
<g filter="url(#far)" opacity="0.85">{city}{tower}</g>
{mist}
{kilns}{smokes}
{canal}{reeds}
<g filter="url(#near)">{bricks}{palm(40, 1960, 760, 40, 1.1, "#46503a", "#5e5244", 3)}{palm(150, 1960, 520, -30, 0.85, "#56604a", "#6a5e4e", 4)}{palm(1060, 1700, 600, -50, 0.9, "#4e5840", "#625648", 5)}</g>
</svg>"""

(Path(__file__).parent / 'image.svg').write_text(svg)
