"""Generates index.html. Page texts live in projects.toml, translations in lang/, the layout here. Run: python build.py"""
import os, re, tomllib
import demos
from html import escape as e

GH = 'https://github.com/Specht1000/'
LINKEDIN = 'https://www.linkedin.com/in/guilherme-martins-specht-01277a233/'

with open('projects.toml', 'rb') as f:
    DATA = tomllib.load(f)

ABOUT = DATA['about']
SITE = 'https://specht1000.github.io/'
LOCALE = {'en': 'en_US', 'pt': 'pt_BR', 'fr': 'fr_FR'}
PAGES = {'en': ('index.html', 'EN', 'English'), 'pt': ('pt.html', 'PT', 'Português'), 'fr': ('fr.html', 'FR', 'Français')}
TR, MISSING = {}, []  # translation of the page being built


def t(text):
    if TR and text not in TR:
        MISSING.append(text)
    return TR.get(text, text)


def url(lang):
    return SITE + ('' if lang == 'en' else PAGES[lang][0])


def projects():
    items = [dict({'repo': None}, **p) for p in DATA['project']]
    first = DATA['featured']
    return sorted(items, key=lambda p: first.index(p['key']) if p['key'] in first else len(first))


def stack(names):
    return ', '.join(TR.get(x, x) for x in names)  # mostly product names: no warning


def techs(names):
    items = []
    for n in names:
        icon = DATA['icons'].get(n)
        label = e(TR.get(n, n))
        src = None if not icon else icon if '.' in icon else icon + '.svg'
        items.append(f'<li><img src="img/{src}" alt="" width="28" height="28">{label}</li>' if src else f'<li class="text">{label}</li>')
    return '<ul class="techs">' + ''.join(items) + '</ul>'


def doc_link(label, target):
    href = target if '://' in target else target
    return f'<a class="btn" href="{href}" target="_blank" rel="noopener">{e(t(label))}</a>'


def _filters():
    from collections import Counter
    c = Counter(n for p in projects() for n in p['stack'])
    return [n for n, k in c.most_common() if k >= 2]


FILTERS = _filters()


def tile(p):
    cls = 'tile lead' if p['key'] == 'gc' else 'tile half' if p['key'] in DATA['featured'] else 'tile'
    alt = e(t('Mockup of the case design with the start screen')) if p['key'] == 'gc' else ''
    return (f'<li class="{cls}" data-tags="{e("|".join(p["stack"]))}"><button type="button" data-open="{p["key"]}">'
            f'<img src="img/cover-{p["key"]}.webp" alt="{alt}" width="1600" height="1000">'
            f'<span class="name">{e(t(p["title"]))}</span><span class="short">{e(t(p["short"]))}</span>'
            f'<span class="stack">{e(stack(p["stack"][:4]))}</span></button></li>')


def movie(key):
    d = demos.demo(key, t)
    if key in demos.INTERACTIVE:
        return f'<figure class="play-box">{d}<figcaption>{e(t("Interactive: try it yourself"))}</figcaption></figure>'
    ctl = (f'<div class="ctl" data-play="{e(t("Play"))}" data-pause="{e(t("Pause"))}"><button type="button" class="pp" aria-label="{e(t("Pause"))}">❚❚</button>'
           f'<input type="range" min="0" max="1000" value="0" aria-label="{e(t("Drag to move through the animation"))}">'
           f'<button type="button" class="rs" aria-label="{e(t("Restart"))}" title="{e(t("Restart"))}">↺</button></div>')
    return f'<figure class="movie">{d}{ctl}<figcaption>{e(t("Animation of how it works, not a recording"))}</figcaption></figure>' if d else ''


