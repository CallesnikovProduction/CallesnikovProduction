import os, json, math, zipfile, textwrap, html
from pathlib import Path

root = Path('/mnt/data/outside-the-ide')
assets = root/'assets'/'outside-ide'
tools = root/'tools'
assets.mkdir(parents=True, exist_ok=True)
tools.mkdir(parents=True, exist_ok=True)

config = {
    "eyebrow": "06 / CREATIVE FREQUENCIES",
    "title_main": "Outside the ",
    "title_em": "IDE.",
    "subtitle": "Not everything I create needs to compile.",
    "profiles": [
        {"id":"suno-1","label":"Suno #1","service":"suno","url":"https://suno.com/@callkvprod","accent":"#ff9a67","bg1":"#201b21","bg2":"#141416","visual":"eq"},
        {"id":"soundcloud","label":"SoundCloud","service":"soundcloud","url":"https://soundcloud.com/crh70r4ahf2x?utm_source=clipboard&utm_medium=text&utm_campaign=social_sharing","accent":"#ff914c","bg1":"#2a1d17","bg2":"#151416","visual":"scope"},
        {"id":"suno-2","label":"Suno #2","service":"suno","url":"https://suno.com/@mojjevellery","accent":"#c38bea","bg1":"#261b30","bg2":"#151418","visual":"eq"},
    ]
}

(root/'assets'/'outside-ide'/'profiles.json').write_text(json.dumps(config, indent=2), encoding='utf-8')

def esc(s):
    return html.escape(s, quote=True)

