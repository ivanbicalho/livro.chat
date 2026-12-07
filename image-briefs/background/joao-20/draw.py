# Draws the João 20 background (brief.md in this folder) as SVG.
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




# ---- more scene parts ----
def stars(n, y0, y1, seed, col="#fffbe8"):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(20, W-20):.0f}" cy="{rnd.uniform(y0, y1):.0f}" r="{rnd.uniform(1.2, 3):.1f}" fill="{col}" opacity="{rnd.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))


def moon(x, y, r, col="#f4f0e0"):
    return (f'<circle cx="{x}" cy="{y}" r="{r*3}" fill="{col}" opacity="0.12" filter="url(#b20)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><circle cx="{x+r*0.3}" cy="{y-r*0.2}" r="{r*0.18}" fill="#000" opacity="0.06"/>')


def city(x, y, w, h, wall="#8a7a64", dark="#4a3e34", seed=1, gate=True, lit=None, towers=4, houses=10):
    """A walled town: battered wall with towers, flat-roofed houses above, an optional gate."""
    rnd = random.Random(seed)
    s = ""
    for i in range(houses):
        hx = x + rnd.uniform(0.05, 0.85) * w; hw = rnd.uniform(0.06, 0.13) * w; hh = rnd.uniform(0.5, 1.1) * h
        s += f'<rect x="{hx:.0f}" y="{y-h-hh:.0f}" width="{hw:.0f}" height="{hh+4:.0f}" fill="{shade_hex(wall, rnd.uniform(0.8, 1.05))}"/>'
        if lit and rnd.random() < 0.3:
            s += f'<rect x="{hx+hw*0.4:.0f}" y="{y-h-hh*0.7:.0f}" width="{max(3,hw*0.15):.0f}" height="{max(4,hh*0.2):.0f}" fill="{lit}"/>'
    s += f'<path d="M{x} {y} L{x+8} {y-h} L{x+w-8} {y-h} L{x+w} {y} Z" fill="{wall}"/>'
    for i in range(towers):
        tx = x + (i + 0.5) * w / towers - w * 0.04
        s += f'<rect x="{tx:.0f}" y="{y-h*1.35:.0f}" width="{w*0.08:.0f}" height="{h*1.35:.0f}" fill="{shade_hex(wall, 0.92)}"/>'
    if gate:
        gx = x + w * 0.5
        s += f'<path d="M{gx-w*0.04:.0f} {y} L{gx-w*0.04:.0f} {y-h*0.55:.0f} Q{gx:.0f} {y-h*0.8:.0f} {gx+w*0.04:.0f} {y-h*0.55:.0f} L{gx+w*0.04:.0f} {y} Z" fill="{dark}"/>'
    s += f'<path d="M{x} {y} L{x+w} {y}" stroke="{dark}" stroke-width="3" opacity="0.4"/>'
    return s


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


def well(x, y, w, cols=("#8a8070", "#9a907e", "#7a7062"), lid=None, seed=3):
    s = f'<ellipse cx="{x}" cy="{y}" rx="{w*0.62}" ry="{w*0.2}" fill="#000" opacity="0.18" filter="url(#b8)"/>'
    s += stones(x, y, w, w * 0.22, 14, list(cols), seed)
    s += f'<ellipse cx="{x}" cy="{y-w*0.2:.0f}" rx="{w*0.32:.0f}" ry="{w*0.08:.0f}" fill="#1a1410"/>'
    if lid:
        s += f'<ellipse cx="{x}" cy="{y-w*0.22:.0f}" rx="{w*0.4:.0f}" ry="{w*0.11:.0f}" fill="{lid}"/><ellipse cx="{x}" cy="{y-w*0.26:.0f}" rx="{w*0.36:.0f}" ry="{w*0.07:.0f}" fill="{shade_hex(lid,1.12)}"/>'
    return s


