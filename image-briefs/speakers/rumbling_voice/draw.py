# Draws the rumbling_voice avatar (brief.md in this folder) as SVG.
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


SEED = 3720
random.seed(SEED)
svg = frame(('#f4e4b0', '#8a94a8', '#34405c', '#10141f'), '<g fill="none" stroke="#f8e8b8">' + ''.join('<circle cx="256" cy="256" r="%d" stroke-width="%d" opacity="%.2f"/>' % (r, 12-i, 0.9-i*0.13) for i, r in enumerate((46, 88, 132, 178, 226))) + '</g><circle cx="256" cy="256" r="26" fill="#fff6d4"/>' + ''.join('<path d="M256 %d C%d %d %d %d %d %d C%d %d %d %d 256 %d Z" fill="#e8ecf4" opacity="0.5"/>' % (330, 256+s*90, 300, 256+s*170, 330, 256+s*216, 420, 256+s*150, 400, 256+s*70, 410, 390) for s in (-1, 1)))
(Path(__file__).parent / 'image.svg').write_text(svg)
