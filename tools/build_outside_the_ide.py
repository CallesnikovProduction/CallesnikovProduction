#!/usr/bin/env python3
"""Build self-contained SMIL SVGs and README snippet using Python 3 stdlib."""
from pathlib import Path
import math, json, html, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'assets'/'outside-ide'
ESC=lambda s:html.escape(str(s),quote=True)
FONT="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif"
TAU=math.tau

def svg(w,h,body,label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{ESC(label)}" font-family="{FONT}"><title>{ESC(label)}</title>{body}</svg>\n'

def txt(x,y,s,size=9,color='#99949f',extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{ESC(s)}</text>'

def pts(p):return ' '.join(f'{x:.1f},{y:.1f}' for x,y in p)
def anim(attr,values,dur,extra=''):
    return f'<animate attributeName="{attr}" values="{";".join(values)}" dur="{dur}s" repeatCount="indefinite" {extra}/>'

def poly(states,fill,extra=''):
    values=[pts(s) for s in states];return f'<polygon points="{values[0]}" fill="{fill}" {extra}>{anim("points",values+[values[0]],6.4)}</polygon>'

def stage(cfg):
    # Everything inside the spectrum panel uses exactly the same coordinate system.
    def project(x,y,z):return (355+x*15+z*11,196+x*.8-z*7-y*1.22)
    grid=[]
    for i in range(-22,23,2):
        a,b=project(i,0,0),project(i,0,9);grid.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}"/>')
    for j in range(10):
        a,b=project(-22,0,j),project(22,0,j);grid.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}"/>')
    bars=[]; reflections=[]
    for z in range(5,-1,-1):
        for i in range(31):
            x=i-15.8; hue=(315+i*2.5)%360; w=.72; d=.66
            a,b,c=project(x,0,z),project(x+w,0,z),project(x+w,0,z+d)
            fs=[];ss=[];ts=[];rs=[]
            env=.35+.65*math.exp(-(x/9)**2)
            for j in range(24):
                t=TAU*j/24
                wave=.25+.38*math.sin(i*.39-2*t+z*.8)**2+.37*math.cos(i*.79+t-z*.6)**2
                h=8+env*wave*(105-z*9)
                A,B,C,D=project(x,h,z),project(x+w,h,z),project(x+w,h,z+d),project(x,h,z+d)
                fs.append([a,b,B,A]);ss.append([b,c,C,B]);ts.append([A,B,C,D]);rs.append([a,b,project(x+w,-h*.29,z),project(x,-h*.29,z)])
            reflections.append(poly(rs,f'hsl({hue},80%,57%)','opacity=".055"'))
            bars.append(poly(fs,f'hsl({hue},73%,{46-z*3}%)',f'stroke="hsl({hue},85%,70%)" stroke-opacity=".24" stroke-width=".5"'))
            bars.append(poly(ss,f'hsl({hue},65%,{25-z}%)'))
            bars.append(poly(ts,f'hsl({hue},86%,{72-z*2}%)'))
    defs='''<defs><linearGradient id="titlegrad"><stop stop-color="#ffd092"/><stop offset=".45" stop-color="#ff9b65"/><stop offset="1" stop-color="#ed514c"/></linearGradient><radialGradient id="panel" cx="50%" cy="65%" r="75%"><stop stop-color="#281b2d"/><stop offset="1" stop-color="#111014"/></radialGradient><radialGradient id="ambient"><stop stop-color="#8e395c" stop-opacity=".27"/><stop offset="1" stop-color="#111014" stop-opacity="0"/></radialGradient><clipPath id="plot"><rect x="0" y="0" width="760" height="252" rx="4"/></clipPath></defs>'''
    body=defs+txt(2,12,cfg['eyebrow'],9,extra='letter-spacing="2"')
    body+=f'<text x="1" y="58" font-size="48" letter-spacing="-2.2" fill="#f5f5f7">{ESC(cfg["title_main"].rstrip())}<tspan dx="8" font-family="Georgia, Times New Roman, serif" font-style="italic" fill="url(#titlegrad)">{ESC(cfg["title_em"])}</tspan></text>'
    body+=txt(2,83,cfg['subtitle'],12,'#a5a1ac')
    body+='<rect x="1" y="105" width="798" height="320" rx="15" fill="url(#panel)" stroke="#36313b"/>'
    body+='<circle cx="16" cy="122" r="2.5" fill="#f6a478"><animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle>'
    body+=txt(24,125,'AUDIO / VISUAL EXPERIMENTS',8,'#a096a7','letter-spacing="1.4"')+txt(784,125,'SPECTRAL FIELD',8,'#a096a7','text-anchor="end" letter-spacing="1.4"')
    body+='<g transform="translate(20 135)" clip-path="url(#plot)"><ellipse cx="380" cy="150" rx="350" ry="160" fill="url(#ambient)"/>'
    body+='<g fill="none" stroke="#856082" stroke-opacity=".2">'+''.join(grid)+'</g>'+''.join(reflections)+''.join(bars)+'</g>'
    body+=txt(20,395,'LOW FREQUENCIES',8,'#8e8495','letter-spacing="1.5"')+txt(780,395,'HIGH FREQUENCIES',8,'#8e8495','text-anchor="end" letter-spacing="1.5"')
    body+=txt(16,414,'CONTINUOUS SPECTRUM',8,'#8e8495','letter-spacing="1.2"')+txt(784,414,'01 — 03 / CREATIVE IDENTITIES',8,'#8e8495','text-anchor="end" letter-spacing="1.2"')
    return svg(800,426,body,'Outside the IDE — animated spatial spectrum')

