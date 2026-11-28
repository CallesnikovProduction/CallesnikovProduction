#!/usr/bin/env python3
"""Build a self-contained, animated SVG footer from an optional local GIF."""
from pathlib import Path
from io import BytesIO
import argparse
import base64
import math
import os
import tempfile

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets' / 'finale'
DEFAULT_GIF = ASSETS / 'preview' / 'snoopy.gif'
OUTPUT = ASSETS / 'stay-curious.svg'
MAX_FRAMES = 240
MAX_BYTES = 12 * 1024 * 1024


def gif_frames(source):
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise SystemExit('Install Pillow first: python -m pip install Pillow') from exc
    frames = []
    with Image.open(source) as im:
        if im.format != 'GIF':
            raise ValueError('Expected a GIF file')
        if im.n_frames > MAX_FRAMES:
            raise ValueError(f'GIF has {im.n_frames} frames; maximum is {MAX_FRAMES}. Shorten the GIF first.')
        for i in range(im.n_frames):
            im.seek(i)
            frame = im.convert('RGBA')  # Pillow composites disposal/transparency across GIF frames.
            frame = ImageOps.contain(frame, (280, 280), Image.Resampling.LANCZOS)
            canvas = Image.new('RGBA', (280, 280))
            canvas.alpha_composite(frame, ((280-frame.width)//2, (280-frame.height)//2))
            buf = BytesIO()
            canvas.save(buf, format='PNG', optimize=True)
            frames.append((base64.b64encode(buf.getvalue()).decode('ascii'), max(20, int(im.info.get('duration') or 100))))
            if sum(len(p) for p, _ in frames) > MAX_BYTES:
                raise ValueError('Embedded frames exceed 12 MiB. Optimize or shorten the GIF first.')
    return frames


def image_slot(frames):
    if not frames:
        return '''<g><rect x="310" y="20" width="140" height="140" rx="22" fill="#17161b" fill-opacity=".84" stroke="#bc8b79" stroke-opacity=".45" stroke-dasharray="3 5"/>
<path d="M380 92 C373 85 353 74 358 62 C363 51 375 54 380 62 C385 54 397 51 402 62 C407 74 387 85 380 92Z" fill="none" stroke="url(#warm)" stroke-width="2" stroke-linejoin="round"/>
<text x="380" y="119" text-anchor="middle" fill="#aaa0a5" font-size="9" letter-spacing="2">YOUR GIF</text></g>'''
    total = sum(d for _, d in frames)
    elapsed = 0
    result = []
    for i, (data, duration) in enumerate(frames):
        start, end = elapsed/total, (elapsed+duration)/total
        elapsed += duration
        times = sorted(set([0.0, start, end, 1.0]))
        vals = ['1' if start <= t < end or (t == 1 and i == 0) else '0' for t in times]
        animation = '' if len(frames)==1 else f'<animate attributeName="opacity" calcMode="discrete" values="{";".join(vals)}" keyTimes="{";".join(f"{t:.9f}" for t in times)}" dur="{total/1000:.3f}s" repeatCount="indefinite"/>'
        result.append(f'<g class="gif-frame {"first" if i==0 else "later"}" opacity="{1 if i==0 else 0}"><image x="310" y="20" width="140" height="140" href="data:image/png;base64,{data}"/>{animation}</g>')
    return '<g clip-path="url(#slot)">'+''.join(result)+'</g>'


def render(frames):
    particles=[]
    # Keep all particles outside the rounded image slot and away from text.
    for i in range(22):
        side = -1 if i%2==0 else 1
        x = 380+side*(83+(i*17)%64)
        y = 46+(i*29)%104
        r = .65+(i%4)*.32
        dur = 3.8+(i%6)*.55
        color = ['#FFD092','#FF9B65','#ED7567'][i%3]
        particles.append(f'''<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="{color}" opacity=".25"><animate attributeName="opacity" values="0;.68;.25;0" keyTimes="0;.28;.65;1" dur="{dur:.2f}s" begin="-{(i*.39)%dur:.2f}s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 12;{side*8} -15" dur="{dur:.2f}s" begin="-{(i*.39)%dur:.2f}s" repeatCount="indefinite"/></circle>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="282" viewBox="0 0 760 282" role="img" aria-labelledby="title desc">
<title id="title">Stay curious. be yourself. live in the moment.</title><desc id="desc">A softly animated coral and gold farewell with a rounded personal GIF.</desc>
<defs>
<linearGradient id="warm" x1="0" y1="0" x2="1" y2=".6"><stop stop-color="#FFD092"/><stop offset=".45" stop-color="#FF9B65"/><stop offset="1" stop-color="#ED514C"/></linearGradient>
<radialGradient id="ambient"><stop stop-color="#FF9B65" stop-opacity=".15"/><stop offset=".55" stop-color="#ED514C" stop-opacity=".045"/><stop offset="1" stop-color="#ED514C" stop-opacity="0"/></radialGradient>
<linearGradient id="line"><stop stop-color="#ED514C" stop-opacity="0"/><stop offset=".5" stop-color="#FF9B65" stop-opacity=".45"/><stop offset="1" stop-color="#FFD092" stop-opacity="0"/></linearGradient>
<clipPath id="slot"><rect x="310" y="20" width="140" height="140" rx="22"/></clipPath>
</defs>
<style>@media(prefers-reduced-motion:reduce){{.motion,.later{{display:none}}.first{{opacity:1!important}}}} </style>
<ellipse cx="380" cy="92" rx="170" ry="100" fill="url(#ambient)" opacity=".8"><animate attributeName="opacity" values=".55;1;.55" dur="4s" repeatCount="indefinite"/></ellipse>
<g class="motion">{''.join(particles)}</g>
{image_slot(frames)}
<text x="380" y="203" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-style="italic" font-size="34" letter-spacing="-1" fill="url(#warm)">Stay curious.</text>
<g text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif" font-weight="400" fill="#a5a1ac">
<text x="380" y="229" font-size="11" letter-spacing="2">be yourself</text>
<text x="380" y="247" font-size="10" letter-spacing="1.8">live in the moment</text>
</g>
<path d="M280 266H480" stroke="url(#line)" stroke-width=".8"/>
</svg>'''


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gif', type=Path, default=DEFAULT_GIF)
    p.add_argument('--output', type=Path, default=OUTPUT)
    p.add_argument('--reset', action='store_true', help='Restore the placeholder instead of loading a GIF')
    args=p.parse_args()
    if args.reset:
        frames=[]
    elif args.gif.is_file():
        frames=gif_frames(args.gif)
    elif args.gif != DEFAULT_GIF:
        p.error(f'GIF not found: {args.gif}')
    elif args.output.exists():
        print('[SKIPPED] No GIF found; existing SVG preserved.'); return
    else:
        frames=[]
    content=render(frames).encode('utf-8')
    if len(content)>MAX_BYTES:
        p.error('Output exceeds 12 MiB; optimize or shorten the GIF.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists() and args.output.read_bytes()==content:
        print('[UNCHANGED]', args.output); return
    with tempfile.NamedTemporaryFile(dir=args.output.parent,delete=False) as f:
        f.write(content); tmp=Path(f.name)
    try: os.replace(tmp,args.output)
    finally: tmp.unlink(missing_ok=True)
    print(f'[UPDATED] {args.output} ({len(frames)} GIF frames; {len(content):,} bytes)')

if __name__=='__main__':
    main()