def camel(x, y, s, col="#3a2e26", kneel=False):
    if kneel:
        return (f'<path d="M{x-40*s} {y} C{x-44*s} {y-20*s} {x-30*s} {y-34*s} {x-10*s} {y-40*s} C{x} {y-56*s} {x+20*s} {y-50*s} {x+28*s} {y-34*s} '
                f'C{x+36*s} {y-36*s} {x+40*s} {y-50*s} {x+44*s} {y-62*s} L{x+56*s} {y-64*s} L{x+58*s} {y-56*s} C{x+52*s} {y-50*s} {x+50*s} {y-30*s} {x+44*s} {y} Z" fill="{col}"/>')
    return (f'<path d="M{x-40*s} {y-40*s} C{x-36*s} {y-70*s} {x-10*s} {y-80*s} {x} {y-64*s} C{x+10*s} {y-80*s} {x+30*s} {y-70*s} {x+34*s} {y-50*s} '
            f'C{x+44*s} {y-56*s} {x+48*s} {y-80*s} {x+54*s} {y-92*s} L{x+68*s} {y-94*s} L{x+68*s} {y-86*s} C{x+60*s} {y-80*s} {x+58*s} {y-56*s} {x+50*s} {y-40*s} '
            f'C{x+44*s} {y-34*s} {x+34*s} {y-32*s} {x+26*s} {y-32*s} L{x+28*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-22*s} {y-30*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-34*s} Z" fill="{col}"/>')


def quad(x, y, s, col, kind="cow", load=None):
    """Cow or donkey silhouette, facing right; `load` draws two sacks."""
    if kind == "cow":
        body = f'<path d="M{x-36*s} {y-40*s} C{x-38*s} {y-58*s} {x+24*s} {y-60*s} {x+30*s} {y-46*s} L{x+46*s} {y-50*s} L{x+50*s} {y-36*s} L{x+34*s} {y-30*s} L{x+30*s} {y-24*s} L{x+28*s} {y} L{x+22*s} {y} L{x+20*s} {y-22*s} L{x-24*s} {y-22*s} L{x-26*s} {y} L{x-32*s} {y} L{x-34*s} {y-26*s} Z" fill="{col}"/>'
        body += f'<path d="M{x+40*s} {y-50*s} l-4 {-8*s} M{x+46*s} {y-50*s} l4 {-8*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>'
    else:
        body = f'<path d="M{x-28*s} {y-34*s} C{x-30*s} {y-46*s} {x+16*s} {y-48*s} {x+20*s} {y-38*s} L{x+34*s} {y-56*s} L{x+42*s} {y-52*s} L{x+40*s} {y-42*s} L{x+26*s} {y-28*s} L{x+24*s} {y} L{x+19*s} {y} L{x+16*s} {y-20*s} L{x-18*s} {y-20*s} L{x-20*s} {y} L{x-25*s} {y} L{x-27*s} {y-22*s} Z" fill="{col}"/>'
        body += f'<path d="M{x+36*s} {y-56*s} l-2 {-12*s} M{x+40*s} {y-54*s} l2 {-12*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>'
    if load:
        body += f'<ellipse cx="{x-12*s}" cy="{y-40*s}" rx="{13*s}" ry="{11*s}" fill="{load}"/><ellipse cx="{x+8*s}" cy="{y-40*s}" rx="{13*s}" ry="{11*s}" fill="{shade_hex(load,0.9)}"/>'
    return body


def pillar(x, y, w, h, col="#8a8274", glow=None):
    s = ""
    if glow:
        s += f'<ellipse cx="{x}" cy="{y-h*0.6}" rx="{w*2}" ry="{h*0.8}" fill="{glow}" opacity="0.25" filter="url(#b20)"/>'
    s += f'<path d="M{x-w/2} {y} L{x-w*0.42} {y-h} C{x-w*0.2} {y-h*1.06} {x+w*0.2} {y-h*1.06} {x+w*0.42} {y-h} L{x+w/2} {y} Z" fill="{col}"/>'
    s += f'<path d="M{x+w*0.1} {y} L{x+w*0.2} {y-h}" stroke="#000" stroke-width="{w*0.2:.0f}" opacity="0.15"/>'
    return s


def cave(x, y, w, h, rock="#9a9080"):
    return (f'<path d="M{x-w*1.6} {y} C{x-w*1.4} {y-h*1.6} {x+w*1.2} {y-h*1.9} {x+w*1.8} {y} Z" fill="{rock}"/>'
            f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.9} {x+w/2} {y-h*0.9} {x+w/2} {y} Z" fill="#1e1814"/>')