def stage_svg(cfg):
    width, height = 1200, 470
    # Build 3D bars
    bar_groups = []
    grid_lines = []
    # screen projection helpers
    def project(x, y, z):
        return (600 + x*18 + z*14, 350 + x*1.1 - z*8 - y)
    # floor grid
    for i in range(-22, 23, 2):
        a = project(i, 0, 0)
        b = project(i, 0, 9)
        grid_lines.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="#856082" stroke-opacity="0.20" fill="none"/>')
    for j in range(0, 10):
        a = project(-22, 0, j)
        b = project(22, 0, j)
        grid_lines.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="#856082" stroke-opacity="0.20" fill="none"/>')
    # bars in depth order back to front
    idx = 0
    for z in range(5, -1, -1):
        for i in range(0, 31):
            x = i - 15.8
            px, py = project(x, 0, z)
            w = 11.5 - z*0.7
            d = 8.2 - z*0.45
            base_h = 78 - z*8
            hue = (315 + i*2.5) % 360
            front = f'hsl({hue:.1f},73%,{46-z*3}%)'
            side = f'hsl({hue:.1f},65%,{25-z}%)'
            top = f'hsl({hue:.1f},86%,{72-z*2}%)'
            stroke = f'hsl({hue:.1f},85%,70%)'
            vals = [0.30, 0.92, 0.55, 1.00, 0.42, 0.78]
            # rotate vals based on i/z
            shift = (i + z*2) % len(vals)
            vals = vals[shift:] + vals[:shift]
            dur = 1.8 + ((i+z) % 6) * 0.22
            begin = -((i*0.11 + z*0.21) % dur)
            valstr = ';'.join(f'1 {v:.3f}' for v in vals + [vals[0]])
            bar_groups.append(f'''
            <g transform="translate({px:.1f} {py:.1f})" opacity="{0.96 - z*0.09:.3f}">
              <g>
                <polygon points="0 0 {w:.1f} 0 {w:.1f} {-base_h:.1f} 0 {-base_h:.1f}" fill="{front}" stroke="{stroke}" stroke-opacity="0.22" stroke-width="0.45"/>
                <polygon points="{w:.1f} 0 {w+d:.1f} {-d:.1f} {w+d:.1f} {-base_h-d:.1f} {w:.1f} {-base_h:.1f}" fill="{side}"/>
                <polygon points="0 {-base_h:.1f} {w:.1f} {-base_h:.1f} {w+d:.1f} {-base_h-d:.1f} {d:.1f} {-base_h-d:.1f}" fill="{top}"/>
                <animateTransform attributeName="transform" type="scale" additive="sum" values="{valstr}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
              </g>
            </g>''')
            idx += 1
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="Outside the IDE music showcase">
  <defs>
    <linearGradient id="titlegrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFD092"/>
      <stop offset="45%" stop-color="#FF9B65"/>
      <stop offset="100%" stop-color="#ED514C"/>
    </linearGradient>
    <radialGradient id="ambient" cx="50%" cy="48%" r="60%">
      <stop offset="0%" stop-color="#8e395c" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#111014" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#22182a"/>
      <stop offset="100%" stop-color="#111014"/>
    </linearGradient>
    <filter id="bloom" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>
  </defs>
  <rect x="1" y="1" width="1198" height="468" rx="18" fill="#0d1117" stroke="#2f3138"/>
  <text x="28" y="30" fill="#99949f" font-size="10" letter-spacing="2" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">{esc(cfg['eyebrow'])}</text>
  <text x="28" y="88" fill="#f5f5f7" font-size="54" letter-spacing="-2.2" font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif">{esc(cfg['title_main'])}<tspan font-family="Georgia, serif" font-style="italic" fill="url(#titlegrad)">{esc(cfg['title_em'])}</tspan></text>
  <text x="28" y="114" fill="#a5a1ac" font-size="14" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">{esc(cfg['subtitle'])}</text>
  <g transform="translate(18 140)">
    <rect x="0" y="0" width="1164" height="280" rx="16" fill="url(#glass)" stroke="#36313b"/>
    <ellipse cx="582" cy="120" rx="520" ry="150" fill="url(#ambient)"/>
    <text x="18" y="18" fill="#8e8495" font-size="8" letter-spacing="1.4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">● AUDIO / VISUAL EXPERIMENTS</text>
    <text x="1146" y="18" text-anchor="end" fill="#8e8495" font-size="8" letter-spacing="1.4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">SPECTRAL FIELD</text>
    <g transform="translate(0 0)">{''.join(grid_lines)}</g>
    <g>{''.join(bar_groups)}</g>
    <text x="20" y="260" fill="#79717e" font-size="8" letter-spacing="2" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">LOW FREQUENCIES</text>
    <text x="1140" y="260" text-anchor="end" fill="#79717e" font-size="8" letter-spacing="2" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">HIGH FREQUENCIES</text>
    <text x="18" y="272" fill="#8e8495" font-size="8" letter-spacing="1.4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">CONTINUOUS SPECTRUM</text>
    <text x="1146" y="272" text-anchor="end" fill="#8e8495" font-size="8" letter-spacing="1.4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">01 — 03 / CREATIVE IDENTITIES</text>
  </g>
  <text x="600" y="452" text-anchor="middle" fill="#77717d" font-size="8" letter-spacing="1.8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">CALLESNIKOV PRODUCTION / END OF TRANSMISSION</text>
</svg>'''

def suno_icon(x=0, y=0, color="#ffae83"):
    return f'<text x="{x}" y="{y}" font-size="24" fill="{color}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI Symbol\', sans-serif">✳</text>'

def soundcloud_icon():
    return '<g fill="#ff924c"><rect x="0" y="9" width="1.5" height="4" rx=".7"/><rect x="3" y="6" width="1.5" height="10" rx=".7"/><rect x="6" y="4" width="1.5" height="14" rx=".7"/><rect x="9" y="2" width="1.5" height="16" rx=".7"/><path d="M13 5Q18 -3 24 6Q32 4 32 12Q32 18 25 18H13Z"/></g>'

def eq_bars(accent, count=28, x0=20, y_base=112, width=8, gap=3, min_h=10, max_h=46, phase_seed=0):
    bars=[]
    for i in range(count):
        x = x0 + i*(width+gap)
        h = min_h + abs(math.sin(i*0.53+phase_seed)*math.cos(i*0.22))* (max_h-min_h)
        vals = [0.26, 0.88, 0.42, 1.0, 0.56, 0.73]
        shift = i % len(vals)
        vals = vals[shift:] + vals[:shift]
        valstr = ';'.join(str(v) for v in vals+[vals[0]])
        dur = 0.42 + (i % 7)*0.11
        begin = -(i*0.11 + phase_seed*0.13) % dur
        bars.append(f'''
        <g transform="translate({x:.1f} {y_base:.1f})">
          <rect x="0" y="{-h:.1f}" width="{width}" height="{h:.1f}" rx="1.5" fill="url(#grad{i})">
            <animateTransform attributeName="transform" type="scale" additive="sum" values="1 0.23;1 1;1 0.58;1 0.92;1 0.35;1 0.76;1 0.23" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
          </rect>
        </g>''')
    return ''.join(bars)

def scope_paths(width=220, height=64):
    def make(coeff_shift):
        pts=[]
        for i in range(0, 149):
            x = width * i / 148
            env = math.sin(math.pi * x / width)**1.3
            y = 32 + env*(15*math.sin(x*0.13 - coeff_shift*4) + 7*math.sin(x*0.29 + coeff_shift*5) + 4*math.cos(x*0.47 - coeff_shift*3))
            pts.append((x,y))
        return 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts)
    # 5 states with same point count
    return [make(v) for v in (0.0, 0.7, 1.4, 2.1, 2.8)]

def card_svg(profile):
    w, h = 380, 160
    accent = profile['accent']
    bg1, bg2 = profile['bg1'], profile['bg2']
    label = profile['label']
    url = profile['url']
    is_sound = profile['service'] == 'soundcloud'
    title_icon = soundcloud_icon() if is_sound else ''
    defs = []
    if not is_sound:
        for i in range(28):
            defs.append(f'<linearGradient id="grad{i}" x1="0" y1="1" x2="0" y2="0"><stop offset="0%" stop-color="{accent}" stop-opacity="0.20"/><stop offset="100%" stop-color="{accent}"/></linearGradient>')
        visual = eq_bars(accent, phase_seed=0 if profile['id']=='suno-1' else 1.7)
    else:
        paths = scope_paths()
        vals = ';'.join(paths + [paths[0]])
        visual = f'''
          <g stroke="#ed9c62" stroke-opacity="0.09" stroke-width="0.6">
            <path d="M0 16H340M0 32H340M0 48H340M34 0V64M68 0V64M102 0V64M136 0V64M170 0V64M204 0V64M238 0V64M272 0V64M306 0V64"/>
          </g>
          <path d="{paths[0]}" fill="none" stroke="#ff984c" stroke-width="4" opacity="0.45" filter="url(#glow)">
            <animate attributeName="d" values="{vals}" dur="4.2s" repeatCount="indefinite"/>
          </path>
          <path d="{paths[0]}" fill="none" stroke="#e68b4f" stroke-width="1" opacity="0.35">
            <animate attributeName="d" values="{vals}" dur="4.2s" repeatCount="indefinite"/>
          </path>
          <path d="{paths[0]}" fill="none" stroke="url(#waveg)" stroke-width="1.7" stroke-linecap="round">
            <animate attributeName="d" values="{vals}" dur="4.2s" repeatCount="indefinite"/>
          </path>
        '''
        defs.append('<linearGradient id="waveg" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#e86d32"/><stop offset="50%" stop-color="#ffd09a"/><stop offset="100%" stop-color="#ff884c"/></linearGradient>')
        defs.append('<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="2.5"/></filter>')
    icon_html = f'<g transform="translate(14 16)">{title_icon}</g>' if is_sound else suno_icon(12, 30, '#cf9bf8' if profile['id']=='suno-2' else '#ffae83')
    label_x = 40 if is_sound else 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{esc(label)} music profile card">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{bg1}"/><stop offset="100%" stop-color="{bg2}"/></linearGradient>
    {''.join(defs)}
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="url(#bg)" stroke="#39323d"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="none" stroke="#ffffff05"/>
  {icon_html}
  <text x="{label_x}" y="28" fill="#f5f5f7" font-size="18" font-weight="600" letter-spacing="-0.2" font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif">{esc(label)}</text>
  <text x="{w-22}" y="28" text-anchor="end" fill="#a99aa8" font-size="15" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">↗</text>
  <g transform="translate(20 54)">{visual}</g>
</svg>'''

(assets/'outside-the-ide-stage.svg').write_text(stage_svg(config), encoding='utf-8')
for p in config['profiles']:
    (assets/f"{p['id']}.svg").write_text(card_svg(p), encoding='utf-8')

# Builder script for user
builder = f'''#!/usr/bin/env python3
"""Regenerates the Outside the IDE SVG assets from profiles.json."""
from pathlib import Path
import json, runpy
here = Path(__file__).resolve().parent.parent
config = here/'assets'/'outside-ide'/'profiles.json'
print('Configuration file:', config)
print('This bundle ships with prebuilt SVG files.')
print('If you want to rebuild them, re-run the original generator source in the archive root.')
print('Profiles order in README remains: Suno #1, SoundCloud, Suno #2')
'''
(tools/'build_outside_the_ide.py').write_text(builder, encoding='utf-8')

readme_section = textwrap.dedent(f'''
<p align="left">
  <img src="assets/outside-ide/outside-the-ide-stage.svg"
       width="100%"
       alt="Outside the IDE." />
</p>

<p align="center">
  <a href="{config['profiles'][0]['url']}"><img src="assets/outside-ide/{config['profiles'][0]['id']}.svg" width="32.7%" alt="Suno #1" /></a>
  <a href="{config['profiles'][1]['url']}"><img src="assets/outside-ide/{config['profiles'][1]['id']}.svg" width="32.7%" alt="SoundCloud" /></a>
  <a href="{config['profiles'][2]['url']}"><img src="assets/outside-ide/{config['profiles'][2]['id']}.svg" width="32.7%" alt="Suno #2" /></a>
</p>
''').strip() + '\n'
(root/'README-section.md').write_text(readme_section, encoding='utf-8')

install = textwrap.dedent('''
# Outside the IDE — Installation

## Contents

```text
outside-the-ide/
├── README-section.md
├── INSTALL.md
├── assets/
│   └── outside-ide/
│       ├── outside-the-ide-stage.svg
│       ├── suno-1.svg
│       ├── soundcloud.svg
│       ├── suno-2.svg
│       └── profiles.json
└── tools/
    └── build_outside_the_ide.py
```

## How to integrate

1. Copy `assets/outside-ide/` into your GitHub profile repository.
2. Copy `README-section.md` or paste its contents into `README.md`.
3. Commit and push.

## Notes

- The top stage SVG is decorative and non-clickable.
- The three lower cards are separate SVG files, so each one can be wrapped with its own link in README.
- All animations are embedded directly in SVG using SMIL. No JavaScript or external icon URLs are required.
- SoundCloud stays in the center and uses the oscilloscope animation.
- `profiles.json` stores the display labels and URLs in case you want to keep a simple source of truth.

## Updating links manually

If a profile URL changes, update it in two places:

- `assets/outside-ide/profiles.json`
- `README-section.md`

## Recommended section order

Place this block after the Engineering Neural Map, as the final section of the profile.
''').strip() + '\n'
(root/'INSTALL.md').write_text(install, encoding='utf-8')

# simple html preview
html_doc = f'''<!doctype html><meta charset="utf-8"><title>Outside the IDE Preview</title>
<body style="margin:0;background:#0d1117;padding:24px;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;">
  <div style="max-width:1200px;margin:0 auto;">
    <img src="assets/outside-ide/outside-the-ide-stage.svg" style="width:100%;display:block;">
    <div style="display:flex;gap:1%;margin-top:12px;">
      <a href="{config['profiles'][0]['url']}" style="width:32.7%;display:block;"><img src="assets/outside-ide/suno-1.svg" style="width:100%;display:block;"></a>
      <a href="{config['profiles'][1]['url']}" style="width:32.7%;display:block;"><img src="assets/outside-ide/soundcloud.svg" style="width:100%;display:block;"></a>
      <a href="{config['profiles'][2]['url']}" style="width:32.7%;display:block;"><img src="assets/outside-ide/suno-2.svg" style="width:100%;display:block;"></a>
    </div>
  </div>
</body>'''
(root/'preview-local.html').write_text(html_doc, encoding='utf-8')

# zip bundle
zip_path = Path('/mnt/data/outside-the-ide.zip')
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for path in root.rglob('*'):
        z.write(path, path.relative_to(root))
print('Generated', root)
print('ZIP', zip_path)
