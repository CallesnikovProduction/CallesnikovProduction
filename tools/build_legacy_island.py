#!/usr/bin/env python3
"""Generate self-contained SVG, no runtime JS, external resources or dependencies."""
import math as m, json, textwrap
from collections import defaultdict
from pathlib import Path
from html import escape

ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'legacy-projects.json').read_text(encoding='utf-8'))
P=C['projects']; assert len(P)==2
speed=float(C['speed_multiplier']); assert speed>0
T=m.tau/(.12*speed); S=T/4; A0=float(C.get("static_angle", -.35))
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
def text(x,y,s,size=12,fill='#e9edf2',extra=''):return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'
def mono(x,y,s,size=10,fill='#6e9da9',extra=''):return text(x,y,s,size,fill,f'font-family="{MONO}" letter-spacing="1.4" {extra}')
def dotpath(coords):
    return ''.join('M'+xy(p)+'h.01' for p in coords)
def scan_anim(x):
    center=(x+1.5)/3; width=.045/3
    pairs=[(0,0)]+[(center+k*width,v) for k,v in [(-3,0),(-1.3,.22),(0,1),(1.3,.22),(3,0)] if 0<center+k*width<1]+[(1,0)]
    return anim('opacity',[f(v) for k,v in pairs],S,'keyTimes="'+';'.join(f'{k:.7f}' for k,v in pairs)+'"')

parts=[]; add=parts.append
add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1002" viewBox="0 0 1000 835" role="img" aria-labelledby="title desc" font-family="{FONT}">
<title id="title">Island of Legacy.</title><desc id="desc">Stationary holographic point-cloud island with a moving scanning wave and ClapCtrl and BetterHunter beacons.</desc>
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
# Static projected grid and coast; no renderer-dependent non-scaling strokes.
add('<g stroke="#5bcfd3" stroke-opacity=".09" fill="none" stroke-width="1">')
for i in range(-9,10):
    k=i*.25
    add(f'<path d="{path([project(k,-.19,-1.55,A0),project(k,-.19,1.55,A0)])}{path([project(-1.75,-.19,k,A0),project(1.75,-.19,k,A0)])}"/>')
for r in range(1,4):
    ring=[project(m.cos(a)*(1.53+r*.09),-.19,m.sin(a)*(1.05+r*.075),A0) for a in [m.tau*i/120 for i in range(121)]]
    add(f'<path d="{path(ring,True)}" stroke-opacity=".07"/>')
add('</g>')
coast=[(1.25*boundary(a)*m.cos(a),.85*boundary(a)*m.sin(a)) for a in [m.tau*i/180 for i in range(181)]]
for level in range(3,-1,-1):
    coastpath=path([project(x,-level*.045,z,A0) for x,z in coast],True)
    add(f'<path d="{coastpath}" fill="none" stroke="{CYAN}" stroke-opacity="{.48-level*.09}" stroke-width="{1.5 if level==0 else .7}"/>')
# Same terrain and density; fixed projection. Batch static dots by style and scan dots by world-X.
pts=[]
for j in range(0,115,2):
    for i in range(0,155,2):
        x=(i-77)/52; z=(j-57)/60; y=terrain(x,z)
        if y>=0:pts.append((x,y,z))
base=defaultdict(list); columns=defaultdict(list)
for x,y,z in pts:
    color=next((p['color'] for p in P if m.hypot(x-p['x'],z-p['z'])<p['radius']),CYAN)
    opacity=min(.95,.28+y*.9); q=project(x,y+.018,z,A0)
    base[(color,f(opacity))].append(q); columns[x].append(q)
add('<g fill="none" stroke-linecap="round" stroke-width="2.06">')
for (color,opacity),coords in base.items():
    add(f'<path d="{dotpath(coords)}" stroke="{color}" opacity="{opacity}"/>')
add('</g>')
# A few dozen lightweight opacity animations, rather than four per particle.
# The scan follows the original world X, not a screen-space wipe.
add('<g fill="none" stroke="#dffaff" stroke-width="3.15" stroke-linecap="round">')
for x,coords in sorted(columns.items()):
    add(f'<path d="{dotpath(coords)}" opacity="0">{scan_anim(x)}</path>')
add('</g>')
# Almost transparent scan plane, no solid wall. Translate using fixed projection.
p0=path([project(-1.5,y,z,A0) for y,z in [(-.18,-1.07),(-.18,1.07),(.63,1.07),(.63,-1.07)]],True)
dx=3*265*m.cos(A0); dy=3*119*m.sin(A0)
add(f'<g opacity="0"><path d="{p0}" fill="{CYAN}" fill-opacity=".008" stroke="{CYAN}" stroke-opacity=".10" stroke-width=".7"/><animateTransform attributeName="transform" type="translate" from="0 0" to="{f(dx)} {f(dy)}" dur="{S:.9f}s" repeatCount="indefinite"/>{anim("opacity",["0","1","1","0"],S,'keyTimes="0;.05;.95;1"')}</g>')
# Static beacons and labels, same positions as the original fixed-angle projection.
beacons=[]
for idx,p in enumerate(P):
    y=terrain(p['x'],p['z'])+.04; q=project(p['x'],y,p['z'],A0); beacons.append(q)
    col=p['color']; add(f'<g transform="translate({xy(q)})"><circle r="22" fill="url(#glow{idx})"/>')
    for k in range(3):
        r=.09+k*.045; add(f'<ellipse rx="{f(r*265)}" ry="{f(r*119)}" fill="none" stroke="{col}" stroke-width=".8" opacity="{f(.55-k*.13)}"/>')
    add(f'<circle r="3.5" fill="{col}"/></g>')
for idx,p in enumerate(P):
    x,y=beacons[idx]; dist=abs(beacons[0][0]-beacons[1][0]); stagger=max(0,1-dist/165)*60
    ty=max(75,min(138,y-136)-(stagger if idx==0 else 0)); tip=(x,ty)
    add(f'<path d="{path([(x,y),tip])}" stroke="{p["color"]}" stroke-opacity=".6" fill="none"/>')
    add(f'<g transform="translate({xy(tip)})">')
    add(mono(0,-21,f'TERRITORY 0{idx+1}',10,p['color'],'text-anchor="middle"'))
    add(text(0,-4,p['name'],17,'#edf2f6','text-anchor="middle"'))
    add(mono(0,11,'ARCHIVED EXPERIMENT',8,'#8196a2','text-anchor="middle"'));add('</g>')
add('</g>')
# HUD fixed outside animated geometry
add('<circle cx="16" cy="29" r="3" fill="#72dbcd"/>')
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
print(f'{len(pts)} points; fixed terrain; {len(columns)} scanning columns; {S:.3f}s scan; {output.stat().st_size:,} bytes')
