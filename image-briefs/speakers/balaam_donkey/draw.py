# Draws the speaker avatar for balaam_donkey (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
from pathlib import Path

FUR, FUR_D, FUR_L, MUZ = "#8a7a6a", "#5e5246", "#a89888", "#d8ccbc"
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<defs>
  <radialGradient id="bg" cx="40%" cy="32%" r="85%">
    <stop offset="0" stop-color="#eee6cc"/><stop offset="0.35" stop-color="#c4b088"/>
    <stop offset="0.7" stop-color="#76603e"/><stop offset="1" stop-color="#241a10"/>
  </radialGradient>
  <radialGradient id="fur" cx="45%" cy="35%" r="75%">
    <stop offset="0" stop-color="{FUR_L}"/><stop offset="0.6" stop-color="{FUR}"/><stop offset="1" stop-color="{FUR_D}"/>
  </radialGradient>
  <filter id="tex" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.6 0.08" numOctaves="2" seed="3"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 -0.2"/>
    <feComposite in2="SourceGraphic" operator="in"/>
  </filter>
</defs>
<rect width="512" height="512" fill="url(#bg)"/>
<!-- vineyard wall -->
<g fill="#9a8a70" opacity="0.55">
  <rect x="0" y="360" width="512" height="152"/>
</g>
<g stroke="#6a5a44" stroke-width="3" opacity="0.5" fill="none">
  <path d="M0 400 H512 M0 440 H512 M0 480 H512 M60 360 V400 M180 360 V400 M300 360 V400 M420 360 V400 M120 400 V440 M240 400 V440 M360 400 V440 M480 400 V440"/>
</g>
<!-- neck -->
<path d="M190 512 C200 420 214 360 230 330 L330 330 C350 380 366 440 372 512 Z" fill="url(#fur)"/>
<!-- mane -->
<path d="M226 120 C212 200 214 280 226 340" stroke="#3a2e26" stroke-width="22" fill="none" stroke-linecap="round"/>
<!-- ears -->
<path d="M214 170 C180 90 176 30 196 18 C222 40 240 110 246 160 Z" fill="url(#fur)"/>
<path d="M206 150 C190 90 190 54 198 44 C212 66 224 112 228 150 Z" fill="#c8aea0"/>
<path d="M300 160 C318 100 344 40 368 30 C380 52 360 120 332 172 Z" fill="url(#fur)"/>
<path d="M310 152 C326 108 346 66 360 56 C364 76 350 118 330 156 Z" fill="#c8aea0"/>
<!-- head -->
<path d="M200 190 C196 150 236 132 270 134 C310 136 336 160 334 200 C334 250 320 300 318 350 C318 400 296 430 262 432 C226 432 206 402 206 350 C204 300 202 240 200 190 Z" fill="url(#fur)"/>
<path d="M200 190 C196 150 236 132 270 134 C310 136 336 160 334 200 C334 250 320 300 318 350 C318 400 296 430 262 432 C226 432 206 402 206 350 C204 300 202 240 200 190 Z" fill="#fff" filter="url(#tex)" opacity="0.5"/>
<!-- muzzle -->
<path d="M212 340 C210 300 236 290 264 290 C292 290 316 300 314 340 C314 400 296 432 262 432 C228 432 212 400 212 340 Z" fill="{MUZ}"/>
<ellipse cx="240" cy="388" rx="9" ry="14" fill="#3a2e26" transform="rotate(-15 240 388)"/>
<ellipse cx="288" cy="388" rx="9" ry="14" fill="#3a2e26" transform="rotate(15 288 388)"/>
<path d="M240 416 Q264 428 288 416" stroke="#6a5a4a" stroke-width="4" fill="none" stroke-linecap="round"/>
<!-- eyes -->
<ellipse cx="226" cy="232" rx="17" ry="14" fill="#1e1612"/><circle cx="231" cy="227" r="5" fill="#fff" opacity="0.85"/>
<ellipse cx="310" cy="232" rx="17" ry="14" fill="#1e1612"/><circle cx="315" cy="227" r="5" fill="#fff" opacity="0.85"/>
<path d="M207 224 Q226 210 244 222 M292 222 Q310 210 328 224" stroke="#4a3e34" stroke-width="4" fill="none" stroke-linecap="round"/>
<!-- halter -->
<path d="M206 300 C240 312 290 312 320 300" stroke="#6a3a1e" stroke-width="10" fill="none"/>
<path d="M206 300 C204 250 202 210 214 176 M320 300 C326 250 330 210 322 172" stroke="#6a3a1e" stroke-width="9" fill="none"/>
<circle cx="208" cy="302" r="8" fill="#b08a4a"/><circle cx="318" cy="302" r="8" fill="#b08a4a"/>
</svg>'''
(Path(__file__).parent / "image.svg").write_text(svg)
