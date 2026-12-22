# Draws the seraph avatar (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random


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


SEED = 5309
random.seed(SEED)
svg = frame(('#6a6a8a', '#3a3a5a', '#20203a', '#0c0c18'), seraph_figure(256, 236, 1.05, ('#f4dca4', '#e8b870', '#fff0c8'), '#9a6a34') + '<path d="M330 512 L262 372 M400 512 L282 366" stroke="#b8863a" stroke-width="13" stroke-linecap="round"/><circle cx="268" cy="352" r="60" fill="#ff6a2a" opacity="0.55" filter="url(#b14)"/><path d="M240 352 L252 326 L282 324 L298 348 L286 374 L254 376 Z" fill="#e8431e"/><path d="M254 350 L264 336 L282 340 L280 360 L262 364 Z" fill="#ffc060"/>')
(Path(__file__).parent / 'image.svg').write_text(svg)
