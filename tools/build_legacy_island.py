#!/usr/bin/env python3
"""Generate self-contained SVG, no runtime JS, external resources or dependencies."""
import math as m, json, textwrap, argparse
from pathlib import Path
from html import escape

ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'legacy-projects.json').read_text(encoding='utf-8'))
P=C['projects']; assert len(P)==2
speed=float(C['speed_multiplier']); assert speed>0
T=m.tau/(.12*speed); S=T/4; N=72; A0=-.35
W=1000; CYAN='#5bcfd3'; FONT="-apple-system,BlinkMacSystemFont,'SF Pro Display','Helvetica Neue',Arial,sans-serif"
MONO="ui-monospace,SFMono-Regular,Consolas,monospace"

def boundary(a): return 1+.13*m.sin(a*3+.5)+.09*m.cos(a*5-1.2)+.065*m.sin(a*9+1)+.035*m.cos(a*13)
def terrain(x,z):
    r=m.hypot(x/1.25,z/.85); a=m.atan2(z/.85,x/1.25); inside=1-r/boundary(a)
    if inside<0:return -1
    return min(1,inside*4.2)*(.055+.47*m.exp(-((x+.43)**2/.19+(z-.05)**2/.14))+.36*m.exp(-((x-.45)**2/.16+(z+.14)**2/.17))+.23*m.exp(-((x+.06)**2/.09+(z+.48)**2/.12))+.055*m.sin(21*x+8*z)*m.cos(17*z-4*x)+.035*m.sin(43*x+21*z))
def project(x,y,z,a): return (500+265*(x*m.cos(a)-z*m.sin(a)),354+119*(x*m.sin(a)+z*m.cos(a))-290*y)
def f(x): return f'{x:.2f}'.rstrip('0').rstrip('.') or '0'
def xy(p): return ' '.join(map(f,p))
def path(points,close=False):return 'M'+'L'.join(xy(p) for p in points)+('Z' if close else '')
def anim(attr,vals,dur=T,extra=''):return f'<animate attributeName="{attr}" values="{";".join(vals)}" dur="{dur:.9f}s" repeatCount="indefinite" calcMode="linear" {extra}/>'
def move(vals):return f'<animateTransform attributeName="transform" type="translate" values="{";".join(xy(v) for v in vals)}" dur="{T:.9f}s" repeatCount="indefinite" calcMode="linear"/>'
def angles():return [A0+m.tau*i/N for i in range(N+1)]
AS=angles()
def rot():return f'<animateTransform attributeName="transform" type="rotate" from="{m.degrees(A0):.8f}" to="{m.degrees(A0)+360:.8f}" dur="{T:.9f}s" repeatCount="indefinite"/>'
def text(x,y,s,size=12,fill='#e9edf2',extra=''):return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'
def mono(x,y,s,size=10,fill='#6e9da9',extra=''):return text(x,y,s,size,fill,f'font-family="{MONO}" letter-spacing="1.4" {extra}')
def scan_anim(x,base,opacity):
    # Gaussian-like white flash at the exact world-X of the moving scanning plane.
    center=(x+1.5)/3; width=.045/3
    ks=[0,center-3*width,center-1.3*width,center,center+1.3*width,center+3*width,1]
    vals=[0,0,.22,1,.22,0,0]; pairs=[(0,0)]+[(k,v) for k,v in zip(ks[1:-1],vals[1:-1]) if 0<k<1]+[(1,0)]
    def blend(v):return '#'+''.join(f'{round(int(base[i:i+2],16)*(1-v)+int("dffaff"[i-1:i+1],16)*v):02x}' for i in (1,3,5))
    times=';'.join(f'{k:.7f}' for k,v in pairs); extra=f'keyTimes="{times}"'
    return anim('fill',[blend(v) for k,v in pairs],S,extra)+anim('opacity',[f(min(1,opacity+.45*v)) for k,v in pairs],S,extra)+anim('r',[f(1.03+.75*v) for k,v in pairs],S,extra)

