# Draws the heaven_voice avatar (brief.md in this folder) as SVG.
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


SEED = 4945
random.seed(SEED)
svg = frame(('#e8e4d0', '#7a8aa8', '#34446a', '#0e1426'), '<path d="M236 60 L276 60 L390 440 L122 440 Z" fill="#fff2c8" opacity="0.6" filter="url(#b6)"/><g fill="#c8d0e0" opacity="0.9">' + ''.join('<circle cx="%d" cy="%d" r="%d"/>' % c for c in ((90,120,62),(160,90,70),(236,76,58),(312,84,66),(388,104,68),(446,130,50))) + '</g><circle cx="256" cy="150" r="90" fill="url(#core)"/><path d="M-10 512 V430 H40 V404 H84 V430 H140 V404 H184 V430 H240 V404 H284 V430 H340 V404 H384 V430 H440 V404 H484 V430 H522 V512 Z" fill="#26304a"/>')
(Path(__file__).parent / 'image.svg').write_text(svg)