def card(p):
    w,h=258,113; accent=p['accent']; sc=p['service']=='soundcloud'
    defs=f'''<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="{p['bg1']}"/><stop offset="1" stop-color="{p['bg2']}"/></linearGradient><linearGradient id="bar" x1="0" y1="1" x2="0" y2="0"><stop stop-color="{accent}" stop-opacity=".35"/><stop offset="1" stop-color="{accent}"/></linearGradient><linearGradient id="wave"><stop stop-color="#e86d32"/><stop offset=".5" stop-color="#ffd09a"/><stop offset="1" stop-color="#ff884c"/></linearGradient><filter id="glow" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="2.1"/></filter><clipPath id="clip"><rect x="12" y="38" width="234" height="65" rx="3"/></clipPath></defs>'''
    body=defs+'<rect x="1" y="1" width="256" height="111" rx="11" fill="url(#bg)" stroke="#39323d"/>'
    if sc:
        body+='<g transform="translate(12 14) scale(.73)" fill="#ff924c"><rect x="0" y="9" width="1.5" height="4" rx=".7"/><rect x="3" y="6" width="1.5" height="10" rx=".7"/><rect x="6" y="4" width="1.5" height="14" rx=".7"/><rect x="9" y="2" width="1.5" height="16" rx=".7"/><path d="M13 5Q18 -3 24 6Q32 4 32 12Q32 18 25 18H13Z"/></g>'
    else:
        body+=f'<g transform="translate(21 21)" stroke="{accent}" stroke-width="1.6" stroke-linecap="round">'+''.join(f'<path d="M0 -8V8" transform="rotate({a})"/>' for a in [0,45,90,135])+'</g>'
    body+=txt(41 if sc else 35,26,p['label'],15,'#f5f5f7','font-weight="500" letter-spacing="-.2"')
    body+='<path d="M237 25l8 -8m-6 0h6v6" fill="none" stroke="#a99aa8" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
    body+='<g clip-path="url(#clip)">'
    if sc:
        body+='<g stroke="#ed9c62" stroke-opacity=".12" stroke-width=".6">'+''.join(f'<path d="M12 {y}H246"/>' for y in [46,62,70,78,94])+''.join(f'<path d="M{x} 39V102"/>' for x in range(12,247,23))+'</g>'
        for k,stroke,sw,op,filter_ in [(1,'#ff984c',4,.45,'filter="url(#glow)"'),(2,'#e68b4f',1,.35,''),(1,'url(#wave)',1.7,1,'')]:
            states=[]
            for j in range(48):
                t=TAU*j/48; xy=[]
                for n in range(157):
                    x=234*n/156; u=x*220/234; env=math.sin(math.pi*n/156)**1.3
                    y=70+env*(15*math.sin(u*.13-4*t+k)+7*math.sin(u*.29+5*t)+4*math.cos(u*.47-3*t))
                    xy.append(f'{12+x:.2f} {y:.2f}')
                states.append('M'+'L'.join(xy))
            body+=f'<path d="{states[0]}" fill="none" stroke="{stroke}" stroke-width="{sw}" opacity="{op}" stroke-linecap="round" {filter_}>{anim("d",states+[states[0]],6.28)}</path>'
    else:
        for i in range(28):
            seed=0 if p['id']=='suno-1' else 1.7
            height=9+abs(math.sin(i*.53+seed)*math.cos(i*.22))*43
            x=14+i*(230/28); vals=[.23,.76,.43,1,.5,.89,.23]; dur=0.7+(i%7)*.18; shift=i%6; vals=vals[:-1];vals=vals[shift:]+vals[:shift];vals+=[vals[0]]
            body+=f'<g transform="translate({x:.2f} 70)"><rect x="0" y="{-height/2:.2f}" width="6.2" height="{height:.2f}" rx="1.5" fill="url(#bar)"><animateTransform attributeName="transform" type="scale" values="{";".join(f"1 {v}" for v in vals)}" dur="{dur:.2f}s" begin="{-i*.12-seed*.22:.2f}s" repeatCount="indefinite"/></rect></g>'
    return svg(w,h,body+'</g>',p['label']+' music profile')