parts=[]; add=parts.append
add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1002" viewBox="0 0 1000 835" role="img" aria-labelledby="title desc" font-family="{FONT}">
<title id="title">Island of Legacy.</title><desc id="desc">Rotating holographic point-cloud island with ClapCtrl and BetterHunter beacons.</desc>
<defs><linearGradient id="accent"><stop stop-color="#ffd092"/><stop offset=".5" stop-color="#ff9b65"/><stop offset="1" stop-color="#ed514c"/></linearGradient>
<radialGradient id="ambient" cx="50%" cy="60%" r="65%"><stop stop-color="#10252c"/><stop offset=".76" stop-color="#080d14"/><stop offset="1" stop-color="#090e14"/></radialGradient>
<linearGradient id="paper" x2="1" y2="1"><stop stop-color="#14232b"/><stop offset=".85" stop-color="#0b1119"/></linearGradient>
<linearGradient id="read" x2="0" y2="1"><stop stop-color="#6bdae0" stop-opacity="0"/><stop offset=".5" stop-color="#6bdae0" stop-opacity=".055"/><stop offset="1" stop-color="#6bdae0" stop-opacity="0"/></linearGradient>
<clipPath id="mapClip"><rect width="1000" height="650" rx="5"/></clipPath>''')
for i,p in enumerate(P):
    add(f'<radialGradient id="glow{i}"><stop stop-color="{p["color"]}" stop-opacity=".65"/><stop offset="1" stop-color="{p["color"]}" stop-opacity="0"/></radialGradient>')
add('</defs>')
add(mono(2,18,'07 / ARCHIVED EXPERIMENTS',11,'#84939e'))
add('<text x="0" y="86" font-size="65" letter-spacing="-3" fill="#f5f5f7">Island of <tspan font-family="Georgia, Times New Roman, serif" font-style="italic" fill="url(#accent)">Legacy.</tspan></text>')
add(text(2,123,'Not everything I built was meant to last.',17,'#9ba5af'))
add('<g transform="translate(0 150)"><rect width="1000" height="650" rx="5" fill="url(#ambient)" stroke="#263c47"/><g clip-path="url(#mapClip)">')
# Planar ground/grid and shoreline use real rotation before projection.
add('<g transform="translate(500 409.1) scale(265 119)"><g stroke="#5bcfd3" stroke-opacity=".09" fill="none">'+rot())
for i in range(-9,10):
    k=i*.25; add(f'<path d="M{k} -1.55V1.55 M-1.75 {k}H1.75" stroke-width="1" vector-effect="non-scaling-stroke"/>')
for r in range(1,4):add(f'<ellipse cy="0" cx="0" rx="{1.53+r*.09}" ry="{1.05+r*.075}" stroke-opacity=".07" stroke-width="1" vector-effect="non-scaling-stroke"/>')
add('</g></g>')
coast=[(1.25*boundary(a)*m.cos(a),.85*boundary(a)*m.sin(a)) for a in [m.tau*i/180 for i in range(181)]]
# precision higher in world coordinates than screen coordinates
coastpath='M'+'L'.join(f'{x:.5f} {z:.5f}' for x,z in coast)+'Z'
for level in range(3,-1,-1):add(f'<g transform="translate(500 {354+level*.045*290}) scale(265 119)"><g fill="none" stroke="{CYAN}" stroke-opacity="{.48-level*.09}" stroke-width="{1.5 if level==0 else .7}"><path d="{coastpath}" vector-effect="non-scaling-stroke"/>{rot()}</g></g>')
# Original balanced point cloud, exact terrain equation. Animated projection keyframes.
pts=[]
for j in range(0,115,2):
    for i in range(0,155,2):
        x=(i-77)/52; z=(j-57)/60; y=terrain(x,z)
        if y>=0:pts.append((x,y,z))
pts.sort(key=lambda p:p[0]*m.sin(A0)+p[2]*m.cos(A0))
for x,y,z in pts:
    color=next((p['color'] for p in P if m.hypot(x-p['x'],z-p['z'])<p['radius']),CYAN)
    opacity=min(.95,.28+y*.9); coords=[project(x,y+.018,z,a) for a in AS]
    add(f'<g transform="translate({xy(coords[0])})">{move(coords)}<circle r="1.03" fill="{color}" opacity="{f(opacity)}">{scan_anim(x,color,opacity)}</circle></g>')
# Thin transparent plane, follows scan in world coordinates; fades at reset.
# Sample in each scan segment including both endpoints. Discrete reset hidden by opacity.
plane_vals=[]; plane_times=[]; plane_op=[]
for cycle in range(4):
    for k in range(181):
        u=k/180; t=(cycle+u)/4
        if k==180 and cycle<3:t-=.000001
        a=A0+m.tau*t; x=-1.5+3*u
        plane_vals.append(path([project(x,y,z,a) for y,z in [(-.18,-1.07),(-.18,1.07),(.63,1.07),(.63,-1.07)]],True));plane_times.append(f'{t:.8f}');plane_op.append(f(min(1,u*22,(1-u)*22)))
add(f'<path d="{plane_vals[0]}" fill="{CYAN}" fill-opacity=".018" stroke="{CYAN}" stroke-opacity=".11" stroke-width=".8" opacity="0">'+anim('d',plane_vals,T,f'keyTimes="{";".join(plane_times)}"')+anim('opacity',plane_op,T,f'keyTimes="{";".join(plane_times)}"')+'</path>')
# Markers anchored to mountain surface; screen-facing glowing rings and animated leaders.
beacons=[]
for idx,p in enumerate(P):
    y=terrain(p['x'],p['z'])+.04; coords=[project(p['x'],y,p['z'],a) for a in AS]; beacons.append(coords)
    col=p['color']; add(f'<g transform="translate({xy(coords[0])})">{move(coords)}<circle r="22" fill="url(#glow{idx})"/>')
    for k in range(3):
        r=.09+k*.045; add(f'<ellipse rx="{f(r*265)}" ry="{f(r*119)}" fill="none" stroke="{col}" stroke-width=".8" opacity=".45">'+anim('rx',[f(r*265),f((r+.06)*265)],1.6)+anim('ry',[f(r*119),f((r+.06)*119)],1.6)+anim('opacity',['.55','0'],1.6)+'</ellipse>')
    add(f'<circle r="3.5" fill="{col}"/>'+ '</g>')
# Keep labels readable at every phase without the abrupt left/right anchor flip.
for idx,p in enumerate(P):
    coords=beacons[idx]; tips=[]
    for j,(x,y) in enumerate(coords):
        dist=abs(beacons[0][j][0]-beacons[1][j][0]); stagger=max(0,1-dist/165)*60
        ty=max(75,min(138,y-136)-(stagger if idx==0 else 0)); tips.append((x,ty))
    lines=[path([q,tip]) for q,tip in zip(coords,tips)]
    add(f'<path d="{lines[0]}" stroke="{p["color"]}" stroke-opacity=".6" fill="none">'+anim('d',lines)+'</path>')
    add(f'<g transform="translate({xy(tips[0])})">{move(tips)}')
    add(mono(0,-21,f'TERRITORY 0{idx+1}',10,p['color'],'text-anchor="middle"'))
    add(text(0,-4,p['name'],17,'#edf2f6','text-anchor="middle"'))
    add(mono(0,11,'ARCHIVED EXPERIMENT',8,'#8196a2','text-anchor="middle"'))
    add('</g>')
add('</g>')
# HUD fixed outside animated geometry
add('<circle cx="16" cy="29" r="3" fill="#72dbcd"><animate attributeName="opacity" values=".65;1;.65" dur="3s" repeatCount="indefinite"/></circle>')
add(mono(30,32,'ARCHIVE SYSTEM / ONLINE'));add(mono(980,32,'SECTOR L-07',10,extra='text-anchor="end"'))
add(mono(20,122,'TOPOGRAPHIC'));add(mono(20,139,'RECONSTRUCTION'));add(text(20,191,'02',34,'#c0d6dc'));add(mono(20,215,'LEGACY TERRITORIES'))
for x in [23,977]:
    for y in [42,608]:
        dx=1 if x<500 else -1;dy=1 if y<325 else -1
        add(f'<path d="M{x+dx*15} {y}H{x}v{dy*15}" fill="none" stroke="{CYAN}" stroke-opacity=".38"/>')
add(mono(500,568,'I S L A N D   /   O F   /   L E G A C Y',10,CYAN,'text-anchor="middle" opacity=".65"'))
add(mono(20,632,'POINT CLOUD / TERRAIN MODEL'));add(mono(980,632,'SCANNING ARCHIVE',10,extra='text-anchor="end"'));add('</g>')
# Split stage and archive documents so each document can be linked from README.
A=ROOT/'assets/legacy'; A.mkdir(parents=True,exist_ok=True)
add('<path d="M500 800v14H245v18M500 814H755v18" fill="none" stroke="#45636c" stroke-dasharray="3 5"/>')
for idx,p in enumerate(P):add(f'<circle cx="{245+510*idx}" cy="832" r="2.5" fill="{p["color"]}"/>')
add('</svg>')
output=A/'island-of-legacy.svg'; output.write_text('\n'.join(parts),encoding='utf-8')
for idx,p in enumerate(P):
    col=p['color']; h=270; shape='M1 1H451L489 29V239L466 269H1Z'
    doc=[f'''<svg xmlns="http://www.w3.org/2000/svg" width="588" height="324" viewBox="0 0 490 270" role="img" font-family="{FONT}"><title>{escape(p['name'])} — archive document</title><desc>{escape(p['quote']+' '+p['body'].replace(chr(10),' '))}</desc>
