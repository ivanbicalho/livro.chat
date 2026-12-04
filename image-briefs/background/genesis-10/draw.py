# Draws the Gênesis 10 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(10)

def qpt(p0,p1,p2,t):
    return ((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1])

def palm(x,y,h,lean,scale=1.0,color="#2c3a22",trunk="#4a3d2a"):
    tx=x+lean; ty=y-h
    s=f'<path d="M{x-10*scale:.0f} {y} Q{x+lean*0.25:.0f} {y-h*0.55:.0f} {tx-5*scale:.0f} {ty:.0f} L{tx+5*scale:.0f} {ty:.0f} Q{x+lean*0.25+14*scale:.0f} {y-h*0.55:.0f} {x+10*scale:.0f} {y} Z" fill="{trunk}"/>'
    # rings on the trunk
    for i in range(1,30):
        t=i/30; px,py=qpt((x,y),(x+lean*0.25+2,y-h*0.55),(tx,ty),t)
        s+=f'<path d="M{px-8*scale:.0f} {py:.0f} q{8*scale:.0f} 4 {16*scale:.0f} 0" stroke="#2e2618" stroke-width="2" fill="none" opacity="0.5"/>'
    angles=[-170,-150,-128,-105,-80,-55,-32,-12,8,-190,-200]
    for ang in angles:
        a=math.radians(ang+random.uniform(-8,8))
        L=random.uniform(150,210)*scale
        p0=(tx,ty)
        p1=(tx+L*0.55*math.cos(a), ty+L*0.55*math.sin(a)-25*scale)
        p2=(tx+L*math.cos(a)*1.05, ty+L*0.25+abs(math.cos(a))*L*0.25)
        s+=f'<path d="M{p0[0]:.0f} {p0[1]:.0f} Q{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}" stroke="{color}" stroke-width="{3.5*scale:.1f}" fill="none"/>'
        n=22
        for i in range(2,n):
            t=i/n; px,py=qpt(p0,p1,p2,t)
            qx,qy=qpt(p0,p1,p2,min(1,t+0.02))
            dx,dy=qx-px,qy-py; d=math.hypot(dx,dy) or 1
            nx,ny=-dy/d,dx/d
            ll=(1-t)*0.6+0.3
            ll*=34*scale
            for side in (1,-1):
                ex=px+side*nx*ll+dx/d*ll*0.5; ey=py+side*ny*ll+abs(ll)*0.55
                s+=f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{color}" stroke-width="{2.6*scale:.1f}" stroke-linecap="round"/>'
    # date clusters
    s+=f'<g fill="#8a5a2a">{"".join(f"<circle cx=\"{tx+random.uniform(-14,14)*scale:.0f}\" cy=\"{ty+random.uniform(8,30)*scale:.0f}\" r=\"{4*scale:.1f}\"/>" for _ in range(14))}</g>'
    return s


W,H=1080,1920
HZ=1240

def village(x,y,n,scale):
    s=""
    for i in range(n):
        w=random.uniform(18,30)*scale; h=random.uniform(10,16)*scale
        xx=x+random.uniform(-40,40)*scale; yy=y+random.uniform(-4,4)*scale
        s+=f'<rect x="{xx:.0f}" y="{yy-h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{random.choice(["#b49c78","#a89070","#bea684"])}"/>'
        s+=f'<rect x="{xx+w*0.4:.0f}" y="{yy-h*0.6:.0f}" width="{w*0.18:.0f}" height="{h*0.4:.0f}" fill="#6e5a44"/>'
    return s

def smoke(x,y,h):
    return f'<path d="M{x} {y} C{x-4} {y-h*0.3:.0f} {x+8} {y-h*0.6:.0f} {x+2} {y-h:.0f}" stroke="url(#smoke)" stroke-width="16" fill="none" filter="url(#smokef)"/>'

# river: meanders from horizon to the lower left
pts=[]
for i in range(0,61):
    t=i/60; y=HZ+6+t*(H+40-HZ-6)
    cx=600-260*t+math.sin(t*5.0+0.4)*140*t**0.7
    w=4+t**1.6*200
    pts.append((cx,y,w))
river=" ".join(f"{cx-w:.0f},{y:.0f}" for cx,y,w in pts)+" "+" ".join(f"{cx+w:.0f},{y:.0f}" for cx,y,w in reversed(pts))

