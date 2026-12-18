# Draws the 2 Reis 11 background (brief.md in this folder) as SVG.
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


# ---- helpers for the Exodus backgrounds ----
def bricks(x, y, cols, rows, s=1.0, col="#a8744a", line="#6a4428"):
    bw, bh = 44 * s, 18 * s
    return "".join(f'<rect x="{x + c*bw + (r % 2) * bw/2:.0f}" y="{y - (r+1)*bh:.0f}" width="{bw-3*s:.0f}" height="{bh-3*s:.0f}" fill="{col}" stroke="{line}" stroke-width="{1.5*s:.1f}"/>'
                   for r in range(rows) for c in range(cols - (r % 2)))


def brick_rows(x0, x1, y, n, s=1.0, col="#b4845a", seed=3):
    """Bricks laid flat on the ground to dry, in perspective rows."""
    rnd = random.Random(seed)
    out = ""
    for r in range(n):
        yy = y + r * 26 * s; k = 1 + r * 0.25
        for xx in range(int(x0), int(x1), int(40 * s * k)):
            out += f'<rect x="{xx}" y="{yy:.0f}" width="{30*s*k:.0f}" height="{9*s*k:.0f}" fill="{col}" opacity="{rnd.uniform(0.75, 1):.2f}"/>'
    return out


def adobe_wall(x, y, w, h, col="#a88a64", dark="#6a5640"):
    s = f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/>'
    s += "".join(f'<path d="M{x} {y-h+i*16} h{w}" stroke="{dark}" stroke-width="1.5" opacity="0.4"/>' for i in range(1, int(h/16)))
    s += f'<path d="M{x+w*0.7} {y-h} l20 -30 l30 30 Z" fill="{col}"/>'
    return s


def papyrus(x0, x1, y, h, n, col="#5a6a34", head="#7a8a44", seed=9):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); hh = h * rnd.uniform(0.6, 1.1); lean = rnd.uniform(-30, 30)
        tx, ty = x + lean, y - hh
        out += f'<path d="M{x:.0f} {y} Q{x+lean*0.3:.0f} {y-hh*0.6:.0f} {tx:.0f} {ty:.0f}" stroke="{col}" stroke-width="4" fill="none"/>'
        out += "".join(f'<path d="M{tx:.0f} {ty:.0f} l{28*math.cos(math.radians(a)):.0f} {28*math.sin(math.radians(a)):.0f}" stroke="{head}" stroke-width="2.5"/>' for a in range(-170, -5, 14))
    return out


def basket(x, y, s=1.0):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{24*s}" fill="#6a4a26"/>'
            f'<path d="M{x-70*s} {y} C{x-70*s} {y-36*s} {x+70*s} {y-36*s} {x+70*s} {y} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-60*s+i*12*s} {y-22*s} q4 10 0 20" stroke="#5a3a1a" stroke-width="2" fill="none"/>' for i in range(11)))


def bush_fire(x, y, s=1.0, seed=5):
    rnd = random.Random(seed)
    glow = f'<circle cx="{x}" cy="{y-80*s}" r="{260*s}" fill="#ffb060" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    bush = "".join(f'<path d="M{x} {y} q{rnd.uniform(-60,60)*s:.0f} {-rnd.uniform(40,90)*s:.0f} {rnd.uniform(-90,90)*s:.0f} {-rnd.uniform(80,140)*s:.0f}" stroke="#3a2a1e" stroke-width="{5*s:.1f}" fill="none"/>' for _ in range(14))
    flames = "".join(f'<path d="M{x+dx*s} {y-30*s} C{x+dx*s-24*s} {y-80*s} {x+dx*s-4*s} {y-120*s} {x+dx*s+4*s} {y-(150+rnd.uniform(0,60))*s:.0f} C{x+dx*s+22*s} {y-110*s} {x+dx*s+26*s} {y-70*s} {x+dx*s} {y-30*s} Z" fill="{c}" opacity="0.85"/>'
                     for dx, c in ((-60, "#e8803a"), (40, "#e8803a"), (-20, "#f4b050"), (10, "#fbe0a0")))
    return glow + bush + f'<g filter="url(#b3)">{flames}</g>'


def peak(cx, y, w, h, col, seed=1, snow=None):
    rnd = random.Random(seed)
    pts = [(cx - w, y)]
    for i in range(1, 12):
        t = i / 12; xx = cx - w + 2 * w * t
        yy = y - h * (1 - abs(2 * t - 1) ** 1.3) + rnd.uniform(-h * 0.05, h * 0.05)
        pts.append((xx, yy))
    pts.append((cx + w, y))
    return f'<polygon points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="{col}"/>'


def lightning(x, y, ln, seed=1, col="#fff6d8"):
    rnd = random.Random(seed)
    pts = [(x, y)]
    for _ in range(7):
        x += rnd.uniform(-40, 40); y += ln / 7; pts.append((x, y))
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
    return f'<path d="{d}" stroke="{col}" stroke-width="10" fill="none" opacity="0.3" filter="url(#b8)"/><path d="{d}" stroke="{col}" stroke-width="3" fill="none" opacity="0.8"/>'


def rain(x0, x1, y0, y1, n, col="#e8eef4", slant=-20, seed=2, op=0.35, ln=30):
    rnd = random.Random(seed)
    return "".join(f'<path d="M{rnd.uniform(x0,x1):.0f} {rnd.uniform(y0,y1):.0f} l{slant*ln/30:.0f} {ln}" stroke="{col}" stroke-width="2" opacity="{op}"/>' for _ in range(n))


def swarm(cx, cy, rx, ry, n, col="#2a2216", seed=4, r=2.2):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        a = rnd.uniform(0, 6.28); k = rnd.random() ** 0.5
        out += f'<circle cx="{cx+math.cos(a)*rx*k:.0f}" cy="{cy+math.sin(a)*ry*k:.0f}" r="{rnd.uniform(r*0.5, r):.1f}" fill="{col}" opacity="{rnd.uniform(0.3, 0.8):.2f}"/>'
    return out


def pylon(x, y, w, h, col="#b8a07a", dark="#8a7656"):
    tw = w * 0.42
    s = ""
    for xx in (x - w/2, x + w/2 - tw):
        s += f'<path d="M{xx} {y} L{xx+tw*0.08} {y-h} L{xx+tw*0.92} {y-h} L{xx+tw} {y} Z" fill="{col}"/>'
        s += f'<path d="M{xx+tw*0.08} {y-h} L{xx+tw*0.92} {y-h}" stroke="{dark}" stroke-width="8"/>'
    s += f'<rect x="{x-w*0.08}" y="{y-h*0.62}" width="{w*0.16}" height="{h*0.62}" fill="{dark}"/>'
    s += f'<rect x="{x-w*0.05}" y="{y-h*0.45}" width="{w*0.1}" height="{h*0.45}" fill="#2a2218"/>'
    return s


def tablets(x, y, s=1.0, col="#a8a090", edge="#6a6458"):
    out = ""
    for dx in (-48, 48):
        cx = x + dx * s
        out += (f'<path d="M{cx-42*s} {y} L{cx-42*s} {y-100*s} C{cx-42*s} {y-140*s} {cx+42*s} {y-140*s} {cx+42*s} {y-100*s} L{cx+42*s} {y} Z" fill="{col}" stroke="{edge}" stroke-width="{3*s:.1f}"/>')
    return out