<defs><linearGradient id="paper" x2="1" y2="1"><stop stop-color="#14232b"/><stop offset=".85" stop-color="#0b1119"/></linearGradient><linearGradient id="read" x2="0" y2="1"><stop stop-color="#6bdae0" stop-opacity="0"/><stop offset=".5" stop-color="#6bdae0" stop-opacity=".055"/><stop offset="1" stop-color="#6bdae0" stop-opacity="0"/></linearGradient><clipPath id="doc"><path d="{shape}"/></clipPath></defs>''']
    d=doc.append
    d(f'<path d="{shape}" fill="url(#paper)" stroke="#263c47" stroke-width="1.4"/><path d="M1 269V1H180 M489 211V239L466 269H320" fill="none" stroke="{col}" stroke-opacity=".8" stroke-width="1.1"/>')
    d(f'<path d="M29 25l4 4-4 4-4-4Z" fill="{col}"/>');d(mono(40,35,f'ARCHIVE DOCUMENT / 0{idx+1}',11,col));d(text(26,83,p['name'],29));d('<path d="M26 103H464" stroke="#52616a" stroke-opacity=".48"/>')
    d(f'<path d="M26 120V222" stroke="{col}" stroke-width="1.4"/>')
    d(text(40,137,p['quote'],20,'#c8d4dd','font-family="Georgia, Times New Roman, serif" font-style="italic"'))
    lines=[line for para in p['body'].splitlines() for line in textwrap.wrap(para,width=49,break_long_words=False,break_on_hyphens=False)]
    assert len(lines)<=3,(p['name'],lines)
    for j,line in enumerate(lines):d(text(40,167+j*21,line,18.5,'#a9bbc5','font-family="Georgia, Times New Roman, serif" font-style="italic"'))
    d('<path d="M26 234H464" stroke="#263c47"/>');d(mono(26,253,'HISTORY PRESERVED',8,'#728c98'));d(mono(448,253,'OPEN REPOSITORY',10,col,'text-anchor="end"'));d(f'<path d="M454 253l8-8m-6 0h6v6" stroke="{col}" fill="none" stroke-width="1.2"/>')
    d(f'<g clip-path="url(#doc)"><rect y="-30" width="490" height="30" fill="url(#read)"><animate attributeName="y" values="-30;-30;271;271" keyTimes="0;.3;.7;1" dur="8s" begin="{idx*4}s" repeatCount="indefinite"/></rect></g></svg>')
    (A/('clapctrl.svg' if idx==0 else 'betterhunter.svg')).write_text('\n'.join(doc),encoding='utf-8')
footer=f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="30" viewBox="0 0 1000 25">'+mono(0,13,'ARCHIVE / STANDBY',9,'#647884')+mono(1000,13,'HISTORY PRESERVED',9,'#647884','text-anchor="end"')+'</svg>'
(A/'archive-footer.svg').write_text(footer,encoding='utf-8')
readme=f'''<p align="left">
  <img src="assets/legacy/island-of-legacy.svg" width="100%" alt="Island of Legacy — ClapCtrl and BetterHunter.">
</p>

<p align="center">
  <a href="{escape(P[0]['url'],quote=True)}"><img src="assets/legacy/clapctrl.svg" width="49%" alt="ClapCtrl — open repository"></a>
  <a href="{escape(P[1]['url'],quote=True)}"><img src="assets/legacy/betterhunter.svg" width="49%" alt="BetterHunter — open repository"></a>
</p>

<p align="left">
  <img src="assets/legacy/archive-footer.svg" width="100%" alt="History preserved">
</p>
'''
(ROOT/'README-section.md').write_text(readme,encoding='utf-8')
print(f'{len(pts)} points; {T:.3f}s revolution; {S:.3f}s scan; {output.stat().st_size:,} bytes')
