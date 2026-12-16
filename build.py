"""Generates index.html. Edit the text here, then run: python build.py"""
import os
from html import escape as e

GH = 'https://github.com/Specht1000/'
LINKEDIN = 'https://www.linkedin.com/in/guilherme-martins-specht-01277a233/'

# (title, repo or None if private, images, tags, description, image note)
PROJECTS = [
 ('ECG Intelligent Arrhythmia Monitor V2', 'ECG-Intelligent-Arrhythmia-Monitor-V2',
  [('ecg2-1','Device screen showing normal rhythm'),('ecg2-2','Device screen showing a ventricular run'),('ecg2-3','PCB render'),('ecg2-4','Confusion matrix on unseen patients')],
  ['C','STM32F072','Embedded AI','Pan-Tompkins','KiCad','Python'],
  'Pocket-size ECG monitor on an STM32: live trace, heart rate, on-device neural network for beat classification and alarms. On 22 MIT-BIH patients never used in training: 99.1% QRS detection sensitivity and 91.3% ventricular beat sensitivity (64.6% precision). Supraventricular detection is still weak (15%). Research prototype, not a medical device.',
  'Screens rendered by the firmware UI code from MIT-BIH recordings. PCB rev B is a design render, not yet built.'),
 ('ECG Intelligent Arrhythmia Monitor V1', 'ECG-Intelligent-Arrhythmia-Monitor',
  [('ecg1-board','Prototype: ESP32-S3, AD8232, ADS1115 and OLED'),('ecg1-bench','Live monitoring with CNN classification on the PC'),('ecg1-schematic','KiCad schematic'),('ecg1-terminal','Medical terminal running in demo mode'),('ecg1-1','Raw ECG signal acquired with AD8232 and ADS1115'),('ecg1-2','Example of a ventricular beat'),('ecg1-3','System architecture')],
  ['C++','ESP32-S3','FreeRTOS','AD8232','ADS1115','KiCad','Python','TensorFlow'],
  'First version: low-cost ECG acquisition with an ESP32-S3, an AD8232 front end, a 16-bit ADC and an OLED, with R-peak detection and BPM estimation, plus a Python monitor that classifies heartbeats with a 1D CNN trained on the MIT-BIH database.',
  'Photos, schematic and figures from the prototype. Not a medical device.'),
 ('SM4 Fault Injection (final-year project)', 'PFE-SM4-Fault-Injection',
  [('sm4-1','Terminal output recovering the SM4 master key')],
  ['Python','C','SM4','Differential Fault Analysis','ChipWhisperer','STM32F303'],
  'Final-year project at Polytech Montpellier in collaboration with STMicroelectronics. A software differential fault analysis recovers the SM4 master key from faulty ciphertexts, followed by physical fault-injection campaigns on an STM32F303 target.',
  'Captured by running the software DFA simulator (not the hardware campaign).'),
 ('Game Companion', None,
  [('gc-1','Trophy overview screen'),('gc-2','Statistics screen'),('gc-3','Platinum suggestions screen'),('gc-4','White theme')],
  ['C++17','Qt 6.8 / QML','Raspberry Pi 5','Python','KiCad'],
  'Handheld PlayStation, Xbox and Steam companion with an ultrawide touchscreen: trophy alerts, full trophy library, statistics, suggestions for the next platinum and Spotify control. Xbox and Steam support is not yet tested against real accounts.',
  'Demo mode screenshots; all values are simulated.'),
 ('Desktop Animal', 'Desktop_Animal',
  [('dog-1','Dog breeds available in the app'),('dog-2','Pet picker window')],
  ['C#','Windows Forms','Avalonia / .NET 8','GitHub Actions'],
  'Little dogs that live on your desktop (Windows, macOS, Linux): they walk, chase the mouse, sleep and stretch. Breed-dependent behaviour, custom colours and hats, six languages.',
  'Images from the repository documentation.'),
 ('SpeakDroid', 'SpeakDroid',
  [],
  ['C','ESP32-S3-Korvo-2','ESP-IDF','ESP-SR','FreeRTOS','WS2812B'],
  'Offline voice assistant themed as a Star Wars Battle Droid. After the wake word it recognises a fixed set of commands locally and answers with sound clips and an LED ring, with no cloud service.',
  'Runs only on the ESP32-S3-Korvo-2 board, so there is no screenshot.'),
 ('Palletizer System', 'Palettiseur-System',
  [('pal-setup','Factory I/O simulation driven by the STM32 board'),('pal-flow','Communication flow between tasks, queues and semaphores'),('pal-2','CPU usage per task (Tracealyzer)'),('pal-stack','Unused stack per task'),('pal-ram-before','RAM use before tuning: 96%'),('pal-ram-after','RAM use with tracing off: 57%'),('pal-1','Current at 48 MHz: 14.6 mA'),('pal-4ma','Current at 8 MHz: 4.1 mA')],
  ['C','STM32F072','FreeRTOS','UART / DMA','Factory I/O','Tracealyzer'],
  'Real-time control of a palletizing line simulated in Factory I/O: conveyors, pusher, lift, gate and clamp coordinated by FreeRTOS tasks on an STM32F072 with 16 kB of RAM. Tasks subscribe to sensor events through a queue and block on semaphores, and UART output uses DMA. Tuning task stacks and heap with Tracealyzer took RAM use from 96% to 84% with tracing on (57% with it off), and lowering the clock from 48 to 8 MHz cut current from 14.6 to 4.1 mA. Built with Andrew Santos Machado.',
  'Photos, traces and measurements from the project.'),
 ('GameIcobs: Pac-Man on RISC-V', 'https://github.com/raffael-daltoe/GameIcobs',
  [('icobs-hw','Hardware hierarchy: the VGA peripheral on the AHB-Lite bus'),('icobs-map','Original map'),('icobs-quarter','The quarter of the map kept in ROM'),('icobs-rom','Reading the ROM from four corners to rebuild the map'),('icobs-flow','Game loop'),('icobs-fpga','FPGA resource use: all 50 block RAMs')],
  ['C','VHDL','RISC-V','FPGA','AHB-Lite','VGA','Basys3'],
  'Pac-Man with four ghosts running on ICOBS, a RISC-V microcontroller on a Basys3 FPGA board (Artix-7). The game is written in C, and a VHDL peripheral on the AHB-Lite bus draws the sprites over VGA from position registers. Board buttons move the player, switches change the background colour and difficulty, and the score shows on the 7-segment display. To fit the block RAM, only a quarter of the map is stored and the ghosts share one sprite. Course project in digital circuit architecture at Polytech Montpellier. Built with Raffael Daltoé.',
  'Figures from the project report.'),
 ('Memory Manager', 'Gerenciamento-de-Memoria-PSB',
  [('mem-1','Memory layout table after three allocations')],
  ['C','Pointers','Linked lists','First / Best / Worst Fit'],
  'Memory-pool allocator comparing First Fit, Best Fit and Worst Fit, with block release, statistics and a textual memory map. Team of three (with Eduardo Camana and Isabella Cunha).',
  'Captured by running the program.'),
 ('Crossword AI', 'Crossword-AI',
  [('cw-1','Solver log with the filled grid')],
  ['Python','Trie','Backtracking','Heuristics'],
  'Fills crossword grids using a Trie for wildcard word search, placement heuristics and recursive backtracking to satisfy crossing constraints. Built with Bianca Zuchinali.',
  'Captured by running the solver (grid 4); the word list is not included in the repository.'),
 ('Least Slack Time First Scheduler', 'Least-Slack-Time-first',
  [('lst-1','Task set input and resulting schedule')],
  ['C++','Real-time systems','Scheduling'],
  'Simulator of the LST algorithm for periodic tasks, producing the CPU timeline and the number of preemptions and context switches.',
  'Captured by running it; output matches the five reference results in the repository.'),
 ('Betting System', 'Sistema-de-Apostas',
  [('bet-1','Web form to register a bet')],
  ['Python','Flask','JavaScript','SQL Server'],
  'Lottery-style web application: register bets, draw numbers, settle winners and split the prize. Built for the DELL IT Academy selection.',
  'Captured by running the web app without the database.'),
 ('Token Ring Network', 'TF_Redes',
  [('ring-1','Logs of two nodes exchanging a message with acknowledgement')],
  ['Python','UDP sockets','Threads','CRC32'],
  'Token ring over UDP with unicast and broadcast messages, CRC32 error checking, ACK/NAK replies and lost-token recovery.',
  'Captured by running three nodes on one machine.'),
]

