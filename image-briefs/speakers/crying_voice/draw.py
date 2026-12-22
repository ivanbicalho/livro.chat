# Draws the crying_voice avatar (brief.md in this folder) as SVG.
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


SEED = 1174
random.seed(SEED)
svg = frame(('#fff0cc', '#f0c896', '#a8a0a8', '#4a5468'), '<path d="M-10 330 C90 280 180 320 256 300 C340 280 420 320 522 290 V512 H-10 Z" fill="#c0935e"/><path d="M-10 390 C120 350 330 400 522 360 V512 H-10 Z" fill="#a87a4a"/><path d="M246 304 C230 360 180 430 130 512 H400 C340 430 280 360 266 304 Z" fill="#f4deb0"/>' + ''.join(f'<path d="M{256-r} 262 A{r} {r} 0 0 1 {256+r} 262" stroke="#fffaf0" stroke-width="{15-i*1.5}" fill="none" stroke-linecap="round" opacity="{0.95-i*0.15}"/>' for i, r in enumerate((56, 98, 142, 188))) + '<circle cx="256" cy="262" r="80" fill="url(#core)"/><circle cx="256" cy="262" r="20" fill="#fffdf2"/>')
(Path(__file__).parent / 'image.svg').write_text(svg)