def ark(x, y, s=1.0):
    gold, dark = "#c8a04a", "#8a6a2a"
    out = f'<rect x="{x-110*s}" y="{y-80*s}" width="{220*s}" height="{80*s}" fill="{gold}"/>'
    out += f'<rect x="{x-118*s}" y="{y-92*s}" width="{236*s}" height="{14*s}" fill="#d8b860"/>'
    out += f'<path d="M{x-160*s} {y-30*s} H{x+160*s}" stroke="{dark}" stroke-width="{8*s}" stroke-linecap="round"/>'
    for sg in (-1, 1):  # cherub wings in silhouette, no faces
        out += f'<path d="M{x+sg*70*s} {y-92*s} C{x+sg*60*s} {y-150*s} {x+sg*20*s} {y-180*s} {x+sg*6*s} {y-150*s} C{x+sg*30*s} {y-140*s} {x+sg*40*s} {y-110*s} {x+sg*40*s} {y-92*s} Z" fill="#d8b860"/>'
    out += f'<circle cx="{x}" cy="{y-120*s}" r="{220*s}" fill="#ffe0a0" opacity="0.25" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return out


def altar(x, y, s=1.0, col="#9a6a3a", top="#b0804a", fire=True):
    out = f'<rect x="{x-80*s}" y="{y-110*s}" width="{160*s}" height="{110*s}" fill="{col}"/>'
    out += f'<path d="M{x-80*s} {y-55*s} H{x+80*s}" stroke="#6a4420" stroke-width="{6*s}"/>'
    for sg in (-1, 1):
        out += f'<path d="M{x+sg*80*s} {y-110*s} l{-sg*14*s} {-22*s} l{-sg*10*s} {22*s} Z" fill="{top}"/>'
    if fire:
        out += smoke(x, y - 115 * s, 520 * s, 30 * s)
        out += f'<path d="M{x-30*s} {y-110*s} C{x-30*s} {y-150*s} {x} {y-160*s} {x+4*s} {y-190*s} C{x+30*s} {y-150*s} {x+34*s} {y-130*s} {x+30*s} {y-110*s} Z" fill="#f0a050" opacity="0.8"/>'
    return out


def lampstand(x, y, s=1.0, col="#c8a04a"):
    out = f'<path d="M{x} {y} V{y-260*s}" stroke="{col}" stroke-width="{10*s}"/>'
    out += f'<path d="M{x-50*s} {y} L{x+50*s} {y} L{x+20*s} {y-30*s} L{x-20*s} {y-30*s} Z" fill="{col}"/>'
    for k in (1, 2, 3):
        r = 46 * k * s
        out += f'<path d="M{x-r} {y-260*s} C{x-r} {y-260*s+r*1.1} {x+r} {y-260*s+r*1.1} {x+r} {y-260*s}" stroke="{col}" stroke-width="{8*s}" fill="none"/>'
    for k in range(-3, 4):
        fx = x + 46 * k * s
        out += f'<circle cx="{fx}" cy="{y-275*s}" r="{30*s}" fill="#ffd890" opacity="0.4" filter="url(#b8)"/>'
        out += f'<path d="M{fx} {y-264*s} C{fx-8*s} {y-276*s} {fx} {y-290*s} {fx} {y-296*s} C{fx+8*s} {y-284*s} {fx+8*s} {y-274*s} {fx} {y-264*s} Z" fill="#ffe8a8"/>'
    return out


def curtain(x, y, w, h, cols, n=8):
    sw = w / n
    out = "".join(f'<rect x="{x+i*sw:.0f}" y="{y-h}" width="{sw+1:.0f}" height="{h}" fill="{cols[i % len(cols)]}"/>' for i in range(n))
    out += "".join(f'<path d="M{x+i*sw/2:.0f} {y-h} V{y}" stroke="#000" stroke-width="3" opacity="0.12"/>' for i in range(0, n * 2, 2))
    return out


def linen_fence(x0, x1, y, h, posts=12, col="#ece6d8", post="#8a6a3a"):
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    step = (x1 - x0) / posts
    out += "".join(f'<rect x="{x0+i*step-4:.0f}" y="{y-h-10}" width="8" height="{h+10}" fill="{post}"/>' for i in range(posts + 1))
    return out


def tabernacle(x, y, s=1.0, glow=None):
    out = linen_fence(x - 300 * s, x + 300 * s, y, 60 * s, 14)
    out += f'<rect x="{x-120*s}" y="{y-170*s}" width="{240*s}" height="{140*s}" fill="#4a3a34"/>'
    out += f'<path d="M{x-130*s} {y-170*s} L{x} {y-220*s} L{x+130*s} {y-170*s} Z" fill="#5a4038"/>'
    out += curtain(x - 50 * s, y - 30 * s, 100 * s, 110 * s, ["#3a4a8a", "#6a3a7a", "#9a3a3a"], 6)
    if glow:
        out += f'<ellipse cx="{x}" cy="{y-330*s}" rx="{260*s}" ry="{150*s}" fill="{glow}" opacity="0.55" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return out


def cloud_pillar(x, y0, y1, w, col="#f4ece0", fire=None, seed=6):
    rnd = random.Random(seed)
    out = ""
    yy = y0
    while yy > y1:
        rr = w * rnd.uniform(0.4, 0.6)
        out += f'<circle cx="{x+rnd.uniform(-w*0.2, w*0.2):.0f}" cy="{yy:.0f}" r="{rr:.0f}" fill="{col}" opacity="0.6"/>'
        yy -= rr * 0.7
    g = f'<g filter="url(#b20)">{out}</g>'
    if fire:
        g += f'<ellipse cx="{x}" cy="{(y0+y1)/2}" rx="{w*0.5}" ry="{(y0-y1)/2}" fill="{fire}" opacity="0.45" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return g


def water_wall(x0, x1, y0, y1, col="#2e5a64", hl="#8ab8bc", seed=8):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{col}"/>'
    out += "".join(f'<path d="M{x0} {rnd.uniform(y0, y1):.0f} q{(x1-x0)*0.5:.0f} {rnd.uniform(-20, 20):.0f} {x1-x0} 0" stroke="{hl}" stroke-width="3" fill="none" opacity="{rnd.uniform(0.15, 0.4):.2f}"/>' for _ in range(30))
    top = "".join(f'<circle cx="{x:.0f}" cy="{y0+rnd.uniform(-10,10):.0f}" r="{rnd.uniform(14,28):.0f}" fill="#e8f2f0" opacity="0.6"/>' for x in range(int(x0), int(x1), 22))
    return out + f'<g filter="url(#b3)">{top}</g>'


def frogs(x0, x1, y0, y1, n, col="#4a5a2a", seed=7):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); k = 0.6 + (y - y0) / max(1, (y1 - y0)) * 0.8
        out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{14*k:.0f}" ry="{9*k:.0f}" fill="{col}"/><circle cx="{x-6*k:.0f}" cy="{y-7*k:.0f}" r="{3.5*k:.1f}" fill="{col}"/><circle cx="{x+6*k:.0f}" cy="{y-7*k:.0f}" r="{3.5*k:.1f}" fill="{col}"/>'
    return out


def calf(x, y, s=1.0, col="#d4a840"):
    return (f'<ellipse cx="{x}" cy="{y-60*s}" rx="{60*s}" ry="{30*s}" fill="{col}"/>'
            + "".join(f'<rect x="{x+dx*s}" y="{y-40*s}" width="{10*s}" height="{40*s}" fill="{col}"/>' for dx in (-48, -26, 18, 40))
            + f'<path d="M{x+50*s} {y-74*s} L{x+82*s} {y-100*s} L{x+96*s} {y-78*s} L{x+66*s} {y-52*s} Z" fill="{col}"/>'
            + f'<path d="M{x+80*s} {y-100*s} q-6 -20 6 -26 M{x+90*s} {y-98*s} q10 -18 22 -14" stroke="{col}" stroke-width="{5*s}" fill="none"/>'
            + f'<circle cx="{x}" cy="{y-60*s}" r="{160*s}" fill="#ffd070" opacity="0.25" filter="url(#b20)" style="mix-blend-mode:screen"/>')