def dialog(p):
    shots = ''.join(f'<figure><a href="img/{n}.webp" target="_blank"><img src="img/{n}.webp" alt="{e(t(a))}" loading="lazy"></a>'
                    f'<figcaption>{e(t(a))}</figcaption></figure>' for n, a in p['images'])
    repo = (f'<a class="btn" href="{p["repo"] if "://" in p["repo"] else GH + p["repo"]}" target="_blank" rel="noopener">{e(t("View the code on GitHub"))}</a>' if p['repo'] else '')
    link = (f'<div class="doclinks">{repo}{"".join(doc_link(*d) for d in p.get("docs", []))}</div>'
            + ('' if p['repo'] else f'<p class="note">{e(t("The repository is private."))}</p>'))
    return (f'<dialog id="{p["key"]}" aria-labelledby="t-{p["key"]}"><form method="dialog"><button class="close">{e(t("Close"))}</button></form>'
            f'<h2 id="t-{p["key"]}">{e(t(p["title"]))}</h2><p>{e(t(p["desc"]))}</p>{techs(p["stack"])}{movie(p["key"])}'
            f'{link}' + (f'<div class="gallery">{shots}</div>' if shots else '') + f'<p class="note">{e(t(p["note"]))}</p></dialog>')


def entry(title, when, bullets, logo=None, start=None):
    lis = ''.join(f'<li>{e(t(b))}</li>' for b in bullets)
    return f'<div class="row"><p class="when">{e(t(when))}</p><div><h3>{logo_img(logo)}{e(t(title))}</h3><ul>{lis}</ul></div></div>'


def logo_img(logo):
    return f'<img class="logo" src="img/{logo}.webp" alt="" width="48" height="48">' if logo else ''


def study(school, when, degree, logo=None, start=None):
    return f'<div class="row"><p class="when">{e(t(when))}</p><div><h3>{logo_img(logo)}{e(t(school))}</h3><p>{e(t(degree))}</p></div></div>'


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
    groups = [(t(g), c) for g, c in groups]
    groups.append((t('Spoken languages'), [chip(t(name), flag, t(level)) for flag, name, level in ABOUT['languages']]))
    return '<dl class="skills">' + ''.join(f'<div><dt>{e(g)}</dt><dd><ul>{"".join(c)}</ul></dd></div>' for g, c in groups) + '</dl>'


def trace():
    with open('assets/demo_record.txt') as f:
        v = [int(x) for x in f.read().split(',')]
    lo, hi = min(v), max(v)
    return ' '.join(f'{i * 1000 / (len(v) - 1):.1f},{140 - (x - lo) * 130 / (hi - lo):.1f}' for i, x in enumerate(v))


