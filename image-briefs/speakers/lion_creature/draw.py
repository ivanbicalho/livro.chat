# Draws the lion_creature avatar (brief.md in this folder) as SVG.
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


SEED = 63009
random.seed(SEED)
svg = frame(('#fff0c4', '#dca858', '#7a4a28', '#26140c'), ray_burst() + six_wings(256, 280, 0.95) + lion_head(256, 286, 0.82))
(Path(__file__).parent / "image.svg").write_text(svg)