def river(y0, y1, top="#9aa8b0", bottom="#6a7a84", seed=5):
    rnd = random.Random(seed)
    s = f'<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    s += f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="url(#riv)"/>'
    for _ in range(28):
        yy = rnd.uniform(y0 + 6, y1 - 6); xx = rnd.uniform(0, W); ll = rnd.uniform(30, 140)
        s += f'<path d="M{xx:.0f} {yy:.0f} h{ll:.0f}" stroke="#eef2f0" stroke-width="2" opacity="{rnd.uniform(0.15,0.4):.2f}"/>'
    return s


def reeds(x0, x1, y, h, n, col="#5a6a3a", seed=9):
    rnd = random.Random(seed)
    s = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.5, 1.1); lean = rnd.uniform(-14, 14)
        s += f'<path d="M{x:.0f} {y} q{lean/2:.0f} {-hh/2:.0f} {lean:.0f} {-hh:.0f}" stroke="{col}" stroke-width="3" fill="none"/>'
        if rnd.random() < 0.3:
            s += f'<ellipse cx="{x+lean:.0f}" cy="{y-hh:.0f}" rx="6" ry="10" fill="{col}"/>'
    return s


def field(y0, y1, col, line, seed=4):
    rnd = random.Random(seed)
    s = f'<rect x="-40" y="{y0}" width="{W+80}" height="{y1-y0}" fill="{col}"/>'
    for _ in range(int((y1 - y0) * 1.2)):
        x = rnd.uniform(0, W); y = rnd.uniform(y0 + 8, y1)
        hh = 6 + (y - y0) / (y1 - y0) * 24
        s += f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-3,3):.0f} {-hh:.0f}" stroke="{line}" stroke-width="{1+ (y-y0)/(y1-y0)*2:.1f}" opacity="0.6"/>'
    return s


def granary(x, y, r, col="#b8a07a"):
    return (f'<path d="M{x-r} {y} L{x-r} {y-r*0.9} C{x-r} {y-r*2.2} {x+r} {y-r*2.2} {x+r} {y-r*0.9} L{x+r} {y} Z" fill="{col}"/>'
            f'<path d="M{x+r*0.3} {y-r*0.2} C{x+r*0.6} {y-r} {x+r*0.6} {y-r*1.4} {x+r*0.2} {y-r*1.8}" stroke="#000" stroke-width="{r*0.25:.0f}" fill="none" opacity="0.12"/>'
            f'<rect x="{x-r*0.15}" y="{y-r*1.7}" width="{r*0.3}" height="{r*0.25}" fill="#3a2e22"/>')


def cart(x, y, s, col="#4a3a2a", ox=True, load="#a89070"):
    o = (f'<rect x="{x-50*s}" y="{y-40*s}" width="{90*s}" height="{18*s}" fill="{col}"/>'
         f'<path d="M{x+40*s} {y-31*s} L{x+90*s} {y-31*s}" stroke="{col}" stroke-width="{4*s:.1f}"/>'
         f'<ellipse cx="{x-6*s}" cy="{y-48*s}" rx="{40*s}" ry="{14*s}" fill="{load}"/>'
         f'<circle cx="{x-10*s}" cy="{y-14*s}" r="{16*s}" fill="none" stroke="{col}" stroke-width="{4*s:.1f}"/>'
         f'<path d="M{x-10*s} {y-30*s} V{y+2*s} M{x-26*s} {y-14*s} H{x+6*s}" stroke="{col}" stroke-width="{2.5*s:.1f}"/>')
    if ox:
        o += quad(x + 120 * s, y, s * 0.9, col, "cow")
    return o


def vine(x, y, s, leaf="#3e5a2e", grape="#5a3a5a", trunk="#4a3a2a", seed=6, arms=3):
    rnd = random.Random(seed)
    o = f'<path d="M{x} {y} C{x-10*s} {y-60*s} {x+14*s} {y-120*s} {x} {y-170*s}" stroke="{trunk}" stroke-width="{10*s:.1f}" fill="none" stroke-linecap="round"/>'
    for k in range(arms):
        a = -1 if k % 2 else 1
        yy = y - 170 * s + k * 20 * s
        ex = x + a * rnd.uniform(110, 170) * s; ey = yy - rnd.uniform(30, 70) * s
        o += f'<path d="M{x} {yy:.0f} Q{(x+ex)/2:.0f} {ey-40*s:.0f} {ex:.0f} {ey:.0f}" stroke="{trunk}" stroke-width="{5*s:.1f}" fill="none"/>'
        for t in (0.3, 0.55, 0.8, 1.0):
            px = x + (ex - x) * t; py = yy + (ey - yy) * t - 30 * s * math.sin(t * math.pi)
            o += f'<g filter="url(#leaf)"><circle cx="{px:.0f}" cy="{py:.0f}" r="{22*s:.0f}" fill="{leaf}"/><circle cx="{px+14*s:.0f}" cy="{py-8*s:.0f}" r="{16*s:.0f}" fill="{shade_hex(leaf,1.15)}"/></g>'
            if t in (0.55, 1.0):
                for gi in range(7):
                    o += f'<circle cx="{px + (gi%3-1)*7*s:.0f}" cy="{py + 18*s + (gi//3)*9*s:.0f}" r="{5*s:.1f}" fill="{grape}"/>'
    return o