def breastplate(x, y, s=1.0):
    gems = ["#a83a3a", "#3a8a5a", "#d8b44a", "#3a5aa8", "#8a3a8a", "#c87a3a", "#3a8a8a", "#e8e0d0", "#6a8a3a", "#b85a6a", "#5a6aa8", "#a8a83a"]
    out = f'<rect x="{x-70*s}" y="{y-180*s}" width="{140*s}" height="{170*s}" rx="{8*s}" fill="#c8a04a"/>'
    out += "".join(f'<rect x="{x-56*s+(i%3)*40*s}" y="{y-166*s+(i//3)*40*s}" width="{30*s}" height="{30*s}" rx="{5*s}" fill="{c}"/>' for i, c in enumerate(gems))
    out += f'<path d="M{x-60*s} {y-180*s} C{x-80*s} {y-260*s} {x-100*s} {y-300*s} {x-120*s} {y-320*s} M{x+60*s} {y-180*s} C{x+80*s} {y-260*s} {x+100*s} {y-300*s} {x+120*s} {y-320*s}" stroke="#d8b44a" stroke-width="{4*s}" fill="none"/>'
    return out


def robe_fold(x, y, w, h, col="#2e3e8a"):
    out = f'<path d="M{x-w/2} {y} L{x-w/2+20} {y-h} L{x+w/2-20} {y-h} L{x+w/2} {y} Z" fill="{col}"/>'
    for i in range(int(w / 40)):
        xx = x - w / 2 + 20 + i * 40
        out += f'<circle cx="{xx}" cy="{y-10}" r="9" fill="#9a3a5a"/><circle cx="{xx+20}" cy="{y-8}" r="7" fill="#d8b44a"/>'
    return out


def laver(x, y, s=1.0):
    return (f'<path d="M{x-24*s} {y} L{x-14*s} {y-70*s} L{x+14*s} {y-70*s} L{x+24*s} {y} Z" fill="#9a6a3a"/>'
            f'<ellipse cx="{x}" cy="{y-80*s}" rx="{90*s}" ry="{26*s}" fill="#a8743e"/><ellipse cx="{x}" cy="{y-86*s}" rx="{76*s}" ry="{16*s}" fill="#9ab0b0"/>')


def manna(x0, x1, y0, y1, n, seed=3):
    rnd = random.Random(seed)
    return "".join(f'<circle cx="{rnd.uniform(x0,x1):.0f}" cy="{(yy:=rnd.uniform(y0,y1)):.0f}" r="{1.2+(yy-y0)/(y1-y0)*3:.1f}" fill="#fbf8ee" opacity="{rnd.uniform(0.5,0.95):.2f}"/>' for _ in range(n))


def house(x, y, w, h, col="#a8906e", door=None):
    s = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x-w/2-4}" y="{y-h-8}" width="{w+8}" height="10" fill="{shade_hex(col, 0.8)}"/>'
    s += f'<rect x="{x-w*0.12}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{door or "#2a2018"}"/>'
    return s


def acacia(x, y, s=1.0, col="#4a5a34", trunk="#4a3a2a"):
    return (f'<path d="M{x} {y} L{x+4*s} {y-80*s} L{x-40*s} {y-130*s} M{x+4*s} {y-80*s} L{x+50*s} {y-126*s}" stroke="{trunk}" stroke-width="{7*s}" fill="none"/>'
            f'<ellipse cx="{x+4*s}" cy="{y-140*s}" rx="{110*s}" ry="{22*s}" fill="{col}" filter="url(#leaf)"/>')


def prop_lamp(x, y):
    return (f'<circle cx="{x}" cy="{y-60}" r="160" fill="#ffc870" opacity="0.35" filter="url(#b20)" style="mix-blend-mode:screen"/>'
            f'<path d="M{x-50} {y} C{x-50} {y-30} {x+50} {y-30} {x+56} {y-10} L{x+76} {y-16} L{x+66} {y+6} C{x+34} {y+22} {x-34} {y+22} {x-50} {y} Z" fill="#8a5a32"/>'
            f'<path d="M{x+72} {y-18} C{x+66} {y-48} {x+82} {y-64} {x+76} {y-86} C{x+96} {y-64} {x+90} {y-38} {x+72} {y-18} Z" fill="#ffd27a"/>')


# ---- helpers for the Leviticus backgrounds ----
def dove(x, y, s=1.0, col="#b8b4ac"):
    return (f'<ellipse cx="{x}" cy="{y-16*s}" rx="{26*s}" ry="{15*s}" fill="{col}"/><circle cx="{x+22*s}" cy="{y-30*s}" r="{9*s}" fill="{col}"/>'
            f'<path d="M{x+30*s} {y-30*s} l{7*s} {2*s} l{-7*s} {2*s} Z" fill="#8a6a4a"/><path d="M{x-24*s} {y-18*s} l{-22*s} {-6*s} l{4*s} {12*s} Z" fill="{shade_hex(col,0.8)}"/>'
            f'<path d="M{x-8*s} {y-24*s} C{x} {y-34*s} {x+12*s} {y-28*s} {x+14*s} {y-18*s}" stroke="{shade_hex(col,0.75)}" stroke-width="{2*s:.1f}" fill="none"/>')


def lamb(x, y, s=1.0, col="#ece6d8"):
    wool = "".join(f'<circle cx="{x+dx*s}" cy="{y+dy*s}" r="{14*s}" fill="{col}"/>' for dx, dy in ((-30, -40), (-12, -46), (6, -44), (22, -38), (-22, -28), (0, -30), (18, -26)))
    return (''.join(f'<rect x="{x+dx*s}" y="{y-24*s}" width="{6*s}" height="{24*s}" fill="#5a4a3a"/>' for dx in (-28, -16, 10, 22))
            + wool + f'<ellipse cx="{x+42*s}" cy="{y-46*s}" rx="{13*s}" ry="{9*s}" fill="#3a302a"/>')


def goat(x, y, s=1.0, col="#2e2622"):
    return (f'<path d="M{x-40*s} {y-50*s} C{x-40*s} {y-66*s} {x+26*s} {y-68*s} {x+32*s} {y-54*s} L{x+48*s} {y-74*s} L{x+56*s} {y-66*s} L{x+50*s} {y-52*s} L{x+36*s} {y-40*s} L{x+30*s} {y} L{x+24*s} {y} L{x+22*s} {y-34*s} L{x-28*s} {y-34*s} L{x-30*s} {y} L{x-36*s} {y} L{x-40*s} {y-36*s} Z" fill="{col}"/>'
            f'<path d="M{x+48*s} {y-74*s} C{x+40*s} {y-96*s} {x+26*s} {y-100*s} {x+20*s} {y-92*s}" stroke="{col}" stroke-width="{4*s:.1f}" fill="none"/>'
            f'<path d="M{x+52*s} {y-56*s} l{-2*s} {14*s}" stroke="{col}" stroke-width="{3*s:.1f}"/>')


def gazelle(x, y, s=1.0, col="#a87a4a"):
    return (f'<path d="M{x-30*s} {y-40*s} C{x-30*s} {y-52*s} {x+20*s} {y-54*s} {x+24*s} {y-44*s} L{x+34*s} {y-70*s} L{x+42*s} {y-66*s} L{x+32*s} {y-38*s} L{x+26*s} {y} L{x+22*s} {y} L{x+18*s} {y-30*s} L{x-20*s} {y-30*s} L{x-24*s} {y} L{x-28*s} {y} Z" fill="{col}"/>'
            f'<path d="M{x+36*s} {y-70*s} q-4 {-20*s} 4 {-30*s} M{x+40*s} {y-68*s} q2 {-20*s} 10 {-28*s}" stroke="#3a2a1a" stroke-width="{2.5*s:.1f}" fill="none"/>')


