# Draws the calf_creature avatar (brief.md in this folder) as SVG.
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


def six_wings(x=256, y=270, s=1.0, cols=("#d8c290", "#c2a870", "#eadcb4"), edge="#7a6438", eyes=True):
    """Six feathered wings spread behind a head, with eyes on the feathers."""
    o = (wing(-6, 20, 215, 128, 30, cols[1], edge, 7) + wing(6, 20, 215, 52, 30, cols[1], edge, 7)
         + wing(-12, -6, 270, 184, 36, cols[0], edge, 9) + wing(12, -6, 270, -4, 36, cols[0], edge, 9)
         + wing(-20, 0, 270, 234, 32, cols[2], edge, 9) + wing(20, 0, 270, 306, 32, cols[2], edge, 9))
    if eyes:
        for a, d in ((234, 215), (306, 215), (184, 205), (-4, 205), (222, 180), (318, 180), (128, 180), (52, 180), (246, 190), (294, 190), (194, 170), (-14, 170)):
            px, py = d * math.cos(math.radians(a)), d * math.sin(math.radians(a))
            o += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="13" ry="8" fill="#fffaf0" stroke="{edge}" stroke-width="2.5"/><circle cx="{px:.0f}" cy="{py:.0f}" r="4.5" fill="#2a4a6a"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'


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


SEED = 63010
random.seed(SEED)
svg = frame(('#fbdcc4', '#cc7c5a', '#6e2e28', '#220e10'), ray_burst() + six_wings(256, 280, 0.95, ('#e8d2b8', '#d0b090', '#f4e4cc'), '#84563c') + calf_head(256, 286, 0.88))
(Path(__file__).parent / "image.svg").write_text(svg)