def booth(x, y, w, h, col="#6a5a36", roof="#8a7a4a"):
    s = f'<path d="M{x-w/2} {y} L{x-w/2} {y-h} M{x+w/2} {y} L{x+w/2} {y-h} M{x} {y} L{x} {y-h}" stroke="{col}" stroke-width="5"/>'
    s += f'<path d="M{x-w/2-12} {y-h} Q{x} {y-h-h*0.25} {x+w/2+12} {y-h} L{x+w/2+6} {y-h+14} L{x-w/2-6} {y-h+14} Z" fill="{roof}"/>'
    s += "".join(f'<path d="M{x-w/2 + i*w/8:.0f} {y-h-4} l{-6+i%3*4} 22" stroke="{col}" stroke-width="2" opacity="0.7"/>' for i in range(9))
    return s


def columns(x, y, n, gap, h, col="#e8e0d0", cap="#6aa0a0"):
    s = f'<rect x="{x-gap*0.4}" y="{y-h-26}" width="{gap*(n-1)+gap*0.8}" height="26" fill="{shade_hex(col,0.9)}"/>'
    for i in range(n):
        cx = x + i * gap
        s += f'<rect x="{cx-11}" y="{y-h}" width="22" height="{h}" fill="{col}"/><path d="M{cx-20} {y-h} C{cx-18} {y-h+22} {cx+18} {y-h+22} {cx+20} {y-h} Z" fill="{cap}"/>'
        s += f'<rect x="{cx+3}" y="{y-h}" width="8" height="{h}" fill="#000" opacity="0.08"/>'
    return s


def pool(x, y, w, h, water="#7aa0a4", rim="#d8d0bc"):
    s = f'<rect x="{x-w/2-10}" y="{y-h/2-6}" width="{w+20}" height="{h+12}" fill="{rim}"/><rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" fill="{water}"/>'
    rnd = random.Random(int(x))
    for _ in range(9):
        lx = rnd.uniform(x - w/2 + 20, x + w/2 - 20); ly = rnd.uniform(y - h/2 + 10, y + h/2 - 10)
        s += f'<ellipse cx="{lx:.0f}" cy="{ly:.0f}" rx="14" ry="5" fill="#4e6e4a"/><circle cx="{lx+4:.0f}" cy="{ly-5:.0f}" r="4" fill="#e8d8e0"/>'
    return s


def ladder(x0, y0, x1, y1, w0, w1, col="#f6e4b0"):
    s = f'<path d="M{x0-w0/2} {y0} L{x1-w1/2} {y1} L{x1+w1/2} {y1} L{x0+w0/2} {y0} Z" fill="{col}" opacity="0.16" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    for i in range(1, 24):
        t = i / 24
        yy = y0 + (y1 - y0) * t; xx = x0 + (x1 - x0) * t; ww = w0 + (w1 - w0) * t
        s += f'<path d="M{xx-ww/2:.0f} {yy:.0f} h{ww:.0f}" stroke="{col}" stroke-width="{3-2*t:.1f}" opacity="{0.35-0.25*t:.2f}" style="mix-blend-mode:screen"/>'
    s += f'<path d="M{x0-w0/2} {y0} L{x1-w1/2} {y1} M{x0+w0/2} {y0} L{x1+w1/2} {y1}" stroke="{col}" stroke-width="3" opacity="0.3" style="mix-blend-mode:screen"/>'
    return s