def footer():
    return svg(800,42,'<defs><linearGradient id="line"><stop stop-color="#f29266" stop-opacity="0"/><stop offset=".5" stop-color="#f29266" stop-opacity=".45"/><stop offset="1" stop-color="#f29266" stop-opacity="0"/></linearGradient></defs><path d="M0 9H800" stroke="url(#line)"/>'+txt(400,30,'CALLESNIKOV PRODUCTION / END OF TRANSMISSION',8,'#88818f','text-anchor="middle" letter-spacing="1.8"'),'Callesnikov Production — End of transmission')

def build():
    cfg=json.loads((OUT/'profiles.json').read_text(encoding='utf-8')); profiles=cfg['profiles']
    assets={'outside-the-ide-stage.svg':stage(cfg),'outside-the-ide-footer.svg':footer(),**{p['id']+'.svg':card(p) for p in profiles}}
    for name,content in assets.items():ET.fromstring(content);(OUT/name).write_text(content,encoding='utf-8')
    cards='\n'.join(f'  <a href="{ESC(p["url"])}"><img src="assets/outside-ide/{p["id"]}.svg" width="32.5%" alt="{ESC(p["label"])}"></a>' for p in profiles)
    md='<p align="left">\n  <img src="assets/outside-ide/outside-the-ide-stage.svg" width="100%" alt="Outside the IDE.">\n</p>\n\n<p align="center">\n'+cards+'\n</p>\n\n<p align="center">\n  <img src="assets/outside-ide/outside-the-ide-footer.svg" width="100%" alt="End of transmission">\n</p>\n'
    (ROOT/'README-section.md').write_text(md,encoding='utf-8')
    (ROOT/'preview-local.html').write_text('<!doctype html><meta charset="utf-8"><title>Outside the IDE</title><style>body{background:#0d1117;margin:0;padding:24px;font-family:Arial}main{max-width:800px;margin:auto}p{margin:0 0 8px}img{vertical-align:middle}a{text-decoration:none}</style><main>'+md+'</main>',encoding='utf-8')
    print(f'Generated {len(assets)} SVG files in {OUT}')
if __name__=='__main__':build()
