# Draws the speaker avatar for rabshakeh (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
from pathlib import Path

import random

def shade(hexc, f):
    """Darken (f<1) or lighten (f>1) a hex colour."""
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    if f <= 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        t = f - 1
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    return f"#{max(0,min(255,r)):02x}{max(0,min(255,g)):02x}{max(0,min(255,b)):02x}"

FACE = "M178 220 C178 160 212 128 256 128 C300 128 334 160 334 220 C334 262 328 296 310 322 C294 344 276 354 256 354 C236 354 218 344 202 322 C184 296 178 262 178 220 Z"
SHOULDERS = "M40 512 C46 440 90 404 160 392 C196 386 214 372 222 352 L290 352 C298 372 316 386 352 392 C422 404 466 440 472 512 Z"

BEARDS = {
    # full beard from the sideburns down; "pointed" trims to a point, "long" falls to the chest
    "short": "M182 250 C184 290 196 320 214 346 C228 366 242 376 256 378 C270 376 284 366 298 346 C316 320 328 290 330 250 C318 280 306 294 292 300 C280 290 268 286 256 288 C244 286 232 290 220 300 C206 294 194 280 182 250 Z",
    "pointed": "M182 250 C184 296 198 330 220 364 C234 386 246 400 256 408 C266 400 278 386 292 364 C314 330 328 296 330 250 C318 282 306 296 292 300 C280 290 268 286 256 288 C244 286 232 290 220 300 C206 296 194 282 182 250 Z",
    "long": "M182 256 C184 300 198 332 214 410 C226 430 206 440 256 444 C306 440 286 430 298 410 C314 332 328 300 330 256 C318 284 306 296 292 300 C280 290 268 286 256 288 C244 286 232 290 220 300 C206 296 194 284 182 256 Z",
}
BEARD_BOX = {"short": (200, 312, 300, 370), "pointed": (200, 312, 310, 400), "long": (196, 316, 300, 436)}