def ship(x, y, s, col="#3a3a4a", sail="#d8d0c0"):
    return (f'<path d="M{x-40*s} {y} L{x+40*s} {y} L{x+30*s} {y+10*s} L{x-30*s} {y+10*s} Z" fill="{col}"/>'
            f'<path d="M{x} {y} V{y-50*s}" stroke="{col}" stroke-width="{2.5*s:.1f}"/><path d="M{x-24*s} {y-46*s} h{48*s} v{36*s} h{-48*s} Z" fill="{sail}"/>')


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


def dry_grass(x0, y, h, n, col, seed=11):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0-200, x0+200):.0f} {y-rnd.uniform(0,300):.0f} l{rnd.uniform(-8,8):.0f} {-h*rnd.uniform(0.5,1.2):.0f}" stroke="{col}" stroke-width="3" opacity="0.6"/>' for _ in range(n))




# ---- parts for the Gospel of John backgrounds ----
def olive(x, y, h, w, seed, cols=("#7a8668", "#6a7658", "#5a6648", "#4a5638"), trunk="#5a4a3a"):
    return broadleaf(x, y, h, w, list(cols), trunk, seed, kind="olive")


def stone_jars(x, y, n, s=1.0, cols=("#d8d0bc", "#cec4ae", "#e0d8c6")):
    o = ""
    for i in range(n):
        cx = x + i * 92 * s; c = cols[i % len(cols)]
        o += (f'<ellipse cx="{cx}" cy="{y}" rx="{44*s}" ry="{10*s}" fill="#000" opacity="0.15" filter="url(#b8)"/>'
              f'<path d="M{cx-30*s} {y} C{cx-44*s} {y-60*s} {cx-42*s} {y-120*s} {cx-30*s} {y-150*s} L{cx+30*s} {y-150*s} C{cx+42*s} {y-120*s} {cx+44*s} {y-60*s} {cx+30*s} {y} Z" fill="{c}"/>'
              f'<path d="M{cx-34*s} {y-150*s} h{68*s} v{-12*s} h{-68*s} Z" fill="{shade_hex(c, 0.9)}"/>'
              f'<path d="M{cx+12*s} {y-10*s} C{cx+26*s} {y-60*s} {cx+26*s} {y-110*s} {cx+16*s} {y-146*s}" stroke="#000" stroke-width="{8*s:.0f}" fill="none" opacity="0.08"/>'
              f'<path d="M{cx-26*s} {y-40*s} h{52*s} M{cx-30*s} {y-80*s} h{60*s}" stroke="#000" stroke-width="2" opacity="0.12"/>')
    return o


def crosses(x, y, s=1.0, col="#3a2e26", gap=150):
    o = ""
    for i, dx in enumerate((-gap, 0, gap)):
        k = 1.0 if dx == 0 else 0.85
        cx = x + dx * s; hh = 300 * s * k
        o += f'<rect x="{cx-7*s*k:.0f}" y="{y-hh:.0f}" width="{14*s*k:.0f}" height="{hh:.0f}" fill="{col}"/>'
        o += f'<rect x="{cx-60*s*k:.0f}" y="{y-hh*0.78:.0f}" width="{120*s*k:.0f}" height="{12*s*k:.0f}" fill="{col}"/>'
    return o


def tomb(x, y, w, h, rock="#9a8e7a", open_=True, stone="#8a8070"):
    o = f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="{rock}"/>'
    o += f'<path d="M{x-w} {y} C{x-w*0.9} {y-h*1.3} {x+w*0.8} {y-h*1.5} {x+w*1.1} {y} Z" fill="#000" filter="url(#ground)" opacity="0.3"/>'
    r = h * 0.42
    o += f'<path d="M{x-r*0.8} {y} L{x-r*0.8} {y-r*0.9} C{x-r*0.8} {y-r*1.7} {x+r*0.8} {y-r*1.7} {x+r*0.8} {y-r*0.9} L{x+r*0.8} {y} Z" fill="#1e1814"/>'
    if open_:
        sx = x + r * 1.9
        o += f'<circle cx="{sx}" cy="{y-r*1.05}" r="{r*1.05}" fill="{stone}"/><circle cx="{sx}" cy="{y-r*1.05}" r="{r*0.8}" fill="none" stroke="#000" stroke-width="4" opacity="0.12"/>'
    return o


