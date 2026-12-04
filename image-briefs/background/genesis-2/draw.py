# Draws the Gênesis 2 background (brief.md in this folder) as SVG.
# Writes image.svg next to this file; the generate-image skill turns that into the site images.
# Seeded, so the same script always draws the same picture.
import math
import random
from pathlib import Path
random.seed(7)
W,H=1080,1920

def blob_cluster(cx,cy,r,n,color,op=1.0):
    out=[]
    for i in range(n):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.8)
        out.append(f'<circle cx="{cx+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*0.8:.0f}" r="{random.uniform(r*0.3,r*0.55):.0f}" fill="{color}" opacity="{op}"/>')
    return "".join(out)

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

def fruit_tree(x,y,h,r,dark,mid,light):
    s=f'<path d="M{x-16} {y} C{x-12} {y-h*0.5} {x-26} {y-h*0.8} {x-8} {y-h} L{x+10} {y-h} C{x+24} {y-h*0.7} {x+10} {y-h*0.4} {x+18} {y} Z" fill="#3a2e20"/>'
    cy=y-h-r*0.2
    s+=f'<g filter="url(#leafy)">{blob_cluster(x,cy,r,34,dark)}{blob_cluster(x-r*0.15,cy-r*0.15,r*0.75,20,mid,0.9)}{blob_cluster(x-r*0.3,cy-r*0.35,r*0.45,10,light,0.8)}</g>'
    for i in range(14):
        a=random.uniform(0,2*math.pi); d=random.uniform(0,r*0.75)
        s+=f'<circle cx="{x+d*math.cos(a):.0f}" cy="{cy+d*math.sin(a)*0.75:.0f}" r="7" fill="#c07a38" opacity="0.8"/>'
    return s

near_l=fruit_tree(20,1560,420,240,"#2e4226","#4a5f34","#6d7f46")+palm(120,1470,880,50,1.2)
near_r=fruit_tree(1070,1580,440,250,"#2b3f24","#475c32","#6a7c44")+palm(970,1450,920,-60,1.25)
mid_l=palm(250,1380,560,-30,0.8,"#4a5a3a","#6a5c44")
mid_r=palm(840,1390,520,25,0.75,"#4a5a3a","#6a5c44")

# meandering river: centre line from horizon to bottom, width grows
pts=[]
for i in range(0,61):
    t=i/60; y=1262+t*(H+40-1262)
    cx=560+math.sin(t*4.2+0.2)*170*t**0.8
    w=6+t**1.5*360*(1+0.12*math.sin(t*11))
    pts.append((cx,y,w))