def portrait(c, seed=1):
    """c: dict of settings; returns the SVG text."""
    random.seed(seed)
    skin = c["skin"]; skin_l = shade(skin, 1.12); skin_d = shade(skin, 0.68)
    fem = c.get("female", False)
    out = []
    a = out.append
    bg = c["bg"]
    a(f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<defs>
  <radialGradient id="bg" cx="{c.get('bg_cx','40%')}" cy="32%" r="85%">
    <stop offset="0" stop-color="{bg[0]}"/><stop offset="0.35" stop-color="{bg[1]}"/>
    <stop offset="0.7" stop-color="{bg[2]}"/><stop offset="1" stop-color="{bg[3]}"/>
  </radialGradient>
  <filter id="cloud" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.016" numOctaves="3" seed="{seed}"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.2  0 0 0 0 0.18  0 0 0 0 0.12  2 0 0 0 -0.95"/>
    <feGaussianBlur stdDeviation="7"/>
  </filter>
  <radialGradient id="skin" cx="42%" cy="35%" r="70%">
    <stop offset="0" stop-color="{skin_l}"/><stop offset="0.55" stop-color="{skin}"/><stop offset="1" stop-color="{skin_d}"/>
  </radialGradient>
  <linearGradient id="neck" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{skin_d}"/><stop offset="1" stop-color="{skin}"/>
  </linearGradient>
  <filter id="wool" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.25 0.04" numOctaves="3" seed="2" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.7 0 0 0 -0.35" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="linen" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.3" numOctaves="2" seed="3" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 -0.25" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <radialGradient id="vig" cx="50%" cy="45%" r="70%"><stop offset="0.6" stop-color="#100c08" stop-opacity="0"/><stop offset="1" stop-color="#100c08" stop-opacity="0.45"/></radialGradient>
  <radialGradient id="glow" cx="50%" cy="40%" r="50%"><stop offset="0" stop-color="#fff6dc" stop-opacity="1"/><stop offset="0.5" stop-color="#f4d68a" stop-opacity="0.5"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  <filter id="b2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="b6" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  {c.get('defs','')}
</defs>
<rect width="512" height="512" fill="url(#bg)"/>
<rect width="512" height="512" filter="url(#cloud)" opacity="{c.get('cloud',0.6)}"/>
''')
    if c.get("glow"):
        a('<ellipse cx="256" cy="230" rx="230" ry="230" fill="url(#glow)" style="mix-blend-mode:screen"/>')
    a(c.get("behind", ""))  # back hair, headcloth, background props

    # garment
    g = c["garment"]
    a(f'<path d="{SHOULDERS}" fill="{g}"/>')
    a(f'<path d="{SHOULDERS}" fill="#000" filter="url(#{c.get("fabric","wool")})" opacity="0.3"/>')
    a(c.get("garment_extra", ""))
    # neck
    a(f'<path d="M214 300 L298 300 L298 366 C284 384 228 384 214 366 Z" fill="url(#neck)"/>')
    a(f'<path d="M206 362 C226 392 286 392 306 362 L300 380 C280 404 232 404 212 380 Z" fill="#000" opacity="0.22"/>')
    a(c.get("over_neck", ""))  # collars, necklaces, cloaks over the shoulder

    # face group (narrower for women and the young)
    sx = c.get("face_sx", 0.94 if fem else 1.0)
    a(f'<g transform="translate(256 240) scale({sx} 1) translate(-256 -240)">')
    if c.get("ears", True):
        a(f'<ellipse cx="172" cy="250" rx="14" ry="26" fill="{skin}"/><ellipse cx="340" cy="250" rx="14" ry="26" fill="{skin_d}"/>')
        if c.get("earrings"):
            a(f'<circle cx="174" cy="282" r="6" fill="none" stroke="{c["earrings"]}" stroke-width="3.5"/><circle cx="338" cy="282" r="6" fill="none" stroke="{c["earrings"]}" stroke-width="3.5"/>')
    face = c.get("face", FACE)
    a(f'<path d="{face}" fill="url(#skin)"/>')
    a(f'<path d="M322 200 C330 240 326 290 300 330" stroke="{skin_d}" stroke-width="16" fill="none" opacity="0.45" filter="url(#b6)"/>')
    a(f'<path d="M206 250 C214 270 216 284 214 296" stroke="{skin_d}" stroke-width="8" fill="none" opacity="0.3" filter="url(#b6)"/>')
    if fem or c.get("blush"):
        a(f'<ellipse cx="212" cy="270" rx="18" ry="10" fill="#c0604a" opacity="0.18" filter="url(#b6)"/><ellipse cx="300" cy="270" rx="18" ry="10" fill="#c0604a" opacity="0.14" filter="url(#b6)"/>')
    for (y, op) in c.get("forehead_lines", []):
        a(f'<path d="M222 {y} C240 {y-4} 272 {y-4} 290 {y}" stroke="{skin_d}" stroke-width="2.2" fill="none" opacity="{op}"/>')
    if c.get("crows"):
        a(f'<path d="M198 236 l-12 6 M198 242 l-12 10 M314 236 l12 6 M314 242 l12 10" stroke="{skin_d}" stroke-width="2" opacity="0.6"/>')
    if c.get("eyebags"):
        a(f'<path d="M208 238 C218 246 232 246 242 238 M270 238 C280 246 294 246 304 238" stroke="{skin_d}" stroke-width="2.4" fill="none" opacity="0.7"/>')

    # beard
    beard = c.get("beard")
    if beard:
        bc = c["beard_color"]
        d = BEARDS[beard]
        a(f'<path d="{d}" fill="{bc}"/>')
        a(f'<path d="{d}" fill="none" stroke="{bc}" stroke-width="8" filter="url(#b2)" opacity="0.8"/>')
        x0, y0, x1, y1 = BEARD_BOX[beard]
        hl = c.get("beard_hl", shade(bc, 1.35))
        for _ in range(int(c.get("beard_strands", 40))):
            x = random.uniform(x0, x1); y = random.uniform(y0, y1 - 26)
            k = (x - 256) / 50
            col, op = (hl, 0.55) if random.random() < 0.85 else ("#000", 0.25)
            a(f'<path d="M{x:.0f} {y:.0f} q{-k*4:.1f} 14 {-k*6:.1f} 26" stroke="{col}" stroke-width="2" fill="none" opacity="{op}"/>')
        # mustache
        a(f'<path d="M222 296 C234 284 248 284 256 290 C264 284 278 284 290 296 C280 296 268 298 256 300 C244 298 232 296 222 296 Z" fill="{bc}"/>')
        a(f'<path d="M236 310 C248 312 264 312 276 310" stroke="#3e1c12" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
        a(f'<path d="M240 314 C250 320 262 320 272 314" stroke="#7a3a2a" stroke-width="4" fill="none" opacity="0.6"/>')
    else:
        lip = c.get("lip", "#9a4a3e")
        if fem:
            a(f'<path d="M234 306 C244 300 252 302 256 304 C260 302 268 300 278 306 C268 310 244 310 234 306 Z" fill="{lip}"/>')
            a(f'<path d="M236 307 C246 320 266 320 276 307 C266 311 246 311 236 307 Z" fill="{shade(lip,1.12)}"/>')
            a(f'<path d="M234 306 C246 310 266 310 278 306" stroke="#4a1e18" stroke-width="1.8" fill="none" opacity="0.7"/>')
        else:
            a(f'<path d="M236 306 C248 310 264 310 276 306" stroke="#4a2418" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
            a(f'<path d="M240 312 C250 320 262 320 272 312" stroke="{lip}" stroke-width="4" fill="none" opacity="0.5"/>')
        if c.get("chin_shadow"):
            a(f'<path d="M222 330 C240 346 272 346 290 330" stroke="{skin_d}" stroke-width="6" fill="none" opacity="0.25" filter="url(#b2)"/>')

    # nose
    nose = c.get("nose", "M252 214 C250 236 246 254 240 266 C246 274 266 274 272 266")
    a(f'<path d="{nose}" stroke="{skin_d}" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.8"/>')
    a(f'<ellipse cx="248" cy="238" rx="5" ry="18" fill="{skin_l}" opacity="0.5" filter="url(#b2)"/>')

    # eyes
    iris = c.get("iris", "#3a2416")
    lid = c.get("lid", 1.0)  # 1 = like Noah; <1 more open, >1 heavier lids
    kohl = c.get("kohl")
    for cx, sgn in ((224, -1), (288, 1)):
        x0 = cx - 20; x1 = cx + 20
        a(f'<path d="M{x0} 222 C{x0+10} 212 {x1-10} 210 {x1} 220 C{x1-10} 228 {x0+10} 230 {x0} 222 Z" fill="#efe2d2"/>')
        a(f'<circle cx="{cx}" cy="220" r="8.5" fill="{iris}"/><circle cx="{cx}" cy="220" r="4" fill="#120a06"/><circle cx="{cx+3}" cy="217" r="2.2" fill="#fff"/>')
        top = 212 - (1 - lid) * 8  # how far the upper lid covers
        a(f'<path d="M{x0-1} 222 C{x0+10} {top} {x1-10} {top} {x1+1} 222 L{x1+1} 200 L{x0-1} 200 Z" fill="{skin}"/>')
        line = "#0e0806" if kohl else "#24160e"
        w = 4.4 if kohl else 3.2
        a(f'<path d="M{x0-2} 222 C{x0+10} {top} {x1-10} {top} {x1+2} 222" stroke="{line}" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
        if kohl:
            ext = 10 * sgn
            outer = x1 if sgn > 0 else x0
            a(f'<path d="M{outer} 221 l{ext} -4" stroke="#0e0806" stroke-width="3" stroke-linecap="round"/>')
            a(f'<path d="M{x0+2} 226 C{x0+12} 231 {x1-12} 231 {x1-2} 225" stroke="#0e0806" stroke-width="1.8" fill="none" opacity="0.8"/>')
        else:
            a(f'<path d="M{x0+2} 230 C{x0+14} 236 {x1-14} 236 {x1-2} 230" stroke="{skin_d}" stroke-width="2" fill="none" opacity="0.6"/>')
    # brows
    bw = c.get("brow_w", 8)
    bcol = c.get("brow", "#2a1a10")
    by = c.get("brow_y", 0)
    a(f'<path d="M198 {200+by} C210 {190+by} 230 {190+by} 246 {198+by}" stroke="{bcol}" stroke-width="{bw}" fill="none" stroke-linecap="round"/>')
    a(f'<path d="M266 {198+by} C282 {190+by} 302 {190+by} 314 {200+by}" stroke="{bcol}" stroke-width="{bw}" fill="none" stroke-linecap="round"/>')
    a(c.get("face_extra", ""))
    a('</g>')

    a(c.get("front", ""))  # hair over the forehead, headcloth, crown
    a('<rect width="512" height="512" fill="url(#vig)"/>')
    a('</svg>')
    return "\n".join(x for x in out if x)


def hair_strands(x0, y0, x1, y1, n, col, op=0.5, length=40, seed=7):
    random.seed(seed)
    s = []
    for _ in range(n):
        x = random.uniform(x0, x1); y = random.uniform(y0, y1)
        k = (x - 256) / 120
        s.append(f'<path d="M{x:.0f} {y:.0f} q{k*6:.1f} {length*0.5:.0f} {k*10:.1f} {length:.0f}" stroke="{col}" stroke-width="2.2" fill="none" opacity="{op}"/>')
    return "".join(s)



# ---- shared parts (head-and-shoulders props) ----
CLOTH_BACK = "M150 220 C140 130 192 90 256 90 C320 90 372 130 362 220 C372 290 392 350 414 420 C380 440 340 440 320 420 L192 420 C172 440 132 440 98 420 C120 350 140 290 150 220 Z"
CLOTH_FRONT = "M168 236 C160 150 200 100 258 100 C316 100 356 150 346 236 C338 200 320 176 300 170 C270 160 240 160 212 170 C190 178 174 202 168 236 Z"
SHORT_HAIR = "M172 226 C164 148 204 110 256 110 C308 110 348 148 340 226 C334 192 318 170 296 164 C270 156 242 156 216 164 C194 170 178 192 172 226 Z"
CURLY_TOP = "M170 232 C156 150 198 100 256 100 C314 100 356 150 342 232 C336 196 322 176 300 168 C272 160 240 160 212 168 C190 176 176 196 170 232 Z"
W_HAIR_BACK = "M168 230 C160 140 200 104 256 104 C312 104 352 140 344 230 C352 300 366 360 380 420 C350 440 310 432 300 400 L212 400 C202 432 162 440 132 420 C146 360 160 300 168 230 Z"
W_VEIL = "M148 210 C136 120 190 84 256 84 C322 84 376 120 364 210 C376 290 400 360 430 440 C380 460 330 450 310 420 L202 420 C182 450 132 460 82 440 C112 360 136 290 148 210 Z"
W_HAIR_FRONT = "M176 236 C170 150 206 112 256 112 C306 112 342 150 336 236 C330 196 314 170 290 160 C276 156 264 160 256 172 C248 160 236 156 222 160 C198 170 182 196 176 236 Z"
WIG_BACK = "M162 230 C156 140 200 102 256 102 C312 102 356 140 350 230 L356 352 C330 362 300 360 296 350 L216 350 C212 360 182 362 156 352 Z"
WIG_FRINGE = "M166 248 C162 150 204 106 256 106 C308 106 350 150 346 248 L334 248 L334 188 L178 188 L178 248 Z"
CAP = "M178 200 C176 140 210 96 256 92 C302 96 336 140 334 200 C300 186 212 186 178 200 Z"
HOOD = "M120 300 C110 150 180 70 256 70 C332 70 402 150 392 300 C400 380 420 440 440 512 L72 512 C92 440 112 380 120 300 Z"
HOOD_IN = "M168 250 C160 160 206 112 256 112 C306 112 352 160 344 250 C340 300 330 340 312 370 L200 370 C182 340 172 300 168 250 Z"


def p_wool(d, col, op=0.3, filt="wool"):
    return f'<path d="{d}" fill="{col}"/><path d="{d}" fill="#000" filter="url(#{filt})" opacity="{op}"/>'


def headcloth(col, band="#3a2a1e", hair="#2a1e16"):
    """Returns (behind, front) for a wool headcloth held by a band."""
    behind = p_wool(CLOTH_BACK, col, 0.28) + \
        '<path d="M150 230 C150 300 136 360 110 418 M362 230 C362 300 376 360 402 418" stroke="#000" stroke-width="6" fill="none" opacity="0.12"/>'
    front = p_wool(CLOTH_FRONT, col, 0.3) + \
        f'<path d="M176 196 C210 176 302 176 336 196" stroke="{band}" stroke-width="11" fill="none" stroke-linecap="round"/>' + \
        hair_strands(180, 196, 192, 232, 8, hair, 0.8, 22, 3) + hair_strands(320, 196, 332, 232, 8, hair, 0.8, 22, 4)
    return behind, front


def short_hair(col, hl, curly=False, band=None):
    d = CURLY_TOP if curly else SHORT_HAIR
    s = f'<path d="{d}" fill="{col}"/>' + hair_strands(186, 112, 326, 166, 30, hl, 0.5, 22, 15)
    if curly:
        s += "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{col}"/><circle cx="{x-2}" cy="{y-2}" r="4" fill="{hl}" opacity="0.35"/>'
                     for x, y in ((180, 186), (194, 150), (218, 124), (248, 112), (280, 114), (310, 128), (330, 156), (336, 190)))
    if band:
        s += f'<path d="M176 192 C210 172 302 172 336 192" stroke="{band}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    return s


def woman(hair, hl, veil=None, veil_op=0.95, side=True):
    """Returns (behind, over_neck, front) for a woman's long hair and optional veil."""
    behind = ""
    if veil:
        behind += f'<path d="{W_VEIL}" fill="{veil}" opacity="{veil_op}"/><path d="{W_VEIL}" fill="#000" filter="url(#wool)" opacity="0.22"/>'
    behind += f'<path d="{W_HAIR_BACK}" fill="{hair}"/>' + hair_strands(150, 250, 370, 400, 50, hl, 0.5, 50, 5)
    over = ""
    if side:
        over = (f'<path d="M166 330 C156 392 166 452 186 512 L230 512 C212 452 204 392 206 346 Z" fill="{hair}"/>'
                f'<path d="M346 330 C356 392 346 452 326 512 L282 512 C300 452 308 392 306 346 Z" fill="{hair}"/>'
                + hair_strands(176, 350, 206, 470, 14, hl, 0.6, 40, 16) + hair_strands(306, 350, 336, 470, 14, hl, 0.6, 40, 17))
    front = f'<path d="{W_HAIR_FRONT}" fill="{hair}"/>' + hair_strands(196, 120, 316, 160, 20, hl, 0.5, 30, 8)
    return behind, over, front


def stripes(cols, w=34, step=120, angle=180):
    s = ""
    x = -80
    i = 0
    while x < 520:
        col = cols[i % len(cols)]
        s += f'<path d="M{x} 340 L{x+angle} 560" stroke="{col}" stroke-width="{w if i % 2 == 0 else w//3}" fill="none"/>'
        x += step // 2
        i += 1
    return f'<g clip-path="url(#sh)" opacity="0.9">{s}</g><path d="{SHOULDERS}" fill="#000" filter="url(#wool)" opacity="0.22"/>'


def hem(col, y=440, h=26, zig="#e8d8b4"):
    z = "".join(f'<path d="M{x} {y+h-6} l16 -12 l16 12" stroke="{zig}" stroke-width="4" fill="none"/>' for x in range(30, 490, 32))
    return f'<g clip-path="url(#sh)"><rect x="0" y="{y}" width="512" height="{h}" fill="{col}"/>{z}</g>'


def wrap(col, op=1.0):
    """A mantle thrown over the left shoulder, crossing the chest."""
    d = "M40 512 C52 446 104 404 176 392 C220 386 250 400 290 440 C320 470 340 492 350 512 Z"
    return f'<path d="{d}" fill="{col}" opacity="{op}"/><path d="{d}" fill="#000" filter="url(#wool)" opacity="0.3"/>' \
           '<path d="M176 392 C220 400 260 430 300 472" stroke="#000" stroke-width="4" fill="none" opacity="0.2"/>'


def rolled_edge(col):
    """Canaanite robe with a thick rolled border across the chest (Syro-Canaanite rulers)."""
    d = "M60 470 C140 420 220 410 300 440 C360 460 420 480 460 500"
    return f'<g clip-path="url(#sh)"><path d="{d}" stroke="{col}" stroke-width="24" fill="none"/><path d="{d}" stroke="#fff" stroke-width="5" fill="none" opacity="0.25" transform="translate(0 -6)"/></g>'


def wig(col="#141010", hl="#2e2622", male=True):
    """Returns (behind, front) for an Egyptian shoulder-length wig."""
    behind = f'<path d="{WIG_BACK}" fill="{col}"/>' + hair_strands(160, 240, 352, 340, 40, hl, 0.7, 40, 9)
    front = f'<path d="{WIG_FRINGE}" fill="{col}"/>' + hair_strands(180, 116, 332, 170, 26, hl, 0.7, 24, 10)
    return behind, front


def shaved(skin):
    return f'<path d="M180 190 C186 140 216 116 256 116 C296 116 326 140 332 190" stroke="{shade(skin,1.25)}" stroke-width="10" fill="none" opacity="0.35" filter="url(#b6)"/>'


def collar(cols, rows=2, cy=356):
    s = ""
    for r in range(rows):
        rx, ry = 92 + r * 16, 52 + r * 13
        for i, a in enumerate(range(22 + r * 2, 159 - r * 2, 8)):
            s += f'<circle cx="{256 + rx*math.cos(math.radians(a)):.1f}" cy="{cy + ry*math.sin(math.radians(a)):.1f}" r="5.5" fill="{cols[(i + r) % len(cols)]}"/>'
    return s


def chain(col="#d8a83a", cy=356):
    s = "".join(f'<ellipse cx="{256 + 118*math.cos(math.radians(a)):.1f}" cy="{cy + 80*math.sin(math.radians(a)):.1f}" rx="7" ry="5" fill="none" stroke="{col}" stroke-width="3.4"/>'
                for a in range(24, 157, 6))
    return s


def seal_cord(cord="#5a3a22", seal="#8a8478"):
    return (f'<path d="M206 372 C214 420 236 452 256 462 C276 452 298 420 306 372" stroke="{cord}" stroke-width="4" fill="none"/>'
            f'<rect x="246" y="458" width="20" height="38" rx="4" fill="{seal}"/><path d="M246 470 h20 M246 482 h20" stroke="#000" stroke-width="1.5" opacity="0.4"/>')


def circlet(col="#d4a640"):
    return f'<path d="M176 194 C210 174 302 174 336 194" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round"/>' \
           f'<circle cx="256" cy="180" r="7" fill="{col}"/>'


def cap(col, band=None):
    s = p_wool(CAP, col, 0.25)
    if band:
        s += f'<path d="M178 200 C212 186 300 186 334 200" stroke="{band}" stroke-width="8" fill="none"/>'
    return s


def crowd(col, light=False, n=2):
    """Faint figures behind the speaker, for a group."""
    s = ""
    for x, y, sc in ((96, 290, 0.8), (416, 290, 0.8), (40, 320, 0.7), (472, 320, 0.7))[:n]:
        s += (f'<g transform="translate({x} {y}) scale({sc})" opacity="{0.55 if light else 0.6}" filter="url(#b6)">'
              f'<ellipse cx="0" cy="-60" rx="46" ry="56" fill="{col}"/>'
              f'<path d="M-120 200 C-110 80 -60 40 0 40 C60 40 110 80 120 200 Z" fill="{col}"/></g>')
    return s


def bow(col="#5a3a1e"):
    return f'<path d="M60 400 C170 330 360 380 470 500" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/>' \
           f'<path d="M60 400 L470 500" stroke="#d8cbb0" stroke-width="2" opacity="0.7"/>'


def fur(col):
    d = "M40 512 C46 440 90 404 160 392 C190 388 206 380 214 366 L300 366 C306 380 322 388 352 392 C422 404 466 440 472 512 Z"
    tufts = "".join(f'<path d="M{x} {y} q4 12 -2 22" stroke="{shade(col,0.6)}" stroke-width="3" fill="none" opacity="0.7"/>'
                    for x, y in ((80, 440), (120, 420), (160, 410), (200, 400), (310, 404), (350, 410), (390, 420), (430, 440), (100, 470), (420, 470), (260, 460), (200, 450), (320, 450)))
    return f'<path d="{d}" fill="{col}"/><path d="{d}" fill="#000" filter="url(#wool)" opacity="0.45"/>{tufts}'


def staff(col="#6a4a2a"):
    return f'<path d="M440 512 L410 230" stroke="{col}" stroke-width="12" stroke-linecap="round"/><path d="M410 230 C400 210 420 196 432 212" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round"/>'




# ---- helpers for the Gospel of John avatars ----
TURBAN = "M164 214 C150 150 190 92 256 90 C322 92 362 150 348 214 C330 190 300 180 256 180 C212 180 182 190 164 214 Z"
HELMET = "M168 214 C160 140 204 96 256 94 C308 96 352 140 344 214 C330 196 300 186 256 186 C212 186 182 196 168 214 Z"


def turban(col="#eeeae2", line="#bdb6a8", band=None, plate=False):
    wraps = "".join(f'<path d="M{170+i*4} {196-i*20} C210 {176-i*24} 300 {176-i*24} {342-i*4} {196-i*20}" stroke="{line}" stroke-width="3" fill="none" opacity="0.8"/>' for i in range(4))
    s = f'<path d="{TURBAN}" fill="{col}"/>{wraps}'
    if band:
        s += f'<path d="M166 206 C204 186 308 186 346 206" stroke="{band}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if plate:
        s += '<rect x="226" y="184" width="60" height="16" rx="3" fill="#d8b44a"/><rect x="226" y="184" width="60" height="5" rx="2" fill="#f4dc8a" opacity="0.8"/>'
    return s


def helmet(col="#6a6a70", hl="#a8a8b0"):
    """Roman iron helmet with a neck guard and cheek pieces (cheeks drawn in `behind`-safe front layer)."""
    return (f'<path d="M150 236 C150 250 170 258 184 252 L178 210 Z" fill="{col}"/><path d="M362 236 C362 250 342 258 328 252 L334 210 Z" fill="{col}"/>'
            f'<path d="{HELMET}" fill="{col}"/>'
            f'<path d="M176 206 C210 188 302 188 336 206" stroke="{hl}" stroke-width="7" fill="none"/>'
            f'<path d="M256 96 L256 186" stroke="{hl}" stroke-width="5" opacity="0.6"/>'
            f'<path d="M176 218 C172 260 180 290 194 312 L210 300 C200 280 196 254 198 224 Z" fill="{col}"/>'
            f'<path d="M336 218 C340 260 332 290 318 312 L302 300 C312 280 316 254 314 224 Z" fill="{col}"/>'
            f'<circle cx="198" cy="262" r="4" fill="{hl}"/><circle cx="314" cy="262" r="4" fill="{hl}"/>')


def mail(col="#5a5a62"):
    rows = "".join(f'<path d="M{x} {y} q6 6 12 0" stroke="#000" stroke-width="2" fill="none" opacity="0.35"/>' for y in range(400, 512, 10) for x in range(40 + (y // 10 % 2) * 6, 472, 12))
    return f'<path d="{SHOULDERS}" fill="{col}"/><g clip-path="url(#sh)">{rows}</g>'


def mantle_head(col, stripe=None, hair="#2a1e16", op=0.28):
    """A mantle (tallit) pulled over the head; optional dark stripes near the edge."""
    behind = p_wool(CLOTH_BACK, col, op)
    front = p_wool(CLOTH_FRONT, col, op) + hair_strands(180, 196, 192, 232, 8, hair, 0.8, 22, 3) + hair_strands(320, 196, 332, 232, 8, hair, 0.8, 22, 4)
    if stripe:
        behind += f'<path d="M122 380 C140 330 146 300 150 260 M390 380 C372 330 366 300 362 260" stroke="{stripe}" stroke-width="9" fill="none" opacity="0.8"/>'
        front += f'<path d="M176 210 C210 172 302 172 336 210" stroke="{stripe}" stroke-width="6" fill="none" opacity="0.7"/>'
    return behind, front


def tzitzit(col="#3a5a8a"):
    return "".join(f'<path d="M{x} 470 l{d} 42 M{x+6} 470 l{d} 42 M{x+12} 470 l{d} 42" stroke="{col}" stroke-width="3"/>'
                   + f'<path d="M{x} 470 l{d} 42 M{x+6} 470 l{d} 42" stroke="#e8e2d4" stroke-width="2" opacity="0.8" transform="translate(3 0)"/>'
                   for x, d in ((96, -2), (404, 2)))


def tefillin():
    return '<rect x="240" y="150" width="32" height="28" rx="3" fill="#1a1412"/><path d="M182 196 C200 176 312 176 330 196" stroke="#1a1412" stroke-width="4" fill="none"/>'


def mantle_over(col, op=1.0):
    """A mantle over both shoulders, open at the neck."""
    d = "M40 512 C46 440 90 404 160 392 C186 388 204 380 214 368 C212 420 200 470 196 512 Z M472 512 C466 440 422 404 352 392 C326 388 308 380 298 368 C300 420 312 470 316 512 Z"
    return f'<path d="{d}" fill="{col}" opacity="{op}"/><path d="{d}" fill="#000" filter="url(#wool)" opacity="0.3"/>'


def prop(kind, x=430, y=420, s=1.0, col=None):
    """Small objects at the lower edge (kept off the face)."""
    if kind == "palm":
        c = col or "#4a6a2e"
        st = f'<path d="M{x} 512 Q{x-6} {y} {x-14} {y-200*s}" stroke="{c}" stroke-width="5" fill="none"/>'
        for i in range(14):
            t = i / 14; px = x - 14 * s * t * 1.0 - 0; py = 512 - (512 - (y - 200 * s)) * t
            st += f'<path d="M{px:.0f} {py:.0f} l{-34*s:.0f} {16*s:.0f} M{px:.0f} {py:.0f} l{30*s:.0f} {18*s:.0f}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>'
        return st
    if kind == "jar":
        c = col or "#a8643a"
        return (f'<path d="M{x-34*s} {y} C{x-50*s} {y+40*s} {x-46*s} {y+92*s} {x} {y+100*s} C{x+46*s} {y+92*s} {x+50*s} {y+40*s} {x+34*s} {y} '
                f'L{x+18*s} {y-14*s} L{x-18*s} {y-14*s} Z" fill="{c}"/><path d="M{x-18*s} {y-14*s} h{36*s}" stroke="#5a3218" stroke-width="5"/>'
                f'<path d="M{x-30*s} {y+30*s} C{x-10*s} {y+40*s} {x+10*s} {y+40*s} {x+30*s} {y+30*s}" stroke="#5a3218" stroke-width="3" fill="none" opacity="0.5"/>')
    if kind == "lamp":
        return (f'<ellipse cx="{x}" cy="{y-40}" rx="70" ry="70" fill="#ffcf6a" opacity="0.35" filter="url(#b14)" style="mix-blend-mode:screen"/>'
                f'<path d="M{x-30} {y} C{x-30} {y-18} {x+30} {y-18} {x+34} {y-6} L{x+46} {y-10} L{x+40} {y+4} C{x+20} {y+14} {x-20} {y+14} {x-30} {y} Z" fill="#9a5a32"/>'
                f'<path d="M{x+44} {y-12} C{x+40} {y-30} {x+50} {y-40} {x+46} {y-54} C{x+58} {y-40} {x+54} {y-24} {x+44} {y-12} Z" fill="#ffd27a"/>')
    if kind == "torch":
        return (f'<ellipse cx="{x}" cy="{y-80}" rx="90" ry="90" fill="#ff9a3a" opacity="0.35" filter="url(#b14)" style="mix-blend-mode:screen"/>'
                f'<path d="M{x+10} 512 L{x} {y-40}" stroke="#4a3220" stroke-width="12" stroke-linecap="round"/>'
                f'<path d="M{x} {y-40} C{x-22} {y-70} {x-6} {y-100} {x+2} {y-130} C{x+18} {y-100} {x+26} {y-70} {x} {y-40} Z" fill="#ffb24a"/>'
                f'<path d="M{x} {y-46} C{x-10} {y-64} {x-2} {y-84} {x+2} {y-96} C{x+10} {y-80} {x+12} {y-64} {x} {y-46} Z" fill="#fff0b0"/>')
    if kind == "scroll":
        return (f'<rect x="{x-60}" y="{y}" width="120" height="44" fill="#e4d4ac"/><rect x="{x-72}" y="{y-6}" width="18" height="56" rx="8" fill="#8a5a32"/>'
                f'<rect x="{x+54}" y="{y-6}" width="18" height="56" rx="8" fill="#8a5a32"/>')
    if kind == "cup":
        return (f'<path d="M{x-30} {y} L{x+30} {y} C{x+28} {y+34} {x+14} {y+44} {x} {y+44} C{x-14} {y+44} {x-28} {y+34} {x-30} {y} Z" fill="#b8784a"/>'
                f'<ellipse cx="{x}" cy="{y}" rx="30" ry="8" fill="#5a1e2a"/><path d="M{x} {y+44} v24 M{x-16} {y+70} h32" stroke="#b8784a" stroke-width="7"/>')
    if kind == "purse":
        return f'<path d="M{x-30} {y} C{x-40} {y+50} {x+40} {y+50} {x+30} {y} C{x+14} {y-10} {x-14} {y-10} {x-30} {y} Z" fill="#6a4426"/><path d="M{x-24} {y-2} C{x-8} {y+8} {x+8} {y+8} {x+24} {y-2}" stroke="#2e1c10" stroke-width="4" fill="none"/>'
    if kind == "alabaster":
        return (f'<path d="M{x-24} {y+10} C{x-36} {y+60} {x-26} {y+96} {x} {y+100} C{x+26} {y+96} {x+36} {y+60} {x+24} {y+10} L{x+12} {y-14} L{x-12} {y-14} Z" fill="#efe6d6"/>'
                f'<ellipse cx="{x}" cy="{y-16}" rx="14" ry="6" fill="#d8ccb4"/><path d="M{x-18} {y+40} C{x-6} {y+48} {x+6} {y+48} {x+18} {y+40}" stroke="#c8b89c" stroke-width="3" fill="none"/>')
    if kind == "fig":
        c = col or "#3e5a2a"
        return "".join(f'<path d="M{px} {py} c-30 -20 -34 -60 -10 -80 c10 20 30 10 40 30 c10 -20 34 -10 30 20 c-4 24 -30 30 -60 30 Z" fill="{c}" opacity="0.85" transform="rotate({r} {px} {py})"/>'
                       for px, py, r in ((70, 200, -20), (450, 170, 30), (40, 300, -10), (470, 290, 20)))
    if kind == "stones":
        return "".join(f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{rx*0.7:.0f}" fill="#8a8274"/><ellipse cx="{px-4}" cy="{py-4}" rx="{rx*0.6:.0f}" ry="{rx*0.35:.0f}" fill="#b0a898"/>'
                       for px, py, rx in ((440, 470, 22), (470, 500, 18), (70, 490, 20)))
    if kind == "mat":
        return f'<rect x="{x-80}" y="{y}" width="160" height="40" rx="18" fill="#b89a5a"/>' + "".join(f'<path d="M{x-70+i*14} {y+4} v32" stroke="#8a6a3a" stroke-width="3"/>' for i in range(11))
    if kind == "embers":
        return (f'<ellipse cx="{x}" cy="{y+60}" rx="120" ry="60" fill="#ff7a2a" opacity="0.35" filter="url(#b14)" style="mix-blend-mode:screen"/>'
                + "".join(f'<circle cx="{x+dx}" cy="{y+60+dy}" r="{r}" fill="{c}"/>' for dx, dy, r, c in ((-30, 10, 10, "#ff9a3a"), (0, 0, 12, "#ffcf6a"), (28, 8, 9, "#e8582a"), (-8, 22, 8, "#ff7a2a"))))
    if kind == "wheat":
        c = col or "#d8c07a"
        s_ = ""
        for k, bx in enumerate((x - 30, x, x + 30)):
            s_ += f'<path d="M{bx} 512 Q{bx-4} {y} {bx-10} {y-130}" stroke="{c}" stroke-width="3" fill="none"/>'
            s_ += "".join(f'<ellipse cx="{bx-10+(j%2)*8-4}" cy="{y-130+j*9}" rx="5" ry="9" fill="{c}"/>' for j in range(8))
        return s_
    if kind == "reeds":
        c = col or "#6a7a4a"
        return "".join(f'<path d="M{px} 512 q{l} -120 {l*2} -{h}" stroke="{c}" stroke-width="5" fill="none"/>' for px, l, h in ((30, 6, 300), (60, -4, 260), (90, 8, 220), (440, -6, 280), (470, 4, 320), (500, -8, 240)))
    if kind == "columns":
        c = col or "#6a6460"
        return "".join(f'<rect x="{px}" y="60" width="44" height="452" fill="{c}" opacity="0.7"/><rect x="{px-8}" y="52" width="60" height="18" fill="{c}" opacity="0.7"/>' for px in (20, 448))
    if kind == "rock":
        c = col or "#3a3430"
        return f'<path d="M0 0 H512 V140 C420 110 360 60 256 60 C152 60 92 110 0 140 Z" fill="{c}" opacity="0.8"/>'
    if kind == "stars":
        import random as _r
        rr = _r.Random(5)
        return "".join(f'<circle cx="{rr.uniform(10,500):.0f}" cy="{rr.uniform(10,200):.0f}" r="{rr.uniform(1,2.4):.1f}" fill="#fff8e0" opacity="{rr.uniform(0.4,0.9):.2f}"/>' for _ in range(40))
    return ""


def M(skin="#9a6440", bg=("#f0d8b0", "#c89a62", "#7a5230", "#26180e"), garment="#9a7e58", head="hair", hair="#1e1612", hl="#4a3a30",
      beard="short", beard_color=None, mantle=None, stripe=None, crowd_n=0, crowd_col="#2a1e14", props="", back_props="", age=0,
      curly=False, band=None, brow=None, iris="#2e1e12", lid=1.0, extra=None, fabric="wool", tz=None, female=False, veil=None, earrings=None):
    """Builds the settings dict for a typical first-century figure."""
    c = dict(bg=bg, skin=skin, garment=garment, defs=f'<clipPath id="sh"><path d="{SHOULDERS}"/></clipPath>', fabric=fabric, iris=iris, lid=lid)
    behind = back_props + (crowd(crowd_col, n=crowd_n) if crowd_n else "")
    front = ""
    over = ""
    if female:
        b, o, f = woman(hair, hl, veil=veil)
        behind += b; over += o; front += f
        c.update(female=True, kohl=True, brow=brow or "#1a120e", brow_w=6, brow_y=2, lip="#9a4a3e")
        if earrings:
            c["earrings"] = earrings
    else:
        if head == "hair":
            front += short_hair(hair, hl, curly=curly, band=band)
        elif head == "cloth":
            b, f = headcloth(mantle or "#c8b896", band or "#5a4a36", hair)
            behind += b; front += f
        elif head == "mantle":
            b, f = mantle_head(mantle or "#e8e0cc", stripe, hair)
            behind += b; front += f
        elif head == "turban":
            front += turban(band=band, plate=(extra == "plate"))
        elif head == "helmet":
            front += helmet()
        elif head == "long":
            hair_back = "M166 230 C160 150 200 110 256 110 C312 110 352 150 346 230 C352 290 360 340 372 390 C344 404 316 400 304 384 L208 384 C196 400 168 404 140 390 C152 340 160 290 166 230 Z"
            behind += f'<path d="{hair_back}" fill="{hair}"/>' + hair_strands(150, 240, 362, 380, 40, hl, 0.6, 44, 11)
            front += short_hair(hair, hl, curly=True)
        bc = beard_color or hair
        if beard:
            c.update(beard=beard, beard_color=bc, beard_strands=45)
        c.update(brow=brow or shade(hair, 0.9), brow_w=9, brow_y=3)
    if age >= 1:
        c.update(forehead_lines=[(176, 0.45)], crows=True)
    if age >= 2:
        c.update(forehead_lines=[(170, 0.5), (182, 0.45)], eyebags=True)
    ge = ""
    if mantle and head != "mantle" and not female:
        ge += wrap(mantle)
    if head == "mantle":
        ge += mantle_over(mantle or "#e8e0cc")
    if tz:
        ge += tzitzit(tz)
    c["behind"] = behind
    c["garment_extra"] = ge
    c["over_neck"] = over
    c["front"] = front + props
    return c


WARM, SAND, NIGHT, TEMPLE, BLUE, GREEN, FIRE, DAWN, ROSE, ROMAN = (('#f0d8b0', '#c89a62', '#7a5230', '#26180e'), ('#f2e6cc', '#d0b48a', '#86683e', '#2a1e12'), ('#8a90b0', '#4a5070', '#262a40', '#0e0e18'), ('#f2ead6', '#d4c098', '#8a7650', '#2a2216'), ('#e6eef0', '#a8bcc4', '#56707a', '#18242a'), ('#e8ecd0', '#b4bc84', '#626a3e', '#1e2212'), ('#f0b878', '#a8603a', '#4a2418', '#140a08'), ('#f6e4d8', '#d8a8a0', '#7a5a6a', '#22182a'), ('#f2dcc8', '#c89a7a', '#7a4e3a', '#241612'), ('#e8d8c8', '#b08a7a', '#6a3a34', '#1e0e0e'))


# ---- helpers for the Exodus avatars ----
NEMES_L = "M176 176 C146 200 124 250 120 300 C118 334 140 352 166 362 L172 452 L220 452 L216 362 C210 330 196 296 188 256 Z"
NEMES_R = "M336 176 C366 200 388 250 392 300 C394 334 372 352 346 362 L340 452 L292 452 L296 362 C302 330 316 296 324 256 Z"
NEMES_CAP = "M170 214 C160 140 202 100 256 100 C310 100 352 140 342 214 L336 190 C306 178 206 178 176 190 Z"
KHEPRESH = "M168 216 C150 170 158 96 210 70 C236 58 276 58 302 70 C354 96 362 170 344 216 C320 200 290 194 256 194 C222 194 192 200 168 216 Z"
URAEUS = ('<path d="M256 196 C246 180 248 160 256 150 C264 160 266 180 256 196 Z" fill="#c99c3e" stroke="#6a4a16" stroke-width="2"/>'
          '<ellipse cx="256" cy="160" rx="7" ry="9" fill="#d8b050" stroke="#6a4a16" stroke-width="2"/>')
FAKE_BEARD = ('<path d="M244 348 L268 348 L266 404 L246 404 Z" fill="#2a1c14"/>'
              '<path d="M246 360 h20 M246 372 h20 M246 384 h20 M247 396 h18" stroke="#6a4a2a" stroke-width="2"/>')


def nemes(gold="#d2ac54", blue="#25406e"):
    """Returns (defs, over_neck, front) for the striped royal headcloth."""
    pat = (f'<pattern id="nemes" width="512" height="16" patternUnits="userSpaceOnUse">'
           f'<rect width="512" height="9" fill="{gold}"/><rect y="9" width="512" height="7" fill="{blue}"/></pattern>')
    over = (f'<path d="{NEMES_L}" fill="url(#nemes)"/><path d="{NEMES_R}" fill="url(#nemes)"/>'
            f'<path d="{NEMES_L}" fill="#000" opacity="0.12"/><path d="{NEMES_R}" fill="#000" opacity="0.2"/>')
    front = (f'<path d="{NEMES_CAP}" fill="url(#nemes)"/>'
             f'<path d="M174 190 C206 176 306 176 338 190 L338 200 C306 186 206 186 174 200 Z" fill="{gold}"/>' + URAEUS.replace("196", "186").replace("150", "140").replace("160", "150"))
    return pat, over, front


def khepresh(col="#2a4a8a"):
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#d8c060" opacity="0.7"/>' for y in range(90, 200, 18) for x in range(186 + (y // 18 % 2) * 9, 330, 18)
                   if (x - 256) ** 2 / 90 ** 2 + (y - 140) ** 2 / 80 ** 2 < 1)
    return (f'<path d="{KHEPRESH}" fill="{col}"/>{dots}'
            f'<path d="{KHEPRESH}" fill="#fff" opacity="0.08"/>'
            f'<path d="M168 216 C192 200 222 194 256 194 C290 194 320 200 344 216" stroke="#d2ac54" stroke-width="6" fill="none"/>' + URAEUS)


def wesekh(cols, rows=6, cy=372):
    return "".join(f'<path d="M{256-r} {cy} A{r} {r*0.62:.0f} 0 0 0 {256+r} {cy}" stroke="{cols[i % len(cols)]}" stroke-width="13" fill="none"/>'
                   for i, r in enumerate(range(76, 76 + rows * 13, 13)))


def leopard():
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#3a2410" opacity="0.8"/>' for x, y in ((90, 450), (130, 420), (170, 470), (120, 490), (210, 430), (70, 490), (160, 400), (240, 470)))
    d = "M40 512 C52 446 104 404 176 392 C220 386 250 400 280 440 C300 470 310 492 314 512 Z"
    return f'<path d="{d}" fill="#c8963e"/>{spots}'


def scales(col="#8a6a3a"):
    rows = "".join(f'<path d="M{x} {y} a8 8 0 0 0 16 0" stroke="#3a2a14" stroke-width="2" fill="{col}"/>' for y in range(396, 512, 12) for x in range(40 + (y // 12 % 2) * 8, 472, 16))
    return f'<g clip-path="url(#sh)">{rows}</g>'


def tambourine(x=410, y=400):
    jingles = "".join(f'<circle cx="{x+62*math.cos(math.radians(a)):.0f}" cy="{y+62*math.sin(math.radians(a)):.0f}" r="7" fill="#d8b44a"/>' for a in range(0, 360, 45))
    return f'<circle cx="{x}" cy="{y}" r="62" fill="#e8d4a8" stroke="#8a5a2a" stroke-width="12"/>{jingles}'


def golden_glow(x=256, y=230, r=230):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r}" fill="url(#glow)" style="mix-blend-mode:screen"/>'


def waves():
    return "".join(f'<path d="M{-40+i*7} {300+i*28} q40 -24 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0" stroke="#e8f4f4" stroke-width="5" fill="none" opacity="{0.35-i*0.03:.2f}"/>' for i in range(6))


def brick_stack():
    return "".join(f'<rect x="{x}" y="{y}" width="40" height="18" fill="#a8643a" stroke="#6a3a1e" stroke-width="2"/>' for y in range(340, 420, 20) for x in range(370 + (y // 20 % 2) * 20, 500, 42))




# ---- helpers for the 1 Samuel avatars ----
def feathers(col="#d8c8a0", band="#a07a3a"):
    """Philistine feathered headdress (Medinet Habu): a band with upright strips."""
    s = ""
    for i in range(15):
        a = -70 + i * 10
        x = 256 + 92 * math.sin(math.radians(a))
        y = 180 - 40 * math.cos(math.radians(a))
        s += (f'<g transform="translate({x:.0f} {y:.0f}) rotate({a*0.55:.0f})">'
              f'<rect x="-8" y="-96" width="16" height="100" rx="8" fill="{col}"/>'
              f'<path d="M0 -90 V0" stroke="#8a7a5a" stroke-width="2" opacity="0.6"/></g>')
    s += f'<path d="M168 196 C206 172 306 172 344 196 L344 214 C306 190 206 190 168 214 Z" fill="{band}"/>'
    s += "".join(f'<circle cx="{x}" cy="{196 - abs(x-256)*0.05:.0f}" r="4" fill="#e8c870"/>' for x in range(186, 330, 18))
    return s


def lyre(x=420, y=380, col="#8a5a2e"):
    return (f'<path d="M{x-50} {y+120} L{x-60} {y-40} Q{x-62} {y-70} {x-40} {y-80} M{x+50} {y+120} L{x+60} {y-40} Q{x+62} {y-70} {x+40} {y-80}" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x-66} {y-48} L{x+66} {y-48}" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
            f'<rect x="{x-56}" y="{y+70}" width="112" height="60" rx="10" fill="{col}"/>'
            + "".join(f'<path d="M{x-36+i*14} {y-48} L{x-36+i*14} {y+72}" stroke="#efe2c4" stroke-width="2"/>' for i in range(6)))


def spear(x=440, col="#5a3e22", tip="#9aa0a4"):
    return (f'<path d="M{x} 512 L{x-10} 120" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M{x-10} 50 L{x-22} 126 L{x+2} 126 Z" fill="{tip}" stroke="#5a6064" stroke-width="2"/>')


def sling(x=420, y=400):
    return (f'<path d="M{x-20} {y-120} C{x-40} {y-20} {x-10} {y+40} {x+10} {y+60} C{x+30} {y+40} {x+40} {y-40} {x+30} {y-120}" stroke="#8a6a3a" stroke-width="5" fill="none"/>'
            f'<ellipse cx="{x+10}" cy="{y+66}" rx="22" ry="14" fill="#7a5a32"/><circle cx="{x+10}" cy="{y+60}" r="10" fill="#c8c0b0"/>')


def ephod(col="#ece6d6"):
    """Linen ephod: a short vest over the garment, with shoulder straps."""
    return (f'<path d="M150 512 L162 410 C190 398 212 392 222 384 L236 512 Z" fill="{col}"/>'
            f'<path d="M362 512 L350 410 C322 398 300 392 290 384 L276 512 Z" fill="{col}"/>'
            f'<path d="M150 460 L362 460" stroke="#c8b888" stroke-width="12"/>')


def blind_eyes():
    return ('<circle cx="224" cy="220" r="8.5" fill="#a8aaa8" opacity="0.85"/><circle cx="288" cy="220" r="8.5" fill="#a8aaa8" opacity="0.85"/>')


def flute(x=410, y=420):
    return f'<path d="M{x-60} {y+40} L{x+50} {y-70}" stroke="#c8a870" stroke-width="12" stroke-linecap="round"/>'



# ---- helpers for the Kings avatars ----
def diadem(col="#d8ac44", gem="#a8443a"):
    """Broad gold band with rosettes (Iron Age Levantine royalty)."""
    s = f'<path d="M172 204 C206 176 306 176 340 204 L338 176 C306 150 206 150 174 176 Z" fill="{col}"/><path d="M174 180 C206 154 306 154 338 180" stroke="#fff0b8" stroke-width="4" fill="none" opacity="0.7"/>'
    for x, y in ((190, 180), (222, 170), (256, 167), (290, 170), (322, 180)):
        s += f'<circle cx="{x}" cy="{y}" r="8" fill="{gem}"/><circle cx="{x}" cy="{y}" r="3" fill="#fff0b8"/>'
    return s


def peaked(col="#7a3a3a", band="#d8c49a"):
    """Tall soft cap that folds back at the tip (north Syrian and Israelite reliefs)."""
    d = "M172 208 C170 140 206 66 270 40 C300 32 318 52 304 70 C332 110 342 160 340 208 C306 186 206 186 172 208 Z"
    return p_wool(d, col, 0.3) + f'<path d="M172 206 C206 184 306 184 340 206" stroke="{band}" stroke-width="13" fill="none" stroke-linecap="round"/>'


def conical(col="#6a4a7a", band="#d8ac44"):
    """Rounded Phoenician cap."""
    d = "M172 208 C172 130 214 58 256 56 C298 58 340 130 340 208 C306 186 206 186 172 208 Z"
    return p_wool(d, col, 0.25) + f'<path d="M172 206 C206 184 306 184 340 206" stroke="{band}" stroke-width="12" fill="none" stroke-linecap="round"/>'


def fringe(col="#e0cc98", y=452):
    """Fringed edge of a shawl crossing the chest."""
    return '<g clip-path="url(#sh)">' + "".join(f'<path d="M{x} {470-(x-60)*0.16+abs(x-256)*0.05:.0f} l-3 26" stroke="{col}" stroke-width="5"/>' for x in range(50, 470, 11)) + \
        f'<path d="M40 474 C180 440 330 424 472 408" stroke="{col}" stroke-width="9" fill="none"/></g>'


def raven(x=418, y=400, s=1.0):
    return (f'<path d="M{x-60*s} {y+40*s} C{x-40*s} {y-10*s} {x} {y-30*s} {x+24*s} {y-44*s} C{x+30*s} {y-66*s} {x+60*s} {y-62*s} {x+58*s} {y-42*s} L{x+82*s} {y-34*s} L{x+56*s} {y-28*s} C{x+54*s} {y+20*s} {x+10*s} {y+44*s} {x-60*s} {y+40*s} Z" fill="#15151c"/>'
            f'<path d="M{x-40*s} {y+30*s} C{x-10*s} {y+6*s} {x+16*s} {y} {x+34*s} {y-8*s}" stroke="#3a3e54" stroke-width="{5*s}" fill="none"/><circle cx="{x+44*s}" cy="{y-46*s}" r="{4*s}" fill="#e8e0c8"/>')


def grapes(x=420, y=400, s=1.0, leaf="#4e6a34"):
    o = f'<path d="M{x-40*s} {y-20*s} C{x-60*s} {y-70*s} {x-10*s} {y-80*s} {x} {y-54*s} C{x+20*s} {y-84*s} {x+66*s} {y-60*s} {x+42*s} {y-18*s} Z" fill="{leaf}"/>'
    for r, n in enumerate((4, 4, 3, 2, 1)):
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * 24 * s; cy = y + r * 20 * s
            o += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{13*s:.0f}" fill="#54305e"/><circle cx="{cx-4*s:.0f}" cy="{cy-4*s:.0f}" r="{4*s:.0f}" fill="#a884b4"/>'
    return o


def iron_horns(x=256, y=120):
    return (f'<path d="M188 150 C130 130 110 80 130 30 C140 80 170 104 212 118 Z" fill="#6a6e76"/><path d="M324 150 C382 130 402 80 382 30 C372 80 342 104 300 118 Z" fill="#6a6e76"/>'
            f'<path d="M180 138 C140 116 126 84 130 50 M332 138 C372 116 386 84 382 50" stroke="#b4b8c0" stroke-width="5" fill="none"/>')


def sword(x=440, col="#a8acb2"):
    return (f'<path d="M{x-12} 400 L{x-8} 190 L{x} 160 L{x+8} 190 L{x+12} 400 Z" fill="{col}"/><path d="M{x} 180 V396" stroke="#5a5e64" stroke-width="3"/>'
            f'<rect x="{x-34}" y="398" width="68" height="14" rx="5" fill="#8a6428"/><rect x="{x-8}" y="410" width="16" height="60" fill="#4a3020"/><circle cx="{x}" cy="478" r="13" fill="#8a6428"/>')


def eye_veil(col="#c8b48a"):
    """Band of cloth over the eyes."""
    d = "M168 198 C206 188 306 188 344 198 L342 240 C306 250 206 250 170 240 Z"
    return p_wool(d, col, 0.3) + '<path d="M170 212 C206 204 306 204 342 212 M170 228 C206 236 306 236 342 228" stroke="#000" stroke-width="2.5" fill="none" opacity="0.2"/>'


def sackcloth(col="#4a3e32"):
    return f'<path d="{SHOULDERS}" fill="{col}"/><g clip-path="url(#sh)">' + "".join(f'<path d="M{x} 350 V512" stroke="#000" stroke-width="2" opacity="0.28"/>' for x in range(40, 480, 9)) + \
        "".join(f'<path d="M30 {y} H480" stroke="#e0d0a8" stroke-width="1.5" opacity="0.18"/>' for y in range(390, 512, 9)) + '</g>'


def rope(col="#b8985a"):
    return f'<path d="M206 366 C214 410 298 410 306 366" stroke="{col}" stroke-width="13" fill="none"/>' + "".join(f'<path d="M{x} {392+8*math.sin((x-200)/34):.0f} l7 -10" stroke="#6a5028" stroke-width="3"/>' for x in range(218, 300, 11))


def horn_prop(x=390, y=470):
    return f'<path d="M{x} {y} C{x+50} {y-10} {x+80} {y-60} {x+76} {y-130} L{x+96} {y-134} C{x+112} {y-40} {x+70} {y+30} {x+4} {y+34} Z" fill="#d8c49a"/><path d="M{x+20} {y+2} l8 24 M{x+52} {y-22} l18 18" stroke="#8a6a3a" stroke-width="5"/>'


def second_face(x, y, s, skin, hair, beard=None, cloth=None, op=0.95):
    """A smaller companion behind the main figure."""
    o = f'<g transform="translate({x} {y}) scale({s})" opacity="{op}"><path d="M-130 210 C-120 110 -70 84 0 80 C70 84 120 110 130 210 Z" fill="{cloth or "#6a5a44"}"/>'
    if cloth:
        o += f'<path d="M-92 100 C-100 -70 -60 -116 0 -118 C60 -116 100 -70 92 100 Z" fill="{cloth}"/>'
    o += f'<ellipse cx="0" cy="0" rx="62" ry="80" fill="{skin}"/><path d="M-66 -6 C-70 -90 -30 -100 0 -100 C30 -100 70 -90 66 -6 C56 -46 30 -58 0 -58 C-30 -58 -56 -46 -66 -6 Z" fill="{cloth and shade(cloth, 0.85) or hair}"/>'
    o += '<path d="M-40 -8 h26 M14 -8 h26" stroke="#1a1008" stroke-width="7" stroke-linecap="round"/><path d="M-44 -24 h32 M12 -24 h32" stroke="#1a1008" stroke-width="6"/>'
    if beard:
        o += f'<path d="M-62 10 C-58 70 -30 104 0 108 C30 104 58 70 62 10 C40 44 20 34 0 34 C-20 34 -40 44 -62 10 Z" fill="{beard}"/>'
    return o + '<path d="M0 -4 L-6 22 L6 22" stroke="#000" stroke-width="4" fill="none" opacity="0.35"/></g>'


def tiara(col="#b8863a", band="#e8d8a8"):
    """Tall Assyrian royal hat with a small point and a long band."""
    d = "M172 208 L190 84 C220 72 240 70 250 52 L262 52 C272 70 292 72 322 84 L340 208 C306 186 206 186 172 208 Z"
    return (p_wool(d, col, 0.25) + f'<path d="M172 206 C206 184 306 184 340 206" stroke="{band}" stroke-width="14" fill="none" stroke-linecap="round"/>'
            f'<path d="M184 138 C216 126 296 126 328 138" stroke="{band}" stroke-width="9" fill="none"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{band}"/>' for x, y in ((206, 164), (232, 160), (256, 158), (280, 160), (306, 164), (226, 106), (256, 102), (286, 106))))


def axe(x=424, y=250, col="#8a9098"):
    return (f'<path d="M{x} 512 L{x-6} {y}" stroke="#6a4a2a" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M{x-14} {y+10} L{x+8} {y+8} C{x+40} {y-14} {x+58} {y-8} {x+64} {y-16} C{x+76} {y+20} {x+74} {y+50} {x+62} {y+78} C{x+50} {y+62} {x+34} {y+50} {x+10} {y+48} L{x-12} {y+50} Z" fill="{col}" stroke="#50565e" stroke-width="2"/>')


def bandage(col="#d8ccb0"):
    """Strips of linen around the head and chin."""
    return (f'<path d="M170 178 C206 150 306 150 342 178 L340 204 C306 180 206 180 172 204 Z" fill="{col}"/><path d="M174 190 C206 166 306 166 338 190" stroke="#8a7a5a" stroke-width="2.5" fill="none" opacity="0.6"/>'
            f'<path d="M176 196 C174 262 186 316 214 350 L236 358 C206 320 192 262 194 196 Z" fill="{col}" opacity="0.95"/>')


def patches(col="#ecd8cc", pts=((212, 262, 13), (298, 250, 10), (240, 176, 9), (304, 286, 8))):
    """Pale patches of diseased skin."""
    return "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r*1.3:.0f}" ry="{r}" fill="{col}" opacity="0.65"/>' for x, y, r in pts)


def reins(x=90):
    return f'<path d="M{x} 512 C{x+40} 440 {x+10} 380 {x-60} 350 M{x+26} 512 C{x+66} 440 {x+40} 370 {x-60} 326" stroke="#4a2e1a" stroke-width="8" fill="none"/>'


def flask(x=420, y=400, col="#b87a4a"):
    return (f'<path d="M{x-10} {y-54} h20 v34 C{x+50} {y} {x+46} {y+78} {x} {y+80} C{x-46} {y+78} {x-50} {y} {x-10} {y-20} Z" fill="{col}"/><ellipse cx="{x}" cy="{y-54}" rx="15" ry="6" fill="#6a3e20"/>'
            f'<path d="M{x-34} {y+26} C{x-12} {y+36} {x+12} {y+36} {x+34} {y+26}" stroke="#6a3e20" stroke-width="4" fill="none" opacity="0.6"/>')


def arrow_prop(x=430):
    return "".join(f'<path d="M{x+d} 512 L{x+d*1.6} 250" stroke="#6a4a2a" stroke-width="6"/><path d="M{x+d*1.6-9} 252 L{x+d*1.6+1} 214 L{x+d*1.6+9} 252 Z" fill="#8a9098"/>' for d in (-16, 4, 24))


def crown_gold(col="#e0b44a"):
    s = f'<path d="M172 204 C206 178 306 178 340 204 L344 140 L314 166 L292 122 L256 158 L220 122 L198 166 L168 140 Z" fill="{col}"/>'
    return s + '<path d="M174 198 C206 172 306 172 338 198" stroke="#fff0b8" stroke-width="4" fill="none" opacity="0.7"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#a83a3a"/>' for x, y in ((206, 178), (256, 170), (306, 178)))


SEED = 752
C = M(skin='#b4825c', head='long', hair='#0e0c0c', beard=None, bg=ROMAN, garment='#5e2e6a')
C['front'] += '<path d="M176 194 C210 174 302 174 336 194" stroke="#d8ac44" stroke-width="15" fill="none" stroke-linecap="round"/>' + ''.join(f'<circle cx="{x}" cy="{184 + abs(x-256)*0.08:.0f}" r="5" fill="#a83a3a"/>' for x in range(196, 330, 20))
C['garment_extra'] = fringe('#e0c070') + ''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="#d8ac44" opacity="0.8"/>' for x, y in ((120, 430), (170, 416), (350, 416), (398, 432)))
C['over_neck'] = collar(['#d8ac44','#a83a3a'], rows=2)
C['earrings'] = '#f0c850'
C.update(kohl=True, face_sx=1.08, lid=1.7, brow_y=-2)
C['face_extra'] = '<path d="M268 308 C278 308 284 302 288 296" stroke="#3e1c12" stroke-width="3" fill="none"/>'

(Path(__file__).parent / 'image.svg').write_text(portrait(C, SEED))
