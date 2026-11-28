#!/usr/bin/env python3
"""Generate the self-contained GitHub SVG. Python 3.9+, standard library only."""
import argparse
import base64
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent.parent
STACK = ROOT / 'assets' / 'stack'
NS = 'http://www.w3.org/2000/svg'
# Coordinates belong to the 1000×660 network, beneath the title.
LAYOUT = {
    'languages': (500,120,168,'M500 247 C500 213 557 212 550 174 S500 161 500 145','top'),
    'frameworks': (770,210,180,'M570 291 C639 291 610 210 680 210','ur'),
    'data': (770,445,208,'M570 369 C634 369 608 445 666 445','lr'),
    'devops': (500,545,156,'M500 413 C500 445 443 449 450 486 S500 497 500 520','bottom'),
    'tools': (230,445,150,'M430 369 C361 369 399 445 305 445','ll'),
    'mobile': (230,210,154,'M430 291 C361 291 397 210 307 210','ul'),
}

def n(x): return f'{x:.6f}'.rstrip('0').rstrip('.') or '0'
def esc(x): return escape(str(x), quote=True)
def anim(attr, values, times, period, begin=0, **extra):
    assert len(values)==len(times) and all(a<b for a,b in zip(times,times[1:])), (attr,times)
    attrs={'attributeName':attr,'values':';'.join(map(str,values)), 'keyTimes':';'.join(n(t) for t in times), 'dur':n(period)+'s','begin':n(begin)+'s','repeatCount':'indefinite',**extra}
    return '<animate '+' '.join(f'{k}="{esc(v)}"' for k,v in attrs.items())+'/>'

def pulse_window(period, begin, hold, fade_in=.12, fade_out=.35, peak=1):
    return anim('opacity',[0,peak,peak,0,0],[0,fade_in/period,(hold-fade_out)/period,hold/period,1],period,begin)

def read_logo(path):
    if path is None: return None
    raw=path.read_bytes()
    if len(raw)>5*1024*1024: raise ValueError('Core logo exceeds 5 MiB; use a smaller transparent image.')
    if raw.startswith(b'\x89PNG\r\n\x1a\n'): mime='image/png'
    elif raw.startswith(b'RIFF') and raw[8:12]==b'WEBP': mime='image/webp'
    else: raise ValueError('Core logo must be PNG or WebP (transparent background).')
    return f'data:{mime};base64,'+base64.b64encode(raw).decode('ascii')

def icon_markup(slug):
    if not re.fullmatch(r'[a-z0-9-]+',slug): raise ValueError('Invalid icon slug: '+slug)
    p=STACK/'icons'/f'{slug}.svg'
    # Trusted local paths only, no external references or scripts.
    raw=p.read_text(encoding='utf-8'); root=ET.fromstring(raw)
    if root.tag!=f'{{{NS}}}svg' or root.get('viewBox')!='0 0 24 24': raise ValueError(f'{p}: expected viewBox 0 0 24 24')
    allowed={'svg','g','path','rect','circle','ellipse','line','polyline','polygon'}
    for e in root.iter():
        if e.tag.split('}')[-1] not in allowed or any(k.lower().split('}')[-1].startswith('on') or k.lower().split('}')[-1] in ('href','style') or 'url(' in v.lower() for k,v in e.attrib.items()):
            raise ValueError(f'{p}: unsafe or unsupported icon element')
    return raw[raw.index('>')+1:raw.rindex('</svg>')].strip()

def pack(items, cx, y, max_width, max_count):
    rows=[]; row=[]; width=0
    for label,color,icon in items:
        # Conservatively allocate room for different system font metrics.
        w=max(79, 39+len(label)*7.25)
        if w>max_width: raise ValueError('Badge too wide: '+label)
        if row and (len(row)>=max_count or width+7+w>max_width): rows.append(row); row=[]; width=0
        width+=w+(7 if row else 0); row.append((label,color,icon,w))
    if row: rows.append(row)
    out=[]
    for j,row in enumerate(rows):
        full=sum(t[3] for t in row)+7*(len(row)-1); x=cx-full/2
        for label,color,icon,w in row:
            out.append((label,color,icon,x,y+j*30,w)); x+=w+7
    return out

