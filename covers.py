"""Draws the project covers into img/cover-*.webp. Needs Pillow and Microsoft Edge.

python covers.py
"""
import base64, csv, math, os, re, subprocess, tempfile
from PIL import Image

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
W, H = 1600, 1000
NIGHT, GOLD, SILK, INK = '#0a0f1f', '#ffb224', '#e8eefc', '#060912'
CYAN, PINK = '#22d3ee', '#ff4d8d'


def b64(path, mime='image/png'):
    with open(path, 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()


FONT = b64('fonts/archivo.woff2', 'font/woff2')


def text(x, y, s, size, fill=SILK, weight=600, anchor='start', stretch=100):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" style="font-stretch:{stretch}%">{s}</text>')


def rect(x, y, w, h, fill, r=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'


def image(href, x, y, w, h, extra=''):
    return f'<image href="{href}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>'


def trace(values, x, y, w, h, color, width=5):
    lo, hi = min(values), max(values)
    pts = ' '.join(f'{x + i * w / (len(values) - 1):.1f},{y + h - (v - lo) * h / (hi - lo):.1f}'
                   for i, v in enumerate(values))
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"/>'


def game_companion():
    # Front of the case, to scale (mm): body 416 x 110, visible screen 219.88 x 55.72.
    s = 3.55
    bx, by = (W - 416 * s) / 2, (H - 110 * s) / 2
    p = lambda x, y: (bx + x * s, by + y * s)
    out = [rect(0, 0, W, H, NIGHT), circle(800, 500, 520, CYAN, 'opacity=".13" style="filter:blur(130px)"')]
    out.append(rect(bx + 6, by + 26, 416 * s, 110 * s, '#000', 46, 'opacity=".35" filter="url(#blur)"'))
    out.append(rect(bx, by, 416 * s, 110 * s, '#23262b', 46, 'stroke="#22d3ee" stroke-width="3"'))
    sx, sy = p((416 - 219.88) / 2, (110 - 55.72) / 2)
    out.append(rect(sx - 26, sy - 30, 219.88 * s + 52, 55.72 * s + 60, '#07090c', 14))
    out.append(image(b64('assets/gc-start.png'), sx, sy, 219.88 * s, 55.72 * s, 'preserveAspectRatio="none"'))
    dx, dy = p(40, 33)
    out.append(rect(dx - 46, dy - 16, 92, 32, '#0b0c0e', 6) + rect(dx - 16, dy - 46, 32, 92, '#0b0c0e', 6))
    fx, fy = p(376, 33)
    for ox, oy in ((0, -42), (42, 0), (0, 42), (-42, 0)):
        out.append(circle(fx + ox, fy + oy, 21, '#0b0c0e', 'stroke="#555b64" stroke-width="3"'))
    for px in (58, 358):
        x, y = p(px, 80)
        out.append(circle(x, y, 52, '#0b0c0e') + circle(x, y - 3, 34, '#2f343b', 'stroke="#555b64" stroke-width="3"'))
    for px, py in ((78, 22), (338, 22), (338, 34)):
        out.append(circle(*p(px, py), 9, '#0b0c0e'))
    return ''.join(out)


def ecg2():
    head = open('assets/demo_record.txt').read().split(',')
    samples = [int(v) for v in head]
    return (rect(0, 0, W, H, '#000') + image(b64('assets/pcb.png'), 150, -40, 1300, 900)
            + rect(0, 700, W, 300, '#000', extra='opacity=".82"')
            + trace(samples, 0, 740, W, 220, CYAN, 6))


def ecg1():
    with open('assets/ecg_raw.csv') as f:
        samples = [int(r['adc']) for r in csv.DictReader(f)][520:1120]
    samples = [sum(samples[i:i + 6]) / 6 for i in range(len(samples) - 5)]  # light smoothing for legibility
    grid = ''.join(f'<path d="M{x} 0V{H}" stroke="#1d2c4f" stroke-width="{3 if x % 200 == 0 else 1}"/>' for x in range(0, W + 1, 40))
    grid += ''.join(f'<path d="M0 {y}H{W}" stroke="#1d2c4f" stroke-width="{3 if y % 200 == 0 else 1}"/>' for y in range(0, H + 1, 40))
    return rect(0, 0, W, H, NIGHT) + grid + trace(samples, 0, 220, W, 560, PINK, 5)


def sm4():
    # Four 32-bit state words (one per row) with one faulted byte, and the key the DFA recovers.
    out = [rect(0, 0, W, H, NIGHT)]
    for i in range(16):
        x, y, bad = 440 + (i % 4) * 184, 70 + (i // 4) * 172, i == 6
        out.append(rect(x, y, 168, 156, PINK if bad else '#262b45', 10))
        out.append(text(x + 84, y + 102, '⊕ε' if bad else '··', 68, SILK if bad else '#5a628c', 700, 'middle'))
    x, y = 440 + 2 * 184 + 140, 70 + 172 + 20  # bolt tip, on the faulted cell
    out.append(f'<path d="M1470 40 L{x + 180} {y - 40} L{x + 230} {y - 20} L{x} {y}" fill="none" stroke="#22d3ee" stroke-width="12" stroke-linejoin="round"/>')
    out.append(text(800, 850, '0123456789ABCDEF FEDCBA9876543210', 48, GOLD, 700, 'middle'))
    out.append(text(800, 920, 'master key recovered from faulty ciphertexts', 36, '#b9bfe0', 500, 'middle'))
    return ''.join(out)


def dogs():
    out = [rect(0, 0, W, H, '#161c44'), rect(0, 760, W, 180, '#123447'), rect(0, 920, W, 80, INK)]
    out += [rect(36 + i * 74, 940, 46, 40, c, 8) for i, c in enumerate(('#4aa3ff', '#e8b04a', '#6fce8a', '#d96b6b'))]
    # a window the dogs sit on
    out.append(rect(520, 210, 640, 400, '#0d1430', 14, 'stroke="#22d3ee" stroke-width="4"') + rect(520, 210, 640, 62, '#22305c', 14) + rect(520, 250, 640, 22, '#22305c'))
    out += [circle(1040 + i * 40, 241, 11, c) for i, c in enumerate(('#e8b04a', '#6fce8a', '#e4572e'))]
    for name, x, y, s in (('shihtzu', 90, 520, 430), ('pug', 1090, 540, 410), ('corgi', 620, 0, 250), ('husky', 640, 590, 340)):
        out.append(image(b64(f'assets/dog-{name}.png'), x, y, s, s, 'preserveAspectRatio="xMidYMax meet" style="image-rendering:pixelated"'))
    return ''.join(out)


def speakdroid():
    out = [rect(0, 0, W, H, NIGHT)]
    for i in range(70):
        x = 40 + i * 22
        if 450 < x < 1150:
            continue
        h = 30 + 280 * abs(math.sin(i * .55) * math.sin(i * .17 + 1))
        out.append(rect(x, 500 - h / 2, 10, h, CYAN, 5, 'opacity=".75"'))
    out.append(circle(800, 500, 340, '#101a36', 'stroke="#22d3ee" stroke-width="6"'))
    for i in range(24):
        a = i * math.tau / 24 - math.pi / 2
        x, y = 800 + 285 * math.cos(a), 500 + 285 * math.sin(a)
        lit = i < 17
        if lit:
            out.append(circle(x, y, 40, '#ff9d2e', 'opacity=".35" filter="url(#blur)"'))
        out.append(rect(x - 20, y - 20, 40, 40, SILK, 6) + circle(x, y, 12, '#ff9d2e' if lit else '#9a9a92'))
    out.append(text(800, 500, '“Hi ESP”', 76, SILK, 800, 'middle'))
    out.append(text(800, 570, 'roger roger', 40, GOLD, 500, 'middle'))
    return ''.join(out)


def palletizer():
    out = [rect(0, 0, W, H, NIGHT)]

    def box(x, y, z, w, d, h, c):
        iso = lambda a, b, e: (800 + (a - b) * .866, 520 + (a + b) * .5 - e)
        face = lambda pts, col: f'<polygon points="{" ".join(f"{p:.0f},{q:.0f}" for p, q in pts)}" fill="{col}" stroke="#060912" stroke-width="3" stroke-linejoin="round"/>'
        return (face([iso(x, y + d, z), iso(x + w, y + d, z), iso(x + w, y + d, z + h), iso(x, y + d, z + h)], c[1])
                + face([iso(x + w, y, z), iso(x + w, y + d, z), iso(x + w, y + d, z + h), iso(x + w, y, z + h)], c[2])
                + face([iso(x, y, z + h), iso(x + w, y, z + h), iso(x + w, y + d, z + h), iso(x, y + d, z + h)], c[0]))

    wood, card = ('#2c3d6b', '#22305a', '#19244a'), ('#ffc14d', '#e8901a', '#b96c0c')
    out.append(box(-250, -180, -50, 520, 380, 40, wood))
    for layer in range(2):  # two layers of six boxes, as in the project
        for j in range(2):
            for i in range(3):
                out.append(box(-240 + i * 168, -170 + j * 182, -10 + layer * 132, 162, 176, 130, card))
    return ''.join(out)


def icobs():
    out = [rect(0, 0, W, H, NIGHT)]
    for i in range(8):  # package pins
        d = 250 + i * 40
        out += [rect(d, 300, 16, 40, '#8fa0c2'), rect(d, 660, 16, 40, '#8fa0c2')]
    out += [rect(220, 340, 360, 320, '#1c2748', 18, f'stroke="{CYAN}" stroke-width="6"'),
            text(400, 490, 'RISC-V', 72, SILK, 800, 'middle'), text(400, 570, 'FPGA', 44, CYAN, 600, 'middle'),
            rect(580, 492, 300, 16, GOLD), text(730, 460, 'AHB-Lite', 40, GOLD, 600, 'middle'),
            rect(880, 250, 600, 460, INK, 20, 'stroke="#2c3a62" stroke-width="14"'),
            rect(1150, 716, 60, 60, '#2c3a62'), rect(1060, 776, 240, 20, '#2c3a62', 8),
            text(1180, 870, 'VGA 640 x 480', 40, '#8fa0c2', 500, 'middle')]
    for r in range(10):  # raster being scanned
        for c in range(14):
            if r < 6 or (r == 6 and c < 8):
                out.append(rect(908 + c * 39, 278 + r * 41, 33, 35, (CYAN, '#1c2748', PINK)[(r + c // 2) % 3], 4))
    return ''.join(out)


def memory():
    out = [rect(0, 0, W, H, NIGHT), text(120, 250, '1024-byte pool, First Fit', 56, SILK, 700)]
    x = 120
    for size, used in ((128, True), (256, True), (64, True), (576, False)):
        w = size / 1024 * 1360
        out.append(rect(x + 4, 360, w - 8, 300, CYAN if used else 'none', 8, '' if used else f'stroke="{PINK}" stroke-width="5" stroke-dasharray="18 14"'))
        out.append(text(x + w / 2, 535, str(size), 56 if size > 64 else 40, INK if used else PINK, 800, 'middle'))
        x += w
    out.append(text(120, 760, 'allocated', 44, CYAN, 500) + text(1480, 760, 'free', 44, PINK, 500, 'end'))
    return ''.join(out)


def crossword():
    rows = open('assets/grid4.txt').read().split()
    s = 64
    ox, oy = (W - s * len(rows[0])) / 2, (H - s * len(rows)) / 2
    out = [rect(0, 0, W, H, NIGHT)]
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != '.':
                hot = r == 4 and 0 < c < 12
                out.append(rect(ox + c * s + 3, oy + r * s + 3, s - 6, s - 6, CYAN if hot else '#1c2748', 6))
                out.append(text(ox + c * s + s / 2, oy + r * s + 45, ch, 38, INK if hot else SILK, 800, 'middle'))
    return ''.join(out)


def lst():
    run = 'AABBAABBBAABAABBABAB'  # schedule printed by ./lst < lst-000.in
    out = [rect(0, 0, W, H, NIGHT)]
    for row, (task, color) in enumerate((('A', CYAN), ('B', GOLD))):
        y = 270 + row * 260
        out.append(text(110, y + 120, task, 90, SILK, 800))
        out.append(rect(220, y + 184, 1280, 5, '#2c3a62'))
        for i, c in enumerate(run):
            if c == task:
                out.append(rect(220 + i * 64 + 2, y, 60, 180, color, 6))
    out += [text(220 + i * 64, 860, str(i), 34, '#8fa0c2', 500, 'middle') for i in range(0, 21, 5)]
    return ''.join(out)


def bets():
    drawn = {7, 13, 24, 38, 45}
    out = [rect(0, 0, W, H, NIGHT)]
    for n in range(1, 51):
        x, y = 170 + ((n - 1) % 10) * 140, 200 + ((n - 1) // 10) * 150
        hit = n in drawn
        out.append(circle(x, y, 58, PINK if hit else '#1c2748'))
        out.append(text(x, y + 17, str(n), 48, INK if hit else '#cfe0ff', 800, 'middle'))
    return ''.join(out)


def socryo():
    out = [rect(0, 0, W, H, NIGHT),
           '<defs>'
           '<linearGradient id="sTank" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#24345f"/><stop offset="1" stop-color="#101a36"/></linearGradient>'
           '<linearGradient id="sPipe" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a5aa8"/><stop offset=".5" stop-color="#4a6ec4"/><stop offset="1" stop-color="#3a5aa8"/></linearGradient>'
           f'<radialGradient id="sHot"><stop offset="0" stop-color="#ff6f9e"/><stop offset="1" stop-color="{PINK}"/></radialGradient>'
           '</defs>',
           circle(240, 220, 420, CYAN, 'opacity=".10" style="filter:blur(140px)"'),
           circle(1420, 820, 420, PINK, 'opacity=".09" style="filter:blur(150px)"')]
    # reservoirs
    out.append(rect(206, 266, 232, 492, '#000', 28, 'opacity=".3" style="filter:blur(18px)"'))
    out.append(rect(200, 258, 232, 492, 'url(#sTank)', 26, f'stroke="{CYAN}" stroke-width="3" stroke-opacity=".8"'))
    out.append(rect(1168, 258, 232, 492, 'url(#sTank)', 26, f'stroke="{PINK}" stroke-width="3" stroke-opacity=".8"'))
    out.append(text(316, 330, 'COLD', 26, CYAN, 700, 'middle', 110))
    out.append(text(1284, 330, 'HOT', 26, PINK, 700, 'middle', 110))
    for ty, tfill in ((420, '#4a6ec4'), (520, '#3a5aa8'), (620, '#2c3a62')):
        out.append(rect(224, ty, 184, 60, tfill, 10, 'opacity=".85"'))
        out.append(rect(1192, ty, 184, 60, '#8a2f4e' if tfill == '#4a6ec4' else ('#6e2742' if tfill == '#3a5aa8' else '#4e1e32'), 10, 'opacity=".85"'))
    # pipe + peltier array
    out.append(rect(432, 470, 736, 68, 'url(#sPipe)', 34, 'opacity=".95"'))
    out.append(rect(432, 470, 736, 24, '#ffffff', 12, 'opacity=".08"'))
    for i, (x, lit) in enumerate(((520, True), (690, True), (860, False), (1030, False))):
        if lit:
            out.append(circle(x, 428, 54, '#ff6f9e', 'opacity=".28" style="filter:blur(18px)"'))
        out.append(f'<line x1="{x}" y1="438" x2="{x}" y2="470" stroke="#4a5280" stroke-width="10"/>')
        out.append(circle(x, 428, 34, 'url(#sHot)' if lit else '#263257', f'stroke="{"#ffb6cf" if lit else "#3b4670"}" stroke-width="3"'))
        out.append(text(x, 392, f'Peltier {i + 1}', 25, SILK, 700, 'middle'))
        out.append(text(x, 585, f'{"42.1" if lit else "21.6"}°C', 32, GOLD if lit else '#8fa0c2', 800, 'middle'))
    # pump
    out.append(circle(800, 760, 56, '#101a36', f'stroke="{CYAN}" stroke-width="4"'))
    for a in range(3):
        px, py = 800 + 26 * math.cos(a * math.tau / 3 - math.pi / 2), 760 + 26 * math.sin(a * math.tau / 3 - math.pi / 2)
        out.append(circle(px, py, 11, CYAN, 'opacity=".85"'))
    out.append(text(800, 850, 'water circulation', 26, '#8fa0c2', 500, 'middle'))
    out.append(text(800, 940, 'STM32H735  ·  TouchGFX  ·  FreeRTOS', 38, '#d7dcf5', 650, 'middle'))
    return ''.join(out)


def igate():
    out = [rect(0, 0, W, H, NIGHT),
           '<defs>'
           '<linearGradient id="iNode" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#15253f"/><stop offset="1" stop-color="#0d1730"/></linearGradient>'
           '<radialGradient id="iBroker"><stop offset="0" stop-color="#1c3250"/><stop offset="1" stop-color="#101a36"/></radialGradient>'
           f'<marker id="iArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           f'<path d="M0 0 L10 5 L0 10 Z" fill="{GOLD}"/></marker>'
           f'<marker id="iArrowC" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           f'<path d="M0 0 L10 5 L0 10 Z" fill="{CYAN}"/></marker>'
           '</defs>',
           circle(1500, 150, 440, GOLD, 'opacity=".07" style="filter:blur(160px)"'),
           circle(120, 900, 420, CYAN, 'opacity=".08" style="filter:blur(150px)"')]
    for name, y, icon in (('RTU #1', 250, 'bars'), ('RTU #2', 500, 'bars'), ('TCP', 750, 'plug')):
        out.append(rect(146, y - 66, 310, 132, '#000', 18, 'opacity=".25" style="filter:blur(10px)"'))
        out.append(rect(140, y - 72, 310, 132, '#16213d', 18, f'stroke="{GOLD}" stroke-width="3" stroke-opacity=".9"'))
        if icon == 'bars':
            for i, h in enumerate((16, 26, 36, 46)):
                out.append(rect(176 + i * 22, y - 20 - h, 14, h, GOLD, 4, 'opacity=".9"'))
        else:
            out.append(rect(176, y - 16, 56, 34, GOLD, 6, 'opacity=".9"'))
            out.append(rect(188, y - 30, 10, 16, GOLD) + rect(210, y - 30, 10, 16, GOLD))
        out.append(text(330, y + 14, name, 38, SILK, 700, 'middle'))
        out.append(f'<path d="M450 {y} H636" stroke="{GOLD}" stroke-width="4" stroke-dasharray="2 14" stroke-linecap="round" marker-end="url(#iArrow)"/>')
    out.append(rect(628, 282, 344, 436, '#000', 26, 'opacity=".3" style="filter:blur(20px)"'))
    out.append(rect(620, 274, 344, 436, 'url(#iNode)', 24, f'stroke="{CYAN}" stroke-width="4"'))
    for gy in range(336, 650, 58):
        out.append(f'<line x1="620" y1="{gy}" x2="600" y2="{gy}" stroke="{CYAN}" stroke-width="4" opacity=".6"/>')
        out.append(f'<line x1="964" y1="{gy}" x2="984" y2="{gy}" stroke="{CYAN}" stroke-width="4" opacity=".6"/>')
    out.append(text(792, 470, 'ESP32', 66, SILK, 800, 'middle'))
    out.append(rect(680, 520, 224, 64, '#0a1226', 14, f'stroke="{CYAN}" stroke-width="2" stroke-opacity=".7"'))
    out.append(text(792, 562, 'Modbus → MQTT', 30, CYAN, 650, 'middle'))
    out.append(f'<path d="M984 470 H1150" stroke="{CYAN}" stroke-width="5" marker-end="url(#iArrowC)"/>')
    out.append(circle(1310, 470, 150, '#000', 'opacity=".25" style="filter:blur(18px)"'))
    out.append(circle(1310, 470, 150, 'url(#iBroker)', f'stroke="{CYAN}" stroke-width="4"'))
    out.append(f'<path d="M1270 420 l20 -24 l20 24 M1290 396 v50" stroke="{SILK}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>')
    out.append(text(1310, 500, 'MQTT', 46, SILK, 800, 'middle'))
    out.append(text(1310, 548, 'broker', 30, '#8fa0c2', 500, 'middle'))
    out.append(text(800, 940, 'ESP32  ·  FreeRTOS  ·  PlatformIO', 38, '#d7dcf5', 650, 'middle'))
    return ''.join(out)


def ring():
    out = [rect(0, 0, W, H, NIGHT), circle(800, 540, 310, 'none', 'stroke="#22d3ee" stroke-width="10"')]
    for name, a in (('Alice', -90), ('Bob', 30), ('Carol', 150)):
        x, y = 800 + 310 * math.cos(math.radians(a)), 540 + 310 * math.sin(math.radians(a))
        out.append(circle(x, y, 108, SILK) + text(x, y + 17, name, 50, INK, 800, 'middle'))
    x, y = 800 + 310 * math.cos(math.radians(-30)), 540 + 310 * math.sin(math.radians(-30))
    out.append(circle(x, y, 52, PINK) + text(x + 90, y + 12, 'token', 44, SILK, 600))
    return ''.join(out)


COVERS = dict(gc=game_companion, ecg2=ecg2, ecg1=ecg1, sm4=sm4, dogs=dogs, droid=speakdroid, pallet=palletizer,
              icobs=icobs, memory=memory, crossword=crossword, lst=lst, bets=bets, ring=ring,
              socryo=socryo, igate=igate)

if __name__ == '__main__':
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, draw in COVERS.items():
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                   f'<style>@font-face{{font-family:A;src:url({FONT});font-weight:100 900;font-stretch:62% 125%}}text{{font-family:A,sans-serif}}</style>'
                   f'<filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="16"/></filter>{draw()}</svg>')
            src, png = os.path.join(tmp, name + '.svg'), os.path.join(tmp, name + '.png')
            open(src, 'w', encoding='utf-8').write(svg)
            subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={tmp}/p',
                            f'--window-size={W},{H}', '--virtual-time-budget=4000', f'--screenshot={png}',
                            'file:///' + src.replace('\\', '/')], capture_output=True, timeout=120, check=True)
            Image.open(png).convert('RGB').save(f'img/cover-{name}.webp', quality=86)
            print(name, end=' ', flush=True)
