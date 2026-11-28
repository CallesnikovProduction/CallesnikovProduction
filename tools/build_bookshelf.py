#!/usr/bin/env python3
"""Build portable, self-contained SVG book cards. Python 3.9+, standard library only."""
from pathlib import Path
from html import escape
import argparse
import base64
import os
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets' / 'books'
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif"
BOOKS = [
    dict(slug='java-core', title='Java Core', category='01 / LANGUAGE FOUNDATIONS', accent='#F2A36B', dark='#382018', label='JAVA', description=('Types, object-oriented programming, collections, generics', 'and JVM fundamentals.'), tags=('Java', 'JVM', 'OOP')),
    dict(slug='java-concurrency', title='Java Concurrency in Practice', category='02 / CONCURRENT SYSTEMS', accent='#8CB8F4', dark='#142B46', label='CONCURRENCY', description=('Thread safety, synchronization, memory visibility', 'and concurrent execution.'), tags=('JMM', 'Threads', 'Locks')),
    dict(slug='kotlin-in-action', title='Kotlin in Action', category='03 / MODERN JVM ENGINEERING', accent='#C49AFA', dark='#2B174B', label='KOTLIN', description=('Idiomatic Kotlin, language design', 'and modern JVM programming.'), tags=('Kotlin', 'JVM', 'Coroutines')),
    dict(slug='kotlin-multiplatform', title='Kotlin Multiplatform', category='04 / CROSS-PLATFORM SYSTEMS', accent='#83D6C6', dark='#123A37', label='MULTIPLATFORM', description=('Shared code, source sets, platform APIs', 'and cross-platform architecture.'), tags=('KMP', 'Shared Code', 'Expect / Actual')),
    dict(slug='rust', title='The Rust Programming Language', category='05 / SYSTEMS PROGRAMMING', accent='#ED926C', dark='#3B2018', label='RUST', description=('Ownership, borrowing, lifetimes', 'and memory-safe systems programming.'), tags=('Rust', 'Ownership', 'Memory Safety')),
]
EXTENSIONS = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}


def find_cover(folder, slug):
    matches = sorted(p for p in folder.iterdir() if p.is_file() and p.stem.lower() == slug and p.suffix.lower() in EXTENSIONS)
    if len(matches) > 1:
        raise ValueError(f'{slug}: multiple covers ({", ".join(p.name for p in matches)}); keep one')
    return matches[0] if matches else None