def orbit_layers(speed):
    rear=[]; front=[]; colors=['#ffd092','#ffb477','#ff946d','#f77b69','#ffbe8b','#e96e64']
    for i,c in enumerate(colors):
        a=i*math.pi/6+.1; r=83-i%2*4; b=25+i%3*6; direction=-1 if i%2 else 1; phase=i*1.73
        period=2*math.pi/((.85+i*.09)*speed)
        def point(t):
            x=r*math.cos(t); y=b*math.sin(t)
            return 500+x*math.cos(a)-y*math.sin(a),330+x*math.sin(a)+y*math.cos(a)
        def path(start,end,steps): return 'M'+' L'.join(f'{n(x)} {n(y)}' for x,y in (point(start+(end-start)*j/steps) for j in range(steps+1)))
        rear.append(f'<path d="{path(math.pi,2*math.pi,60)}" fill="none" stroke="{c}" stroke-width=".8" opacity=".22"/>')
        front.append(f'<path d="{path(0,math.pi,60)}" fill="none" stroke="{c}" stroke-width=".85" opacity=".32"/>')
        # Exact front/back half-plane crossings, with identical trajectories in both layers.
        cuts=[0.,1.]
        for k in range(-5,10):
            t=(k*math.pi-phase)/(direction*2*math.pi)
            if 1e-8<t<1-1e-8: cuts.append(t)
        cuts=sorted(cuts)
        signs=[math.sin(phase+direction*2*math.pi*((a+b)/2))>=0 for a,b in zip(cuts,cuts[1:])]
        signs.append(signs[0])
        motion=f'<animateMotion path="{path(phase,phase+direction*2*math.pi,180)}" dur="{n(period)}s" calcMode="linear" repeatCount="indefinite"/>'
        for layer,is_front in ((rear,False),(front,True)):
            v=[(1 if is_front else .64) if s==is_front else 0 for s in signs]
            depth=[n(.78+.28*(math.sin(phase+direction*2*math.pi*j/24)+1)/2) for j in range(25)]
            scale=f'<animateTransform attributeName="transform" type="scale" values="{";".join(depth)}" dur="{n(period)}s" repeatCount="indefinite"/>'
            layer.append(f'<g class="motion" opacity="{v[0]}">{anim("opacity",v,cuts,period,calcMode="discrete")}{motion}<g>{scale}<circle r="7" fill="{c}" opacity=".7" filter="url(#blur)"/><circle r="2.8" fill="{c}"/><circle r="1.15" fill="#fff3dc"/></g></g>')
    return ''.join(rear),''.join(front)

