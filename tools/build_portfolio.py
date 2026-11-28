#!/usr/bin/env python3
"""Build standalone SVG project cards. No third-party packages or network access."""
from pathlib import Path
from html import escape
import base64
import argparse
import sys
import tempfile
import os

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets' / 'projects'
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif"
PROJECTS = [
    dict(slug='ksenax-local-mobile', window='ksenax-local-mobile', category='LOCAL-FIRST AI / ANDROID', title='OpenKsenax Mobile', art=('OpenKsenax', 'Mobile.'), desc=('On-device LLM orchestration with trusted', 'Android add-ons and controlled model access.'), tags=('Kotlin','Compose','LiteRT-LM'), accent='#A3D9C9', dark='#234E48', base='#0C1716', link='View project ↗', graphic='check'),
    dict(slug='earthquake-fourier-processing', window='earthquake-fourier-processing', category='SCIENTIFIC COMPUTING / 2025', title='Earthquake Fourier Processing', art=('Earthquake', 'Fourier.'), desc=('FFT-based seismic signal analysis and', 'approximate epicenter localization.'), tags=('Java','FFT','JavaFX'), accent='#AFCEF5', dark='#243E5E', base='#0B111B', link='View project ↗', graphic='wave'),
    dict(slug='onionall-github-mirror', window='onionall-github-mirror', category='RESEARCH SYSTEMS', title='Onionall Brawler', art=('Onionall', 'Brawler.'), desc=('JVM-first search engine foundation for', 'public onion services that permit indexing.'), tags=('Java','Kotlin','Tor'), accent='#CDB0F6', dark='#47265D', base='#110D18', link='View project ↗', graphic='radar'),
    dict(slug='jvm-deslop-please-skill', window='jvm-deslop-please-skill', category='DEVELOPER TOOLING', title='JVM Deslop Please', art=('JVM Deslop', 'Please.'), desc=('Evidence-driven architecture auditing', 'and refactoring for Java and Kotlin.'), tags=('JVM','Python','Codex'), accent='#F5A16C', dark='#573021', base='#110D0C', link='View project ↗', graphic='graph'),
]
EXTENSIONS = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}
ALIASES = {'ksenax-local-mobile': ('ksenax', 'openksenax'), 'earthquake-fourier-processing': ('earthquake',), 'onionall-github-mirror': ('onionall',), 'jvm-deslop-please-skill': ('jvm-deslop',)}

def find_preview(folder, slug):
    names = {slug, *ALIASES[slug]}
    matches = sorted(p for p in folder.iterdir() if p.is_file() and p.stem.lower() in names and p.suffix.lower() in EXTENSIONS)
    if len(matches) > 1:
        raise ValueError(f'{slug}: multiple previews: {", ".join(p.name for p in matches)}; keep exactly one')
    return matches[0] if matches else None