EXTRA = [('ecg2', 'Pocket ECG monitor with a neural network running on an STM32.'),
 ('ecg1', 'My first ECG prototype: ESP32-S3 acquisition and a CNN on the PC.'),
 ('sm4', 'Recovering an SM4 key through injected faults, with STMicroelectronics.'),
 ('gc', 'A touchscreen companion for trophies, music and time, on a Raspberry Pi 5.'),
 ('dogs', 'Dogs that walk, sleep and chase the mouse on your desktop.'),
 ('droid', 'An offline voice assistant with a Battle Droid personality.'),
 ('pallet', 'FreeRTOS control of a palletizing line in Factory I/O.'),
 ('icobs', 'Pac-Man in C and VHDL on a RISC-V FPGA system, shown over VGA.'),
 ('memory', 'A memory allocator comparing three fit strategies.'),
 ('crossword', 'A solver that fills crossword grids by backtracking.'),
 ('lst', 'A Least Slack Time real-time scheduler simulator.'),
 ('bets', 'A lottery web app built for the DELL IT Academy.'),
 ('ring', 'A token ring network over UDP.')]

GC_DESC = ('A small device with an ultrawide 8.8 inch touchscreen that sits beside you while you play. It announces new '
    'PlayStation trophies about a minute after PSN receives them, keeps the full trophy library and statistics, suggests '
    'the next platinum and controls Spotify. A clock mode adds weather, calendar, alarms, timer and pixel art. Setup is '
    'done on the device or from a phone by QR code, over HTTPS with a pairing code. Updates arrive over the air with rollback.')