def fish(x, y, s=1.0, col="#7a8a94"):
    return f'<ellipse cx="{x}" cy="{y}" rx="{24*s}" ry="{9*s}" fill="{col}" opacity="0.7"/><path d="M{x-22*s} {y} l{-14*s} {-9*s} l0 {18*s} Z" fill="{col}" opacity="0.7"/>'


def bowl(x, y, s=1.0, col="#a8643a", fill="#f0e8d4"):
    return (f'<ellipse cx="{x}" cy="{y-30*s}" rx="{70*s}" ry="{16*s}" fill="{fill}"/>'
            f'<path d="M{x-70*s} {y-30*s} C{x-64*s} {y+4*s} {x+64*s} {y+4*s} {x+70*s} {y-30*s} C{x+40*s} {y-20*s} {x-40*s} {y-20*s} {x-70*s} {y-30*s} Z" fill="{col}"/>')


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


def basket_bread(x, y, s=1.0):
    return (f'<path d="M{x-90*s} {y-60*s} L{x-70*s} {y} L{x+70*s} {y} L{x+90*s} {y-60*s} Z" fill="#8a6434"/>'
            + "".join(f'<path d="M{x-80*s+i*16*s} {y-56*s} l{4*s} {54*s}" stroke="#5a3a1a" stroke-width="{2*s:.1f}"/>' for i in range(11))
            + loaves(x + 40 * s, y - 66 * s, 4, 0.9 * s))


def horn(x, y, s=1.0, col="#d8c49a"):
    return (f'<path d="M{x} {y} C{x+40*s} {y-10*s} {x+90*s} {y-40*s} {x+110*s} {y-100*s} L{x+128*s} {y-96*s} C{x+110*s} {y-30*s} {x+50*s} {y+14*s} {x} {y+18*s} Z" fill="{col}"/>'
            f'<path d="M{x+20*s} {y+4*s} l{8*s} {12*s} M{x+50*s} {y-8*s} l{8*s} {12*s} M{x+80*s} {y-30*s} l{10*s} {10*s}" stroke="{shade_hex(col,0.7)}" stroke-width="{3*s:.1f}"/>')


def censer(x, y, s=1.0, ang=0, col="#9a6a3a"):
    return (f'<g transform="rotate({ang} {x} {y})"><ellipse cx="{x}" cy="{y}" rx="{40*s}" ry="{14*s}" fill="{col}"/>'
            f'<path d="M{x+40*s} {y} L{x+130*s} {y-8*s}" stroke="{col}" stroke-width="{8*s:.1f}" stroke-linecap="round"/></g>'
            + "".join(f'<circle cx="{x+dx*s}" cy="{y+12*s}" r="{5*s}" fill="#e87a3a" opacity="0.8"/>' for dx in (-60, -40, 30, 60, 80)))


def sheaf(x, y, s=1.0, col="#d8b464"):
    out = "".join(f'<path d="M{x} {y} L{x+dx*s} {y-180*s}" stroke="{col}" stroke-width="{4*s:.1f}"/><ellipse cx="{x+dx*s}" cy="{y-190*s}" rx="{6*s}" ry="{18*s}" fill="{col}"/>' for dx in range(-40, 44, 10))
    return out + f'<path d="M{x-24*s} {y-70*s} H{x+24*s}" stroke="#8a6a2a" stroke-width="{8*s:.1f}"/>'


def garment(x, y, w, h, col="#e4dcc8"):
    return (f'<path d="M{x-w/2-40} {y-h-10} L{x+w/2+40} {y-h-10}" stroke="#4a3a2a" stroke-width="4"/>'
            f'<path d="M{x-w/2} {y-h} L{x+w/2} {y-h} L{x+w/2-10} {y} L{x-w/2+10} {y} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x-w/2+i*w/6:.0f} {y-h} V{y}" stroke="#000" stroke-width="2" opacity="0.1"/>' for i in range(1, 6)))


def stream(x0, x1, y, col="#8ab0bc"):
    return (f'<path d="M{x0} {y} C{(x0+x1)/2} {y-30} {(x0+x1)/2} {y+30} {x1} {y} L{x1} {y+50} C{(x0+x1)/2} {y+80} {(x0+x1)/2} {y+20} {x0} {y+50} Z" fill="{col}"/>'
            + "".join(f'<path d="M{x0+i*60} {y+25} q20 -6 40 0" stroke="#e8f2f4" stroke-width="2" fill="none" opacity="0.5"/>' for i in range(int((x1-x0)/60))))


def ruins(x, y, s=1.0, col="#8a8070"):
    return "".join(f'<rect x="{x+dx*s}" y="{y-h*s}" width="{30*s}" height="{h*s}" fill="{col}"/>' for dx, h in ((0, 80), (40, 40), (80, 110), (130, 30), (170, 60))) + f'<rect x="{x-20*s}" y="{y-8*s}" width="{240*s}" height="{8*s}" fill="{col}"/>'


def fold(x, y, w, h, col="#8a8070"):
    return "".join(f'<ellipse cx="{x - w/2 + i*w/14:.0f}" cy="{y - (i%2)*6}" rx="{w/24:.0f}" ry="{h/2:.0f}" fill="{shade_hex(col, 0.9 + (i%3)*0.08)}"/>' for i in range(15))

# ---- helpers for the Numbers backgrounds ----
def banner(x, y, h, col, s=1.0):
    return (f'<path d="M{x} {y} V{y-h}" stroke="#4a3a2a" stroke-width="{6*s:.1f}"/>'
            f'<path d="M{x} {y-h} L{x+70*s} {y-h+14*s} L{x+60*s} {y-h+40*s} L{x} {y-h+50*s} Z" fill="{col}" opacity="0.9"/>')


def trumpet(x, y, s=1.0, ang=0, col="#cfd2d4"):
    return (f'<g transform="rotate({ang} {x} {y})"><path d="M{x} {y-5*s} L{x+260*s} {y-8*s} L{x+300*s} {y-40*s} L{x+300*s} {y+40*s} L{x+260*s} {y+8*s} L{x} {y+5*s} Z" fill="{col}"/>'
            f'<rect x="{x-10*s}" y="{y-8*s}" width="{16*s}" height="{16*s}" rx="3" fill="#a8acb0"/><path d="M{x+120*s} {y-7*s} V{y+7*s}" stroke="#a8acb0" stroke-width="{6*s:.1f}"/></g>')


def serpent_pole(x, y, h, s=1.0, col="#b07a3a"):
    out = f'<path d="M{x} {y} V{y-h}" stroke="#5a3a1e" stroke-width="{14*s:.1f}" stroke-linecap="round"/>'
    out += f'<path d="M{x-80*s} {y-h+40*s} H{x+80*s}" stroke="#5a3a1e" stroke-width="{10*s:.1f}" stroke-linecap="round"/>'
    pts = " ".join(f"{x + 34*s*math.sin(t/3):.0f},{y-h+70*s + t*16*s:.0f}" for t in range(0, 22))
    out += f'<polyline points="{pts}" stroke="{col}" stroke-width="{16*s:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    out += f'<path d="M{x-20*s} {y-h+60*s} C{x-40*s} {y-h+30*s} {x+10*s} {y-h+10*s} {x+40*s} {y-h+40*s} L{x+56*s} {y-h+50*s} L{x+36*s} {y-h+62*s} Z" fill="{col}"/>'
    out += f'<circle cx="{x}" cy="{y-h+80*s}" r="{180*s}" fill="#ffc070" opacity="0.25" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return out


