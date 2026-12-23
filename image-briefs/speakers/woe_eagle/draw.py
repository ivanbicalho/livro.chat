# Draws the woe_eagle avatar (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re




def eagle_head(x, y, s=1.0):
    """Eagle's head in profile, facing right, with ruffled neck feathers."""
    o = '<path d="M-70 200 C-130 90 -120 -20 -80 -80 C-46 -132 40 -140 84 -92 C110 -64 104 -20 78 6 C60 60 84 130 100 200 Z" fill="#6a4a2a"/>'
    r = random.Random(4)
    for k in range(46):
        yy = r.uniform(-60, 170); xx = r.uniform(-88 + max(0, yy) * 0.1, 40)
        o += f'<path d="M{xx:.0f} {yy:.0f} q-14 26 -4 44 q16 -14 14 -42 Z" fill="{r.choice(["#8e683c","#a88050","#573a20"])}"/>'
    o += '<path d="M-60 -86 C-30 -126 40 -132 80 -92 C100 -70 98 -40 82 -20 C40 -10 0 -30 -60 -86 Z" fill="#c09a62"/>'
    o += '<path d="M78 -78 C130 -92 176 -60 172 6 C170 26 160 34 156 34 C152 6 134 -8 84 -10 C74 -30 72 -58 78 -78 Z" fill="#e8ae3a"/><path d="M84 -16 C110 -22 136 -14 152 0" stroke="#8a5a14" stroke-width="5" fill="none"/><ellipse cx="104" cy="-56" rx="8" ry="5" fill="#8a5a14"/>'
    o += '<circle cx="36" cy="-62" r="21" fill="#f6cf4e"/><circle cx="40" cy="-62" r="11" fill="#170d06"/><circle cx="44" cy="-67" r="4" fill="#fff"/><path d="M4 -84 L70 -78" stroke="#4a2e16" stroke-width="12" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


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


SEED = 63018
random.seed(SEED)
body = '<circle cx="256" cy="190" r="120" fill="#d88a54" opacity="0.8"/><path d="M256 70 A120 120 0 0 1 376 190 L256 190 Z" fill="#4a3440" opacity="0.8"/>' + puffs(((90, 120, 0.9), (430, 130, 0.9), (110, 440, 1.2), (400, 450, 1.2)), '#6a5a68', 0.7)
body += '<g transform="translate(256 300)">' + wing(-30, 0, 270, 202, 50, '#6a4a2e', '#2e1e12', 10) + wing(30, 0, 270, 338, 50, '#6a4a2e', '#2e1e12', 10) + '<path d="M-40 130 L-56 200 L0 180 L56 200 L40 130 Z" fill="#4e3420"/><path d="M0 -60 C-56 -30 -56 90 0 160 C56 90 56 -30 0 -60 Z" fill="#7e5a38"/>' + ''.join(f'<path d="M{dx} {dy} q-9 16 0 26 q9 -10 0 -26 Z" fill="#b08a5c"/>' for dy in (10, 44, 78) for dx in (-22, 0, 22)) + '</g>' + eagle_head(256, 224, 0.5)
svg = frame(('#c89a84', '#7c5a64', '#3a2c40', '#120e1a'), body)
(Path(__file__).parent / "image.svg").write_text(svg)
