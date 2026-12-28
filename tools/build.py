"""Generates index.html. Page texts live in projects.toml, translations in lang/, the layout here. Run: python tools/build.py"""
import os as _os
_os.chdir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..'))  # paths below are relative to the repo root
import json, os, re, tomllib
import demos
from html import escape as e

GH = 'https://github.com/Specht1000/'
LINKEDIN = 'https://www.linkedin.com/in/guilherme-martins-specht-01277a233/'

with open('projects.toml', 'rb') as f:
    DATA = tomllib.load(f)

ABOUT = DATA['about']
SITE = 'https://specht1000.github.io/'
# Scrimba explainers (no ?claim= token in public links: it would let a visitor claim the draft)
VIDEOS = {'sm4': {'pt': 'guide0frlv88cm', 'fr': 'guide0ehs84uok'},
          'ecg2': {'pt': 'guide0bpt9cukl', 'fr': 'guide0v0vn0msk'},
          'gc': {'en': 'guide0017odqpq', 'pt': 'guide0dr3esdo1', 'fr': 'guide0v836jr8l'}}
# Homemade animated videos, local files, take priority over the Scrimba embeds above
LOCAL_VIDEOS = {'ecg2': {'pt': 'videos/ECG_V2_Explainer_PT.mp4', 'en': 'videos/ECG_V2_Explainer_EN.mp4', 'fr': 'videos/ECG_V2_Explainer_FR.mp4'}, 'gc': {'pt': 'videos/GameCompanion_Explainer_PT.mp4', 'en': 'videos/GameCompanion_Explainer_EN.mp4', 'fr': 'videos/GameCompanion_Explainer_FR.mp4'}, 'dogs': {'pt': 'videos/Desktop_Animal_Explainer_PT.mp4', 'en': 'videos/Desktop_Animal_Explainer_EN.mp4', 'fr': 'videos/Desktop_Animal_Explainer_FR.mp4'}, 'droid': {'pt': 'videos/SpeakDroid_Explainer_PT.mp4', 'en': 'videos/SpeakDroid_Explainer_EN.mp4', 'fr': 'videos/SpeakDroid_Explainer_FR.mp4'}, 'pallet': {'pt': 'videos/Palletizer_Explainer_PT.mp4', 'en': 'videos/Palletizer_Explainer_EN.mp4', 'fr': 'videos/Palletizer_Explainer_FR.mp4'}, 'icobs': {'pt': 'videos/GameIcobs_Explainer_PT.mp4', 'en': 'videos/GameIcobs_Explainer_EN.mp4', 'fr': 'videos/GameIcobs_Explainer_FR.mp4'}, 'memory': {'pt': 'videos/Memory_Manager_Explainer_PT.mp4', 'en': 'videos/Memory_Manager_Explainer_EN.mp4', 'fr': 'videos/Memory_Manager_Explainer_FR.mp4'}, 'crossword': {'pt': 'videos/Crossword_AI_Explainer_PT.mp4', 'en': 'videos/Crossword_AI_Explainer_EN.mp4', 'fr': 'videos/Crossword_AI_Explainer_FR.mp4'}, 'lst': {'pt': 'videos/LST_Scheduler_Explainer_PT.mp4', 'en': 'videos/LST_Scheduler_Explainer_EN.mp4', 'fr': 'videos/LST_Scheduler_Explainer_FR.mp4'}, 'bets': {'pt': 'videos/Betting_System_Explainer_PT.mp4', 'en': 'videos/Betting_System_Explainer_EN.mp4', 'fr': 'videos/Betting_System_Explainer_FR.mp4'}, 'ring': {'pt': 'videos/Token_Ring_Explainer_PT.mp4', 'en': 'videos/Token_Ring_Explainer_EN.mp4', 'fr': 'videos/Token_Ring_Explainer_FR.mp4'}, 'socryo': {'pt': 'videos/SOCRYO_Explainer_PT.mp4', 'en': 'videos/SOCRYO_Explainer_EN.mp4', 'fr': 'videos/SOCRYO_Explainer_FR.mp4'}, 'igate': {'pt': 'videos/iGate_S_Explainer_PT.mp4', 'en': 'videos/iGate_S_Explainer_EN.mp4', 'fr': 'videos/iGate_S_Explainer_FR.mp4'}, 'sm4': {'pt': 'videos/SM4_Explainer_PT.mp4', 'en': 'videos/SM4_Explainer_EN.mp4', 'fr': 'videos/SM4_Explainer_FR.mp4'}}
CUR = ['en']
LOCALE = {'en': 'en_US', 'pt': 'pt_BR', 'fr': 'fr_FR'}
PAGES = {'pt': ('index.html', 'PT', 'Português'), 'en': ('en.html', 'EN', 'English'), 'fr': ('fr.html', 'FR', 'Français')}
TR, MISSING = {}, []  # translation of the page being built


