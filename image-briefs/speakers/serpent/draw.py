"""Draws image.svg for "serpent": a snake raised in an S, over a hanging fig.

A script because the body is covered with scales, each one placed and lit by where it sits on the round body.
"""
import math
from pathlib import Path

# Middle line of the body from tail to neck, and half its width at each point.
SPINE = [(600, 470), (500, 482), (400, 486), (280, 478), (160, 462), (92, 410), (112, 350), (190, 330), (290, 338), (380, 326), (430, 262), (424, 186), (372, 134), (300, 126), (262, 134)]
WIDTH = [24, 30, 35, 40, 43, 44, 45, 46, 46, 45, 42, 38, 35, 34, 34]
LIGHT = (-0.42, -0.68, 0.6)


def spline(p0, p1, p2, p3, t):
    return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)


line = []
for i in range(len(SPINE) - 1):
    k = [max(0, i - 1), i, i + 1, min(len(SPINE) - 1, i + 2)]
    for j in range(60):
        t = j / 60
        line.append((spline(*(SPINE[q][0] for q in k), t), spline(*(SPINE[q][1] for q in k), t), spline(*(WIDTH[q] for q in k), t)))

# Points at an even distance along the body: x, y, half width, tangent.
STEP = 2
even, left = [], 0
for a, b in zip(line, line[1:]):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    while left <= d:
        f = left / d
        even.append([a[n] + (b[n] - a[n]) * f for n in range(3)] + [math.atan2(b[1] - a[1], b[0] - a[0])])
        left += STEP
    left -= d
N = len(even)


def mix(a, b, t):
    t = max(0, min(1, t))
    return [x + (y - x) * t for x, y in zip(a, b)]


def colour(rgb):
    return "#" + "".join(f"{round(max(0, min(255, c))):02x}" for c in rgb)


def light(angle, v):
    """Brightness of the round body at v (-1 one edge, 1 the other) with the body heading along angle."""
    side = v
    up = math.sqrt(max(0, 1 - side * side))
    nx, ny = -math.sin(angle) * side, math.cos(angle) * side
    return max(0, nx * LIGHT[0] + ny * LIGHT[1] + up * LIGHT[2])


def belly_from(i):
    """Where the belly starts across the body. It turns into view on the rising neck."""
    t = max(0, min(1, (i / N - 0.56) / 0.24))
    return -1.05 + 0.68 * t * t * (3 - 2 * t)


def skin(i, v, tint=0):
    b = light(even[i][3], v)
    base = mix((22, 34, 20), (112, 124, 44), b * 1.25)
    if b > 0.72:
        base = mix(base, (246, 214, 112), (b - 0.72) * 2.7)
    return mix(base, (16, 24, 16), tint)


def at(i, v):
    x, y, w, a = even[i]
    return x - math.sin(a) * w * v, y + math.cos(a) * w * v


def outline(first, last):
    edge = [at(i, -1) for i in range(first, last, 3)] + [at(i, 1) for i in range(last - 1, first, -3)]
    return "M" + " ".join(f"{x:.0f} {y:.0f}" for x, y in edge) + "Z"


def body(first, last):
    out = []
    out.append(f'<path d="{outline(first, last)}" fill="#141f14" stroke="#0d160f" stroke-width="3"/>')
    for row, i in enumerate(range(first, last - 1, 5)):
        x, y, w, a = even[i]
        start = belly_from(i)
        for c in range(-6, 7):
            u = (c + (0.5 if row % 2 else 0)) / 6.4
            v = math.sin(u * math.pi / 2)
            if abs(u) > 1 or v < start + 0.04:
                continue
            px, py = at(i, v)
            squash = max(0.22, math.sqrt(1 - v * v))
            # Dark saddles along the back.
            saddle = 0.42 if (math.sin(i / 11.5) > 0.35 and abs(v - 0.12) < 0.42) else 0
            out.append(
                f'<ellipse rx="{w * 0.19:.1f}" ry="{w * 0.135 * squash:.1f}" transform="translate({px:.1f} {py:.1f}) rotate({math.degrees(a):.0f})" '
                f'fill="{colour(skin(i, v, saddle))}"/>'
            )
    # Belly plates.
    for i in range(first, last - 8, 7):
        start = belly_from(i)
        if start < -0.985:
            continue
        b = light(even[i][3], (start - 1) / 2)
        q = [at(i, -0.99), at(i, start), at(i + 6, belly_from(i + 6)), at(i + 6, -0.99)]
        fill = colour(mix((112, 78, 40), (250, 222, 158), b * 1.35 + 0.12))
        out.append(f'<path d="M{" ".join(f"{x:.1f} {y:.1f}" for x, y in q)}Z" fill="{fill}" stroke="#6e4a26" stroke-width="1"/>')
    return "\n".join(out)


split = next(i for i in range(N) if i > N * 0.5 and even[i][0] > 170)
LEAF = "M0 0C-14 -22 -52 -18 -66 -44C-42 -52 -28 -46 -20 -40C-42 -66 -50 -92 -40 -118C-18 -106 -8 -84 -6 -66C-8 -98 0 -126 18 -146C36 -122 36 -92 26 -66C38 -86 56 -98 80 -100C80 -72 62 -50 38 -38C54 -40 70 -36 84 -22C64 -4 26 -8 0 0Z"
VEINS = "M0 0C6 -44 12 -90 17 -132M3 -14C-16 -26 -38 -34 -58 -42M6 -34C-8 -58 -24 -84 -36 -108M8 -34C28 -54 50 -76 72 -92M4 -14C28 -20 52 -24 76 -22"