def render(lang):
    switch = ''.join(f'<a href="{href}" lang="{k}" hreflang="{k}" title="{name}"' + (' aria-current="page"' if k == lang else '') + f'>{short}</a>'
                     for k, (href, short, name) in PAGES.items())
    alternates = ''.join(f'<link rel="alternate" hreflang="{k}" href="{url(k)}">' for k in PAGES)
    return f'''<!DOCTYPE html>
<html lang="{'pt-BR' if lang == 'pt' else lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#060912">
<meta name="color-scheme" content="dark">
<title>{e(t("Guilherme Martins Specht, embedded software and firmware engineer"))}</title>
<meta name="description" content="{e(t("Portfolio of Guilherme Martins Specht: embedded systems, firmware, hardware and AI projects."))}">
{alternates}<link rel="canonical" href="{url(lang)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url(lang)}">
<meta property="og:site_name" content="Guilherme Martins Specht">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:title" content="{e(t("Guilherme Martins Specht, embedded software and firmware engineer"))}">
<meta property="og:description" content="{e(t("Portfolio of Guilherme Martins Specht: embedded systems, firmware, hardware and AI projects."))}">
<meta property="og:image" content="{SITE}img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(t("Guilherme Martins Specht, embedded software and firmware engineer"))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top">
<nav class="wrap" aria-label="{e(t("Main"))}"><a href="#work">{e(t("Projects"))}</a><a href="#about">{e(t("About"))}</a><a href="#path">{e(t("Experience"))}</a><a href="#contact">{e(t("Contact"))}</a><span class="langs" role="group" aria-label="{e(t("Language"))}">{switch}</span></nav>
<div class="wrap hero">
<div class="who"><img src="img/me.webp" alt="{e(t("Photo of Guilherme"))}" width="400" height="400"><p>{e(t(ABOUT['role']))}<br><span>{e(t(ABOUT['location']))}</span></p></div>
<h1>Guilherme Martins Specht</h1>
<p class="lede">{e(t(ABOUT['intro']))}</p>
<p class="actions"><a class="btn solid" href="#work">{e(t("See projects"))}</a><a class="btn" href="mailto:gmspecht27@gmail.com">{e(t("Email me"))}</a><a class="btn" href="docs/CV_Guilherme_Martins_Specht.pdf" target="_blank" rel="noopener">{e(t("Download CV (EN)"))}</a><a class="btn" href="{GH[:-1]}" target="_blank" rel="noopener">GitHub</a><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></p>
</div>
<figure class="scope">
<svg viewBox="0 0 1000 150" preserveAspectRatio="none" role="img" aria-label="{e(t("Electrocardiogram trace"))}"><polyline points="{trace()}" pathLength="1"/></svg>
<figcaption class="wrap">{e(t("MIT-BIH record 233, the signal built into my ECG monitor firmware"))}</figcaption>
</figure>
</header>
<main class="wrap">
<section id="work"><h2>{e(t("Projects"))}</h2>
<p class="chips" role="group" aria-label="{e(t("Filter by technology"))}"><button type="button" class="on" data-f="">{e(t("All"))}</button>{''.join(f'<button type="button" data-f="{e(n)}">{e(n)}</button>' for n in FILTERS)}</p>
<ul class="work">{''.join(tile(p) for p in projects())}</ul>
<script>document.querySelectorAll('.chips button').forEach(b => b.onclick = () => {{ document.querySelectorAll('.chips button').forEach(x => x.classList.toggle('on', x === b)); document.querySelectorAll('.work > li').forEach(li => {{ li.hidden = !!b.dataset.f && !li.dataset.tags.split('|').includes(b.dataset.f); }}); }});</script>
</section>

<section id="about"><h2>{e(t("About"))}</h2>
<div class="about"><div class="prose">
{''.join(f'<p>{e(t(x))}</p>' + chr(10) for x in ABOUT['paragraphs'])}</div>
{skills()}</div>
</section>

<section id="path"><h2>{e(t("Experience and education"))}</h2>
<div class="timeline">
{timeline()}
</div>
</section>

<section id="contact"><h2>{e(t("Contact"))}</h2>
<p class="mail"><a href="mailto:gmspecht27@gmail.com">gmspecht27@gmail.com</a></p>
<p class="links"><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a><a href="{GH[:-1]}" target="_blank" rel="noopener">GitHub</a><a href="http://lattes.cnpq.br/1030543682921334" target="_blank" rel="noopener">{e(t("Lattes CV"))}</a><a href="https://instagram.com/gmspecht" target="_blank" rel="noopener">Instagram</a></p>
</section>
</main>
<footer><div class="wrap">Guilherme Martins Specht, 2026<span id="visits" hidden> &nbsp; <b></b> {e(t("visits"))}</span></div></footer>
<script>
// Free counter (abacus), no sign-up. Counts once per browser session; a failure just leaves the number hidden.
const v=document.getElementById('visits');
fetch('https://abacus.jasoncameron.dev/'+(sessionStorage.seen?'get':'hit')+'/specht1000-github-io/visits').then(r=>r.json()).then(d=>{{sessionStorage.seen=1;v.querySelector('b').textContent=d.value.toLocaleString();v.hidden=false}}).catch(()=>{{}});
</script>
{''.join(dialog(p) for p in projects())}
<script>
{demos.JS}
const movies = [...document.querySelectorAll('.movie')].map(f => ({{ g: f.querySelector('svg'), pp: f.querySelector('.pp'), r: f.querySelector('input'), rs: f.querySelector('.rs'), c: f.querySelector('.ctl'), paused: false }}));
for (const m of movies) {{
  const dur = +m.g.dataset.dur;
  const set = p => {{ m.paused = p; m.pp.textContent = p ? '▶' : '❚❚'; m.pp.setAttribute('aria-label', m.c.dataset[p ? 'play' : 'pause']); }};
  m.pp.onclick = () => {{ const p = !m.paused; p ? m.g.pauseAnimations() : m.g.unpauseAnimations(); set(p); }};
  m.r.oninput = () => {{ m.g.pauseAnimations(); m.g.setCurrentTime(m.r.value / 1000 * dur * .999); set(true); }};
  m.g.reset = m.rs.onclick = () => {{ m.g.setCurrentTime(+m.g.dataset.skip || 0); m.g.unpauseAnimations(); set(false); }};
}}
(function tick() {{ for (const m of movies) if (!m.paused && m.g.getBoundingClientRect().width) m.r.value = m.g.getCurrentTime() % +m.g.dataset.dur / +m.g.dataset.dur * 1000; requestAnimationFrame(tick); }})();
let pushed = false;
const openKey = k => {{ const o = document.querySelector('[data-open="' + k.replace(/[^\\w-]/g, '') + '"]'); if (o) o.click(); return !!o; }};
for (const b of document.querySelectorAll('[data-open]')) b.onclick = () => {{ const d = document.getElementById(b.dataset.open); if (!d.open) d.showModal(); if (location.hash !== '#' + d.id) {{ history.pushState(null, '', '#' + d.id); pushed = true; }} for (const g of d.querySelectorAll('svg.demo')) g.reset(); }};
for (const d of document.querySelectorAll('dialog')) d.addEventListener('close', () => {{ if (location.hash !== '#' + d.id) return; if (pushed) {{ pushed = false; history.back(); }} else history.replaceState(null, '', location.href.split('#')[0]); }});
addEventListener('popstate', () => {{ const k = decodeURIComponent(location.hash.slice(1)), o = document.querySelector('dialog[open]'); if (o && o.id !== k) o.close(); if (k && !(o && o.id === k)) openKey(k); }});
openKey(decodeURIComponent(location.hash.slice(1)));
for (const a of document.querySelectorAll('.langs a')) a.addEventListener('click', () => {{ a.href = a.href.split('#')[0] + location.hash; }});
for (const d of document.querySelectorAll('dialog')) d.onclick = e => {{ const r = d.getBoundingClientRect(); if (e.target === d && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) d.close(); }};
</script>
</body>
</html>
'''


# self-check: every image exists, the private project has no link, no phone number
keys = [p['key'] for p in DATA['project']]
assert len(keys) == len(set(keys)), 'two projects with the same key'
for p in DATA['project']:  # a private project may only show its user guide
    assert p.get('repo') or all(label == 'User guide' for label, _ in p.get('docs', [])), p['key']
for lang, (out, _, _) in PAGES.items():
    TR.clear()
    MISSING.clear()
    if lang != 'en':
        with open(f'lang/{lang}.toml', 'rb') as f:
            TR.update(tomllib.load(f))
    page = render(lang)
    missing = [s for s in re.findall(r'src="(img/[^"]+)"', page) if not os.path.exists(s)]
    missing += [h for h in re.findall(r'href="(docs/[^"]+)"', page) if not os.path.exists(h)]
    assert not missing, missing
    assert GH + 'GameCompanion' not in page and 'tel:' not in page
    for text in dict.fromkeys(MISSING):
        print(f'{lang}: sem traducao: {text!r}'.encode('ascii', 'backslashreplace').decode())
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    print(out, 'ok,', len(keys), 'projects')
