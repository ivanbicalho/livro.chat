# Draws the ulai_voice avatar (brief.md in this folder) as SVG.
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


SEED = 4117
random.seed(SEED)
svg = frame(('#f4ecc8', '#a8c0b0', '#3e6a6a', '#0e2024'), '<path d="M190 300 H322 L470 512 H42 Z" fill="#6aa0a4"/><path d="M230 330 h60 M200 370 h90 M250 410 h110 M130 450 h120" stroke="#e0f0ec" stroke-width="6" opacity="0.6"/><path d="M-10 290 H190 L42 512 H-10 Z M522 290 H322 L470 512 H522 Z" fill="#5a6a44"/><g stroke="#33482c" stroke-width="8" stroke-linecap="round">' + ''.join('<path d="M%d 470 L%d %d"/>' % (x, x+d, y) for x, d, y in ((30,-8,250),(62,6,220),(96,14,280),(482,8,250),(450,-6,226),(416,-14,284))) + '</g><g fill="none" stroke="#fff4d0" stroke-linecap="round">' + ''.join('<path d="M%d 290 A%d %d 0 0 1 %d 290" stroke-width="%d" opacity="%.2f"/>' % (256-r, r, r, 256+r, 13-i*2, 0.95-i*0.17) for i, r in enumerate((44, 84, 126, 170))) + '</g><circle cx="256" cy="290" r="60" fill="url(#core)"/>')
(Path(__file__).parent / 'image.svg').write_text(svg)