def almond_rod(x, y, h, s=1.0):
    out = f'<path d="M{x} {y} C{x-8*s} {y-h*0.5} {x+10*s} {y-h*0.8} {x} {y-h}" stroke="#6a4a2a" stroke-width="{12*s:.1f}" fill="none" stroke-linecap="round"/>'
    rnd = random.Random(17)
    for k in range(12):
        yy = y - h * (0.35 + 0.65 * k / 12); xx = x + rnd.uniform(-10, 10) * s; a = -1 if k % 2 else 1
        out += f'<ellipse cx="{xx + a*22*s:.0f}" cy="{yy:.0f}" rx="{16*s:.0f}" ry="{8*s:.0f}" fill="#7a9a4a" transform="rotate({a*30} {xx + a*22*s:.0f} {yy:.0f})"/>'
        if k % 3 == 0:
            out += "".join(f'<circle cx="{xx + a*8*s + dx*s:.0f}" cy="{yy - 10*s + dy*s:.0f}" r="{7*s:.0f}" fill="#f6e8ec"/>' for dx, dy in ((0, 0), (8, 6), (-6, 8), (4, -8)))
        if k % 3 == 1:
            out += f'<ellipse cx="{xx - a*14*s:.0f}" cy="{yy+6*s:.0f}" rx="{10*s:.0f}" ry="{14*s:.0f}" fill="#9aa86a"/>'
    out += f'<circle cx="{x}" cy="{y-h*0.6}" r="{260*s}" fill="#fff0c8" opacity="0.25" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return out


def birds(cx, cy, rx, ry, n, col="#5a4a3a", seed=4, s=1.0):
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x = cx + rnd.uniform(-rx, rx); y = cy + rnd.uniform(-ry, ry); k = rnd.uniform(0.6, 1.3) * s
        out += f'<path d="M{x-14*k:.0f} {y:.0f} q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0 q{7*k:.0f} {-8*k:.0f} {14*k:.0f} 0" stroke="{col}" stroke-width="{2.5*k:.1f}" fill="none"/>'
    return out


def crack(x0, x1, y, col="#120c0a"):
    rnd = random.Random(16)
    pts_top = []; pts_bot = []
    n = 12
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; w = 40 * math.sin(math.pi * i / n) + 4
        yy = y + rnd.uniform(-20, 20)
        pts_top.append(f"{x:.0f},{yy - w/2:.0f}"); pts_bot.append(f"{x:.0f},{yy + w/2:.0f}")
    return f'<polygon points="{" ".join(pts_top + pts_bot[::-1])}" fill="{col}"/>'


def wall_path(x0, x1, y, h, col="#9a8a70", seed=3):
    rnd = random.Random(seed)
    out = f'<rect x="{x0}" y="{y-h}" width="{x1-x0}" height="{h}" fill="{col}"/>'
    for r in range(int(h / 34)):
        yy = y - h + r * 34
        out += f'<path d="M{x0} {yy} H{x1}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
        for xx in range(int(x0) + (r % 2) * 30, int(x1), 60):
            out += f'<path d="M{xx} {yy} V{yy+34}" stroke="{shade_hex(col, 0.7)}" stroke-width="2"/>'
    return out


def rock(x, y, w, h, col="#9a7a5a"):
    return (f'<path d="M{x-w/2} {y} C{x-w/2} {y-h*0.6} {x-w*0.3} {y-h} {x} {y-h} C{x+w*0.35} {y-h} {x+w/2} {y-h*0.5} {x+w/2} {y} Z" fill="{col}"/>'
            f'<path d="M{x-w*0.2} {y-h*0.7} L{x-w*0.05} {y-h*0.4} L{x+w*0.15} {y-h*0.6}" stroke="{shade_hex(col,0.7)}" stroke-width="4" fill="none"/>')


def cow(x, y, s=1.0, col="#a8442a"):
    return quad(x, y, s, col, "cow")


