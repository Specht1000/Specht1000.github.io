"""Generates index.html. Card texts live in projects.toml, the rest of the page here. Run: python build.py"""
import os, tomllib
from html import escape as e

GH = 'https://github.com/Specht1000/'
LINKEDIN = 'https://www.linkedin.com/in/guilherme-martins-specht-01277a233/'

with open('projects.toml', 'rb') as f:
    DATA = tomllib.load(f)

SKILLS = {
 'Programming': ['C','C++','Python','C#','MATLAB','CUDA','VHDL'],
 'Embedded systems': ['STM32','ESP32','FreeRTOS','TouchGFX','Qt'],
 'Protocols': ['UART','SPI','I2C','CAN','Modbus RTU/TCP','MQTT'],
 'Hardware & digital design': ['FPGA','Vivado','KiCad','Cadence Virtuoso'],
 'Tools': ['Linux','Git','GitHub','Docker'],
}

EXPERIENCE = [
 ('Firmware Engineer Intern, Rivinnov', 'Jun to Aug 2026, Montpellier, France', [
  'Embedded C/C++ firmware for biomedical and robotics applications.',
  'STM32 control firmware for the SOCRYO biomedical system: sensors, actuators, pumps, valves and power monitoring.',
  'TouchGFX screens for configuration, monitoring, alarms and treatment control.',
  'Hardware bring-up, debugging, testing and prototype integration.']),
 ('Firmware Engineer Intern, iGoal Tecnologia', 'Sep 2024 to Apr 2025, Porto Alegre, Brazil', [
  'Production C/C++ firmware for ESP32 industrial IoT gateways with FreeRTOS.',
  'Modbus RTU/TCP communication with industrial sensors and controllers.',
  'MQTT telemetry, remote monitoring, configuration and command handling.',
  'Reusable Modbus acquisition modules and hardware validation.']),
 ('Researcher, Academic League of Artificial Intelligence (LIA)', 'Nov 2026 to present, Araranguá, Brazil', [
  'Research and collaborative activities in artificial intelligence and machine learning.']),
 ('Research final project, SM4 fault injection', 'With STMicroelectronics', [
  'Fault injection attacks against embedded SM4 implementations and evaluation of countermeasures.']),
]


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


def entry(title, when, bullets):
    lis = ''.join(f'<li>{e(b)}</li>' for b in bullets)
    return f'<div class="row"><p class="when">{e(when)}</p><div><h3>{e(title)}</h3><ul>{lis}</ul></div></div>'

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
<div class="who"><img src="img/me.webp" alt="Photo of Guilherme" width="400" height="400"><p>Embedded Software &amp; Firmware Engineer<br><span>Montpellier, France</span></p></div>
<h1>Guilherme Martins Specht</h1>
<p class="lede">I write firmware and design the hardware around it: STM32, ESP32, FreeRTOS and embedded AI. Looking for a 4 to 6 month final-year internship from March 2027.</p>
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
<p>I am in my final year of Microelectronics and Automation at Polytech Montpellier, on a double degree with Computer Engineering at PUCRS in Brazil. Most of my work is C and C++ on STM32 and ESP32: FreeRTOS, industrial communication, bringing up boards and finding why they do not work.</p>
<p>Next, I want to grow in embedded systems, artificial intelligence, digital hardware design and research. My interests also reach automotive, biomedical engineering and cryptography.</p>
<!-- Hobbies inferred from the projects: confirm or edit. -->
<p>Away from work: video games and trophy hunting, dogs, Star Wars, and building gadgets of my own.</p>
</div>
<dl class="skills">{''.join(f'<div><dt>{e(k)}</dt><dd>{e(", ".join(v))}</dd></div>' for k, v in SKILLS.items())}<div><dt>Spoken languages</dt><dd>Portuguese (native), English (C1, TOEIC), French (B1, DELF)</dd></div></dl></div>
</section>

<section id="path"><h2>Experience and education</h2>
<div class="timeline">
{''.join(entry(*x) for x in EXPERIENCE)}
<div class="row"><p class="when">2025 to 2027, Montpellier</p><div><h3>Polytech Montpellier, University of Montpellier</h3><p>Master's and double degree in Microelectronics and Automation.</p></div></div>
<div class="row"><p class="when">2020 to 2025, Porto Alegre</p><div><h3>PUCRS</h3><p>B.Sc. in Computer Engineering.</p></div></div>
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
