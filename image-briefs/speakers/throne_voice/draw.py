# Draws the throne_voice avatar (brief.md in this folder) as SVG.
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


SEED = 63013
random.seed(SEED)
arc = ''.join(f'<path d="M{256-r} 330 A{r} {r} 0 0 1 {256+r} 330" stroke="{c}" stroke-width="17" fill="none" opacity="0.75"/>' for r, c in ((206, '#2e8a68'), (190, '#4cae84'), (174, '#8ad4ac')))
bolts = '<path d="M96 60 L130 130 L108 136 L150 214 M416 60 L382 130 L404 136 L362 214" stroke="#fff4c4" stroke-width="7" fill="none" stroke-linejoin="round"/>'
seat = '<path d="M186 420 V220 C190 160 322 160 326 220 V420 Z" fill="#d8aa48"/><path d="M204 400 V226 C210 184 302 184 308 226 V400 Z" fill="#fff2cc"/><rect x="160" y="336" width="36" height="104" rx="8" fill="#c08f34"/><rect x="316" y="336" width="36" height="104" rx="8" fill="#c08f34"/><rect x="152" y="326" width="52" height="20" rx="8" fill="#ecc870"/><rect x="308" y="326" width="52" height="20" rx="8" fill="#ecc870"/><rect x="176" y="372" width="160" height="34" fill="#e6be60"/><rect x="140" y="432" width="232" height="26" fill="#e8dcc0"/><rect x="104" y="458" width="304" height="54" fill="#cfc2a4"/>'
svg = frame(('#e8f4dc', '#5a9484', '#1e3c54', '#0c1226'), ray_burst(256, 270, 18, 400) + '<g filter="url(#b2)">' + arc + '</g>' + bolts + seat + '<circle cx="256" cy="278" r="135" fill="url(#core)"/>')
(Path(__file__).parent / "image.svg").write_text(svg)
