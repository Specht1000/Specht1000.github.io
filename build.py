"""Generates index.html. Page texts live in projects.toml, the layout here. Run: python build.py"""
import os, tomllib
from html import escape as e

GH = 'https://github.com/Specht1000/'
LINKEDIN = 'https://www.linkedin.com/in/guilherme-martins-specht-01277a233/'

with open('projects.toml', 'rb') as f:
    DATA = tomllib.load(f)

ABOUT = DATA['about']


def projects():
    items = [dict({'repo': None}, **p) for p in DATA['project']]
    first = DATA['featured']
    return sorted(items, key=lambda p: first.index(p['key']) if p['key'] in first else len(first))


def tile(p):
    cls = 'tile lead' if p['key'] == 'gc' else 'tile half' if p['key'] in DATA['featured'] else 'tile'
    alt = 'Mockup of the case design with the start screen' if p['key'] == 'gc' else ''
    return (f'<li class="{cls}"><button type="button" data-open="{p["key"]}">'
            f'<img src="img/cover-{p["key"]}.webp" alt="{alt}" width="1600" height="1000">'
            f'<span class="name">{e(p["title"])}</span><span class="short">{e(p["short"])}</span>'
            f'<span class="stack">{e(", ".join(p["stack"][:4]))}</span></button></li>')


def dialog(p):
    shots = ''.join(f'<figure><a href="img/{n}.webp" target="_blank"><img src="img/{n}.webp" alt="{e(a)}" loading="lazy"></a>'
                    f'<figcaption>{e(a)}</figcaption></figure>' for n, a in p['images'])
    link = (f'<a class="btn" href="{p["repo"] if "://" in p["repo"] else GH + p["repo"]}" target="_blank" rel="noopener">View the code on GitHub</a>' if p['repo']
            else '<p class="note">The repository is private.</p>')
    return (f'<dialog id="{p["key"]}" aria-labelledby="t-{p["key"]}"><form method="dialog"><button class="close">Close</button></form>'
            f'<h2 id="t-{p["key"]}">{e(p["title"])}</h2><p>{e(p["desc"])}</p><p class="stack">{e(", ".join(p["stack"]))}</p>'
            f'{link}' + (f'<div class="gallery">{shots}</div>' if shots else '') + f'<p class="note">{e(p["note"])}</p></dialog>')


def entry(title, when, bullets, logo=None, start=None):
    lis = ''.join(f'<li>{e(b)}</li>' for b in bullets)
    return f'<div class="row"><p class="when">{e(when)}</p><div><h3>{logo_img(logo)}{e(title)}</h3><ul>{lis}</ul></div></div>'


def logo_img(logo):
    return f'<img class="logo" src="img/{logo}.webp" alt="" width="48" height="48">' if logo else ''


def study(school, when, degree, logo=None, start=None):
    return f'<div class="row"><p class="when">{e(when)}</p><div><h3>{logo_img(logo)}{e(school)}</h3><p>{e(degree)}</p></div></div>'


def timeline():
    """Work and studies together, newest first."""
    items = sorted(DATA['experience'] + DATA['education'], key=lambda x: x['start'], reverse=True)
    return '\n'.join(study(**x) if 'school' in x else entry(**x) for x in items)


def chip(name, icon, note=''):
    if not icon:
        return f'<li class="text">{e(name)}</li>'
    extra = f'<small>{e(note)}</small>' if note else ''
    src = icon if '.' in icon else icon + '.svg'
    return f'<li><img src="img/{src}" alt="" width="52" height="52"><span>{e(name)}</span>{extra}</li>'


def skills():
    groups = [(group, [chip(n, DATA['icons'].get(n)) for n in names]) for group, names in DATA['skills'].items()]
    groups.append(('Spoken languages', [chip(name, flag, level) for flag, name, level in ABOUT['languages']]))
    return '<dl class="skills">' + ''.join(f'<div><dt>{e(g)}</dt><dd><ul>{"".join(c)}</ul></dd></div>' for g, c in groups) + '</dl>'


def trace():
    with open('assets/demo_record.txt') as f:
        v = [int(x) for x in f.read().split(',')]
    lo, hi = min(v), max(v)
    return ' '.join(f'{i * 1000 / (len(v) - 1):.1f},{140 - (x - lo) * 130 / (hi - lo):.1f}' for i, x in enumerate(v))


page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#060912">
<meta name="color-scheme" content="dark">
<title>Guilherme Martins Specht, embedded software and firmware engineer</title>
<meta name="description" content="Portfolio of Guilherme Martins Specht: embedded systems, firmware, hardware and AI projects.">
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top">
<nav class="wrap" aria-label="Main"><a href="#work">Projects</a><a href="#about">About</a><a href="#path">Experience</a><a href="#contact">Contact</a></nav>
<div class="wrap hero">
<div class="who"><img src="img/me.webp" alt="Photo of Guilherme" width="400" height="400"><p>{e(ABOUT['role'])}<br><span>{e(ABOUT['location'])}</span></p></div>
<h1>Guilherme Martins Specht</h1>
<p class="lede">{e(ABOUT['intro'])}</p>
<p class="actions"><a class="btn solid" href="#work">See projects</a><a class="btn" href="mailto:gmspecht27@gmail.com">Email me</a><a class="btn" href="{GH[:-1]}" target="_blank" rel="noopener">GitHub</a><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></p>
</div>
<figure class="scope">
<svg viewBox="0 0 1000 150" preserveAspectRatio="none" role="img" aria-label="Electrocardiogram trace"><polyline points="{trace()}" pathLength="1"/></svg>
<figcaption class="wrap">MIT-BIH record 233, the signal built into my ECG monitor firmware</figcaption>
</figure>
</header>
<main class="wrap">
<section id="work"><h2>Projects</h2>
<ul class="work">{''.join(tile(p) for p in projects())}</ul>
</section>

<section id="about"><h2>About</h2>
<div class="about"><div class="prose">
{''.join(f'<p>{e(x)}</p>' + chr(10) for x in ABOUT['paragraphs'])}</div>
{skills()}</div>
</section>

<section id="path"><h2>Experience and education</h2>
<div class="timeline">
{timeline()}
</div>
</section>

<section id="contact"><h2>Contact</h2>
<p class="mail"><a href="mailto:gmspecht27@gmail.com">gmspecht27@gmail.com</a></p>
<p class="links"><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a><a href="{GH[:-1]}" target="_blank" rel="noopener">GitHub</a><a href="http://lattes.cnpq.br/1030543682921334" target="_blank" rel="noopener">Lattes CV</a><a href="https://instagram.com/gmspecht" target="_blank" rel="noopener">Instagram</a></p>
</section>
</main>
<footer><div class="wrap">Guilherme Martins Specht, 2026</div></footer>
{''.join(dialog(p) for p in projects())}
<script>
for (const b of document.querySelectorAll('[data-open]')) b.onclick = () => document.getElementById(b.dataset.open).showModal();
for (const d of document.querySelectorAll('dialog')) d.onclick = e => {{ const r = d.getBoundingClientRect(); if (e.target === d && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) d.close(); }};
</script>
</body>
</html>
'''

# self-check: every image exists, the private project has no link, no phone number
import re
missing = [s for s in re.findall(r'src="(img/[^"]+)"', page) if not os.path.exists(s)]
assert not missing, missing
assert GH + 'GameCompanion' not in page and 'tel:' not in page
keys = [p['key'] for p in DATA['project']]
assert len(keys) == len(set(keys)), 'two projects with the same key'
open('index.html', 'w', encoding='utf-8').write(page)
print('index.html ok,', len(keys), 'projects')