def spoils(x, y, s=1.0):
    out = ""
    for i in range(14):
        xx = x + (i % 7 - 3) * 34 * s; yy = y - (i // 7) * 22 * s
        out += f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{14*s:.0f}" fill="none" stroke="#e0b848" stroke-width="{5*s:.1f}"/>'
    out += f'<ellipse cx="{x}" cy="{y+16*s}" rx="{150*s}" ry="{22*s}" fill="#8a6a3a"/>'
    return out


# ---- helpers for the Kings backgrounds ----
def cedar(x, y, h, w, col="#3e5440", trunk="#4e3c2c", seed=1):
    """Cedar of Lebanon: flat, layered branches."""
    rnd = random.Random(seed)
    s = f'<path d="M{x-w*0.05} {y} L{x-w*0.02} {y-h} L{x+w*0.02} {y-h} L{x+w*0.05} {y} Z" fill="{trunk}"/>'
    g = ""
    for i in range(8):
        t = i / 7
        yy = y - h * (0.32 + 0.66 * t); ww = w * (0.5 - 0.36 * t) * rnd.uniform(0.85, 1.1); dx = rnd.uniform(-0.06, 0.06) * w
        g += f'<ellipse cx="{x+dx:.0f}" cy="{yy:.0f}" rx="{ww:.0f}" ry="{h*0.042:.0f}" fill="{shade_hex(col, rnd.uniform(0.85, 1.2))}"/>'
    return s + f'<g filter="url(#leaf)">{g}</g>'


def temple(x, y, s=1.0, col="#e0d2b0", dark="#8a7450", bronze="#a8743a", pillars=True, glow=None):
    """Long-room temple seen from the front, with side chambers and two free-standing bronze pillars."""
    o = ""
    if glow:
        o += glow_at(x, y - 200 * s, 520 * s, 460 * s, glow, 0.8)
    o += f'<rect x="{x-230*s}" y="{y-170*s}" width="{460*s}" height="{170*s}" fill="{shade_hex(col,0.86)}"/>'
    o += f'<rect x="{x-150*s}" y="{y-330*s}" width="{300*s}" height="{330*s}" fill="{col}"/><rect x="{x-162*s}" y="{y-344*s}" width="{324*s}" height="{20*s}" fill="{shade_hex(col,0.8)}"/>'
    o += "".join(f'<path d="M{x-150*s} {y-k*40*s} H{x+150*s}" stroke="{dark}" stroke-width="1.5" opacity="0.3"/>' for k in range(1, 8))
    o += f'<rect x="{x-60*s}" y="{y-230*s}" width="{120*s}" height="{230*s}" fill="{shade_hex(dark,0.7)}"/><rect x="{x-48*s}" y="{y-218*s}" width="{46*s}" height="{218*s}" fill="#b08a3e"/><rect x="{x+2*s}" y="{y-218*s}" width="{46*s}" height="{218*s}" fill="#a47e36"/>'
    for k in range(3):
        o += f'<rect x="{x-(190+k*24)*s}" y="{y+k*14*s}" width="{(380+k*48)*s}" height="{15*s}" fill="{shade_hex(col,0.94-k*0.06)}"/>'
    if pillars:
        for sg in (-1, 1):
            o += bronze_pillar(x + sg * 104 * s, y, 250 * s, 30 * s, bronze)
    return o


def bronze_pillar(x, y, h, w, col="#a8743a"):
    o = f'<rect x="{x-w/2}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/><rect x="{x+w*0.14}" y="{y-h}" width="{w*0.3}" height="{h}" fill="#000" opacity="0.14"/><rect x="{x-w*0.36}" y="{y-h}" width="{w*0.14}" height="{h}" fill="#fff0c8" opacity="0.25"/>'
    o += f'<rect x="{x-w*0.7}" y="{y-w*0.4}" width="{w*1.4}" height="{w*0.4}" fill="{shade_hex(col,0.8)}"/>'
    o += f'<path d="M{x-w*0.5} {y-h} C{x-w*1.1} {y-h-w*0.5} {x-w*1.1} {y-h-w*1.3} {x-w*0.7} {y-h-w*1.7} L{x+w*0.7} {y-h-w*1.7} C{x+w*1.1} {y-h-w*1.3} {x+w*1.1} {y-h-w*0.5} {x+w*0.5} {y-h} Z" fill="{shade_hex(col,1.12)}"/>'
    o += "".join(f'<circle cx="{x-w*0.8+i*w*0.4:.1f}" cy="{y-h-w*0.25:.1f}" r="{w*0.17:.1f}" fill="{shade_hex(col,0.72)}"/>' for i in range(5))
    return o


def bronze_sea(x, y, s=1.0, col="#a8743a"):
    """Great basin on twelve oxen."""
    o = f'<ellipse cx="{x}" cy="{y+4*s}" rx="{240*s}" ry="{30*s}" fill="#000" opacity="0.16" filter="url(#b8)"/>'
    for dx in (-120, -40, 40, 120):
        o += quad(x + dx * s, y, 1.5 * s * (1 if dx > 0 else 1), shade_hex(col, 0.78), "cow")
    o += f'<path d="M{x-210*s} {y-170*s} C{x-200*s} {y-36*s} {x+200*s} {y-36*s} {x+210*s} {y-170*s} Z" fill="{col}"/><ellipse cx="{x}" cy="{y-170*s}" rx="{216*s}" ry="{34*s}" fill="{shade_hex(col,1.2)}"/><ellipse cx="{x}" cy="{y-168*s}" rx="{196*s}" ry="{26*s}" fill="#88a8ac"/>'
    return o + f'<path d="M{x-196*s} {y-120*s} C{x-120*s} {y-84*s} {x+120*s} {y-84*s} {x+196*s} {y-120*s}" stroke="{shade_hex(col,0.75)}" stroke-width="{7*s}" fill="none" stroke-dasharray="{14*s} {9*s}"/>'


def throne(x, y, s=1.0, col="#e4d8bc", gold="#c89c40", cloth="#6a3a5a"):
    o = "".join(f'<rect x="{x-(130+k*36)*s}" y="{y-(3-k)*26*s}" width="{(260+k*72)*s}" height="{27*s}" fill="{shade_hex(col,0.98-k*0.08)}"/>' for k in range(3))
    b = y - 78 * s
    o += f'<path d="M{x-80*s} {b} V{b-270*s} C{x-70*s} {b-320*s} {x+70*s} {b-320*s} {x+80*s} {b-270*s} V{b} Z" fill="{gold}"/><path d="M{x-62*s} {b-20*s} V{b-260*s} C{x-54*s} {b-296*s} {x+54*s} {b-296*s} {x+62*s} {b-260*s} V{b-20*s} Z" fill="{cloth}"/>'
    o += f'<rect x="{x-96*s}" y="{b-100*s}" width="{192*s}" height="{26*s}" fill="{shade_hex(gold,1.1)}"/><rect x="{x-96*s}" y="{b-76*s}" width="{20*s}" height="{76*s}" fill="{shade_hex(gold,0.85)}"/><rect x="{x+76*s}" y="{b-76*s}" width="{20*s}" height="{76*s}" fill="{shade_hex(gold,0.85)}"/>'
    o += f'<rect x="{x-104*s}" y="{b-160*s}" width="{26*s}" height="{64*s}" rx="6" fill="{shade_hex(gold,0.92)}"/><rect x="{x+78*s}" y="{b-160*s}" width="{26*s}" height="{64*s}" rx="6" fill="{shade_hex(gold,0.92)}"/>'
    return o


def lion(x, y, s=1.0, col="#b08a50", mane="#7a5a30"):
    return (f'<path d="M{x-60*s} {y-60*s} C{x-50*s} {y-80*s} {x+20*s} {y-82*s} {x+36*s} {y-70*s} L{x+40*s} {y} L{x+26*s} {y} L{x+20*s} {y-34*s} L{x-34*s} {y-34*s} L{x-40*s} {y} L{x-54*s} {y} Z" fill="{col}"/>'
            f'<circle cx="{x+46*s}" cy="{y-78*s}" r="{30*s}" fill="{mane}"/><ellipse cx="{x+56*s}" cy="{y-76*s}" rx="{18*s}" ry="{17*s}" fill="{col}"/>'
            f'<path d="M{x-60*s} {y-58*s} C{x-90*s} {y-50*s} {x-84*s} {y-20*s} {x-96*s} {y-14*s}" stroke="{col}" stroke-width="{6*s}" fill="none"/><circle cx="{x-97*s}" cy="{y-13*s}" r="{7*s}" fill="{mane}"/>')


def chariot(x, y, s=1.0, col="#5a3e28", metal="#8a6a3a"):
    spokes = "".join(f'<path d="M{x} {y-50*s} L{x+48*s*math.cos(a*math.pi/4):.0f} {y-50*s+48*s*math.sin(a*math.pi/4):.0f}" stroke="{metal}" stroke-width="{5*s}"/>' for a in range(8))
    return (f'<path d="M{x-70*s} {y-62*s} L{x+60*s} {y-62*s} L{x+84*s} {y-160*s} C{x+40*s} {y-176*s} {x-10*s} {y-150*s} {x-60*s} {y-100*s} Z" fill="{col}"/>'
            f'<path d="M{x+60*s} {y-70*s} C{x+140*s} {y-60*s} {x+190*s} {y-60*s} {x+250*s} {y-20*s}" stroke="{col}" stroke-width="{10*s}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y-50*s}" r="{50*s}" fill="none" stroke="{metal}" stroke-width="{9*s}"/>{spokes}<circle cx="{x}" cy="{y-50*s}" r="{9*s}" fill="{metal}"/>')


def raft(x, y, s=1.0, col="#7a5636"):
    return "".join(f'<rect x="{x-110*s}" y="{y+i*13*s}" width="{220*s}" height="{12*s}" rx="{6*s}" fill="{shade_hex(col, 1+(i%2)*0.15)}"/><circle cx="{x+110*s}" cy="{y+i*13*s+6*s}" r="{6*s}" fill="#c8a070"/>' for i in range(5)) + \
        f'<path d="M{x-70*s} {y-3*s} V{y+66*s} M{x+64*s} {y-3*s} V{y+66*s}" stroke="#d0b888" stroke-width="{5*s}"/>'


def logs(x, y, s=1.0, col="#7a5636"):
    o = ""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 44 * s; cy = y - 22 * s - r * 38 * s
            o += f'<rect x="{cx-200*s}" y="{cy-21*s}" width="{200*s}" height="{42*s}" fill="{shade_hex(col, 0.8+(i%2)*0.12)}"/><circle cx="{cx}" cy="{cy}" r="{21*s}" fill="#c09a6a"/><circle cx="{cx}" cy="{cy}" r="{11*s}" fill="none" stroke="#8a6438" stroke-width="{3*s}"/>'
    return o


def blocks(x, y, s=1.0, col="#d4c6a4", rows=3, n=4):
    o = ""
    for r in range(rows):
        k = n - r
        for i in range(k):
            bx = x + (i - k / 2) * 92 * s
            o += f'<rect x="{bx:.0f}" y="{y-(r+1)*50*s:.0f}" width="{88*s:.0f}" height="{47*s:.0f}" fill="{shade_hex(col, 0.9+((i+r)%3)*0.06)}"/><rect x="{bx+8*s:.0f}" y="{y-(r+1)*50*s+7*s:.0f}" width="{72*s:.0f}" height="{33*s:.0f}" fill="none" stroke="#000" stroke-width="1.5" opacity="0.12"/>'
    return o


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


def side_column(x, hz, w=90, col="#c8b48c"):
    o = f'<rect x="{x-w/2}" y="0" width="{w}" height="{hz+120}" fill="{col}"/><rect x="{x+w*0.1}" y="0" width="{w*0.34}" height="{hz+120}" fill="#000" opacity="0.1"/><rect x="{x-w*0.75}" y="{hz+100}" width="{w*1.5}" height="40" fill="{shade_hex(col,0.85)}"/>'
    return o + f'<path d="M{x-w*0.5} 250 C{x-w*1.3} 230 {x-w*1.2} 130 {x-w*0.7} 150 M{x+w*0.5} 250 C{x+w*1.3} 230 {x+w*1.2} 130 {x+w*0.7} 150" stroke="{shade_hex(col,0.85)}" stroke-width="22" fill="none"/><rect x="{x-w*0.9}" y="90" width="{w*1.8}" height="40" fill="{shade_hex(col,0.85)}"/>'


def fire_heaven(x, y0, y1, w):
    """Column of fire falling from the sky, soft at the edges."""
    o = f'<linearGradient id="fh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffdf9a" stop-opacity="0"/><stop offset="0.6" stop-color="#ffc45a" stop-opacity="0.45"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0.9"/></linearGradient>'
    o += f'<path d="M{x-w*0.25} {y0} L{x+w*0.25} {y0} L{x+w} {y1} L{x-w} {y1} Z" fill="url(#fh)" filter="url(#b20)" style="mix-blend-mode:screen"/>'
    return o + f'<path d="M{x-w*0.08} {y0} L{x+w*0.08} {y0} L{x+w*0.4} {y1} L{x-w*0.4} {y1} Z" fill="url(#fh)" filter="url(#b8)"/>' + glow_at(x, y1, w*5, w*3, "#ffc070", 0.6)


def flames(x, y, s=1.0, seed=3):
    rnd = random.Random(seed)
    o = ""
    for dx, c in ((-50, "#e07a30"), (46, "#e07a30"), (-20, "#f4a444"), (20, "#f0943a"), (0, "#ffe09a")):
        h = (120 + rnd.uniform(0, 70)) * s
        o += f'<path d="M{x+dx*s} {y} C{x+dx*s-34*s} {y-h*0.35:.0f} {x+dx*s-6*s} {y-h*0.6:.0f} {x+dx*s+4*s} {y-h:.0f} C{x+dx*s+30*s} {y-h*0.6:.0f} {x+dx*s+32*s} {y-h*0.3:.0f} {x+dx*s} {y} Z" fill="{c}" opacity="0.85"/>'
    return f'<g filter="url(#b3)">{o}</g>'


def cloud(x, y, s=1.0, col="#f4f0e8", op=0.8):
    return f'<g filter="url(#b8)" opacity="{op}">' + "".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.6*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) + '</g>'


