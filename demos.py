"""Animated explainers shown at the top of each project dialog: inline SVG with SMIL, no JavaScript.
They illustrate how each project works; they are not recordings. demo(key) returns '' for a project without one."""
C, A, P, V = '#22d3ee', '#ffb224', '#ff4d8d', '#a78bfa'
INK, MUT, LINE, BG = '#e8edff', '#8fa0c7', '#1c2a52', '#080d1c'
W, H = 640, 240


def anim(attr, values, kt, dur, extra=''):
    return f'<animate attributeName="{attr}" values="{values}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"{extra}/>'


def on(a, b, body, D):
    """body is visible between fractions a and b of the loop (b <= .97)."""
    pts = [(0, 0 if a > 0 else 1)]
    if a > 0:
        pts += [(a, 0), (a + .02, 1)]
    if b < 1:
        pts += [(b, 1), (b + .02, 0)]
    pts.append((1, 1 if b >= 1 else 0))
    return f'<g opacity="{pts[0][1]}">{body}{anim("opacity", ";".join(str(v) for _, v in pts), ";".join(f"{k:.3f}" for k, _ in pts), D)}</g>'


def mv(body, pts, a, b, D):
    """Move through pts [(x, y), ...] between a and b, parked at the ends the rest of the loop."""
    n = len(pts)
    ks = [0, a] + [a + (b - a) * i / (n - 1) for i in range(1, n)] + [1]
    vs = [pts[0]] + pts + [pts[-1]]
    return (f'<g>{body}<animateTransform attributeName="transform" type="translate" values="{";".join(f"{x} {y}" for x, y in vs)}" '
            f'keyTimes="{";".join(f"{k:.3f}" for k in ks)}" dur="{D}s" repeatCount="indefinite"/></g>')