def stairs(x, y, w, n, step=24, col="#d8ceb8", edge="#b4aa94"):
    o = ""
    for i in range(n):
        ww = w - i * 40
        o += f'<rect x="{x-ww/2}" y="{y-i*step}" width="{ww}" height="{step}" fill="{shade_hex(col, 1 - i*0.02)}"/><path d="M{x-ww/2} {y-i*step} h{ww}" stroke="{edge}" stroke-width="3"/>'
    return o


def fold(x, y, w, h, cols=("#9a907c", "#8a8070", "#a8a08c"), seed=7):
    """Low ring of stacked stones with a gap (the door) at the front."""
    rnd = random.Random(seed)
    o = ""
    for k in range(int(w / 9)):
        a = math.radians(k / (w / 9) * 360)
        if 80 < math.degrees(a) < 100:
            continue
        cx = x + math.cos(a) * w / 2; cy = y + math.sin(a) * h / 2
        for r in range(3):
            o += f'<ellipse cx="{cx+rnd.uniform(-4,4):.0f}" cy="{cy-r*14:.0f}" rx="16" ry="9" fill="{rnd.choice(cols)}"/>'
    return o


def temple(x, y, s=1.0, col="#e8e0cc", gold="#d8b870"):
    """Herod's temple on its platform, far away."""
    return (f'<rect x="{x-260*s}" y="{y-60*s}" width="{520*s}" height="{60*s}" fill="{shade_hex(col,0.85)}"/>'
            f'<rect x="{x-200*s}" y="{y-90*s}" width="{400*s}" height="{30*s}" fill="{shade_hex(col,0.92)}"/>'
            f'<rect x="{x-70*s}" y="{y-200*s}" width="{140*s}" height="{110*s}" fill="{col}"/>'
            f'<rect x="{x-40*s}" y="{y-170*s}" width="{80*s}" height="{80*s}" fill="{gold}" opacity="0.7"/>'
            f'<rect x="{x-110*s}" y="{y-140*s}" width="{40*s}" height="{50*s}" fill="{shade_hex(col,0.95)}"/><rect x="{x+70*s}" y="{y-140*s}" width="{40*s}" height="{50*s}" fill="{shade_hex(col,0.95)}"/>')


def lampstand(x, y, h, col="#a89060", flame=None):
    o = f'<path d="M{x} {y} V{y-h}" stroke="{col}" stroke-width="10"/><path d="M{x-40} {y} h80" stroke="{col}" stroke-width="10"/>'
    for dx in (-60, -30, 30, 60):
        o += f'<path d="M{x} {y-h*0.4} Q{x+dx} {y-h*0.45} {x+dx} {y-h}" stroke="{col}" stroke-width="7" fill="none"/>'
    for dx in (-60, -30, 0, 30, 60):
        o += f'<rect x="{x+dx-9}" y="{y-h-12}" width="18" height="12" fill="{col}"/>'
        if flame:
            o += f'<ellipse cx="{x+dx}" cy="{y-h-24}" rx="7" ry="12" fill="{flame}"/>'
    return o


def path_road(x0, y0, x1, y1, w0, w1, col="#c8b48e"):
    return (f'<path d="M{x0-w0/2} {y0} C{x0-w0/2+80} {y0-(y0-y1)*0.4} {x1-w1/2-60} {y1+(y0-y1)*0.3} {x1-w1/2} {y1} '
            f'L{x1+w1/2} {y1} C{x1+w1/2-60} {y1+(y0-y1)*0.3} {x0+w0/2+80} {y0-(y0-y1)*0.4} {x0+w0/2} {y0} Z" fill="{col}"/>')


def tower(x, y, w, h, col="#a89a80"):
    return (f'<path d="M{x-w/2} {y} L{x-w*0.42} {y-h} L{x+w*0.42} {y-h} L{x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.46} {y-h} h{w*0.92} v{-14} h{-w*0.92} Z" fill="{shade_hex(col,0.9)}"/>'
            f'<rect x="{x-8}" y="{y-h*0.6}" width="16" height="26" fill="#2a2018"/>' + stones(x, y, w, h * 0.6, 20, [col, shade_hex(col, 0.9), shade_hex(col, 1.05)], int(x)))