def road(x0, y0, x1, y1, w0, w1, col="#d0bc94"):
    m = (x0 + x1) / 2 + 120
    return f'<path d="M{x0-w0/2} {y0} C{m-w0*0.4} {y0+(y1-y0)*0.4} {m-w1*0.5} {y0+(y1-y0)*0.6} {x1-w1/2} {y1} L{x1+w1/2} {y1} C{m+w1*0.6} {y0+(y1-y0)*0.6} {m+w0*0.5} {y0+(y1-y0)*0.4} {x0+w0/2} {y0} Z" fill="{col}" opacity="0.8" filter="url(#b3)"/>'


DAY = [(0, "#a8bccc"), (0.45, "#dfe2dc"), (0.7, "#f2e8cc")]
DUSK = [(0, "#6a6484"), (0.42, "#c0a0a4"), (0.68, "#ecc8a4")]
NIGHT = [(0, "#121a2e"), (0.5, "#24304a"), (0.72, "#3a4864")]
GREY = [(0, "#8a929c"), (0.45, "#bcc0be"), (0.7, "#dad8cc")]
GREENS = ["#4a5a3c", "#56664a", "#627254", "#6e7e5e"]


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


def beam(x, y0, y1, w0, w1, col="#d8e4ff", op=0.3):
    """Soft shaft of light that fades towards the top."""
    i = f"bm{int(x)}_{int(y1)}"
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset="1" stop-color="{col}" stop-opacity="{op}"/></linearGradient>'
            f'<path d="M{x-w0/2} {y0} L{x+w0/2} {y0} L{x+w1/2} {y1} L{x-w1/2} {y1} Z" fill="url(#{i})" filter="url(#b20)"/>')


def fire_chariot(x, y, s=1.0):
    """Chariot and two horses made of fire."""
    o = glow_at(x, y - 50 * s, 330 * s, 230 * s, "#ffb050", 0.75)
    o += f'<g opacity="0.92">' + quad(x - 130 * s, y, 1.9 * s, "#ffc060", "donkey") + quad(x - 90 * s, y - 14 * s, 1.9 * s, "#ff9a40", "donkey") + chariot(x + 70 * s, y, 1.1 * s, "#ff8a34", "#ffe09a") + '</g>'
    for i in range(16):
        fx = x + random.uniform(-190, 190) * s; fy = y - random.uniform(50, 130) * s; h = random.uniform(40, 110) * s
        o += f'<path d="M{fx:.0f} {fy:.0f} C{fx+20*s:.0f} {fy-h*0.3:.0f} {fx+60*s:.0f} {fy-h*0.5:.0f} {fx+80*s:.0f} {fy-h:.0f} C{fx+30*s:.0f} {fy-h*0.7:.0f} {fx-10*s:.0f} {fy-h*0.4:.0f} {fx:.0f} {fy:.0f} Z" fill="{random.choice(("#ffd080", "#ffa040", "#ff7a30"))}" opacity="0.6"/>'
    return o


def whirlwind(x, y0, y1, w0, w1, col="#f4e0c0", n=26):
    o = ""
    for i in range(n):
        t = i / (n - 1); y = y0 + (y1 - y0) * t; w = w0 + (w1 - w0) * t
        dx = 30 * math.sin(i * 0.5)
        o += f'<ellipse cx="{x+dx:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w*0.2:.0f}" fill="none" stroke="{col}" stroke-width="{4+6*(1-t):.0f}" opacity="{0.1+0.2*t:.2f}"/>'
    return o


def scroll(x, y, s=1.0, col="#e8d8b0"):
    o = f'<path d="M{x-150*s} {y-60*s} C{x-60*s} {y-76*s} {x+60*s} {y-44*s} {x+150*s} {y-60*s} L{x+150*s} {y+60*s} C{x+60*s} {y+76*s} {x-60*s} {y+44*s} {x-150*s} {y+60*s} Z" fill="{col}"/>'
    for dx in (-150, 150):
        o += f'<rect x="{x+dx*s-16*s}" y="{y-84*s}" width="{32*s}" height="{168*s}" rx="{14*s}" fill="#cdb684"/><rect x="{x+dx*s-7*s}" y="{y-108*s}" width="{14*s}" height="{216*s}" rx="{6*s}" fill="#7a5230"/>'
    return o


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