# three dirt tracks fanning out from near the viewer toward the horizon
paths=""
for ex,ey in ((330,HZ+10),(720,HZ+8),(1010,HZ+70)):
    sx,sy=640,1960
    cx,cy=(sx+ex)/2+(ex-sx)*0.25,(sy+ey)/2+120
    for k in range(12):
        t0=k/12; t1=(k+1)/12
        def q(t): return ((1-t)**2*sx+2*(1-t)*t*cx+t*t*ex, (1-t)**2*sy+2*(1-t)*t*cy+t*t*ey)
        (x0,y0),(x1,y1)=q(t0),q(t1)
        paths+=f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="#7e6a4e" stroke-width="{2+26*(1-t0)**2:.1f}" opacity="0.28" stroke-linecap="round" filter="url(#b3)"/>'

near_l=palm(50,1960,640,50,1.05,"#46503a","#5e5244")+palm(170,1960,470,-20,0.85,"#56604a","#6a5e4e")
near_r=palm(1030,1960,700,-60,1.1,"#46503a","#5e5244")+palm(910,1960,450,25,0.8,"#56604a","#6a5e4e")

svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#a4b8c4"/><stop offset="0.3" stop-color="#c6d0cc"/>
    <stop offset="0.55" stop-color="#e8e0c8"/><stop offset="0.65" stop-color="#f0dcb8"/>
  </linearGradient>
  <radialGradient id="sun" cx="700" cy="{HZ-10}" r="600" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fff2d4" stop-opacity="0.9"/><stop offset="0.35" stop-color="#f6e2b8" stop-opacity="0.4"/><stop offset="1" stop-color="#f6e2b8" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="plain" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c8b694"/><stop offset="0.35" stop-color="#ad9a76"/><stop offset="1" stop-color="#857256"/>
  </linearGradient>
  <linearGradient id="river" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ece2c8"/><stop offset="0.2" stop-color="#bcc4bc"/><stop offset="1" stop-color="#8a9a98"/>
  </linearGradient>
  <linearGradient id="smoke" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#e8e2d8" stop-opacity="0.7"/><stop offset="1" stop-color="#e8e2d8" stop-opacity="0"/>
  </linearGradient>
  <filter id="smokef" x="-200%" y="-20%" width="500%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.03 0.012" numOctaves="2" seed="5" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="24" xChannelSelector="R" yChannelSelector="G"/>
    <feGaussianBlur stdDeviation="5"/>
  </filter>
  <filter id="dust" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.015 0.06" numOctaves="4" seed="44" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.4  0 0 0 0 0.36  0 0 0 0 0.24  1.8 0 0 0 -0.75" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="fields" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.01 0.05" numOctaves="2" seed="45" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.5  0 0 0 0 0.3  2.6 0 0 0 -1.3" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="39"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.97  0 0 0 0 0.95  0 0 0 0 0.9  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.5" stop-color="#000"/><stop offset="0.6" stop-color="#fff"/><stop offset="0.67" stop-color="#fff"/><stop offset="0.74" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="far" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.5"/></filter>
  <filter id="b3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="near" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#sun)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="url(#plain)"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#fields)" opacity="0.35"/>
<path d="M-40 {HZ} L1120 {HZ} L1120 1960 L-40 1960 Z" fill="#000" filter="url(#dust)" opacity="0.3"/>
<polygon points="{river}" fill="url(#river)"/>
{paths}
<!-- distant city wall on the horizon, and villages with smoke -->
<g filter="url(#far)" opacity="0.8">
  <path d="M760 {HZ+2} L760 {HZ-16} L776 {HZ-16} L776 {HZ-22} L790 {HZ-22} L790 {HZ-16} L880 {HZ-16} L880 {HZ-22} L894 {HZ-22} L894 {HZ-16} L960 {HZ-16} L960 {HZ+2} Z" fill="#a8927a"/>
  {village(300,HZ+10,6,1.2)}{village(560,HZ+44,7,1.5)}{village(820,HZ+70,6,1.6)}
</g>
{smoke(310,HZ,140)}{smoke(570,HZ+30,170)}{smoke(830,HZ+52,150)}
<g mask="url(#mm)" opacity="0.55"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<g filter="url(#near)">{near_l}{near_r}</g>
</svg>"""
(Path(__file__).parent / 'image.svg').write_text(svg)
