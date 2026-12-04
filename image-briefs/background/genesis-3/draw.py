# Draws the Gênesis 3 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(3)
W,H=1080,1920
HZ=1270  # horizon

def blobs(cx,cy,r,n,color,op=1.0,flat=0.8):
    out=[]
    for _ in range(n):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.8)
        out.append(f'<circle cx="{cx+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*flat:.0f}" r="{random.uniform(r*0.3,r*0.55):.0f}" fill="{color}" opacity="{op}"/>')
    return "".join(out)

def thistle(x,y,h,lean,scale,stem="#5b5a3c",head="#7d6478"):
    s=""
    tx=x+lean; ty=y-h
    s+=f'<path d="M{x} {y} Q{x+lean*0.3:.0f} {y-h*0.5:.0f} {tx:.0f} {ty:.0f}" stroke="{stem}" stroke-width="{4*scale:.1f}" fill="none"/>'
    # spiky leaves along the stem
    for i in range(1,6):
        t=i/7; px=x+(tx-x)*t; py=y-h*t
        for side in (1,-1):
            L=(60-30*t)*scale
            pts=[]
            for k in range(7):
                u=k/6; ex=px+side*L*u; ey=py-L*0.35*u+ (8*scale if k%2 else -6*scale)*(1-u*0.5)
                pts.append(f"{ex:.0f},{ey:.0f}")
            s+=f'<polyline points="{px:.0f},{py:.0f} {" ".join(pts)}" stroke="{stem}" stroke-width="{3*scale:.1f}" fill="none" stroke-linejoin="miter"/>'
    # flower head: spiny bulb and muted purple tuft
    r=14*scale
    s+=f'<ellipse cx="{tx:.0f}" cy="{ty+r*0.6:.0f}" rx="{r:.0f}" ry="{r*0.9:.0f}" fill="{stem}"/>'
    for k in range(-5,6):
        a=math.radians(-90+k*13)
        s+=f'<line x1="{tx:.0f}" y1="{ty:.0f}" x2="{tx+math.cos(a)*r*1.6:.0f}" y2="{ty+math.sin(a)*r*1.6:.0f}" stroke="{head}" stroke-width="{3*scale:.1f}" stroke-linecap="round"/>'
    for k in range(8):
        a=math.radians(k*45+10)
        s+=f'<line x1="{tx:.0f}" y1="{ty+r*0.6:.0f}" x2="{tx+math.cos(a)*r*1.5:.0f}" y2="{ty+r*0.6+math.sin(a)*r*1.5:.0f}" stroke="{stem}" stroke-width="{1.6*scale:.1f}"/>'
    return s

def thorn_bush(cx,cy,w,h,color):
    s=""
    for _ in range(26):
        x0=cx+random.uniform(-w*0.2,w*0.2); y0=cy
        a=math.radians(random.uniform(-160,-20)); L=random.uniform(h*0.4,h)
        x1=x0+math.cos(a)*L; y1=y0+math.sin(a)*L
        s+=f'<path d="M{x0:.0f} {y0:.0f} Q{(x0+x1)/2+random.uniform(-30,30):.0f} {(y0+y1)/2:.0f} {x1:.0f} {y1:.0f}" stroke="{color}" stroke-width="{random.uniform(2,4):.1f}" fill="none"/>'
        for k in range(1,6):
            t=k/6; px=x0+(x1-x0)*t; py=y0+(y1-y0)*t; sd=random.choice((1,-1))
            s+=f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px+sd*12:.0f}" y2="{py-10:.0f}" stroke="{color}" stroke-width="1.8"/>'
    return s

def fig_leaf(x,y,size,rot,color,vein):
    # five-lobed leaf drawn pointing up, then rotated
    lobes=[(-80,0.65),(-40,0.9),(0,1.0),(40,0.9),(80,0.65)]
    pts=[]
    for i,(ang,l) in enumerate(lobes):
        a=math.radians(ang-90)
        tip=(math.cos(a)*size*l, math.sin(a)*size*l)
        for da,f in ((-16,0.55),(0,1.0),(16,0.55)):
            b=math.radians(ang-90+da)
            pts.append((math.cos(b)*size*l*f, math.sin(b)*size*l*f))
        if i<4:
            b=math.radians(ang-90+20)
            pts.append((math.cos(b)*size*0.32, math.sin(b)*size*0.32))
    pts=[(-size*0.12,size*0.15)]+pts+[(size*0.12,size*0.15)]
    d="M"+" L".join(f"{px:.0f} {py:.0f}" for px,py in pts)+" Z"
    s=f'<g transform="translate({x} {y}) rotate({rot})"><path d="{d}" fill="{color}" stroke="#3a4630" stroke-width="10" stroke-linejoin="round"/>'
    for ang,l in lobes:
        a=math.radians(ang-90)
        s+=f'<line x1="0" y1="0" x2="{math.cos(a)*size*l*0.85:.0f}" y2="{math.sin(a)*size*l*0.85:.0f}" stroke="{vein}" stroke-width="3"/>'
    s+=f'<line x1="0" y1="0" x2="0" y2="{size*0.45:.0f}" stroke="{vein}" stroke-width="5"/></g>'
    return s

