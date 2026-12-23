# Draws the angel_host avatar (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re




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


SEED = 63007
random.seed(SEED)
def small_angel(x, y, s, op):
    return (f'<g transform="translate({x} {y}) scale({s})" opacity="{op}">' + wing(-16, -10, 150, 214, 44, '#fff8e4', '#c8ac70', 6) + wing(16, -10, 150, 326, 44, '#fff8e4', '#c8ac70', 6)
            + '<path d="M-52 150 C-46 40 -34 -6 0 -10 C34 -6 46 40 52 150 Z" fill="#fdf6e2" stroke="#c8ac70" stroke-width="3"/><circle cy="-36" r="27" fill="#e8c48c"/><path d="M-27 -38 C-28 -72 28 -72 27 -38 C14 -52 -14 -52 -27 -38 Z" fill="#6a4a2e"/></g>')
body = ray_burst(256, 60, 22, 520, '#fff8dc', 0.24) + '<circle cx="256" cy="60" r="170" fill="url(#core)"/>' + ''.join(small_angel(x, 210, 0.5, 0.65) for x in (60, 158, 256, 354, 452)) + ''.join(small_angel(x, 300, 0.75, 0.85) for x in (84, 428)) + small_angel(256, 330, 1.2, 1)
svg = frame(('#fff2c8', '#a8c0dc', '#4a6a9c', '#141e3c'), body)
(Path(__file__).parent / "image.svg").write_text(svg)
