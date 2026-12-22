# Draws the holy_spirit avatar (brief.md in this folder) as SVG.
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


SEED = 45013
random.seed(SEED)
rays = "".join(f'<path d="M256 236 L{256+430*math.cos(math.radians(a-3)):.0f} {236+430*math.sin(math.radians(a-3)):.0f} L{256+430*math.cos(math.radians(a+3)):.0f} {236+430*math.sin(math.radians(a+3)):.0f} Z" fill="#fff4cc" opacity="0.22"/>' for a in range(0, 360, 20))
tongues = "".join(f'<path d="M{x} {y} C{x-30*s} {y-34*s} {x-8*s} {y-64*s} {x} {y-104*s} C{x+14*s} {y-62*s} {x+32*s} {y-36*s} {x} {y} Z" fill="#f08a34" opacity="0.9"/><path d="M{x} {y-4*s} C{x-14*s} {y-24*s} {x-4*s} {y-42*s} {x} {y-64*s} C{x+8*s} {y-40*s} {x+16*s} {y-24*s} {x} {y-4*s} Z" fill="#ffe08a"/>' for x, y, s in ((106, 420, 0.9), (180, 468, 1.0), (256, 486, 1.1), (332, 468, 1.0), (406, 420, 0.9)))
dove = ('<g stroke="#c8b890" stroke-width="3" stroke-linejoin="round">'
        '<path d="M244 214 C196 206 132 172 74 104 C70 166 92 214 134 244 C116 246 104 244 92 240 C120 284 176 302 226 286 Z" fill="#fffdf6"/>'
        '<path d="M268 214 C316 206 380 172 438 104 C442 166 420 214 378 244 C396 246 408 244 420 240 C392 284 336 302 286 286 Z" fill="#f8f2e4"/>'
        '<path d="M232 156 L256 176 L280 156 L286 112 L256 124 L226 112 Z" fill="#f4ecd8"/>'
        '<path d="M256 150 C222 178 216 262 238 316 C244 332 248 340 256 346 C264 340 268 332 274 316 C296 262 290 178 256 150 Z" fill="#fffef8"/></g>'
        '<circle cx="256" cy="334" r="25" fill="#fffef8"/><path d="M248 354 L256 376 L264 354 Z" fill="#d89a4a"/><circle cx="246" cy="334" r="4" fill="#2a1a10"/><circle cx="266" cy="334" r="4" fill="#2a1a10"/>'
        '<path d="M108 158 C140 200 180 226 222 240 M404 158 C372 200 332 226 290 240 M122 214 C152 238 190 254 224 262 M390 214 C360 238 322 254 288 262" stroke="#d8c8a0" stroke-width="3" fill="none"/>')
body = f'<g filter="url(#b6)">{rays}</g><circle cx="256" cy="236" r="230" fill="url(#core)" opacity="0.75"/><g filter="url(#b2)">{tongues}</g>{dove}'
svg = frame(('#fff0c0', '#eab868', '#a8583a', '#3e1c1e'), body)
(Path(__file__).parent / 'image.svg').write_text(svg)