def boat(x, y, s=1.0, col="#4a3a2e"):
    return (f'<path d="M{x-90*s} {y} C{x-80*s} {y+30*s} {x+80*s} {y+30*s} {x+100*s} {y-6*s} Z" fill="{col}"/>'
            f'<path d="M{x-90*s} {y} L{x+100*s} {y-6*s}" stroke="{shade_hex(col,1.3)}" stroke-width="{4*s:.1f}"/>'
            f'<path d="M{x} {y} V{y-110*s}" stroke="{col}" stroke-width="{5*s:.1f}"/>')


def fish_fire(x, y, s=1.0):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{150*s}" ry="{70*s}" fill="#ff8a3a" opacity="0.3" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            + stones(x, y + 10 * s, 170 * s, 30 * s, 12, ["#5a5048", "#6a6058", "#4a4038"], 21)
            + "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{r*s}" fill="{c}"/>' for dx, dy, r, c in ((-40, -6, 12, "#e86a2a"), (-10, -10, 14, "#ffb04a"), (22, -4, 12, "#ff8a3a"), (46, -8, 9, "#e8582a")))
            + f'<path d="M{x-50*s} {y-24*s} C{x-20*s} {y-40*s} {x+30*s} {y-40*s} {x+50*s} {y-24*s} L{x+70*s} {y-36*s} L{x+66*s} {y-14*s} L{x+50*s} {y-22*s} C{x+30*s} {y-10*s} {x-20*s} {y-10*s} {x-50*s} {y-24*s} Z" fill="#8a8a8a"/>'
            + f'<ellipse cx="{x-120*s}" cy="{y-6*s}" rx="{36*s}" ry="{18*s}" fill="#c8a06a"/><ellipse cx="{x-120*s}" cy="{y-12*s}" rx="{26*s}" ry="{9*s}" fill="#d8b07a"/>')


def net(x, y, w, h, col="#8a7a5a", fish="#b8c0c4"):
    o = f'<path d="M{x} {y} C{x+w*0.3} {y+h} {x+w*0.7} {y+h} {x+w} {y}" fill="#3a3a3a" opacity="0.3"/>'
    for i in range(0, int(w), 18):
        o += f'<path d="M{x+i} {y} L{x+i+w*0.08} {y+h*0.9}" stroke="{col}" stroke-width="2" opacity="0.7"/>'
    for i in range(14):
        o += f'<ellipse cx="{x+w*0.15+i*w*0.05}" cy="{y+h*0.45+(i%3)*10}" rx="16" ry="5" fill="{fish}" transform="rotate({(i*37)%40-20} {x+w*0.15+i*w*0.05} {y+h*0.45})"/>'
    return o


def basin_table(y):
    return (f'<rect x="120" y="{y-60}" width="840" height="40" rx="10" fill="#6a4a32"/><rect x="160" y="{y-20}" width="30" height="80" fill="#5a3e2a"/><rect x="890" y="{y-20}" width="30" height="80" fill="#5a3e2a"/>'
            + "".join(f'<ellipse cx="{x}" cy="{y-66}" rx="44" ry="14" fill="#c8a06a"/>' for x in (300, 520, 760))
            + f'<ellipse cx="380" cy="{y+230}" rx="140" ry="44" fill="#8a5a3a"/><ellipse cx="380" cy="{y+220}" rx="120" ry="30" fill="#6a8a94"/>'
            + f'<path d="M640 {y+250} C620 {y+160} 640 {y+90} 680 {y+80} C720 {y+90} 740 {y+160} 720 {y+250} Z" fill="#a8643a"/>'
            + f'<path d="M760 {y+250} C780 {y+190} 840 {y+170} 900 {y+180} L920 {y+250} Z" fill="#e8e0d0"/>')

def lamp_row():
    return "".join(f'<ellipse cx="{x}" cy="1180" rx="40" ry="40" fill="#ffd27a" opacity="0.35" filter="url(#b8)" style="mix-blend-mode:screen"/><circle cx="{x}" cy="1180" r="6" fill="#ffe8a8"/><path d="M{x} 1080 V1170" stroke="#3a2a1e" stroke-width="2"/>' for x in (200, 380, 700, 880))


def lamp_on(x, y):
    return (f'<ellipse cx="{x}" cy="{y-40}" rx="200" ry="160" fill="#ffc870" opacity="0.3" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            f'<path d="M{x-40} {y} C{x-40} {y-24} {x+40} {y-24} {x+46} {y-8} L{x+62} {y-14} L{x+54} {y+4} C{x+26} {y+16} {x-26} {y+16} {x-40} {y} Z" fill="#8a5232"/>'
            f'<path d="M{x+60} {y-16} C{x+54} {y-40} {x+68} {y-54} {x+62} {y-72} C{x+78} {y-54} {x+74} {y-32} {x+60} {y-16} Z" fill="#ffd27a"/>')


