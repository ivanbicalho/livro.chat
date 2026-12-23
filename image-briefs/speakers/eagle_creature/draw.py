# Draws the eagle_creature avatar (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re




def eagle_head(x, y, s=1.0):
    """Eagle's head in profile, facing right, with ruffled neck feathers."""
    o = '<path d="M-70 200 C-130 90 -120 -20 -80 -80 C-46 -132 40 -140 84 -92 C110 -64 104 -20 78 6 C60 60 84 130 100 200 Z" fill="#6a4a2a"/>'
    r = random.Random(4)
    for k in range(46):
        yy = r.uniform(-60, 170); xx = r.uniform(-88 + max(0, yy) * 0.1, 40)
        o += f'<path d="M{xx:.0f} {yy:.0f} q-14 26 -4 44 q16 -14 14 -42 Z" fill="{r.choice(["#8e683c","#a88050","#573a20"])}"/>'
    o += '<path d="M-60 -86 C-30 -126 40 -132 80 -92 C100 -70 98 -40 82 -20 C40 -10 0 -30 -60 -86 Z" fill="#c09a62"/>'
    o += '<path d="M78 -78 C130 -92 176 -60 172 6 C170 26 160 34 156 34 C152 6 134 -8 84 -10 C74 -30 72 -58 78 -78 Z" fill="#e8ae3a"/><path d="M84 -16 C110 -22 136 -14 152 0" stroke="#8a5a14" stroke-width="5" fill="none"/><ellipse cx="104" cy="-56" rx="8" ry="5" fill="#8a5a14"/>'
    o += '<circle cx="36" cy="-62" r="21" fill="#f6cf4e"/><circle cx="40" cy="-62" r="11" fill="#170d06"/><circle cx="44" cy="-67" r="4" fill="#fff"/><path d="M4 -84 L70 -78" stroke="#4a2e16" stroke-width="12" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


def frame(bg, body, defs=""):
    """Square symbolic avatar: radial background, blur filters and a vignette."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<defs>
  <radialGradient id="bg" cx="50%" cy="42%" r="78%"><stop offset="0" stop-color="{bg[0]}"/><stop offset="0.4" stop-color="{bg[1]}"/><stop offset="0.75" stop-color="{bg[2]}"/><stop offset="1" stop-color="{bg[3]}"/></radialGradient>
  <radialGradient id="core"><stop offset="0" stop-color="#fffdf0"/><stop offset="0.35" stop-color="#ffe6a0" stop-opacity="0.9"/><stop offset="1" stop-color="#ffd890" stop-opacity="0"/></radialGradient>
  <filter id="b2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="b6" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <radialGradient id="vig" cx="50%" cy="45%" r="70%"><stop offset="0.6" stop-color="#100c08" stop-opacity="0"/><stop offset="1" stop-color="#100c08" stop-opacity="0.45"/></radialGradient>
  {defs}
</defs>
<rect width="512" height="512" fill="url(#bg)"/>
{body}
<rect width="512" height="512" fill="url(#vig)"/>
</svg>'''


def ray_burst(x=256, y=236, n=18, r=430, col="#fff4cc", op=0.22, w=4):
    """Straight rays from a point."""
    p = "".join(f'<path d="M{x} {y} L{x+r*math.cos(math.radians(a-w)):.0f} {y+r*math.sin(math.radians(a-w)):.0f} L{x+r*math.cos(math.radians(a+w)):.0f} {y+r*math.sin(math.radians(a+w)):.0f} Z" fill="{col}" opacity="{op}"/>' for a in (k * 360 / n + 5 for k in range(n)))
    return f'<g filter="url(#b6)">{p}</g>'


def six_wings(x=256, y=270, s=1.0, cols=("#d8c290", "#c2a870", "#eadcb4"), edge="#7a6438", eyes=True):
    """Six feathered wings spread behind a head, with eyes on the feathers."""
    o = (wing(-6, 20, 215, 128, 30, cols[1], edge, 7) + wing(6, 20, 215, 52, 30, cols[1], edge, 7)
         + wing(-12, -6, 270, 184, 36, cols[0], edge, 9) + wing(12, -6, 270, -4, 36, cols[0], edge, 9)
         + wing(-20, 0, 270, 234, 32, cols[2], edge, 9) + wing(20, 0, 270, 306, 32, cols[2], edge, 9))
    if eyes:
        for a, d in ((234, 215), (306, 215), (184, 205), (-4, 205), (222, 180), (318, 180), (128, 180), (52, 180), (246, 190), (294, 190), (194, 170), (-14, 170)):
            px, py = d * math.cos(math.radians(a)), d * math.sin(math.radians(a))
            o += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="13" ry="8" fill="#fffaf0" stroke="{edge}" stroke-width="2.5"/><circle cx="{px:.0f}" cy="{py:.0f}" r="4.5" fill="#2a4a6a"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


def wing(x, y, length, ang, width, col, edge, n=9):
    """One wing of overlapping feathers growing from (x, y) towards `ang` degrees (0 = right, 90 = down)."""
    o = ""
    for i in range(n):
        t = i / (n - 1)
        a = ang + (t - 0.5) * width
        l = length * (1 - 0.45 * abs(t - 0.35))
        o += (f'<g transform="translate({x} {y}) rotate({a:.1f})"><path d="M0 0 C{l*0.3:.0f} {-l*0.13:.0f} {l*0.8:.0f} {-l*0.11:.0f} {l:.0f} 0 C{l*0.8:.0f} {l*0.09:.0f} {l*0.3:.0f} {l*0.1:.0f} 0 0 Z" fill="{col}" stroke="{edge}" stroke-width="3"/>'
              f'<path d="M{l*0.1:.0f} 0 L{l*0.9:.0f} 0" stroke="{edge}" stroke-width="2" opacity="0.6"/></g>')
    return o


SEED = 63012
random.seed(SEED)
svg = frame(('#f2f4cc', '#b8bc74', '#565e38', '#181c10'), ray_burst() + six_wings(256, 280, 0.95, ('#cdb488', '#ac9064', '#e0cca4'), '#5e4828') + eagle_head(232, 292, 0.95))
(Path(__file__).parent / "image.svg").write_text(svg)