def image_data(path):
    raw = path.read_bytes()
    mime = EXTENSIONS[path.suffix.lower()]
    valid = (mime == 'image/png' and raw.startswith(b'\x89PNG\r\n\x1a\n') or
             mime == 'image/jpeg' and raw.startswith(b'\xff\xd8\xff') or
             mime == 'image/webp' and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP')
    if not valid:
        raise ValueError(f'{path}: invalid image signature for {mime}')
    if len(raw) > 2_000_000:
        print(f'[WARNING] {path.name}: large cover; consider resizing to 512 × 512 and compressing')
    return f'data:{mime};base64,' + base64.b64encode(raw).decode('ascii')


def txt(x, y, value, size, fill='#F5F5F7', extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(value)}</text>'


def placeholder(book):
    c = book['accent']
    slug = book['slug']
    if slug == 'java-core':
        shape = f'<g fill="none" stroke="{c}" stroke-width="2.5" stroke-linecap="round"><path d="M35 48H79L74 79Q55 90 40 79Z M79 53Q98 52 91 67Q87 73 77 72M28 87Q57 97 89 87M55 42C35 28 80 29 58 13M65 43C53 32 87 30 73 18"/></g>'
    elif slug == 'java-concurrency':
        shape = ''.join(f'<path d="M12 {23+j*13} C45 {23+j*13} 66 {75-j*13} 108 {75-j*13}" fill="none" stroke="{c}" stroke-opacity=".75" stroke-width="1.8"/><circle cx="12" cy="{23+j*13}" r="3" fill="{c}"/>' for j in range(5))
    elif slug == 'kotlin-in-action':
        shape = '<path d="M28 20H93L57 57L93 93H28Z" fill="#C49AFA"/><path d="M28 20H93L28 84Z" fill="#ED9A83"/><path d="M28 84L57 57L93 93H28Z" fill="#9271EF"/>'
    elif slug == 'kotlin-multiplatform':
        shape = f'<g stroke="{c}" fill="none" stroke-width="1.5"><path d="M60 18L98 40V82L60 104L22 82V40Z M22 40L60 62L98 40M60 62V104M60 18V62"/><circle cx="60" cy="62" r="14" fill="{book["dark"]}"/></g><circle cx="60" cy="62" r="6" fill="{c}"/>'
    else:
        shape = f'<g transform="translate(60 57)" fill="none" stroke="{c}"><circle r="32" stroke-width="6" stroke-dasharray="12 5"/><circle r="25" stroke-width="2"/><circle r="17" opacity=".4"/></g>{txt(60,72,"R",40,c,"text-anchor=\"middle\" font-family=\"Georgia, serif\" font-weight=\"bold\"")}'
    return f'<g transform="translate(22 22) scale(1.55)"><rect width="120" height="120" fill="url(#cover-bg)"/>{shape}{txt(60,112,book["label"],7,c,"text-anchor=\"middle\" letter-spacing=\"1.5\"")}</g>'


def render(book, cover=None):
    c = book['accent']
    art = (f'<image x="22" y="22" width="186" height="186" preserveAspectRatio="xMidYMid slice" xlink:href="{image_data(cover)}"/>' if cover else placeholder(book))
    tags = []
    x = 242
    for tag in book['tags']:
        w = 26 + len(tag) * 10
        tags.append(f'<rect x="{x}" y="169" width="{w}" height="31" rx="7" fill="#252528" stroke="#303034"/>' + txt(x+w/2,190,tag,16,'#BCBCC3','text-anchor="middle"'))
        x += w + 9
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="230" viewBox="0 0 1200 230" role="img" aria-labelledby="title desc" font-family="{FONT}">
<title id="title">{escape(book['title'])}</title>
<desc id="desc">{escape(' '.join(book['description']) + ' Topics: ' + ', '.join(book['tags']))}</desc>
<defs>
  <linearGradient id="card" x2=".7" y2="1"><stop stop-color="#1C1C1F"/><stop offset="1" stop-color="#151517"/></linearGradient>
  <radialGradient id="cover-bg" cx="65%" cy="30%" r="90%"><stop stop-color="{book['dark']}"/><stop offset="1" stop-color="#09090C"/></radialGradient>
  <clipPath id="cover"><rect x="22" y="22" width="186" height="186" rx="14"/></clipPath>
</defs>
<rect x="1" y="1" width="1198" height="228" rx="24" fill="url(#card)" stroke="#343439" stroke-width="2"/>
<g clip-path="url(#cover)"><rect x="22" y="22" width="186" height="186" fill="#101013"/>{art}</g>
<rect x="22" y="22" width="186" height="186" rx="14" fill="none" stroke="#FFFFFF" stroke-opacity=".13"/>
<circle cx="247" cy="42" r="4.5" fill="{c}"/>
{txt(260,47,book['category'],15,'#A5A5AD','letter-spacing="2"')}
{txt(242,88,book['title'],37,extra='font-weight="500" letter-spacing="-1.3"')}
{txt(242,121,book['description'][0],23,'#B3B3BA')}
{txt(242,149,book['description'][1],23,'#B3B3BA')}
{''.join(tags)}
</svg>\n'''


def write_if_changed(target, contents):
    raw = contents.encode('utf-8')
    if target.exists() and target.read_bytes() == raw:
        return False
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(raw)
    try:
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cover-dir', '--preview-dir', type=Path, default=ASSETS/'covers', help='source image directory')
    parser.add_argument('--book', choices=[b['slug'] for b in BOOKS], help='rebuild only one book')
    parser.add_argument('--strict', action='store_true', help='require all selected covers before writing any cards')
    parser.add_argument('--reset-missing', action='store_true', help='replace existing cards with placeholders if their covers are missing')
    args = parser.parse_args()
    folder = args.cover_dir.resolve()
    if not folder.is_dir():
        parser.error(f'cover directory does not exist: {folder}')
    chosen = [b for b in BOOKS if not args.book or b['slug'] == args.book]
    pending = []
    try:
        for b in chosen:
            slug = b['slug']
            cover = find_cover(folder, slug)
            target = ASSETS/f'{slug}.svg'
            if cover is None and args.strict:
                raise ValueError(f'{slug}: missing cover ({slug}.png / .jpg / .jpeg / .webp)')
            if cover is None and target.exists() and not args.reset_missing:
                pending.append((target, None, None))
            else:
                pending.append((target, cover, render(b, cover)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    ASSETS.mkdir(parents=True, exist_ok=True)
    print(f'Cover directory: {folder}\nSVG output: {ASSETS}')
    for target, cover, svg in pending:
        if svg is None:
            print(f'[KEPT] {target.name}: no cover found; existing SVG preserved')
            continue
        status = 'UPDATED' if write_if_changed(target, svg) else 'UNCHANGED'
        print(f'[{status}] {target.name}: ' + (f'embedded {cover.name}' if cover else 'built-in illustration'))
    print(f'Done: {len(pending)} card(s) processed.')


if __name__ == '__main__':
    main()