left_edge=" ".join(f"{cx-w:.0f},{y:.0f}" for cx,y,w in pts)
right_edge=" ".join(f"{cx+w:.0f},{y:.0f}" for cx,y,w in reversed(pts))
river_poly=left_edge+" "+right_edge
bank_l=" ".join(f"{cx-w-4-t*(40+60*abs(math.sin(t*7+1))):.0f},{y:.0f}" for (cx,y,w),t in zip(pts,[i/60 for i in range(61)]))
bank_r=" ".join(f"{cx+w+4+t*(40+60*abs(math.sin(t*6+2))):.0f},{y:.0f}" for (cx,y,w),t in zip(reversed(pts),[i/60 for i in range(60,-1,-1)]))
earth_poly=bank_l+" "+bank_r

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8aa3ab"/><stop offset="0.3" stop-color="#b8c3b8"/>
    <stop offset="0.55" stop-color="#e2d9b6"/><stop offset="0.66" stop-color="#efe2b8"/>
  </linearGradient>
  <radialGradient id="sun" cx="620" cy="1230" r="700" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fff6da"/><stop offset="0.3" stop-color="#f4e2a8" stop-opacity="0.6"/><stop offset="1" stop-color="#f4e2a8" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="river" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#e8e0c2"/><stop offset="0.2" stop-color="#b4c2bc"/><stop offset="1" stop-color="#5a777c"/>
  </linearGradient>
  <linearGradient id="bank" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#a7a87a"/><stop offset="0.3" stop-color="#7d7c48"/><stop offset="1" stop-color="#4e4a2a"/>
  </linearGradient>
  <linearGradient id="earth" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c49a78"/><stop offset="0.3" stop-color="#a8704a"/><stop offset="1" stop-color="#7a452a"/>
  </linearGradient>
  <filter id="leafy" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="3" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="34" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="grass" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.008 0.06" numOctaves="3" seed="12" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.22  0 0 0 0 0.3  0 0 0 0 0.14  1.8 0 0 0 -0.7" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="ripple" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.006 0.07" numOctaves="2" seed="5" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.93  0 0 0 0 0.82  2.4 0 0 0 -1.2" result="c"/>
    <feComposite in="c" in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="mist" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.015" numOctaves="4" seed="21"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.97  0 0 0 0 0.95  0 0 0 0 0.88  1.8 0 0 0 -0.45"/>
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <linearGradient id="mistG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.52" stop-color="#000"/><stop offset="0.62" stop-color="#fff"/><stop offset="0.7" stop-color="#fff"/><stop offset="0.8" stop-color="#000"/>
  </linearGradient>
  <mask id="mm"><rect width="{W}" height="{H}" fill="url(#mistG)"/></mask>
  <filter id="far" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="near" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="midf" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter>
  <filter id="b3" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="4"/></filter>
  <filter id="b40" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#sun)"/>
<path d="M-40 1262 C120 1232 260 1242 400 1238 C520 1234 600 1248 720 1240 C860 1230 980 1238 1120 1252 L1120 1290 L-40 1290 Z" fill="#a3ad92" filter="url(#far)" opacity="0.8"/>
<g filter="url(#far)" opacity="0.5" fill="#7f8f70">{"".join(f'<ellipse cx="{x}" cy="{1252-random.uniform(0,14):.0f}" rx="{random.uniform(18,40):.0f}" ry="{random.uniform(14,26):.0f}"/>' for x in range(0,1100,38))}</g>
<g filter="url(#far)" opacity="0.5">
  <rect x="604" y="1170" width="10" height="84" fill="#6a6a52"/>
  {blob_cluster(609,1160,70,18,"#6f8264")}
</g>
<path d="M-40 1268 L1120 1268 L1120 1960 L-40 1960 Z" fill="url(#bank)"/>
<path d="M-40 1268 L1120 1268 L1120 1960 L-40 1960 Z" fill="#000" filter="url(#grass)" opacity="0.6"/>
<polygon points="{earth_poly}" fill="url(#earth)" filter="url(#b3)" opacity="0.75"/>
<polygon points="{river_poly}" fill="url(#river)"/>
<polygon points="{river_poly}" fill="#fff" filter="url(#ripple)" opacity="0.6"/>
<!-- the river parts into branches in the distance -->
<g filter="url(#b3)" stroke="#d6d4bc" fill="none" stroke-linecap="round">
  <path d="M560 1264 C500 1258 420 1258 330 1262" stroke-width="7"/>
  <path d="M562 1264 C640 1257 740 1256 860 1260" stroke-width="7"/>
  <path d="M556 1262 C530 1252 490 1246 440 1244" stroke-width="4" opacity="0.7"/>
</g>
<g mask="url(#mm)" opacity="0.7"><rect width="{W}" height="{H}" filter="url(#mist)"/></g>
<g filter="url(#midf)" opacity="0.85">{mid_l}{mid_r}</g>
<g filter="url(#near)">{near_l}{near_r}</g>
<ellipse cx="560" cy="1150" rx="520" ry="280" fill="#fff4d6" opacity="0.2" filter="url(#b40)"/>
</svg>'''
(Path(__file__).parent / 'image.svg').write_text(svg)