def leaf(x, y, turn, size, fill, vein, extra=""):
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({size})" {extra}><path d="{LEAF}" fill="{fill}"/><path d="{VEINS}" fill="none" stroke="{vein}" stroke-width="3" stroke-linecap="round"/></g>'


svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<defs>
<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="180" cy="90" r="440"><stop offset="0" stop-color="#e0a35c"/><stop offset=".3" stop-color="#8d6157"/><stop offset=".65" stop-color="#3a3350"/><stop offset="1" stop-color="#15182e"/></radialGradient>
<linearGradient id="head" gradientUnits="userSpaceOnUse" x1="190" y1="70" x2="215" y2="190"><stop offset="0" stop-color="#f1d273"/><stop offset=".25" stop-color="#a3a144"/><stop offset=".62" stop-color="#56692c"/><stop offset="1" stop-color="#2a3a1e"/></linearGradient>
<linearGradient id="jaw" gradientUnits="userSpaceOnUse" x1="180" y1="150" x2="200" y2="196"><stop offset="0" stop-color="#f6dc9c"/><stop offset="1" stop-color="#9a6c3a"/></linearGradient>
<radialGradient id="eye" cx=".42" cy=".38" r=".62"><stop offset="0" stop-color="#ffe67a"/><stop offset=".6" stop-color="#f09a1c"/><stop offset="1" stop-color="#8c3d08"/></radialGradient>
<radialGradient id="fig" cx=".34" cy=".36" r=".75"><stop offset="0" stop-color="#b883a8"/><stop offset=".45" stop-color="#6c3a68"/><stop offset="1" stop-color="#2c1736"/></radialGradient>
<filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="b10" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="10"/></filter>
<clipPath id="lower"><path d="{outline(0, split + 12)}"/></clipPath>
</defs>
<rect width="512" height="512" fill="url(#bg)"/>
<g filter="url(#b2)">
{leaf(40, 210, -28, 1.25, "#2f4a3c", "#48654c")}
{leaf(330, 60, 28, 1.0, "#33483d", "#4d654d")}
{leaf(500, 190, 14, 1.2, "#22343a", "#36504a")}
{leaf(286, 296, 40, 0.95, "#28403a", "#3e5a48")}
</g>
<path d="M-10 236C40 204 96 200 136 220" stroke="#3a2a2c" stroke-width="7" fill="none" stroke-linecap="round"/>
<g transform="translate(-18 24) scale(.86)">
<path d="M178 226C181 238 180 244 180 250C204 262 212 288 200 306C190 320 166 320 156 306C144 288 154 262 176 250C176 242 175 234 174 228Z" fill="url(#fig)"/>
<path d="M168 262C162 276 162 290 168 304M190 262C198 276 198 290 192 304" stroke="#d3a5c4" stroke-width="2" opacity=".4" fill="none"/>
</g>
{body(0, split + 12)}
<g clip-path="url(#lower)"><path d="M150 380C230 410 340 410 470 380L480 462C360 470 240 462 150 440Z" fill="#070b0c" opacity=".6" filter="url(#b10)"/></g>
{body(split, N)}
<!-- head -->
<path d="M288 172C262 186 226 192 190 188C150 184 116 172 104 158C130 150 220 142 288 150Z" fill="url(#jaw)"/>
<path d="M310 92C286 74 250 66 218 72C184 78 150 100 122 122C104 134 94 144 98 154C104 164 124 162 146 162C186 164 226 176 262 168C290 164 316 158 322 132C324 114 320 100 310 92Z" fill="url(#head)"/>
<path d="M99 154C120 166 146 160 176 166C208 174 236 178 266 166" stroke="#1b2412" stroke-width="4.500" fill="none" stroke-linecap="round"/>
<g stroke="#2c3b1c" stroke-width="2" fill="none" opacity=".75"><path d="M130 118C138 128 142 140 140 160M160 96C162 106 160 114 154 122M160 164C160 154 164 148 170 144M190 168C190 160 192 154 196 150M220 172C220 162 222 156 228 150M250 170C250 158 252 150 258 142M236 72C238 84 246 92 258 94C272 96 284 90 292 80M258 94C260 108 268 118 282 122C296 124 310 118 320 112M282 122C278 134 270 140 258 142"/></g>
<path d="M150 104C176 84 210 74 246 76" stroke="#fff0b0" stroke-width="6" fill="none" stroke-linecap="round" opacity=".7" filter="url(#b2)"/>
<ellipse cx="117" cy="137" rx="5" ry="3.500" fill="#141b0d" transform="rotate(-35 117 137)"/>
<path d="M174 122C180 106 200 98 218 104C230 110 234 124 226 136C212 148 186 144 174 122Z" fill="#141b0d"/>
<ellipse cx="203" cy="122" rx="21" ry="18" fill="url(#eye)"/>
<path d="M204 104C210 114 210 130 204 140C198 130 198 114 204 104Z" fill="#0d0a06"/>
<circle cx="195" cy="115" r="4" fill="#fffbe8"/>
<path d="M164 116C182 98 210 92 240 106C232 108 226 108 220 108C202 104 186 110 172 124Z" fill="#6d7a34"/>
<path d="M164 116C182 98 210 92 240 106" stroke="#f4dc8a" stroke-width="3" fill="none" stroke-linecap="round"/>
</svg>
'''
(Path(__file__).parent / "image.svg").write_text(svg)