def build(config,logo):
    speed=float(config['orbital_speed']); travel=float(config['signal_travel_seconds']); slot=float(config['domain_slot_seconds']); domains=config['domains']
    if not .1<=speed<=4 or not .25<=travel<=2 or not travel+1.8<slot<=15: raise ValueError('Invalid timing configuration')
    if len(domains)!=6 or {d['id'] for d in domains}!=set(LAYOUT): raise ValueError('Exactly the six existing domain IDs are required.')
    period=slot*len(domains); edges=[]; signals=[]; nodes=[]; badges=[]; status=[]; icon_defs={}
    for i,d in enumerate(domains):
        id=d['id']; x,y,w,path,zone=LAYOUT[id]; c=d['color']; begin=i*slot; items=d['items']; name=esc(d['name'])
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',c) or not items: raise ValueError('Invalid category or color: '+id)
        edges.append(f'<path d="{path}" fill="none" stroke="{c}" stroke-width="1.4" opacity=".30"/>')
        edges.append(f'<path class="motion" d="{path}" fill="none" stroke="{c}" stroke-width="1.8" opacity="0">{pulse_window(period,begin,slot-.35,.12,.4,.65)}</path>')
        # The trail is a set of short-lived, staggered particles; all disappear before contact.
        for j in reversed(range(7)):
            delay=j*.024; end=travel-delay; radius=3.1 if j==0 else max(1.0,2.6-j*.23); peak=1 if j==0 else .65-j*.075
            fade=pulse_window(period,begin+delay,end,.045,min(.13,end*.35),peak)
            motion=f'<animateMotion path="{path}" dur="{n(period)}s" begin="{n(begin+delay)}s" keyPoints="0;1;1" keyTimes="0;{n(travel/period)};1" calcMode="linear" repeatCount="indefinite"/>'
            signals.append(f'<g class="motion" opacity="0">{fade}{motion}<circle r="{n(radius*2.5)}" fill="{c}" opacity=".65" filter="url(#blur)"/><circle r="{n(radius)}" fill="{"#fff4e9" if j==0 else c}"/></g>')
        # A stationary outline—not a light dot over the label—receives the signal.
        active=pulse_window(period,begin+travel,slot-travel-.3,.16,.38)
        nodes.append(f'<g><rect x="{x-w/2-2}" y="{y-27}" width="{w+4}" height="54" rx="16" fill="none" stroke="{c}" stroke-width="5" opacity="0" filter="url(#blur)" class="motion">{pulse_window(period,begin+travel,slot-travel-.3,.16,.38,.55)}</rect><rect x="{x-w/2}" y="{y-25}" width="{w}" height="50" rx="13" fill="#1d1b23" stroke="{c}" stroke-opacity=".48"/><g class="motion" opacity="0">{active}<rect x="{x-w/2}" y="{y-25}" width="{w}" height="50" rx="13" fill="#29242e" stroke="{c}" stroke-width="1.4"/></g><text x="{x-w/2+25}" y="{y+6}" font-size="19" text-anchor="middle" class="emoji">{esc(d["emoji"])}</text><text x="{x+12}" y="{y+5}" font-size="15" text-anchor="middle" fill="#eeeaf1">{name}</text></g>')
        if zone=='top': packed=pack(items,500,35,320,3); max_y=93
        elif zone=='bottom': packed=pack(items,500,580,390,3); max_y=646
        elif zone=='ll': packed=pack(items,230,483,365,3); max_y=646
        elif zone=='lr': packed=pack(items,770,483,340,1); max_y=646
        elif zone=='ul': packed=pack(items,230,71,340,1); max_y=183
        else: packed=pack(items,770,49,350,1); max_y=183
        if packed[-1][4]+26>max_y: raise ValueError(f'{id}: too many badges for the current layout')
        for j,(label,color,icon,bx,by,bw) in enumerate(packed):
            if not re.fullmatch(r'#[0-9a-fA-F]{6}',color): raise ValueError('Invalid badge color: '+label)
            icon_defs[icon]=icon_markup(icon)
            delay=travel+j*.10; hold=slot-delay-.18
            fade=pulse_window(period,begin+delay,hold,.35,.48)
            shift=f'<animateTransform attributeName="transform" type="translate" values="0 8;0 0;0 0;0 -3;0 8" keyTimes="0;{n(.35/period)};{n((hold-.48)/period)};{n(hold/period)};1" dur="{n(period)}s" begin="{n(begin+delay)}s" repeatCount="indefinite"/>'
            badges.append(f'<g class="motion" opacity="0">{fade}{shift}<g transform="translate({n(bx)} {by})"><rect width="{n(bw)}" height="25" rx="6" fill="{color}" stroke="#ffffff" stroke-opacity=".09"/><use href="#icon-{icon}" x="7" y="4" width="17" height="17"/><text x="30" y="16.8" font-size="12" font-weight="500" fill="#fff">{esc(label)}</text></g></g>')
        status.append(f'<text class="motion" x="976" y="650" font-size="9" letter-spacing="1.4" text-anchor="end" fill="{c}" opacity="0">{pulse_window(period,begin,travel,.04,.09)}TRANSMITTING / {esc(d["name"].upper())}</text><text class="motion" x="976" y="650" font-size="9" letter-spacing="1.4" text-anchor="end" fill="{c}" opacity="0">{pulse_window(period,begin+travel,slot-travel-.1,.12,.35)}ACTIVATED / {esc(d["name"].upper())}</text>')
    icon_defs=''.join(f'<symbol id="icon-{slug}" viewBox="0 0 24 24">{m}</symbol>' for slug,m in icon_defs.items())
    rear,front=orbit_layers(speed)
    mask=f'<image href="{logo}" x="466" y="296" width="68" height="68" preserveAspectRatio="xMidYMid meet"/>' if logo else '<g fill="white"><path d="M500 296L531 314V346L500 364L469 346V314ZM500 307L479 319V340L500 352L521 340V319Z" fill-rule="evenodd"/><path d="M488 321L500 314L512 321V339L500 346L488 339Z"/></g>'
    desc='; '.join(d['name']+': '+', '.join(a[0] for a in d['items']) for d in domains)
    return f'''<svg xmlns="{NS}" width="1000" height="780" viewBox="0 0 1000 780" role="img" aria-labelledby="title description">
<title id="title">Under the hood — Engineering Neural Map</title><desc id="description">Animated competency network. {esc(desc)}</desc>
<defs>
 <linearGradient id="warm" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FFD092"/><stop offset=".45" stop-color="#FF9B65"/><stop offset="1" stop-color="#ED514C"/></linearGradient>
 <linearGradient id="heading"><stop stop-color="#FFB266"/><stop offset="1" stop-color="#ED514C"/></linearGradient>
 <radialGradient id="ambient"><stop stop-color="#59334f" stop-opacity=".28"/><stop offset="1" stop-color="#111115" stop-opacity="0"/></radialGradient>
 <radialGradient id="corefill"><stop stop-color="#33232a"/><stop offset="1" stop-color="#1b181e"/></radialGradient>
 <filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4"/></filter>
 <pattern id="dots" width="23" height="23" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".7" fill="#87818f" opacity=".22"/></pattern>
 <mask id="logomask" maskUnits="userSpaceOnUse" x="458" y="288" width="84" height="84" style="mask-type:alpha">{mask}</mask>
 {icon_defs}
</defs>
<style>text{{font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display','Helvetica Neue',Arial,sans-serif}}.emoji{{font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}}.static{{display:none}}@media(prefers-reduced-motion:reduce){{.motion{{display:none}}.static{{display:inline}}}}</style>
<text x="4" y="17" font-size="13" letter-spacing="2.7" fill="#93939d">05 / ENGINEERING TOOLCHAIN</text>
<text x="0" y="69" font-size="55" letter-spacing="-2.5" fill="#F5F5F7">Under the <tspan font-family="Georgia,'Times New Roman',serif" font-style="italic" fill="url(#heading)">hood.</tspan></text>
<text x="4" y="97" font-size="15" fill="#a5a5ad">An interconnected ecosystem of languages, tools and systems.</text>
<g transform="translate(0 112)">
 <rect x="1" y="1" width="998" height="666" rx="22" fill="#101014" stroke="#34313b"/>
 <rect x="2" y="2" width="996" height="664" rx="22" fill="url(#dots)"/>
 <ellipse cx="500" cy="330" rx="435" ry="285" fill="url(#ambient)"/>
 <g fill="none" stroke="#716579" opacity=".14" stroke-dasharray="2 9"><circle cx="500" cy="330" r="180"/><circle cx="500" cy="330" r="242"/></g>
 <g id="edges">{''.join(edges)}</g><g id="signals">{''.join(signals)}</g>
 <g id="nodes">{''.join(nodes)}</g><g id="badges">{''.join(badges)}</g>
 <g id="rear-orbits">{rear}</g>
 <circle cx="500" cy="330" r="57" fill="#ed9565" opacity=".09" filter="url(#blur)"/>
 <circle cx="500" cy="330" r="49" fill="url(#corefill)" stroke="url(#warm)" stroke-opacity=".7"/>
 <circle cx="500" cy="330" r="43" fill="none" stroke="#ffb77e" stroke-opacity=".08"/>
 <rect x="458" y="288" width="84" height="84" fill="url(#warm)" mask="url(#logomask)"/>
 <g id="front-orbits">{front}</g>
 <text x="500" y="429" text-anchor="middle" font-size="9" letter-spacing="2.5" fill="#b58b80">CALLESNIKOV / CORE</text>
 <g fill="#85818e" font-size="10" letter-spacing="1.5"><text x="24" y="25">ENGINEERING NEURAL NETWORK</text><text x="976" y="25" text-anchor="end">06 / DOMAINS</text><text x="24" y="650">CALLESNIKOV PRODUCTION</text></g>
 <text class="static" x="976" y="650" font-size="9" text-anchor="end" fill="#a5a5ad">ATOMIC NEURAL CORE</text>{''.join(status)}
</g></svg>'''

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--logo',type=Path,help='Transparent PNG or WebP'); ap.add_argument('--config',type=Path,default=STACK/'technologies.json'); ap.add_argument('--output',type=Path,default=STACK/'neural-map.svg'); args=ap.parse_args()
    config=json.loads(args.config.read_text(encoding='utf-8'))
    logo=args.logo
    if logo is None:
        logo=next((p for p in (STACK/'preview'/'core-logo.png',STACK/'preview'/'core-logo.webp') if p.is_file()),None)
    data=read_logo(logo)
    print(f'[LOGO] {logo}' if logo else '[LOGO] default geometric symbol (add assets/stack/preview/core-logo.png to replace)')
    svg=build(config,data); ET.fromstring(svg); args.output.parent.mkdir(parents=True,exist_ok=True)
    raw=svg.encode('utf-8'); changed=not args.output.exists() or args.output.read_bytes()!=raw
    if changed:
        temp=args.output.with_suffix(args.output.suffix+'.tmp'); temp.write_bytes(raw); temp.replace(args.output)
    print(f'[{"UPDATED" if changed else "UNCHANGED"}] {args.output} ({len(raw):,} bytes)')
if __name__=='__main__':
    try: main()
    except (OSError,ValueError,KeyError,ET.ParseError) as e: raise SystemExit(f'[ERROR] {e}')
