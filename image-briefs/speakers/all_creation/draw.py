# Draws the all_creation avatar (brief.md in this folder) as SVG.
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


SEED = 63008
random.seed(SEED)
birds = ''.join(f'<path d="M{x-30*s} {y} Q{x-14*s} {y-20*s} {x} {y} Q{x+14*s} {y-20*s} {x+30*s} {y}" stroke="#3a4a5e" stroke-width="{7*s}" fill="none" stroke-linecap="round"/>' for x, y, s in ((150, 120, 1), (350, 100, 1.1), (400, 160, 0.8)))
body = ray_burst(256, 236, 20, 400, '#fff6d0', 0.35) + '<circle cx="256" cy="236" r="180" fill="url(#core)"/><circle cx="256" cy="236" r="62" fill="#fff4c0"/><path d="M0 330 L110 190 L190 280 L230 250 L300 320 L400 200 L512 330 V400 H0 Z" fill="#5c8254"/><path d="M110 190 L84 224 L108 218 L128 230 L142 226 Z M400 200 L372 234 L400 226 L418 240 L436 234 Z" fill="#f4f2ea"/><path d="M0 340 C120 310 200 340 300 322 C400 306 460 330 512 318 V400 H0 Z" fill="#7a9e5c"/><path d="M0 372 Q32 352 64 372 T128 372 T192 372 T256 372 T320 372 T384 372 T448 372 T512 372 V512 H0 Z" fill="#3a7a9c"/><path d="M0 420 Q32 402 64 420 T128 420 T192 420 T256 420 T320 420 T384 420 T448 420 T512 420" stroke="#a8d4e0" stroke-width="7" fill="none" opacity="0.7"/><path d="M180 450 C220 414 290 414 326 448 L366 424 V480 L326 456 C290 488 220 488 180 450 Z" fill="#f0c468"/><circle cx="212" cy="444" r="6" fill="#2a1a10"/>'
svg = frame(('#dcecf4', '#a4cce0', '#5c94b8', '#2a4a68'), body + birds)
(Path(__file__).parent / "image.svg").write_text(svg)