def thistle(x, y, s=1.0):
    o = f'<path d="M{x} {y} C{x-10*s} {y-120*s} {x+10*s} {y-200*s} {x} {y-300*s} M{x} {y-130*s} C{x+40*s} {y-170*s} {x+60*s} {y-200*s} {x+64*s} {y-240*s}" stroke="#6a7a4a" stroke-width="{9*s}" fill="none"/>'
    for hx, hy, k in ((0, -310, 1), (66, -250, 0.7)):
        cx, cy = x + hx * s, y + hy * s
        o += "".join(f'<path d="M{cx:.0f} {cy:.0f} L{cx+math.sin(math.radians(a))*62*s*k:.0f} {cy-math.cos(math.radians(a))*62*s*k:.0f}" stroke="#9a6a9a" stroke-width="{7*s*k:.0f}" stroke-linecap="round"/>' for a in range(-60, 61, 12))
        o += f'<ellipse cx="{cx}" cy="{cy+12*s*k}" rx="{30*s*k}" ry="{30*s*k}" fill="#7a8a56"/>'
    for yy, d in ((-60, 1), (-90, -1), (-160, 1), (-190, -1)):
        o += f'<path d="M{x} {y+yy*s} l{d*36*s} {-30*s} l{d*4*s} {14*s} l{d*36*s} {-20*s} l{-d*14*s} {26*s} l{d*26*s} {4*s} Z" fill="#7a8a56"/>'
    return o


def bow_arrows(x, y, s=1.0):
    o = f'<path d="M{x-200*s} {y} C{x-110*s} {y-120*s} {x+110*s} {y-120*s} {x+200*s} {y}" stroke="#6a4426" stroke-width="{15*s}" fill="none" stroke-linecap="round"/><path d="M{x-200*s} {y} H{x+200*s}" stroke="#e8dcc0" stroke-width="{4*s}"/>'
    for i in range(3):
        yy = y + (40 + i * 30) * s
        o += f'<path d="M{x-150*s} {yy} H{x+140*s}" stroke="#8a6238" stroke-width="{7*s}"/><path d="M{x+138*s} {yy-12*s} l{34*s} {12*s} l{-34*s} {12*s} Z" fill="#8a9098"/><path d="M{x-150*s} {yy} l{-26*s} {-12*s} M{x-136*s} {yy} l{-26*s} {-12*s} M{x-150*s} {yy} l{-26*s} {12*s} M{x-136*s} {yy} l{-26*s} {12*s}" stroke="#d8c8a8" stroke-width="{4*s}"/>'
    return o


def sundial_steps(x, y, n=10, w=70, h=34, col="#d8c6a0"):
    """Stairway whose steps measure the shadow."""
    o = ""
    for i in range(n):
        px, py = x + i * w, y - (i + 1) * h
        o += f'<rect x="{px}" y="{py}" width="{(n-i)*w}" height="{h+2}" fill="{shade_hex(col, 0.84 + i*0.016)}"/><rect x="{px}" y="{py}" width="{(n-i)*w}" height="7" fill="{shade_hex(col, 1.3)}"/>'
    return o


def window(x, y, w, h, sky=("#f8dca8", "#f4c088")):
    return (f'<linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
            f'<rect x="{x-w/2-26}" y="{y-26}" width="{w+52}" height="{h+52}" fill="#8a7450"/><rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" fill="url(#win)"/>'
            f'<path d="M{x-w/2} {y+h} C{x-w/4} {y+h-60} {x} {y+h-36} {x+w/4} {y+h-70} L{x+w/2} {y+h-40} V{y+h} Z" fill="#a88a70" opacity="0.8"/>')


def bed(x, y, s=1.0, cloth="#b8a888"):
    return (f'<path d="M{x-190*s} {y} V{y-100*s} M{x+190*s} {y} V{y-70*s}" stroke="#6a4628" stroke-width="{20*s}"/><rect x="{x-196*s}" y="{y-74*s}" width="{392*s}" height="{26*s}" fill="#7a5230"/>'
            f'<path d="M{x-180*s} {y-74*s} C{x-170*s} {y-120*s} {x+160*s} {y-116*s} {x+184*s} {y-74*s} Z" fill="{cloth}"/><ellipse cx="{x-132*s}" cy="{y-108*s}" rx="{52*s}" ry="{20*s}" fill="#ece2cc"/>')


def table(x, y, s=1.0):
    return f'<rect x="{x-90*s}" y="{y-110*s}" width="{180*s}" height="{18*s}" fill="#8a6036"/><path d="M{x-74*s} {y-96*s} V{y} M{x+74*s} {y-96*s} V{y}" stroke="#6a4628" stroke-width="{14*s}"/>'


def camp(x0, x1, y, n, s, col, seed=1, lit=None):
    r = random.Random(seed)
    return "".join(tent(x0 + (x1 - x0) * i / (n - 1), y + r.uniform(-14, 14), 150 * s, 100 * s, color=col, lit=lit if i % 2 else None) for i in range(n))


def fallen_pillar(x, y, s=1.0, col="#a8743a"):
    return (f'<g transform="rotate(-6 {x} {y})"><rect x="{x-260*s}" y="{y-60*s}" width="{330*s}" height="{70*s}" fill="{col}"/><path d="M{x-260*s} {y-42*s} h{330*s} M{x-260*s} {y-16*s} h{330*s}" stroke="#000" stroke-width="{5*s}" opacity="0.18"/>'
            f'<path d="M{x+120*s} {y-70*s} l{110*s} {-10*s} c{40*s} {30*s} {40*s} {70*s} 0 {100*s} l{-110*s} {-10*s} Z" fill="{shade_hex(col,1.12)}"/><ellipse cx="{x-260*s}" cy="{y-25*s}" rx="{14*s}" ry="{35*s}" fill="{shade_hex(col,0.6)}"/></g>')


def soft_lamp(x, y):
    """Oil lamp with an edgeless glow."""
    import re
    return glow_at(x, y - 10, 260, 220, "#ffe0a0", 0.7) + re.sub(r'<(?:ellipse|circle)[^>]*(?:filter|screen)[^>]*/>', '', prop_lamp(x, y))


random.seed(411)
HZ=1260
body = temple(540, HZ+180, 1.1) + trumpet(150, HZ+300, 0.75, -60, "#d8b860") + trumpet(930, HZ+300, 0.75, 240, "#d8b860")
body += "".join(f'<circle cx="{x}" cy="{HZ+430}" r="64" fill="#b08a44" stroke="#7a5a26" stroke-width="9"/><circle cx="{x}" cy="{HZ+430}" r="18" fill="#e4c880"/>' for x in (130, 950))
body += f'<path d="M380 {HZ+470} H700 V{HZ+620} H380 Z" fill="#c8b48c"/><path d="M370 {HZ+470} H710 V{HZ+496} H370 Z" fill="#e0d0aa"/><path d="M410 {HZ+470} C420 {HZ+420} 660 {HZ+420} 670 {HZ+470} Z" fill="#4e5a8e"/>'
body += glow_at(540, HZ+390, 230, 130, "#ffe8a8", 0.7) + f'<path d="M452 {HZ+438} L440 {HZ+350} L484 {HZ+388} L512 {HZ+334} L540 {HZ+384} L568 {HZ+334} L596 {HZ+388} L640 {HZ+350} L628 {HZ+438} Z" fill="#d8aa42"/><path d="M452 {HZ+438} H628" stroke="#f4dc90" stroke-width="10"/>' + "".join(f'<circle cx="{x}" cy="{HZ+414}" r="8" fill="#a8383a"/>' for x in (484, 540, 596))
svg = scene(11, DAY, [(0, "#d0c09c"), (1, "#a48e6a")], HZ, body, glow=(540, 840, 620, "#fff4d4"), seed=11, far=("#b0b8bc", 26), near=None, ground_op=0.1)
(Path(__file__).parent / 'image.svg').write_text(svg)
