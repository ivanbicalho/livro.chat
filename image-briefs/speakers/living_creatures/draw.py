# Draws the living_creatures avatar (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
from pathlib import Path
import math
import random
import re




def calf_head(x, y, s=1.0):
    """Young bull's face from the front."""
    o = "".join(f'<path d="M{k*60} -110 C{k*100} -130 {k*124} -170 {k*108} -208 C{k*92} -170 {k*66} -160 {k*30} -136 Z" fill="#e8dcc0"/><path d="M{k*80} -84 C{k*130} -120 {k*180} -100 {k*196} -64 C{k*160} -40 {k*110} -40 {k*82} -52 Z" fill="#8a4e2e"/><path d="M{k*96} -76 C{k*130} -96 {k*160} -86 {k*176} -66 C{k*150} -54 {k*116} -54 {k*96} -60 Z" fill="#d8a488"/>' for k in (-1, 1))
    o += '<path d="M-88 -80 C-84 -140 -40 -152 0 -152 C40 -152 84 -140 88 -80 C90 -10 66 60 58 104 C46 140 -46 140 -58 104 C-66 60 -90 -10 -88 -80 Z" fill="#a4623a"/><path d="M-20 -140 C-30 -80 -26 0 -34 60 H34 C26 0 30 -80 20 -140 Z" fill="#c4835a" opacity="0.7"/>'
    o += "".join(f'<circle cx="{dx}" cy="{dy}" r="18" fill="#7a4226"/>' for dx, dy in ((-34, -146), (-12, -154), (12, -154), (34, -146), (-20, -130), (20, -130), (0, -126)))
    o += '<ellipse cx="0" cy="102" rx="66" ry="46" fill="#e4bca4"/><ellipse cx="-26" cy="94" rx="11" ry="14" fill="#5a2e22"/><ellipse cx="26" cy="94" rx="11" ry="14" fill="#5a2e22"/><path d="M-30 128 Q0 140 30 128" stroke="#5a2e22" stroke-width="6" fill="none" stroke-linecap="round"/>'
    o += "".join(f'<ellipse cx="{k*54}" cy="-34" rx="17" ry="19" fill="#22120c"/><circle cx="{k*54+5}" cy="-41" r="5" fill="#fff"/><path d="M{k*78} -52 Q{k*56} -66 {k*34} -50" stroke="#5e321c" stroke-width="7" fill="none" stroke-linecap="round"/>' for k in (-1, 1))
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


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


def lion_head(x, y, s=1.0):
    """Lion's face from the front, with a full mane."""
    o = "".join(f'<path d="M0 0 L{190*math.cos(math.radians(a-9)):.0f} {190*math.sin(math.radians(a-9)):.0f} Q{225*math.cos(math.radians(a)):.0f} {225*math.sin(math.radians(a)):.0f} {190*math.cos(math.radians(a+9)):.0f} {190*math.sin(math.radians(a+9)):.0f} Z" fill="{c}"/>' for a, c in ((k * 15, "#7a4c22" if k % 2 else "#8e5c2a") for k in range(24)))
    o += "".join(f'<path d="M0 0 L{150*math.cos(math.radians(a-10)):.0f} {150*math.sin(math.radians(a-10)):.0f} Q{178*math.cos(math.radians(a)):.0f} {178*math.sin(math.radians(a)):.0f} {150*math.cos(math.radians(a+10)):.0f} {150*math.sin(math.radians(a+10)):.0f} Z" fill="#a87434"/>' for a in range(0, 360, 20))
    o += '<circle cx="-84" cy="-98" r="30" fill="#c8954c"/><circle cx="84" cy="-98" r="30" fill="#c8954c"/><circle cx="-84" cy="-98" r="16" fill="#7a4c22"/><circle cx="84" cy="-98" r="16" fill="#7a4c22"/>'
    o += '<path d="M-98 -40 C-96 -110 -50 -128 0 -128 C50 -128 96 -110 98 -40 C98 40 70 110 0 124 C-70 110 -98 40 -98 -40 Z" fill="#d8a65c"/><path d="M-28 -60 L-34 40 L34 40 L28 -60 Z" fill="#e6bc78"/>'
    o += '<ellipse cx="-28" cy="66" rx="42" ry="34" fill="#f0d8ac"/><ellipse cx="28" cy="66" rx="42" ry="34" fill="#f0d8ac"/><path d="M-30 28 H30 L8 54 H-8 Z" fill="#4a2a1c"/><path d="M0 54 V74 M0 74 C-14 88 -34 86 -44 76 M0 74 C14 88 34 86 44 76" stroke="#4a2a1c" stroke-width="6" fill="none" stroke-linecap="round"/>'
    o += "".join(f'<ellipse cx="{k*48}" cy="-26" rx="20" ry="15" fill="#f4d06a"/><circle cx="{k*48}" cy="-26" r="9" fill="#1c100a"/><circle cx="{k*48+3}" cy="-30" r="3" fill="#fff"/><path d="M{k*76} -46 Q{k*48} -58 {k*24} -36" stroke="#6a3e1c" stroke-width="8" fill="none" stroke-linecap="round"/>' for k in (-1, 1))
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


def ray_burst(x=256, y=236, n=18, r=430, col="#fff4cc", op=0.22, w=4):
    """Straight rays from a point."""
    p = "".join(f'<path d="M{x} {y} L{x+r*math.cos(math.radians(a-w)):.0f} {y+r*math.sin(math.radians(a-w)):.0f} L{x+r*math.cos(math.radians(a+w)):.0f} {y+r*math.sin(math.radians(a+w)):.0f} Z" fill="{col}" opacity="{op}"/>' for a in (k * 360 / n + 5 for k in range(n)))
    return f'<g filter="url(#b6)">{p}</g>'


SEED = 63002
random.seed(SEED)
face = '<g transform="translate(372 372) scale(0.62)"><path d="M-84 -20 C-90 -120 -50 -140 0 -140 C50 -140 90 -120 84 -20 C96 30 90 70 80 100 L-80 100 C-90 70 -96 30 -84 -20 Z" fill="#2a1c14"/><path d="M-70 -30 C-70 -84 -40 -106 0 -106 C40 -106 70 -84 70 -30 C70 40 40 100 0 104 C-40 100 -70 40 -70 -30 Z" fill="#a8744a"/><path d="M-46 -24 h30 M16 -24 h30" stroke="#160c06" stroke-width="10" stroke-linecap="round"/><path d="M-50 -44 h36 M14 -44 h36" stroke="#2a1c14" stroke-width="8" stroke-linecap="round"/><path d="M0 -16 L-10 22 H10 M-22 54 Q0 64 22 54" stroke="#5a3420" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
svg = frame(('#ffeab0', '#c89440', '#3c3a62', '#12122a'), ray_burst(256, 256, 16, 400) + lion_head(152, 150, 0.56) + calf_head(362, 172, 0.58) + eagle_head(136, 350, 0.6) + face + '<circle cx="256" cy="256" r="90" fill="url(#core)"/>')
(Path(__file__).parent / "image.svg").write_text(svg)