def text(x, y, s, size=13, fill=MUT, anchor='start', weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def svg(body):
    return (f'<svg class="demo" viewBox="0 0 {W} {H}" role="img" aria-hidden="true"><rect width="{W}" height="{H}" rx="10" fill="{BG}" stroke="{LINE}"/>'
            f'{body}</svg>')


def grid():
    return ''.join(f'<path d="M0 {y}H{W}" stroke="{LINE}" opacity=".45"/>' for y in range(30, H, 30)) + ''.join(f'<path d="M{x} 0V{H}" stroke="{LINE}" opacity=".45"/>' for x in range(40, W, 40))


def ecg(chip, sub):
    D = 8
    n = 'M0 150H28L38 138L48 150H62L68 160L76 60L84 176L90 150H112L126 128L140 150H160'
    v = 'M0 150H40L58 50L96 190L130 176L160 150'
    beats, marks = '', ''
    for i in range(8):
        ventr = i % 4 == 2
        beats += f'<path d="{v if ventr else n}" transform="translate({i * 160} 0)"/>'
        x, y = (i * 160 + (58 if ventr else 76)), (50 if ventr else 60)
        col = P if ventr else C
        marks += f'<circle cx="{x}" cy="{y - 14}" r="5" fill="{col}"/>{text(x, y - 26, "V" if ventr else "N", 14, col, "middle", 800)}'
    scroll = (f'<g>{beats}'.replace('<path ', f'<path fill="none" stroke="{C}" stroke-width="3" stroke-linejoin="round" ') + marks +
              f'<animateTransform attributeName="transform" type="translate" values="0 0;-640 0" dur="{D}s" repeatCount="indefinite"/></g>')
    heart = f'<g transform="translate(34 36)"><path d="M0 4C-12 -8 -4 -16 0 -9C4 -16 12 -8 0 4Z" fill="{P}"><animateTransform attributeName="transform" type="scale" values="1;1.25;1" dur=".8s" repeatCount="indefinite"/></path></g>'
    return svg(grid() + f'<g style="filter:drop-shadow(0 0 5px {C})">{scroll}</g>' + f'<rect x="10" y="12" width="140" height="42" rx="8" fill="{BG}"/>' + heart
               + text(56, 42, 'HR 72 bpm', 16, INK, weight=700) + text(16, 226, 'N normal beat, V ventricular beat', 12) + text(W - 16, 226, f'{chip}, {sub}', 12, A, 'end', 650))


def sm4():
    D = 10
    cells = ''.join(f'<rect x="{16 + i * 19.2:.1f}" y="62" width="15" height="34" rx="3" fill="{LINE}"/>' for i in range(32))
    lit = ''.join(on(.04 + i * .008, .66, f'<rect x="{16 + i * 19.2:.1f}" y="62" width="15" height="34" rx="3" fill="{P if i == 28 else C}"/>', D) for i in range(32))
    bolt = on(.27, .34, f'<path d="M{16 + 28 * 19.2 + 6:.0f} 28L{16 + 28 * 19.2 - 4:.0f} 54H{16 + 28 * 19.2 + 6:.0f}L{16 + 28 * 19.2 - 2:.0f} 84L{16 + 28 * 19.2 + 18:.0f} 48H{16 + 28 * 19.2 + 8:.0f}Z" fill="{A}"/>', D)
    good = '3d 91 0c a7 52 e8 1b 64 f0 2a 9e 77 c3 05 ba 48'.split()
    bad = good[:]
    for i in (2, 3, 9, 13):
        bad[i] = ('7f', '10', 'd2', '6e')[(2, 3, 9, 13).index(i)]
    row = lambda y, bytes_, hot: ''.join(text(16 + i * 38, y, b, 15, P if (hot and i in (2, 3, 9, 13)) else INK, weight=600) for i, b in enumerate(bytes_))
    key = ''.join(on(.60 + i * .02, .97, text(16 + i * 38, 214, f'{(i * 37 + 11) % 256:02x}', 15, A, weight=700), D) for i in range(16))
    return svg(grid() + cells + lit + bolt + text(16, 50, '32 rounds of SM4', 13)
               + on(.27, .66, text(W - 90, 50, 'a fault flips bits in a late round', 13, P, 'end', 700), D)
               + text(16, 118, 'correct ciphertext', 12) + row(138, good, False)
               + on(.36, .97, text(16, 162, 'faulty ciphertext', 12) + row(180, bad, True), D)
               + on(.60, .97, text(16, 206, 'master key bytes recovered', 12, A), D) + key.replace('y="214"', 'y="224"'))


def gc():
    D = 9
    dev = f'<rect x="90" y="20" width="460" height="200" rx="16" fill="#0d1326" stroke="{C}" stroke-width="2"/>'
    clock = text(120, 88, '21:04', 38, INK, weight=800) + text(120, 112, 'Clear, 18 °C', 13) + text(120, 190, 'Now playing', 12) \
        + ''.join(f'<rect x="{120 + i * 14}" y="140" width="8" height="40" fill="{C}"><animate attributeName="y" values="140;{150 - i % 3 * 6};140" dur="{.6 + i * .13:.2f}s" repeatCount="indefinite"/><animate attributeName="height" values="40;{30 + i % 3 * 6};40" dur="{.6 + i * .13:.2f}s" repeatCount="indefinite"/></rect>' for i in range(5))
    cup = f'<path d="M0 0H30V12C30 24 22 30 15 30C8 30 0 24 0 12ZM30 4H38V10C38 16 34 18 30 18M0 4H-8V10C-8 16 -4 18 0 18M15 30V42M6 44H24" fill="none" stroke="{A}" stroke-width="3" stroke-linejoin="round"/>'
    card = mv(f'<rect x="300" y="-90" width="230" height="86" rx="12" fill="#14204a" stroke="{A}" stroke-width="2"/><g transform="translate(332 -72)">{cup}</g>'
              + text(392, -62, 'Platinum unlocked', 15, INK, weight=700) + text(392, -42, '100% complete', 13, A), [(0, 0), (0, 130), (0, 130), (0, 0)], .12, .62, D)
    ring = on(.2, .97, f'<circle cx="420" cy="150" r="34" fill="none" stroke="{LINE}" stroke-width="8"/><circle cx="420" cy="150" r="34" fill="none" stroke="{A}" stroke-width="8" stroke-dasharray="214" stroke-dashoffset="214" transform="rotate(-90 420 150)" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="214;214;0;0" keyTimes="0;.0;.4;1" dur="{D * .8}s" fill="freeze" repeatCount="indefinite"/></circle>' + text(420, 156, '100', 16, INK, 'middle', 800), D)
    return svg(dev + clock + ring + card)


def dogs():
    D = 10

    def dog(sleep):
        if sleep:
            return (f'<rect x="0" y="-14" width="40" height="14" rx="5" fill="{A}"/><rect x="34" y="-18" width="16" height="14" rx="4" fill="{A}"/>'
                    f'<rect x="43" y="-12" width="3" height="3" fill="#000"/><path d="M-4 -10Q-12 -14 -10 -20" stroke="{A}" stroke-width="4" fill="none"/>'
                    + ''.join(f'<text x="{52 + i * 12}" y="-26" font-size="{12 + i * 3}" fill="{C}" font-weight="800">z<animate attributeName="y" values="-26;-{46 + i * 8};-26" dur="2.4s" begin="{i * .5}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="2.4s" begin="{i * .5}s" repeatCount="indefinite"/></text>' for i in range(3)))
        legs = ''.join(f'<rect x="{x}" y="-12" width="6" height="12" fill="{A}"><animate attributeName="y" values="-12;-18;-12" dur=".5s" begin="{b}s" repeatCount="indefinite"/></rect>' for x, b in ((4, 0), (12, .25), (28, .25), (34, 0)))
        return (f'<rect x="0" y="-30" width="42" height="20" rx="6" fill="{A}"/><rect x="34" y="-44" width="20" height="20" rx="5" fill="{A}"/>'
                f'<path d="M36 -44L40 -56L46 -44Z" fill="{A}"/><rect x="46" y="-38" width="3" height="3" fill="#000"/><rect x="52" y="-32" width="4" height="4" fill="#000"/>'
                f'<path d="M0 -26Q-12 -34 -10 -44" stroke="{A}" stroke-width="4" fill="none"><animate attributeName="d" values="M0 -26Q-12 -34 -10 -44;M0 -26Q-14 -26 -16 -36;M0 -26Q-12 -34 -10 -44" dur=".4s" repeatCount="indefinite"/></path>{legs}')
    cur = f'<path d="M0 0L0 22L6 17L10 26L14 24L10 16L18 16Z" fill="{INK}" stroke="#000"/>'
    return svg(f'<path d="M0 186H{W}" stroke="{LINE}" stroke-width="3"/>'
               + on(0, .5, mv(dog(False), [(40, 186), (430, 186)], .06, .5, D), D) + on(.5, .97, f'<g transform="translate(430 186)">{dog(True)}</g>', D)
               + mv(f'<g transform="translate(0 -8)">{cur}</g>', [(300, 160), (480, 160)], .04, .5, D)
               + on(.5, .97, text(W - 16, 34, 'the mouse stopped: nap time', 13, C, 'end', 700), D) + on(0, .5, text(W - 16, 34, 'chasing the mouse', 13, A, 'end', 700), D))


def droid():
    D = 8
    stages = ['Microphone', 'Wake word', 'Command', 'Sound + LEDs']
    boxes = ''
    for i, s in enumerate(stages):
        x = 20 + i * 154
        boxes += f'<rect x="{x}" y="24" width="140" height="46" rx="8" fill="#0d1326" stroke="{LINE}" stroke-width="2"/>' + text(x + 70, 53, s, 14, MUT, 'middle', 650)
        boxes += on(.05 + i * .2, .97, f'<rect x="{x}" y="24" width="140" height="46" rx="8" fill="#10304a" stroke="{C}" stroke-width="2"/>' + text(x + 70, 53, s, 14, INK, 'middle', 700), D)
        if i < 3:
            boxes += f'<path d="M{x + 144} 47h6" stroke="{LINE}" stroke-width="3"/>'
    bars = ''.join(f'<rect x="{30 + i * 22}" y="150" width="12" height="40" rx="3" fill="{C}"><animate attributeName="y" values="{170 - (i * 7) % 40};{130 + (i * 11) % 30};{170 - (i * 7) % 40}" dur="{.5 + i % 4 * .17:.2f}s" repeatCount="indefinite"/><animate attributeName="height" values="{(i * 7) % 40 + 8};{60 - (i * 11) % 30};{(i * 7) % 40 + 8}" dur="{.5 + i % 4 * .17:.2f}s" repeatCount="indefinite"/></rect>' for i in range(12))
    import math
    leds = ''.join(f'<circle cx="{500 + 46 * math.cos(i * math.pi / 6):.1f}" cy="{150 + 46 * math.sin(i * math.pi / 6):.1f}" r="7" fill="{LINE}"/>'
                   + on(.55 + i * .03, .97 if i == 11 else .55 + i * .03 + .09, f'<circle cx="{500 + 46 * math.cos(i * math.pi / 6):.1f}" cy="{150 + 46 * math.sin(i * math.pi / 6):.1f}" r="7" fill="{A}" style="filter:drop-shadow(0 0 6px {A})"/>', D) for i in range(12))
    return svg(boxes + bars + text(30, 212, 'voice heard locally', 12) + leds + text(500, 156, 'LED ring', 12, MUT, 'middle') + text(500, 224, 'no cloud, everything on the ESP32-S3', 12, MUT, 'middle'))


def pallet():
    D = 10
    belt = f'<rect x="20" y="168" width="290" height="12" rx="4" fill="#14204a"/><path d="M26 174H306" stroke="{C}" stroke-width="2" stroke-dasharray="10 14"><animate attributeName="stroke-dashoffset" values="24;0" dur=".8s" repeatCount="indefinite"/></path>'
    out = grid() + belt + f'<rect x="395" y="176" width="150" height="8" fill="#6b4a2a"/><rect x="408" y="184" width="124" height="6" fill="#4a3320"/>'
    box = lambda x, y, c: f'<rect x="{x}" y="{y}" width="32" height="26" rx="3" fill="{c}" stroke="#000" stroke-opacity=".3"/>'
    cols = [C, A, P, V, C, A]
    push = []
    for k in range(6):
        a = k * .15 + .02
        out += mv(box(0, 0, cols[k]), [(30, 142), (270, 142)], a, a + .1, D)
        out += on(a + .13, .97, box(404 + (k % 3) * 38, 176 - (k // 3 + 1) * 28, cols[k]), D)
        push += [a + .1, a + .12]
    kt = [0] + [t for t in push] + [1]
    vals = [0] + [v for _ in range(6) for v in (0, 0)] + [0]
    xs = [0]
    for _ in range(6):
        xs += [0, 70]
    xs.append(0)
    # pusher: out at each hit, back after
    pk, pv = [0], [0]
    for k in range(6):
        a = k * .15 + .02
        pk += [a + .1, a + .12, a + .14]
        pv += [0, 70, 0]
    pk.append(1)
    pv.append(0)
    out += (f'<rect x="276" y="138" width="14" height="34" fill="{MUT}"><animate attributeName="x" values="{";".join(str(276 + v) for v in pv)}" '
            f'keyTimes="{";".join(f"{k:.3f}" for k in pk)}" dur="{D}s" repeatCount="indefinite"/></rect>')
    out += text(20, 34, 'conveyor', 12) + text(20, 54, 'sensor event, queue, semaphore, pusher', 13, C, weight=700) + text(W - 20, 224, 'pallet', 12, MUT, 'end')
    return svg(out)


def icobs():
    import math
    D = 9
    walls = f'<rect x="20" y="64" width="600" height="14" rx="7" fill="none" stroke="#2a46ff" stroke-width="3"/><rect x="20" y="142" width="600" height="14" rx="7" fill="none" stroke="#2a46ff" stroke-width="3"/>'
    dots = ''.join(on(0, .04 + (x - 40) / 520 * .8 + .02 if False else min(.96, .12 + (x - 40) / 520 * .72), f'<circle cx="{x}" cy="110" r="4" fill="{INK}"/>', D) for x in range(60, 580, 40))
    op, cl = 'M0 0L14 -9A17 17 0 1 0 14 9Z', 'M0 0L17 -2A17 17 0 1 0 17 2Z'
    pac = mv(f'<path d="{op}" fill="{A}"><animate attributeName="d" values="{op};{cl};{op}" dur=".35s" repeatCount="indefinite"/></path>', [(40, 110), (590, 110)], .05, .9, D)
    ghost = mv(f'<path d="M-16 14V-2A16 16 0 0 1 16 -2V14L10 9L5 14L0 9L-5 14L-10 9Z" fill="{P}"/><circle cx="-5" cy="-3" r="4" fill="#fff"/><circle cx="6" cy="-3" r="4" fill="#fff"/><circle cx="-4" cy="-3" r="2" fill="#00f"/><circle cx="7" cy="-3" r="2" fill="#00f"/>', [(-40, 110), (520, 110)], .08, .9, D)
    score = ''.join(on(.1 + i * .17, .1 + (i + 1) * .17 if i < 4 else .97, text(W - 24, 36, f'{i * 40:04d}', 26, A, 'end', 800), D) for i in range(5))
    return svg(grid() + walls + dots + pac + ghost + score + text(24, 36, 'Pac-Man in C, sprites drawn by a VHDL peripheral', 13, C, weight=700) + text(24, 218, 'RISC-V CPU, AHB-Lite bus, VGA output on the Basys3 FPGA', 12))


def memory():
    D = 12
    cells = ''.join(f'<rect x="{48 + i * 34}" y="96" width="32" height="52" rx="3" fill="#0d1326" stroke="{LINE}"/>' for i in range(16))
    blk = lambda i0, n, c, lab: f'<rect x="{48 + i0 * 34}" y="96" width="{n * 34 - 2}" height="52" rx="3" fill="{c}"/>' + text(48 + i0 * 34 + n * 17 - 1, 129, lab, 20, '#06101c', 'middle', 800)
    out = grid() + cells + on(.08, .97, blk(0, 4, C, 'A'), D) + on(.18, .44, blk(4, 3, A, 'B'), D) + on(.28, .97, blk(7, 5, P, 'C'), D) + on(.56, .97, blk(4, 3, V, 'D'), D)
    caps = [(.08, .18, 'malloc A: 4 blocks'), (.18, .28, 'malloc B: 3 blocks'), (.28, .44, 'malloc C: 5 blocks'), (.44, .56, 'free B: a hole opens'), (.56, .97, 'malloc D: First Fit takes the first hole that fits')]
    out += ''.join(on(a, b, text(48, 190, s, 15, INK, weight=700), D) for a, b, s in caps)
    out += text(48, 70, 'memory pool, 16 blocks', 13) + text(W - 48, 70, 'First / Best / Worst Fit', 13, A, 'end', 700)
    return svg(out)


def crossword():
    D = 10
    grid_ = {(0, 0): 'R', (0, 1): 'O', (0, 2): 'B', (0, 3): 'O', (0, 4): 'T', (1, 0): 'A', (2, 0): 'M', (1, 2): 'U', (2, 2): 'S', (1, 4): 'A', (2, 4): 'G'}
    order = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (2, 0), (1, 2), (2, 2), (1, 4), (2, 4)]
    t0 = {c: (.06 + i * .045) if c != (1, 2) else .46 for i, c in enumerate(order)}
    t0[(2, 2)] = .52
    t0[(1, 4)] = .6
    t0[(2, 4)] = .65
    X, Y, S = 150, 40, 56
    out = ''
    for r in range(3):
        for c in range(5):
            x, y = X + c * S, Y + r * S
            if (r, c) not in grid_:
                out += f'<rect x="{x}" y="{y}" width="{S - 4}" height="{S - 4}" rx="4" fill="#04070f"/>'
                continue
            out += f'<rect x="{x}" y="{y}" width="{S - 4}" height="{S - 4}" rx="4" fill="#0d1326" stroke="{LINE}" stroke-width="2"/>'
            out += on(t0[(r, c)], .97, text(x + S / 2 - 2, y + 36, grid_[(r, c)], 28, INK, 'middle', 800), D)
    wrong = on(.34, .43, f'<rect x="{X + 2 * S}" y="{Y + S}" width="{S - 4}" height="{S - 4}" rx="4" fill="{P}" fill-opacity=".25" stroke="{P}" stroke-width="2"/>' + text(X + 2 * S + S / 2 - 2, Y + S + 36, 'A', 28, P, 'middle', 800), D)
    done = on(.75, .97, ''.join(f'<rect x="{X + c * S}" y="{Y + r * S}" width="{S - 4}" height="{S - 4}" rx="4" fill="none" stroke="{A}" stroke-width="3"/>' for (r, c) in grid_), D)
    caps = on(.06, .33, text(X, 224, 'Trie finds words that fit the pattern', 14, C, weight=700), D) + on(.34, .45, text(X, 224, 'crossing conflict: backtrack', 14, P, weight=700), D) + on(.46, .97, text(X, 224, 'all crossings satisfied', 14, A, weight=700), D)
    return svg(out + wrong + done + caps)


def lst():
    D = 10
    segs = {0: [(0, 2), (8, 10), (16, 18)], 1: [(2, 5), (10, 13)], 2: [(5, 8), (13, 16), (18, 20)]}
    cols = [C, A, P]
    X0, U, Y0 = 90, 26, 54
    out = ''
    for r in range(3):
        y = Y0 + r * 46
        out += text(24, y + 26, f'Task {r + 1}', 14, INK, weight=700) + f'<rect x="{X0}" y="{y}" width="{20 * U}" height="36" rx="4" fill="#0d1326" stroke="{LINE}"/>'
    for t in range(0, 21, 2):
        out += text(X0 + t * U, 214, str(t), 11, MUT, 'middle')
    bars = ''.join(f'<rect x="{X0 + a * U}" y="{Y0 + r * 46}" width="{(b - a) * U}" height="36" rx="4" fill="{cols[r]}"/>' for r, ss in segs.items() for a, b in ss)
    clip = f'<clipPath id="lstclip"><rect x="{X0}" y="0" width="0" height="{H}"><animate attributeName="width" values="0;{20 * U};{20 * U}" keyTimes="0;.85;1" dur="{D}s" repeatCount="indefinite"/></rect></clipPath>'
    cursor = f'<path d="M0 40V196" stroke="{INK}" stroke-width="2"><animateTransform attributeName="transform" type="translate" values="{X0} 0;{X0 + 20 * U} 0;{X0 + 20 * U} 0" keyTimes="0;.85;1" dur="{D}s" repeatCount="indefinite"/></path>'
    sw = [2, 5, 8, 10, 13, 16, 18]
    out += clip + f'<g clip-path="url(#lstclip)">{bars}</g>' + cursor
    for i, t in enumerate(sw):
        out += on(t / 20 * .85, .97, f'<circle cx="{X0 + t * U}" cy="44" r="5" fill="{P}"/>', D)
        out += on(t / 20 * .85, (sw[i + 1] / 20 * .85 if i + 1 < len(sw) else .97), text(W - 24, 34, f'context switches: {i + 1}', 14, P, 'end', 700), D)
    out += text(24, 34, 'least slack runs first', 14, C, weight=700)
    return svg(out)


def bets():
    D = 10
    mine = [4, 17, 23, 31, 42, 58]
    drawn = [17, 42, 9, 4, 50, 23]
    out = text(40, 52, 'Your bet', 13) + ''.join(f'<rect x="{40 + i * 50}" y="66" width="42" height="42" rx="8" fill="#0d1326" stroke="{LINE}" stroke-width="2"/>' + text(61 + i * 50, 94, f'{n:02d}', 18, INK, 'middle', 700) for i, n in enumerate(mine))
    out += text(40, 146, 'Drawn numbers', 13)
    for i, n in enumerate(drawn):
        x = 40 + i * 50
        out += mv(f'<circle cx="{x + 21}" cy="0" r="21" fill="{A if n in mine else MUT}"/>' + text(x + 21, 6, f'{n:02d}', 17, '#08101e', 'middle', 800), [(0, 130), (0, 190)], .08 + i * .1, .14 + i * .1, D).replace('<g>', f'<g>', 1)
    hits = ''.join(on(.72, .97, f'<rect x="{40 + i * 50}" y="66" width="42" height="42" rx="8" fill="{A}" fill-opacity=".25" stroke="{A}" stroke-width="3"/>', D) for i, n in enumerate(mine) if n in drawn)
    return svg(out + hits + on(.74, .97, text(400, 94, '4 matches', 26, A, weight=800) + text(400, 126, 'prize split between winners', 13, INK), D) + text(400, 52, 'Draw, settle, split the prize', 13, C, weight=700))


def ring():
    D = 10
    import math
    nodes = [(320, 52), (400, 120), (320, 188), (240, 120)]
    ringp = f'<circle cx="320" cy="120" r="68" fill="none" stroke="{LINE}" stroke-width="3"/>'
    ns = ''.join(f'<circle cx="{x}" cy="{y}" r="20" fill="#0d1326" stroke="{C}" stroke-width="2"/>' + text(x, y + 5, 'ABCD'[i], 16, INK, 'middle', 800) for i, (x, y) in enumerate(nodes))
    path = 'M320 52A68 68 0 0 1 320 188A68 68 0 0 1 320 52'
    token = f'<circle r="6" fill="{A}" style="filter:drop-shadow(0 0 6px {A})"><animateMotion dur="4s" repeatCount="indefinite" path="{path}"/></circle>'
    pkt = lambda c, lab: f'<rect x="-17" y="-9" width="34" height="18" rx="4" fill="{c}"/>' + text(0, 4, lab, 10, '#06101c', 'middle', 800)
    send = mv(pkt(C, 'MSG'), [nodes[0], nodes[1], nodes[2]], .12, .42, D)
    ack = mv(pkt(P, 'ACK'), [nodes[2], nodes[3], nodes[0]], .56, .86, D)
    caps = on(.0, .11, text(500, 90, 'token circulates', 14, A, weight=700), D) + on(.12, .43, text(500, 90, 'A sends to C, with CRC32', 14, C, weight=700), D) \
        + on(.44, .55, text(500, 90, 'C checks CRC32: ok', 14, INK, weight=700), D) + on(.56, .97, text(500, 90, 'C answers ACK', 14, P, weight=700), D)
    return svg(ringp + ns + token + send + ack + caps + text(500, 120, 'lost token? recovered', 12) + text(500, 140, 'bad CRC? answers NAK', 12))


DEMOS = {'ecg1': lambda: ecg('ESP32-S3 + AD8232', 'beats classified by a CNN on the PC'), 'ecg2': lambda: ecg('STM32F072', 'beats classified on the device'),
         'sm4': sm4, 'gc': gc, 'dogs': dogs, 'droid': droid, 'pallet': pallet, 'icobs': icobs, 'memory': memory, 'crossword': crossword,
         'lst': lst, 'bets': bets, 'ring': ring}


def demo(key):
    return DEMOS[key]() if key in DEMOS else ''
