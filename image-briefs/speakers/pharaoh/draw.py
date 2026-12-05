# Draws the speaker avatar for pharaoh (brief.md in this folder) as SVG.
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


SEED = 24
side_l = "M176 176 C146 200 124 250 120 300 C118 334 140 352 166 362 L172 452 L220 452 L216 362 C210 330 196 296 188 256 Z"
side_r = "M336 176 C366 200 388 250 392 300 C394 334 372 352 346 362 L340 452 L292 452 L296 362 C302 330 316 296 324 256 Z"
cap = "M170 214 C160 140 202 100 256 100 C310 100 352 140 342 214 L336 190 C306 178 206 178 176 190 Z"
pat = ('<pattern id="nemes" width="512" height="16" patternUnits="userSpaceOnUse">'
       '<rect width="512" height="9" fill="#d2ac54"/><rect y="9" width="512" height="7" fill="#25406e"/></pattern>')
collar = "".join(
    f'<path d="M{256-r} 372 A{r} {r*0.62:.0f} 0 0 0 {256+r} 372" stroke="{col}" stroke-width="13" fill="none"/>'
    for r, col in ((76, "#c99c3e"), (89, "#2e6a8a"), (102, "#c99c3e"), (115, "#3e8a6a"), (128, "#2e6a8a"), (141, "#c99c3e")))
uraeus = ('<path d="M256 186 C246 170 248 150 256 140 C264 150 266 170 256 186 Z" fill="#c99c3e" stroke="#6a4a16" stroke-width="2"/>'
          '<ellipse cx="256" cy="150" rx="7" ry="9" fill="#d8b050" stroke="#6a4a16" stroke-width="2"/>')
C = dict(
    bg=("#e8d8b0", "#c09a5c", "#6e4e2a", "#241a10"),
    bg_cx="50%",
    skin="#a2603a",
    garment="#a2603a",
    defs=pat + f'<clipPath id="sh"><path d="{SHOULDERS}"/></clipPath>',
    garment_extra='<path d="M140 420 C180 410 220 430 256 440 C292 430 332 410 372 420" stroke="#6e3e22" stroke-width="5" fill="none" opacity="0.4"/>',
    over_neck=f'<g clip-path="url(#sh)">{collar}</g>'
              f'<path d="{side_l}" fill="url(#nemes)"/><path d="{side_r}" fill="url(#nemes)"/>'
              f'<path d="{side_l}" fill="#000" opacity="0.12"/><path d="{side_r}" fill="#000" opacity="0.2"/>',
    ears=True,
    kohl=True, lid=1.35, eyebags=True,
    iris="#24140a",
    brow="#1a100a", brow_w=6, brow_y=2,
    lip="#7a3a28",
    chin_shadow=True,
    nose="M254 212 C254 234 250 252 242 266 C248 274 266 274 272 266",
    face_extra='<path d="M244 348 L268 348 L266 404 L246 404 Z" fill="#2a1c14"/>'
               '<path d="M246 360 h20 M246 372 h20 M246 384 h20 M247 396 h18" stroke="#6a4a2a" stroke-width="2"/>',
    front=f'<path d="{cap}" fill="url(#nemes)"/>'
          '<path d="M174 190 C206 176 306 176 338 190 L338 200 C306 186 206 186 174 200 Z" fill="#c99c3e"/>' + uraeus,
)

(Path(__file__).parent / 'image.svg').write_text(portrait(C, SEED))