def image_data(path):
    raw = path.read_bytes()
    mime = EXTENSIONS[path.suffix.lower()]
    valid = (mime == 'image/png' and raw.startswith(b'\x89PNG\r\n\x1a\n') or
             mime == 'image/jpeg' and raw.startswith(b'\xff\xd8\xff') or
             mime == 'image/webp' and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP')
    if not valid:
        raise ValueError(f'{path}: image signature does not match its extension')
    return f'data:{mime};base64,' + base64.b64encode(raw).decode('ascii')


def txt(x,y,value,size=20,fill='#F5F5F7',extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(value)}</text>'

def graphic(kind,c):
    if kind=='wave':
        import math
        points = ' '.join(f'{x},{(math.sin(x*.27)*math.exp(-abs(x)*.035)*48):.2f}' for x in range(-65,66,2))
        return f'<g stroke="{c}" fill="none"><path d="M-68 0H68" opacity=".25"/><polyline points="{points}" stroke-width="2"/><circle r="3" fill="{c}"><animate attributeName="cx" from="-65" to="65" dur="3s" repeatCount="indefinite"/></circle></g>'
    if kind=='graph':
        pts=[(0,-61),(-64,0),(64,0),(0,61),(0,0)]
        return f'<g fill="none" stroke="{c}" opacity=".45"><path d="M0 -61L-64 0L0 61L64 0Z M-64 0H64 M0 -61V61"/></g>'+''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#151315" stroke="{c}"/>' for x,y in pts)+f'<circle r="3" fill="{c}"><animateMotion path="M0 -61L-64 0L0 61L64 0L0 -61" dur="5s" repeatCount="indefinite"/></circle>'
    if kind=='radar':
        return f'<g fill="none" stroke="{c}" opacity=".5"><circle r="20"/><circle r="42"/><circle r="64"/><path d="M-64 0H64M0 -64V64"/></g><g><path d="M0 0V-64A64 64 0 0 1 55 -32Z" fill="{c}" opacity=".18"/><path d="M0 0L55 -32" stroke="{c}"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6s" repeatCount="indefinite"/></g><g fill="{c}"><circle cx="-23" cy="-29" r="3"/><circle cx="30" cy="21" r="3"/><circle cx="-30" cy="39" r="2"/></g>'
    if kind=='check':
        return f'<circle r="58" fill="none" stroke="{c}" stroke-dasharray="4 6" opacity=".5"/><circle r="32" fill="{c}" opacity=".1"/><path d="M-15 0L-5 12L17 -13" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/><g><circle cy="-58" r="4" fill="{c}"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="5s" repeatCount="indefinite"/></g>'
    return f'<g fill="none" stroke="{c}" opacity=".5"><ellipse rx="65" ry="25" transform="rotate(30)"/><ellipse rx="65" ry="25" transform="rotate(-30)"/><ellipse rx="65" ry="25" transform="rotate(90)"/></g><circle r="6" fill="{c}"/>'

def render(p, preview=None):
    c=p['accent']; slug=p['slug']
    if preview:
        data=image_data(preview)
        art=f'<image x="25" y="63" width="550" height="232" preserveAspectRatio="xMidYMid slice" xlink:href="{data}"/>'
    else:
        art=f'<rect x="25" y="63" width="550" height="232" fill="url(#art)"/>'+txt(47,112,p['category'],12,'#A5A0A4','letter-spacing="1.8"')+txt(45,175,p['art'][0],40,extra='letter-spacing="-1.6"')+txt(45,224,p['art'][1],46,c,'font-family="Georgia, Times New Roman, serif" font-style="italic" letter-spacing="-1"')+f'<g transform="translate(472 180)">{graphic(p["graphic"],c)}</g>'
    tags=''; x=26
    for tag in p['tags']:
        w=len(tag)*8+25
        tags+=f'<rect x="{x}" y="455" width="{w}" height="31" rx="7" fill="#222225" stroke="#343438"/>'+txt(x+w/2,475,tag,14,'#B1B1B7','text-anchor="middle"')
        x+=w+8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="600" height="550" viewBox="0 0 600 550" role="img" aria-labelledby="title desc" font-family="{FONT}">
<title id="title">{escape(p['title'])}</title><desc id="desc">{escape(' '.join(p['desc']))}</desc>
<defs><linearGradient id="card" x2=".7" y2="1"><stop stop-color="#1B1B1E"/><stop offset="1" stop-color="#141416"/></linearGradient><radialGradient id="art" cx="95%" cy="70%" r="90%"><stop stop-color="{p['dark']}"/><stop offset="1" stop-color="{p['base']}"/></radialGradient><clipPath id="window"><rect x="25" y="25" width="550" height="270" rx="10"/></clipPath></defs>
<rect x="1" y="1" width="598" height="548" rx="19" fill="url(#card)" stroke="#303034" stroke-width="2"/>
<g clip-path="url(#window)"><rect x="25" y="25" width="550" height="38" fill="#28282C"/>{art}</g>
<rect x="25" y="25" width="550" height="270" rx="10" fill="none" stroke="#3A393E"/>
<circle cx="43" cy="44" r="5" fill="#FF6159"/><circle cx="59" cy="44" r="5" fill="#FFBD2E"/><circle cx="75" cy="44" r="5" fill="#28C840"/>
{txt(300,49,p['window'],13,'#A0A0A7','text-anchor="middle"')}
<circle cx="31" cy="326" r="4" fill="{c}"/>{txt(44,330,p['category'],13,'#98989E','letter-spacing="1.6"')}
{txt(25,370,p['title'],30 if len(p['title']) > 26 else 32,extra='font-weight="500" letter-spacing="-1.1"')}
{txt(26,403,p['desc'][0],20,'#A7A7AE')}{txt(26,430,p['desc'][1],20,'#A7A7AE')}
{tags}{txt(26,524,p['link'],18,'#A0B9DF')}
<style>@media (prefers-reduced-motion:reduce) {{ svg {{ }} }}</style>
</svg>'''

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview-dir', type=Path, default=ASSETS/'previews', help='directory of source images; default: assets/projects/previews')
    parser.add_argument('--project', choices=[p['slug'] for p in PROJECTS], help='rebuild only one project')
    parser.add_argument('--strict', action='store_true', help='fail if any selected image is missing; write no cards on validation failure')
    args = parser.parse_args()
    folder = args.preview_dir.resolve()
    if not folder.is_dir():
        parser.error(f'preview directory does not exist: {folder}')
    chosen = [p for p in PROJECTS if not args.project or p['slug'] == args.project]
    print(f'Preview directory: {folder}')
    print(f'SVG output: {ASSETS}')
    pending = []
    try:
        for p in chosen:
            slug = p['slug']
            preview = find_preview(folder, slug)
            if not preview and args.strict:
                raise ValueError(f'{slug}: missing preview ({slug}.png / .jpg / .jpeg / .webp)')
            pending.append((slug, preview, render(p, preview)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    ASSETS.mkdir(parents=True, exist_ok=True)
    for slug, preview, svg in pending:
        target = ASSETS/f'{slug}.svg'
        changed = not target.exists() or target.read_text(encoding='utf-8') != svg
        if changed:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n', dir=ASSETS, delete=False) as temp:
                temp.write(svg)
                temp_path = Path(temp.name)
            try:
                os.replace(temp_path, target)
            finally:
                temp_path.unlink(missing_ok=True)
        status = 'UPDATED' if changed else 'UNCHANGED'
        source = f'embedded {preview.name}' if preview else 'NO IMAGE — built-in illustration'
        print(f'[{status}] {target.name}: {source}')
    print(f'Done: {len(pending)} card(s).')
    return 0

if __name__=='__main__':
    sys.exit(main())