garden="".join(blobs(x,HZ-40-random.uniform(0,40),random.uniform(60,110),16,random.choice(["#3d4a34","#45523a","#4b583e"])) for x in range(-120,1220,60))
thistles_l=thistle(70,1930,460,30,1.6)+thistle(190,1940,330,-25,1.3)+thistle(10,1930,300,10,1.2)+thistle(260,1950,220,-10,1.0)
thistles_r=thistle(900,1950,260,-30,1.1)+thistle(1000,1940,420,-15,1.5)+thistle(1070,1930,320,-5,1.3)
bush_l=thorn_bush(110,1900,300,320,"#433d2a")+thorn_bush(300,1930,200,180,"#4d4632")
bush_r=thorn_bush(980,1900,300,300,"#433d2a")+thorn_bush(800,1935,200,160,"#4d4632")

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#76838c"/><stop offset="0.35" stop-color="#a8aaa6"/>
    <stop offset="0.58" stop-color="#d2c4ac"/><stop offset="0.66" stop-color="#ddc2a0"/>
  </linearGradient>
  <radialGradient id="glow" cx="560" cy="{HZ-30}" r="260" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#c8743c"/><stop offset="0.4" stop-color="#6e3c1e"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#b59f7e"/><stop offset="0.35" stop-color="#9d8160"/><stop offset="1" stop-color="#6e5640"/>
  </linearGradient>
  <linearGradient id="fore" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3d2e20" stop-opacity="0"/><stop offset="0.5" stop-color="#3d2e20" stop-opacity="0.12"/><stop offset="1" stop-color="#3d2e20" stop-opacity="0.45"/>
  </linearGradient>
  <linearGradient id="leafG" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#5a6a44"/><stop offset="1" stop-color="#2f3a24"/>
  </linearGradient>
  <filter id="dust" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02 0.05" numOctaves="4" seed="8" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.29  0 0 0 0 0.2  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="leafy" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="4" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="30" xChannelSelector="R" yChannelSelector="G"/>
    <feGaussianBlur stdDeviation="3"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="17"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.92  0 0 0 0 0.88  0 0 0 0 0.82  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.5" stop-color="#000"/><stop offset="0.6" stop-color="#fff"/><stop offset="0.66" stop-color="#fff"/><stop offset="0.72" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="b5" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="b30" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<!-- far garden of Eden on the horizon -->
<rect x="-40" y="{HZ-70}" width="1160" height="80" fill="#3f4a36" filter="url(#b5)" opacity="0.85"/>
<g filter="url(#leafy)" opacity="0.85">{garden}</g>
<!-- the guarding flame: a soft glow between the trees, no shape -->
<ellipse cx="560" cy="{HZ-30}" rx="260" ry="220" fill="url(#glow)" style="mix-blend-mode:screen" filter="url(#b30)"/>
<ellipse cx="560" cy="{HZ-60}" rx="14" ry="90" fill="url(#glow)" style="mix-blend-mode:screen" filter="url(#b5)"/>
<!-- dusty steppe outside the garden -->
<path d="M-40 {HZ} C200 {HZ-8} 420 {HZ+6} 640 {HZ-2} C820 {HZ-8} 980 {HZ+4} 1120 {HZ} L1120 1960 L-40 1960 Z" fill="url(#ground)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#dust)" opacity="0.35"/>
<rect x="-40" y="{HZ}" width="1160" height="{H-HZ}" fill="url(#fore)"/>
<g mask="url(#mm)" opacity="0.6"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<!-- thorns and thistles at the sides -->
<g filter="url(#b2)" opacity="0.9">{bush_l}{bush_r}</g>
<g>{thistles_l}{thistles_r}</g>
<!-- fig leaves at the lower right edge -->
<g filter="url(#b2)">{fig_leaf(1090,1640,190,-55,"url(#leafG)","#2a3320")}{fig_leaf(-20,1760,160,50,"url(#leafG)","#2a3320")}</g>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
