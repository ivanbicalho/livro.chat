# Draws the altar_voice avatar (brief.md in this folder) as SVG.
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


SEED = 63019
random.seed(SEED)
body = ray_burst(256, 220, 16, 380, '#ffd890', 0.2) + '<path d="M236 210 C180 150 270 110 220 40 M276 210 C340 150 240 100 300 20 M256 200 C250 130 286 90 256 10" stroke="#f4e4d0" stroke-width="26" fill="none" opacity="0.45" filter="url(#b6)"/><ellipse cx="256" cy="222" rx="130" ry="50" fill="#ff9438" opacity="0.7" filter="url(#b14)"/>'
body += '<path d="M118 250 C108 220 112 190 98 164 C130 176 150 210 152 250 Z M394 250 C404 220 400 190 414 164 C382 176 362 210 360 250 Z" fill="#e6bc58"/><path d="M186 236 C182 214 186 196 178 180 C198 190 208 212 208 236 Z M326 236 C330 214 326 196 334 180 C314 190 304 212 304 236 Z" fill="#b88a30"/>' + ''.join(f'<circle cx="{170+i*19}" cy="{234+(i%2)*7}" r="13" fill="{c}"/>' for i, c in enumerate(('#e8582a', '#ffb24a', '#ff7a2a', '#ffd070', '#e8582a', '#ff9a3a', '#ffd070', '#e8582a', '#ffb24a', '#ff7a2a')))
body += '<rect x="112" y="246" width="288" height="34" rx="5" fill="#f0cc74"/><rect x="132" y="280" width="248" height="190" fill="#d0a040"/><rect x="156" y="304" width="200" height="142" fill="none" stroke="#f4dc94" stroke-width="7"/><path d="M256 320 L286 374 L256 430 L226 374 Z" fill="#f0cc74"/><rect x="112" y="466" width="288" height="46" fill="#b88a30"/>'
svg = frame(('#f0a860', '#9a4a3a', '#46202c', '#160a12'), body)
(Path(__file__).parent / "image.svg").write_text(svg)