GC_NOTE = ('The app runs on a Raspberry Pi 5 with real PlayStation and Spotify accounts. Xbox and Steam support has not been tried '
    'with real accounts yet. The ESP32-S3 controller firmware, three PCBs and the 3D printed case are designed but not yet '
    'built or tested. The screens use demo data.')
GC_SHOTS = [('gc-start', 'Choosing a platform'), ('gc-overview', 'Trophy totals'), ('gc-notice', 'A platinum arrives'),
    ('gc-stats', 'Statistics'), ('gc-platinums', 'What to play next'), ('gc-social', 'Friends and store sales'),
    ('gc-clock', 'Clock mode with weather'), ('gc-calendar', 'Calendar'), ('gc-alarm', 'Alarms'), ('gc-art', 'Pixel art gallery'),
    ('gc-white', 'White theme'), ('gc-wifi', 'Wi-Fi setup on the device'), ('gc-setup', 'Setup page on a phone or PC'),
    ('gc-core-board', 'Core board (KiCad render)'), ('gc-left-grip', 'Left grip board'), ('gc-right-grip', 'Right grip board')]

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


FEATURED = ['gc', 'ecg2', 'sm4']


def projects():
    items = []
    for (title, repo, images, stack, desc, note), (key, short) in zip(PROJECTS, EXTRA):
        if key == 'gc':
            images, desc, note = GC_SHOTS, GC_DESC, GC_NOTE
            stack = ['C++17', 'Qt 6 / QML', 'Python', 'Raspberry Pi 5', 'ESP32-S3', 'KiCad', 'OpenSCAD']
        items.append(dict(key=key, title=title, repo=repo, images=images, stack=stack, desc=desc, note=note, short=short))
    return sorted(items, key=lambda p: FEATURED.index(p['key']) if p['key'] in FEATURED else len(FEATURED))


def tile(p):
    cls = 'tile lead' if p['key'] == 'gc' else 'tile half' if p['key'] in FEATURED else 'tile'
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
assert len(PROJECTS) == len(EXTRA)
open('index.html', 'w', encoding='utf-8').write(page)
print('index.html ok,', len(PROJECTS), 'projects')
