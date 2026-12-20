# Draws the 2 Crônicas 28 background (brief.md in this folder) as SVG.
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


def shade_hex(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"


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


def jar(x, y, s=1.0, col="#a8643a"):
    return (f'<path d="M{x-34*s} {y-100*s} C{x-50*s} {y-60*s} {x-46*s} {y-8*s} {x} {y} C{x+46*s} {y-8*s} {x+50*s} {y-60*s} {x+34*s} {y-100*s} '
            f'L{x+18*s} {y-114*s} L{x-18*s} {y-114*s} Z" fill="{col}"/><path d="M{x-18*s} {y-114*s} h{36*s}" stroke="#5a3218" stroke-width="{5*s:.1f}"/>')


def loaves(x, y, n=5, s=1.0, col="#d8b884"):
    return "".join(f'<ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s:.0f}" rx="{30*s}" ry="{11*s}" fill="{col}"/><ellipse cx="{x + (i - n/2) * 46*s:.0f}" cy="{y - (i % 2) * 8*s - 4*s:.0f}" rx="{20*s}" ry="{5*s}" fill="{shade_hex(col, 1.15)}"/>' for i in range(n))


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


def road(x0, y0, x1, y1, w0, w1, col="#d0bc94"):
    m = (x0 + x1) / 2 + 120
    return f'<path d="M{x0-w0/2} {y0} C{m-w0*0.4} {y0+(y1-y0)*0.4} {m-w1*0.5} {y0+(y1-y0)*0.6} {x1-w1/2} {y1} L{x1+w1/2} {y1} C{m+w1*0.6} {y0+(y1-y0)*0.6} {m+w0*0.5} {y0+(y1-y0)*0.4} {x0+w0/2} {y0} Z" fill="{col}" opacity="0.8" filter="url(#b3)"/>'


def glow_at(x, y, rx, ry, col, op=0.5):
    """Soft light with no visible edge."""
    i = f"g{int(x)}_{int(y)}_{int(rx)}"
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/><stop offset="0.4" stop-color="{col}" stop-opacity="{op*0.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>')


random.seed(628)
HZ=1260
body = mound(300, HZ+80, 560, 150, "#6e6472") + temple(300, HZ-30, 0.62, col="#8e8490", dark="#2e2834", bronze="#6a5450") + f'<rect x="262" y="{HZ-166}" width="76" height="136" fill="#4a3830"/><path d="M256 {HZ-96} H344" stroke="#8a7050" stroke-width="10"/>'
body += road(330, HZ+90, 640, H, 24, 330, "#b89c80") + quad(640, HZ+360, 2.1, "#5a4a42", "donkey", load="#a88a5c")
body += palm(930, HZ+400, 620, 40, 1.4, color="#3e4c36", seed=8) + palm(1040, HZ+450, 480, -40, 1.1, color="#46543c", seed=9)
body += f'<path d="M110 {HZ+570} C150 {HZ+520} 300 {HZ+520} 340 {HZ+570} C320 {HZ+600} 130 {HZ+600} 110 {HZ+570} Z" fill="#c8b48e"/><path d="M140 {HZ+540} C180 {HZ+500} 270 {HZ+500} 310 {HZ+536} C290 {HZ+556} 160 {HZ+560} 140 {HZ+540} Z" fill="#8a5a5e"/>' + loaves(760, HZ+600, 5, 1.4) + jar(930, HZ+610, 1.1) + jar(430, HZ+600, 0.9, "#b87a4a")
svg = scene(28, [(0, "#545272"), (0.45, "#9c8498"), (0.7, "#e4b090")], [(0, "#94806e"), (1, "#5a4c42")], HZ, body, glow=(760, HZ-60, 560, "#ffd0a4"), seed=108, far=("#7e7288", 36), near=None, ground_op=0.17)
(Path(__file__).parent / 'image.svg').write_text(svg)