def prop_lamp(x, y):
    return lamp_on(x, y)


def prop_mat(x, y):
    return f'<rect x="{x-90}" y="{y}" width="180" height="40" rx="18" fill="#b89a5a"/>' + "".join(f'<path d="M{x-80+i*16} {y+4} v32" stroke="#8a6a3a" stroke-width="3"/>' for i in range(11))


def baskets(x, y):
    return (f'<path d="M{x-60} {y-60} L{x+60} {y-60} L{x+46} {y} L{x-46} {y} Z" fill="#a8844a"/>'
            + "".join(f'<path d="M{x-58+i*12} {y-60} L{x-44+i*9} {y}" stroke="#7a5a2e" stroke-width="2"/>' for i in range(10))
            + "".join(f'<ellipse cx="{x-36+i*18}" cy="{y-64}" rx="14" ry="8" fill="#d8b87a"/>' for i in range(5)))


def water_jar(x, y):
    return (f'<path d="M{x-40} {y} C{x-60} {y-60} {x-50} {y-110} {x-20} {y-130} L{x+20} {y-130} C{x+50} {y-110} {x+60} {y-60} {x+40} {y} Z" fill="#b8784a"/>'
            f'<path d="M{x+30} {y-120} C{x+70} {y-110} {x+90} {y-60} {x+96} {y}" stroke="#a8c8d0" stroke-width="10" fill="none" opacity="0.7"/>')


def branches(y0, y1):
    rnd = random.Random(12)
    o = ""
    for _ in range(26):
        x = rnd.uniform(240, 840); y = rnd.uniform(y0, y1 - 20); a = rnd.uniform(-40, 40)
        o += f'<g transform="rotate({a:.0f} {x:.0f} {y:.0f})"><path d="M{x-50:.0f} {y:.0f} h100" stroke="#5a6a3a" stroke-width="3"/>' + "".join(f'<path d="M{x-46+i*9:.0f} {y:.0f} l-6 -12 M{x-46+i*9:.0f} {y:.0f} l-6 12" stroke="#5a6a3a" stroke-width="2"/>' for i in range(11)) + '</g>'
    return o


def embers(x, y):
    return (f'<ellipse cx="{x}" cy="{y}" rx="160" ry="60" fill="#ff7a2a" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            + stones(x, y + 10, 180, 30, 12, ["#3a3430", "#4a4038", "#2e2a26"], 18)
            + "".join(f'<circle cx="{x+dx}" cy="{y+dy}" r="{r}" fill="{c}"/>' for dx, dy, r, c in ((-40, -6, 12, "#e86a2a"), (-10, -10, 14, "#ffb04a"), (22, -4, 12, "#ff8a3a"), (46, -8, 9, "#e8582a"))))


random.seed(120)
HZ = 1300
linen = '<path d="M420 1800 h140 l-10 24 h-140 Z" fill="#efe8da"/><path d="M430 1790 h100" stroke="#d8d0c0" stroke-width="5"/>'
flowers = "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}"/>' for x, y, c in ((150, 1900, "#e8d0d8"), (190, 1880, "#f0e4c0"), (880, 1890, "#e8d0d8"), (930, 1910, "#f0e4c0"), (840, 1920, "#e0e4f0")))
body = (tomb(500, 1880, 360, 360, "#a8a08c", True, "#8a8474") + '<ellipse cx="480" cy="1740" rx="90" ry="110" fill="#fff4dc" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
  + linen + flowers + olive(40, 1990, 620, 380, 201) + olive(1050, 1990, 560, 340, 202))
svg = scene(20, [(0, "#4a5478"), (0.4, "#9aa0b8"), (0.62, "#e8c4bc"), (0.68, "#f6dcc4")], [(0, "#8a8a70"), (1, "#5e604c")], HZ, body,
  glow=(700, HZ-30, 700, "#ffe4c8"), top=stars(20, 30, 300, 201), seed=20, far=("#8a8090", 70), near=("#7a7a70", 30))

(Path(__file__).parent / 'image.svg').write_text(svg)
