# Draws the seraphim avatar (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random


def flame_tips(n=16, r=236, col="#ffb050"):
    """Soft tongues of fire around the edge."""
    o = ""
    for i in range(n):
        a = math.radians(i * 360 / n + random.uniform(-6, 6))
        px, py = 256 + r * math.cos(a), 262 + r * math.sin(a)
        o += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="22" ry="60" fill="{col}" opacity="0.35" transform="rotate({math.degrees(a)+90:.0f} {px:.0f} {py:.0f})"/>'
    return f'<g filter="url(#b14)">{o}</g>'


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


def seraph_figure(x=256, y=262, s=1.0, cols=("#f6b24e", "#f08a3c", "#ffd27a"), edge="#a8481c"):
    """Six wings of fire: two up, two spread out, two folded down, over a core of light."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            + wing(-6, 20, 215, 104, 20, cols[1], edge, 6) + wing(6, 20, 215, 76, 20, cols[1], edge, 6)
            + wing(-12, -6, 250, 200, 52, cols[0], edge, 12) + wing(12, -6, 250, -20, 52, cols[0], edge, 12)
            + wing(-26, 40, 235, 281, 18, cols[2], edge, 6) + wing(26, 40, 235, 259, 18, cols[2], edge, 6)
            + '<circle r="105" fill="url(#core)" style="mix-blend-mode:screen"/><circle r="34" fill="#fffbe6"/></g>')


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


SEED = 5784
random.seed(SEED)
svg = frame(('#c8703c', '#7a3428', '#3a1a20', '#140a10'), flame_tips() + '<g opacity="0.6" filter="url(#b2)">' + seraph_figure(105, 170, 0.45) + seraph_figure(407, 170, 0.45) + '</g>' + seraph_figure(256, 282, 0.95))
(Path(__file__).parent / 'image.svg').write_text(svg)
