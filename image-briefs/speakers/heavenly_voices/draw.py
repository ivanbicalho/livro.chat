# Draws the heavenly_voices avatar (brief.md in this folder) as SVG.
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


def puffs(pts, col="#eef0f4", op=0.9):
    """Soft cloud banks: (x, y, scale) each."""
    return f'<g filter="url(#b6)" opacity="{op}">' + "".join("".join(f'<ellipse cx="{x+dx*s}" cy="{y+dy*s}" rx="{rx*s}" ry="{rx*0.62*s}" fill="{col}"/>' for dx, dy, rx in ((-70, 10, 50), (-24, -14, 56), (30, -8, 60), (80, 12, 44), (0, 18, 80))) for x, y, s in pts) + '</g>'


def ray_burst(x=256, y=236, n=18, r=430, col="#fff4cc", op=0.22, w=4):
    """Straight rays from a point."""
    p = "".join(f'<path d="M{x} {y} L{x+r*math.cos(math.radians(a-w)):.0f} {y+r*math.sin(math.radians(a-w)):.0f} L{x+r*math.cos(math.radians(a+w)):.0f} {y+r*math.sin(math.radians(a+w)):.0f} Z" fill="{col}" opacity="{op}"/>' for a in (k * 360 / n + 5 for k in range(n)))
    return f'<g filter="url(#b6)">{p}</g>'


SEED = 63022
random.seed(SEED)
horns = ''.join(f'<g transform="translate(256 404) rotate({a})"><path d="M-6 -90 L-9 -270 C-14 -310 -30 -330 -44 -344 H44 C30 -330 14 -310 9 -270 L6 -90 Z" fill="{c}"/><ellipse cy="-344" rx="44" ry="11" fill="#8a5e1c"/><ellipse cy="-344" rx="44" ry="11" fill="none" stroke="#fbe6a0" stroke-width="5"/><rect x="-11" y="-190" width="22" height="9" fill="#fbe6a0"/></g>' for a, c in ((-66, '#c49436'), (66, '#c49436'), (-33, '#d8aa48'), (33, '#d8aa48'), (0, '#ecc464')))
body = ray_burst(256, 380, 22, 520, '#fff2d0', 0.25) + '<circle cx="256" cy="380" r="180" fill="url(#core)"/>' + horns + puffs(((80, 440, 1.3), (256, 452, 1.5), (430, 440, 1.3)), '#f2ecf8', 0.97)
svg = frame(('#f8e4f0', '#b48cc4', '#5a4488', '#1a1438'), body)
(Path(__file__).parent / "image.svg").write_text(svg)