def t(text):
    if TR and text not in TR:
        MISSING.append(text)
    return TR.get(text, text)


def url(lang):
    return SITE + ('' if lang == 'pt' else PAGES[lang][0])


def projects():
    items = [dict({'repo': None, 'wip': False}, **p) for p in DATA['project']]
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
    wip = f'<span class="wip">{e(t("In development"))}</span>' if p['wip'] else ''
    return (f'<li class="{cls}" data-tags="{e("|".join(p["stack"]))}"><button type="button" data-open="{p["key"]}">'
            f'<img src="img/cover-{p["key"]}.webp" alt="{alt}" width="1600" height="1000">{wip}'
            f'<span class="name">{e(t(p["title"]))}</span><span class="short">{e(t(p["short"]))}</span>'
            f'<span class="stack">{e(stack(p["stack"][:4]))}</span><span class="more">{e(t("See more"))}</span></button></li>')


def movie(key):
    d = demos.demo(key, t)
    return f'<figure class="play-box">{d}<figcaption>{e(t("Interactive: try it yourself"))}</figcaption></figure>' if d else ''


def dialog(p):
    shots = ''.join(f'<figure><a href="img/{n}.webp" target="_blank"><img src="img/{n}.webp" alt="{e(t(a))}" loading="lazy"></a>'
                    f'<figcaption>{e(t(a))}</figcaption></figure>' for n, a in p['images'])
    repo = (f'<a class="btn" href="{p["repo"] if "://" in p["repo"] else GH + p["repo"]}" target="_blank" rel="noopener">{e(t("View the code on GitHub"))}</a>' if p['repo'] else '')
    local = LOCAL_VIDEOS.get(p['key'], {}).get(CUR[0]) or next(iter(LOCAL_VIDEOS.get(p['key'], {}).values()), None)
    vid = VIDEOS.get(p['key'], {}).get(CUR[0])
    if local:
        video = f'<a class="btn" href="{local}" target="_blank" rel="noopener">{e(t("Watch the video explainer"))}</a>'
        player = f'<div class="vid"><video controls preload="metadata" src="{local}"></video></div>'
    elif vid:
        video = f'<a class="btn" href="https://scrimba.com/explain/{vid}" target="_blank" rel="noopener">{e(t("Watch the video explainer"))}</a>'
        player = (f'<div class="vid"><iframe loading="lazy" src="https://scrimba.com/explain/{vid}" title="{e(t("Watch the video explainer"))}" '
                  f'allow="autoplay; fullscreen" allowfullscreen></iframe></div>')
    else:
        video = player = ''
    link = (f'<div class="doclinks">{video}{repo}{"".join(doc_link(*d) for d in p.get("docs", []))}</div>'
            + ('' if p['repo'] else f'<p class="note">{e(t("The repository is private."))}</p>'))
    return (f'<dialog id="{p["key"]}" aria-labelledby="t-{p["key"]}"><form method="dialog"><button class="close">{e(t("Close"))}</button></form>'
            f'<h2 id="t-{p["key"]}">{e(t(p["title"]))}</h2><p>{e(t(p["desc"]))}</p>{techs(p["stack"])}{player}{movie(p["key"])}'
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


import hashlib
ROOM_V = hashlib.md5(open('bancada/index.html', 'rb').read()).hexdigest()[:8]  # muda a URL do quarto quando ele muda (evita cache antigo)


def certs():
    return ''.join(f'<li><img src="img/cert-{c["logo"]}.webp" alt="" width="52" height="52" loading="lazy"><div><small>{e(t(c["kind"]))}</small><h3>{e(c["title"])}</h3><p>{e(c["issuer"])}</p>'
                   + (f'<p class="when">{e(t(c["when"]))}</p>' if c.get('when') else '') + '</div></li>' for c in DATA['cert'])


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


def pixel_scenes():
    return [{'f': p['file'], 's': TR.get(p['series'], p['series']), 'w': TR.get(p['who'], p['who']), **({'k': 1} if p.get('still') else {})} for p in DATA['pixel']]


def pixel_banner():
    sc = pixel_scenes()
    first = sc[0]
    series = ''.join(f'<button type="button" data-s="{e(n)}">{e(n)}</button>' for n in dict.fromkeys(x['s'] for x in sc))
    return f'''<figure class="pix wrap" aria-label="{e(t("Pixel art scenes"))}">
<p class="series" role="group" aria-label="{e(t("Filter by series"))}"><button type="button" class="on" data-s="">{e(t("All"))}</button>{series}</p>
<div class="frame"><video muted playsinline preload="auto" poster="pixel/{first['f']}.webp" src="pixel/{first['f']}.mp4"></video><img class="still" alt="" hidden></div>
<figcaption><p class="ref"><b>{e(first['s'])}</b><span>{e(first['w'])}</span><small>Fan art</small></p>
<div class="ctl"><button type="button" class="step" data-d="-1" aria-label="{e(t("Previous scene"))}">&#8592;</button><span class="cnt">1 / {len(sc)}</span><button type="button" class="step" data-d="1" aria-label="{e(t("Next scene"))}">&#8594;</button><a class="dl" href="pixel/{first['f']}.mp4" download aria-label="{e(t("Download this pixel art"))}" title="{e(t("Download this pixel art"))}"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg></a><button type="button" class="dlall" aria-label="{e(t("Download all pixel arts"))}" title="{e(t("Download all pixel arts"))}"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v9M8 8l4 4 4-4M4 15h16M4 19h16"/></svg></button><button type="button" class="pp" aria-label="{e(t("Pause"))}" data-play="{e(t("Play"))}" data-pause="{e(t("Pause"))}">&#10074;&#10074;</button></div></figcaption>
</figure>
<script>
const S={json.dumps(sc, ensure_ascii=False)},pix=document.querySelector('.pix'),vid=pix.querySelector('video'),ref=pix.querySelector('.ref'),pp=pix.querySelector('.pp'),pre=document.createElement('video');
let cur=0,flt='',auto=!matchMedia('(prefers-reduced-motion:reduce)').matches;
const slug=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^A-Za-z0-9]+/g,'-').replace(/^-|-$/g,''),ext=x=>x.k?'webp':'mp4',nm=i=>slug(S[i].s)+'_'+slug(S[i].w)+'.'+ext(S[i]),dl=pix.querySelector('.dl'),cnt=pix.querySelector('.cnt'),setDl=()=>{{dl.href='pixel/'+S[cur].f+'.'+ext(S[cur]);dl.download=nm(cur);}};
const CRCT=(()=>{{const t=[];for(let n=0;n<256;n++){{let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0;}}return t;}})(),crc=u=>{{let c=-1;for(let i=0;i<u.length;i++)c=CRCT[(c^u[i])&255]^(c>>>8);return(c^-1)>>>0;}};
async function zipAll(btn){{if(btn.disabled)return;btn.disabled=true;btn.classList.add('busy');try{{const enc=new TextEncoder(),parts=[],cd=[];let off=0;for(let i=0;i<S.length;i++){{const u=new Uint8Array(await (await fetch('pixel/'+S[i].f+'.'+ext(S[i]))).arrayBuffer()),n=enc.encode(String(i+1).padStart(2,'0')+'_'+nm(i)),c=crc(u),h=new DataView(new ArrayBuffer(30));h.setUint32(0,0x04034b50,true);h.setUint16(4,20,true);h.setUint16(6,0x800,true);h.setUint32(14,c,true);h.setUint32(18,u.length,true);h.setUint32(22,u.length,true);h.setUint16(26,n.length,true);parts.push(h,n,u);const r=new DataView(new ArrayBuffer(46));r.setUint32(0,0x02014b50,true);r.setUint16(4,20,true);r.setUint16(6,20,true);r.setUint16(8,0x800,true);r.setUint32(16,c,true);r.setUint32(20,u.length,true);r.setUint32(24,u.length,true);r.setUint16(28,n.length,true);r.setUint32(42,off,true);cd.push(r,n);off+=30+n.length+u.length;}}const size=cd.reduce((s,x)=>s+(x.byteLength),0),e=new DataView(new ArrayBuffer(22));e.setUint32(0,0x06054b50,true);e.setUint16(8,S.length,true);e.setUint16(10,S.length,true);e.setUint32(12,size,true);e.setUint32(16,off,true);const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([...parts,...cd,e],{{type:'application/zip'}}));a.download='Specht_PixelArt.zip';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);}}catch(x){{console.error(x);}}btn.disabled=false;btn.classList.remove('busy');}}
const sync=()=>{{pp.textContent=auto?'\u275A\u275A':'\u25B6';pp.setAttribute('aria-label',pp.dataset[auto?'pause':'play']);pp.classList.toggle('hold',!auto);}},vis=()=>S.map((_,i)=>i).filter(i=>!flt||S[i].s===flt),nxt=d=>{{const v=vis();return v[(v.indexOf(cur)+d+v.length)%v.length];}};
const still=pix.querySelector('.still');let tm,pt;const tick=()=>{{pp.classList.remove('run');void pp.offsetWidth;pp.classList.add('run');}};
const show=i=>{{cur=i;const x=S[cur];clearTimeout(tm);pp.classList.remove('run');still.removeAttribute('src');still.src='pixel/'+x.f+'.webp';still.hidden=false;if(x.k){{vid.pause();vid.hidden=true;tick();tm=setTimeout(()=>auto&&show(nxt(1)),4800);}}else{{vid.hidden=false;vid.src='pixel/'+x.f+'.mp4';vid.load();if(auto)vid.play().catch(()=>{{}});}}ref.innerHTML='<b></b><span></span><small>Fan art</small>';ref.firstChild.textContent=x.s;ref.children[1].textContent=x.w;setDl();cnt.textContent=(vis().indexOf(cur)+1)+' / '+vis().length;const n=S[nxt(1)];clearTimeout(pt);if(!n.k)pt=setTimeout(()=>{{pre.src='pixel/'+n.f+'.mp4';}},120);}};
vid.oncanplay=()=>{{if(auto&&vid.paused&&!vid.hidden)vid.play().catch(()=>{{}});}};vid.onplaying=()=>{{if(!S[cur].k&&vid.currentSrc.endsWith('/'+S[cur].f+'.mp4')){{still.hidden=true;tick();}}}};setInterval(()=>{{if(!auto||vid.hidden||S[cur].k)return;if(vid.paused&&vid.readyState>=2)vid.play().catch(()=>{{}});else if(!still.hidden&&!vid.paused&&vid.currentTime>.1&&vid.currentSrc.endsWith('/'+S[cur].f+'.mp4')){{still.hidden=true;tick();}}}},400);vid.onended=()=>auto?show(nxt(1)):0;
pix.onclick=e=>{{const b=e.target.closest('button');if(!b)return;if(b.dataset.d)show(nxt(+b.dataset.d));else if(b.dataset.s!=null){{flt=b.dataset.s;pix.querySelectorAll('.series button').forEach(x=>x.classList.toggle('on',x===b));show(vis()[0]);}}else if(b.classList.contains('dlall'))zipAll(b);else if(b===pp){{auto=!auto;sync();if(S[cur].k)auto?show(cur):clearTimeout(tm);else auto?vid.play():vid.pause();}}}};
pre.preload='auto';pre.muted=true;pre.src='pixel/'+S[1].f+'.mp4';sync();setDl();if(auto)vid.play().catch(()=>{{}});
</script>'''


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
<link rel="icon" href="icon.svg" type="image/svg+xml">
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
<nav class="wrap" aria-label="{e(t("Main"))}"><a href="#work">{e(t("Projects"))}</a><a href="#about">{e(t("About"))}</a><a href="#path">{e(t("Experience"))}</a><a href="#certs">{e(t("Certifications"))}</a><a href="#contact">{e(t("Contact"))}</a><span class="langs" role="group" aria-label="{e(t("Language"))}">{switch}</span></nav>
<div class="wrap hero">
<div class="who"><img src="img/me.webp" alt="{e(t("Photo of Guilherme"))}" width="400" height="400"><p>{e(t(ABOUT['role']))}<br><span>{e(t(ABOUT['location']))}</span></p></div>
<h1>Guilherme Martins Specht</h1>
<p class="lede">{e(t(ABOUT['intro']))}</p>
<p class="actions"><a class="btn solid" href="#work">{e(t("See projects"))}</a><a class="btn" href="mailto:gmspecht27@gmail.com">{e(t("Email me"))}</a><a class="btn" href="docs/CV_Guilherme_Martins_Specht.pdf" target="_blank" rel="noopener">{e(t("Download CV (EN)"))}</a><a class="btn" href="{GH[:-1]}" target="_blank" rel="noopener">GitHub</a><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></p>
</div>
<div class="bench wrap"><button type="button" class="room-btn" data-open="room">{e(t("Enter Specht's Room"))}</button></div>
<dialog id="room" class="room" aria-label="{e(t("Specht's interactive workbench"))}"><form method="dialog"><button class="close">{e(t("Close"))}</button></form><iframe data-src="bancada/?v={ROOM_V}" title="{e(t("Specht's interactive workbench"))}" allow="autoplay; encrypted-media; fullscreen; picture-in-picture" referrerpolicy="strict-origin-when-cross-origin"></iframe></dialog>
{pixel_banner()}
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

<section id="certs"><h2>{e(t("Courses and certifications"))}</h2>
<ul class="certs">{certs()}</ul>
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
let pushed = false;
const openKey = k => {{ const o = document.querySelector('[data-open="' + k.replace(/[^\\w-]/g, '') + '"]'); if (o) o.click(); return !!o; }};
for (const b of document.querySelectorAll('[data-open]')) b.onclick = () => {{ const d = document.getElementById(b.dataset.open); if (!d.open) d.showModal(); if (location.hash !== '#' + d.id) {{ history.pushState(null, '', '#' + d.id); pushed = true; }} }};
for (const d of document.querySelectorAll('dialog')) d.addEventListener('close', () => {{ if (location.hash !== '#' + d.id) return; if (pushed) {{ pushed = false; history.back(); }} else history.replaceState(null, '', location.href.split('#')[0]); }});
addEventListener('popstate', () => {{ const k = decodeURIComponent(location.hash.slice(1)), o = document.querySelector('dialog[open]'); if (o && o.id !== k) o.close(); if (k && !(o && o.id === k)) openKey(k); }});
openKey(decodeURIComponent(location.hash.slice(1)));
for (const a of document.querySelectorAll('.langs a')) a.addEventListener('click', () => {{ a.href = a.href.split('#')[0] + location.hash; }});
{{ const r = document.getElementById('room'), f = r.querySelector('iframe'); document.querySelector('[data-open=room]').addEventListener('click', () => {{ f.src = f.dataset.src; }}); r.addEventListener('close', () => {{ f.removeAttribute('src'); }}); }}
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
    CUR[0] = lang
    if lang != 'en':
        with open(f'lang/{lang}.toml', 'rb') as f:
            TR.update(tomllib.load(f))
    page = render(lang)
    missing = [s for s in re.findall(r'src="(img/[^"]+)"', page) if not os.path.exists(s)]
    missing += [h for h in re.findall(r'href="(docs/[^"]+)"', page) if not os.path.exists(h)]
    missing += [s for s in re.findall(r'src="(videos/[^"]+)"', page) if not os.path.exists(s)]
    assert not missing, missing
    assert GH + 'GameCompanion' not in page and 'tel:' not in page
    for text in dict.fromkeys(MISSING):
        print(f'{lang}: sem traducao: {text!r}'.encode('ascii', 'backslashreplace').decode())
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    print(out, 'ok,', len(keys), 'projects')
