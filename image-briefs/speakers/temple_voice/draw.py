# Draws the temple_voice avatar (brief.md in this folder) as SVG.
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


SEED = 63030
random.seed(SEED)
body = ray_burst(256, 330, 18, 460, '#fff4d8', 0.25) + '<path d="M86 200 L256 96 L426 200 Z" fill="#f0e8d4"/><path d="M132 186 L256 112 L380 186 Z" fill="#dcd0b4"/><rect x="80" y="198" width="352" height="30" fill="#e4bc60"/><rect x="100" y="228" width="312" height="220" fill="#cfc4aa"/>' + ''.join(f'<rect x="{x}" y="228" width="38" height="220" fill="#f6f0e0"/><rect x="{x+26}" y="228" width="12" height="220" fill="#d8ccb0"/><rect x="{x-6}" y="228" width="50" height="14" fill="#e4bc60"/>' for x in (104, 160, 314, 370))
body += '<path d="M208 448 V280 C208 240 304 240 304 280 V448 Z" fill="#fffbe8"/><rect x="64" y="446" width="384" height="22" fill="#efe6d0"/><rect x="36" y="468" width="440" height="44" fill="#d8ccb0"/><circle cx="256" cy="360" r="130" fill="url(#core)"/>' + puffs(((256, 470, 1.0), (180, 80, 0.8), (340, 70, 0.8), (256, 40, 1.0)), '#fff8ec', 0.75)
svg = frame(('#fff0cc', '#8cA4bc'.lower(), '#3e5878', '#101a30'), body)
(Path(__file__).parent / "image.svg").write_text(svg)
