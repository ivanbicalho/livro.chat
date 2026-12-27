"""Draws image.svg for "god": a parting in night clouds, lit from behind by a white light under a rainbow.

A script because every cloud is a heap of puffs, each shaded on the side that faces the light.
"""
import math
import random
from pathlib import Path

random.seed(7)
LX, LY = 256, 226


def mix(a, b, t):
    t = max(0, min(1, t))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


defs = []


def tone(name, lit, body, shade):
    defs.append(
        f'<radialGradient id="{name}" cx=".98" cy=".5" r=".95"><stop offset="0" stop-color="{lit}"/>'
        f'<stop offset=".34" stop-color="{body}"/><stop offset=".72" stop-color="{shade}" stop-opacity=".85"/>'
        f'<stop offset="1" stop-color="{shade}" stop-opacity="0"/></radialGradient>'
    )


# Ten tones, from next to the light to far from it.
for i in range(10):
    t = i / 9
    tone(f"t{i}", mix((255, 252, 236), (150, 120, 170), t ** 1.1), mix((255, 214, 140), (76, 72, 134), t ** 0.7), mix((206, 132, 104), (24, 28, 72), t ** 0.6))


def puff(x, y, r, far=0):
    d = math.hypot(x - LX, y - LY)
    i = max(0, min(9, int((d - 95) / 22) + far))
    a = math.degrees(math.atan2(LY - y, LX - x))
    return f'<circle r="{r:.0f}" fill="url(#t{i})" transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})"/>'


def heap(points, size, far=0):
    """Puffs along a ridge: small ones on the crest, larger ones filling below it."""
    out = []
    for x, y in points:
        out.append(puff(x, y + size * 0.9, size * 1.25, far + 2))
    for x, y in points:
        for _ in range(7):
            r = size * random.uniform(0.3, 0.8)
            out.append(puff(x + random.uniform(-0.8, 0.8) * size, y + random.uniform(-0.25, 0.75) * size, r, far))
    return "\n".join(out)


back = heap([(20, 190), (62, 214), (108, 236), (402, 226), (446, 200), (494, 176), (146, 280), (366, 274)], 46, 1)
middle = heap([(30, 290), (86, 306), (140, 330), (196, 346), (256, 354), (314, 344), (368, 322), (424, 300), (484, 280)], 50)
front = heap([(10, 392), (80, 404), (152, 424), (224, 436), (296, 430), (366, 412), (438, 392), (506, 378)], 64, 2)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<defs>
{"".join(defs)}
<radialGradient id="sky" gradientUnits="userSpaceOnUse" cx="{LX}" cy="{LY}" r="340"><stop offset="0" stop-color="#34438a"/><stop offset=".5" stop-color="#161f50"/><stop offset="1" stop-color="#060920"/></radialGradient>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{LX}" cy="{LY}" r="215"><stop offset="0" stop-color="#fff3cf"/><stop offset=".3" stop-color="#d99a4a"/><stop offset=".6" stop-color="#5a3420"/><stop offset="1" stop-color="#000"/></radialGradient>
<radialGradient id="core"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#fffdf2"/><stop offset=".68" stop-color="#ffe8a8" stop-opacity=".8"/><stop offset="1" stop-color="#ffc55c" stop-opacity="0"/></radialGradient>
<filter id="cloud" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="4" seed="8"/><feDisplacementMap in="SourceGraphic" scale="34" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3.5"/></filter>
</defs>
<rect width="512" height="512" fill="url(#sky)"/>
<g fill="#dfe6ff"><circle cx="150" cy="52" r="1.8"/><circle cx="214" cy="26" r="1.3"/><circle cx="318" cy="22" r="2"/><circle cx="392" cy="66" r="1.5"/><circle cx="92" cy="104" r="1.4"/></g>
<rect width="512" height="512" fill="url(#glow)" style="mix-blend-mode:screen"/>
<g fill="none" stroke-width="13" filter="url(#soft)">
<circle cx="{LX}" cy="258" r="190" stroke="#c8506a" opacity=".8"/>
<circle cx="{LX}" cy="258" r="178" stroke="#eda143" opacity=".85"/>
<circle cx="{LX}" cy="258" r="166" stroke="#f0dc6c" opacity=".9"/>
<circle cx="{LX}" cy="258" r="152" stroke="#17cf86" stroke-width="20"/>
<circle cx="{LX}" cy="258" r="138" stroke="#3f8fe0" opacity=".6"/>
</g>
<g filter="url(#cloud)">{back}</g>
<circle cx="{LX}" cy="{LY}" r="122" fill="url(#core)"/>
<g filter="url(#cloud)">{middle}</g>
<g filter="url(#cloud)">{front}</g>
</svg>
'''
(Path(__file__).parent / "image.svg").write_text(svg)
