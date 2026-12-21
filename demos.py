"""Animated explainers shown at the top of each project dialog: inline SVG with SMIL, no JavaScript.
They illustrate how each project works; they are not recordings. demo(key) returns '' for a project without one."""
import json
import re
from html import escape as esc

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


def svg(body, skip=0):
    dur = max(float(x) for x in re.findall(r'dur="([\d.]+)s"', body))  # the loop length is the longest animation
    return (f'<svg class="demo" data-skip="{skip}" data-dur="{dur}" viewBox="0 0 {W} {H}" role="img" aria-hidden="true"><rect width="{W}" height="{H}" rx="10" fill="{BG}" stroke="{LINE}"/>'
            f'{body}</svg>')


def grid():
    return ''.join(f'<path d="M0 {y}H{W}" stroke="{LINE}" opacity=".45"/>' for y in range(30, H, 30)) + ''.join(f'<path d="M{x} 0V{H}" stroke="{LINE}" opacity=".45"/>' for x in range(40, W, 40))


def gc():
    D = 15
    shots = [('gc-clock', 'Clock mode with weather'), ('gc-notice', 'A platinum arrives'), ('gc-overview', 'Trophy totals'), ('gc-stats', 'Statistics'), ('gc-platinums', 'What to play next')]
    X, Y, WW, HH = 20, 34, 600, 150
    out = f'<rect x="{X - 8}" y="{Y - 8}" width="{WW + 16}" height="{HH + 16}" rx="16" fill="#05070f" stroke="{C}" stroke-width="2" style="filter:drop-shadow(0 0 10px {C}55)"/>'
    out += f'<clipPath id="gcclip"><rect x="{X}" y="{Y}" width="{WW}" height="{HH}" rx="9"/></clipPath><g clip-path="url(#gcclip)">'
    n = len(shots)
    for i, (img, cap) in enumerate(shots):
        a, b = i / n, (i + 1) / n - .01
        out += on(a, min(b, .97), f'<image href="img/{img}.webp" x="{X}" y="{Y}" width="{WW}" height="{HH}"/>', D)
    out += '</g>'
    for i, (img, cap) in enumerate(shots):
        a, b = i / n, (i + 1) / n - .01
        out += on(a, min(b, .97), text(W / 2, 222, cap, 14, A if img == 'gc-notice' else INK, 'middle', 700), D)
    return svg(out)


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
        out += on(a, a + .11, mv(box(0, 0, cols[k]), [(30, 142), (270, 142)], a, a + .1, D), D)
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
    return svg(out + wrong + done + caps, 0.45)
DEMOS = {'gc': gc, 'droid': droid, 'pallet': pallet, 'icobs': icobs, 'crossword': crossword}
INTERACTIVE = ('bets', 'memory', 'dogs', 'ring', 'lst', 'sm4', 'ecg1', 'ecg2')


def demo(key, t=lambda s: s):
    if key in INTERACTIVE:
        return interactive(key, t)
    return DEMOS[key]() if key in DEMOS else ''


BETS_S = ['Pick 5 numbers from 1 to 50', 'Random pick', 'Draw', 'You', 'Drawn numbers', 'Extra balls come one at a time until a bet is fully covered',
          'You win! The prize is split if there are several winners.', 'wins! The prize is split if there are several winners.', 'No winner after the extra balls.',
          'Nobody has all 5 numbers yet', 'Ana and Bruno bet at random each time', 'Same rules as the project: 5 numbers drawn, then up to 24 extra balls']
SM4_S = ['Key (hex)', 'Plaintext (hex)', 'Random key', 'Ciphertext', 'Matches the official SM4 test vector', 'Fault in round', 'last round', 'Byte', 'Mask (hex)', 'Inject fault',
         'Correct', 'Faulty', 'Difference', 'Recover the key', 'Enter 32 hex digits for the key and the plaintext, and a mask from 01 to FF', 'Master key recovered',
         'faults used', 'The recovered key does not match', 'Attack: after each fault, keep only the key bytes that explain the output difference. Candidates left per byte:',
         'Same round-input byte fault model and solver as the project, run in your browser']
ECG_S = ['Raw signal', 'Band-pass', 'Derivative', 'Squared', 'Integrated', 'Noise', 'Threshold', 'Position', 'Heart rate', 'beats', 'bpm', 'No beats found',
         'Real recording from my ESP32-S3 prototype', 'MIT-BIH record 233, the signal built into the firmware',
         'Pan-Tompkins style detector running in your browser. More noise or a bad threshold makes it miss beats or invent them.']
LST_S = ['Example 1', 'Example 2', 'Example with missed deadlines', 'Task', 'Compute', 'Period', 'Deadline', 'Add task', 'Remove', 'Time units', 'Context switches', 'Preemptions',
         'Lowercase letter: ran after its deadline. Dot: CPU idle.', 'Least slack runs first, ported from the project code']
DOG_S = ['Move the pointer over the box: the dog chases it. Keep still and it takes a nap.']
RING_S = ['From', 'To', 'Everyone (broadcast)', 'Corrupt the data (CRC32 will fail)', 'Send', 'Lose the token',
          '{a} waits for the token to send to {b}', '{a} has the token and sends to {b}', '{n}: CRC32 ok, copies the message', '{n}: CRC32 does not match, marks NAK',
          '{a} receives ACK, releases the token', '{a} receives NAK and sends the message again', 'The token is lost', '{a} (monitor) waited too long for the token', '{a} creates a new token',
          'everyone']
MEM_S = ['Strategy', 'First Fit', 'Best Fit', 'Worst Fit', 'Block size', 'Allocate', 'Reset', 'Click an allocated block to free it',
         'Allocated {id} ({n} blocks) with {s} at block {at}', 'No free hole holds {n} blocks (largest hole: {m})', 'Freed {id}',
         'Used', 'Free', 'Largest hole', 'Holes']


def interactive(key, t):
    if key == 'bets':
        s = {k: t(k) for k in BETS_S}
        return (f'<div class="play" data-kind="bets" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><p class="hint">{esc(s[BETS_S[0]])} <b class="count">0/5</b></p>'
                f'<div class="board"></div><div class="acts"><button type="button" class="qp">{esc(s[BETS_S[1]])}</button><button type="button" class="go btn solid" disabled>{esc(s[BETS_S[2]])}</button></div>'
                f'<div class="rows"></div><div class="balls" aria-hidden="true"></div><p class="out" role="status" aria-live="polite"></p></div>')
    if key == 'sm4':
        s = {k: t(k) for k in SM4_S}
        return (f'<div class="play" data-kind="sm4" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="acts">'
                f'<label class="size wide">{esc(s["Key (hex)"])} <input class="k" value="0123456789ABCDEFFEDCBA9876543210" maxlength="32" spellcheck="false"></label>'
                f'<label class="size wide">{esc(s["Plaintext (hex)"])} <input class="p" value="0123456789ABCDEFFEDCBA9876543210" maxlength="32" spellcheck="false"></label>'
                f'<button type="button" class="rnd">{esc(s["Random key"])}</button></div>'
                f'<p class="line">{esc(s["Ciphertext"])}: <code class="ct"></code> <b class="ok"></b></p>'
                f'<div class="acts"><label class="size">{esc(s["Fault in round"])} <select class="fr"><option value="31">31 ({esc(s["last round"])})</option><option>30</option><option>29</option><option>28</option></select></label>'
                f'<label class="size">{esc(s["Byte"])} <select class="fb"><option>0</option><option>1</option><option>2</option><option>3</option></select></label>'
                f'<label class="size">{esc(s["Mask (hex)"])} <input class="fm" value="01" maxlength="2" spellcheck="false"></label><button type="button" class="go">{esc(s["Inject fault"])}</button></div>'
                f'<div class="cmp"></div><div class="acts"><button type="button" class="atk btn solid">{esc(s["Recover the key"])}</button></div>'
                f'<p class="hint">{esc(s[SM4_S[18]])}</p><div class="rks"></div><p class="out" role="status" aria-live="polite"></p><p class="hint">{esc(s[SM4_S[19]])}</p></div>')
    if key in ('ecg1', 'ecg2'):
        s = {k: t(k) for k in ECG_S}
        if key == 'ecg1':
            rows = open('assets/ecg_raw.csv').read().split('\n')[1:]
            x, fs, win, src = [int(r.split(',')[1]) for r in rows if r][520:], 100, 800, s[ECG_S[12]]
        else:
            x, fs, win, src = [int(v) for v in open('assets/demo_record.txt').read().split(',')], 360, 900, s[ECG_S[13]]
        return (f'<div class="play" data-kind="ecg" data-fs="{fs}" data-win="{win}" data-x="{",".join(map(str, x))}" data-s="{esc(json.dumps(s, ensure_ascii=False))}">'
                f'<p class="hint">{esc(src)}</p><div class="tabs">'
                + ''.join(f'<button type="button" class="stg" data-st="{i}" aria-pressed="{"true" if i == 0 else "false"}">{esc(s[k])}</button>' for i, k in enumerate(ECG_S[:5]))
                + f'</div><svg class="ecgsvg" viewBox="0 0 640 220" aria-hidden="true"></svg><div class="acts">'
                f'<label class="size">{esc(s["Noise"])} <input type="range" class="nz" min="0" max="100" value="0"></label>'
                f'<label class="size">{esc(s["Threshold"])} <input type="range" class="th" min="10" max="90" value="40"></label>'
                + (f'<label class="size">{esc(s["Position"])} <input type="range" class="pos" min="0" max="{len(x) - win}" step="20" value="0"></label>' if len(x) > win else '')
                + f'</div><p class="out" role="status"></p><p class="hint">{esc(s[ECG_S[14]])}</p></div>')
    if key == 'lst':
        s = {k: t(k) for k in LST_S}
        return (f'<div class="play" data-kind="lst" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="acts">'
                + ''.join(f'<button type="button" class="ex" data-ex="{i}">{esc(s[k])}</button>' for i, k in enumerate(LST_S[:3]))
                + f'</div><table class="tasks"><thead><tr><th>{esc(s["Task"])}</th><th>{esc(s["Compute"])}</th><th>{esc(s["Period"])}</th><th>{esc(s["Deadline"])}</th><th></th></tr></thead><tbody></tbody></table>'
                f'<div class="acts"><button type="button" class="add">{esc(s["Add task"])}</button><label class="size">{esc(s["Time units"])} <input type="number" class="T" min="1" max="120" value="20"></label></div>'
                f'<div class="tl"></div><p class="hint">{esc(s[LST_S[12]])}</p><p class="out" role="status" aria-live="polite"></p></div>')
    if key == 'dogs':
        s = {k: t(k) for k in DOG_S}
        return (f'<div class="play" data-kind="dog" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="stage"><div class="ground"></div><div class="sprite"></div></div>'
                f'<p class="hint">{esc(s[DOG_S[0]])}</p></div>')
    if key == 'ring':
        s = {k: t(k) for k in RING_S}
        return (f'<div class="play" data-kind="ring" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="acts"><label class="size">{esc(s["From"])} <select class="src"></select></label>'
                f'<label class="size">{esc(s["To"])} <select class="dst"></select></label><label class="chk"><input type="checkbox" class="bad"> {esc(s["Corrupt the data (CRC32 will fail)"])}</label>'
                f'<button type="button" class="go btn solid">{esc(s["Send"])}</button><button type="button" class="lose">{esc(s["Lose the token"])}</button></div>'
                f'<svg class="ringsvg" viewBox="0 0 420 240" aria-hidden="true"></svg><ol class="log" role="log" aria-live="polite"></ol></div>')
    s = {k: t(k) for k in MEM_S}
    return (f'<div class="play" data-kind="mem" data-s="{esc(json.dumps(s, ensure_ascii=False))}">'
            f'<div class="acts"><fieldset class="strat"><legend>{esc(s["Strategy"])}</legend>'
            + ''.join(f'<label><input type="radio" name="fit-{key}" value="{v}"{" checked" if v == "first" else ""}> {esc(s[l])}</label>' for v, l in (('first', 'First Fit'), ('best', 'Best Fit'), ('worst', 'Worst Fit')))
            + f'</fieldset><label class="size">{esc(s["Block size"])} <input type="number" min="1" max="16" value="2"></label>'
            f'<button type="button" class="go btn solid">{esc(s["Allocate"])}</button><button type="button" class="rs2">{esc(s["Reset"])}</button></div>'
            f'<div class="pool"></div><p class="hint">{esc(s["Click an allocated block to free it"])}</p><p class="stats"></p><p class="out" role="status" aria-live="polite"></p></div>')


LST_FN = r'''function lst(tasks, T) {
  const ts = tasks.map((t, i) => ({ l: String.fromCharCode(65 + i), c: t.c, p: t.p, d: t.d, rem: t.c, start: 0 })), idle = { l: '.', c: 1, rem: 1 };
  let sched = '', cs = 0, pre = 0, last = null;
  for (let now = 0; now < T + 1; now++) {
    let pr = false;
    for (const t of ts) if (now % t.p === 0) { t.rem = t.c; t.start = now; }
    let min = Infinity, next = idle;
    for (const t of ts) if (t.rem > 0) { const s = t.start + t.d - now - t.rem; if (s < min) { min = s; next = t; } }
    let ch = '.';
    if (next.l !== '.') { ch = next.l; if (now >= next.start + next.d) ch = ch.toLowerCase(); next.rem--; }
    if (now !== T) sched += ch;
    if (now === 0) last = next;
    else {
      if (last.l !== next.l) { cs++; if (last.rem !== 0 && last.rem !== last.c) pr = true; else if (ch === '.' && now !== T) pr = true; }
      else if (next.l !== '.' && now % next.p === 0) cs++;
      last = next;
    }
    if (pr) pre++;
  }
  return { sched, cs, pre };
}
'''

SM4_FN = r'''const SB=[214, 144, 233, 254, 204, 225, 61, 183, 22, 182, 20, 194, 40, 251, 44, 5, 43, 103, 154, 118, 42, 190, 4, 195, 170, 68, 19, 38, 73, 134, 6, 153, 156, 66, 80, 244, 145, 239, 152, 122, 51, 84, 11, 67, 237, 207, 172, 98, 228, 179, 28, 169, 201, 8, 232, 149, 128, 223, 148, 250, 117, 143, 63, 166, 71, 7, 167, 252, 243, 115, 23, 186, 131, 89, 60, 25, 230, 133, 79, 168, 104, 107, 129, 178, 113, 100, 218, 139, 248, 235, 15, 75, 112, 86, 157, 53, 30, 36, 14, 94, 99, 88, 209, 162, 37, 34, 124, 59, 1, 33, 120, 135, 212, 0, 70, 87, 159, 211, 39, 82, 76, 54, 2, 231, 160, 196, 200, 158, 234, 191, 138, 210, 64, 199, 56, 181, 163, 247, 242, 206, 249, 97, 21, 161, 224, 174, 93, 164, 155, 52, 26, 85, 173, 147, 50, 48, 245, 140, 177, 227, 29, 246, 226, 46, 130, 102, 202, 96, 192, 41, 35, 171, 13, 83, 78, 111, 213, 219, 55, 69, 222, 253, 142, 47, 3, 255, 106, 114, 109, 108, 91, 81, 141, 27, 175, 146, 187, 221, 188, 127, 17, 217, 92, 65, 31, 16, 90, 216, 10, 193, 49, 136, 165, 205, 123, 189, 45, 116, 208, 18, 184, 229, 180, 176, 137, 105, 151, 74, 12, 150, 119, 126, 101, 185, 241, 9, 197, 110, 198, 132, 24, 240, 125, 236, 58, 220, 77, 32, 121, 238, 95, 62, 215, 203, 57, 72];
const FK=[0xA3B1BAC6,0x56AA3350,0x677D9197,0xB27022DC].map(x=>x>>>0);
const CK=Array.from({length:32},(_,i)=>[0,1,2,3].reduce((a,j)=>((a<<8)|((4*i+j)*7%256))>>>0,0));
const rol=(x,n)=>((x<<n)|(x>>>(32-n)))>>>0, ror=(x,n)=>rol(x,32-n);
const tau=x=>((SB[x>>>24]<<24)|(SB[x>>>16&255]<<16)|(SB[x>>>8&255]<<8)|SB[x&255])>>>0;
const L=b=>(b^rol(b,2)^rol(b,10)^rol(b,18)^rol(b,24))>>>0, Lp=b=>(b^rol(b,13)^rol(b,23))>>>0;
const T=x=>L(tau(x)), Tp=x=>Lp(tau(x)), Linv=y=>ror(L(L(L(y))),8);
const hex8=w=>(w>>>0).toString(16).padStart(8,'0');
function sm4keys(mk){const K=[0,1,2,3].map(i=>(mk[i]^FK[i])>>>0),rk=[];for(let i=0;i<32;i++){K[i+4]=(K[i]^Tp((K[i+1]^K[i+2]^K[i+3]^CK[i])>>>0))>>>0;rk.push(K[i+4]);}return rk;}
function sm4enc(rk,pt,fault){const X=pt.slice();for(let i=0;i<32;i++){if(fault&&fault.r===i)X[i+1]=(X[i+1]^fault.m)>>>0;X[i+4]=(X[i]^T((X[i+1]^X[i+2]^X[i+3]^rk[i])>>>0))>>>0;}return [X[35],X[34],X[33],X[32]];}
function sm4window(c,r,got){const X=[];X[32]=c[3];X[33]=c[2];X[34]=c[1];X[35]=c[0];for(let j=31;j>r;j--)X[j]=(X[j+4]^T((X[j+1]^X[j+2]^X[j+3]^got[j])>>>0))>>>0;return [X[r+1],X[r+2],X[r+3],X[r+4]];}
function* sm4attack(rk,pt){
  const C=sm4enc(rk,pt),got={};
  for(let r=31;r>=28;r--){let v=0;
    for(let j=0;j<4;j++){const sh=24-8*j;let cand=[...Array(256).keys()];
      for(let b=0;b<8&&cand.length>1;b++){
        const F=sm4enc(rk,pt,{r,m:((1<<b)<<sh)>>>0}),w=sm4window(C,r,got),f=sm4window(F,r,got);
        const m=((w[0]^f[0])>>>sh)&255,q=((w[0]^w[1]^w[2])>>>sh)&255,d=(Linv((w[3]^f[3])>>>0)>>>sh)&255;
        cand=cand.filter(g=>(SB[q^g]^SB[q^g^m])===d);
        yield {r,j,count:cand.length};
      }
      v=((v|(cand[0]<<sh))>>>0);
      yield {r,j,done:cand[0]};
    }
    got[r]=v;
  }
  const K=[];K[32]=got[28];K[33]=got[29];K[34]=got[30];K[35]=got[31];
  for(let i=31;i>=0;i--)K[i]=(K[i+4]^Tp((K[i+1]^K[i+2]^K[i+3]^CK[i])>>>0))>>>0;
  return [0,1,2,3].map(i=>(K[i]^FK[i])>>>0);
}
'''

ECG_FN = r'''function ecgpt(x, fs, thr) {
  const n = x.length, cma = (a, w) => { const h = w >> 1, P = new Float64Array(n + 1); for (let i = 0; i < n; i++) P[i + 1] = P[i] + a[i]; return Float64Array.from(a, (_, i) => { const lo = Math.max(0, i - h), hi = Math.min(n - 1, i + h); return (P[hi + 1] - P[lo]) / (hi - lo + 1); }); };
  const sw = Math.max(1, Math.round(.03 * fs)), lw = Math.round(.2 * fs) | 1, m1 = cma(x, sw), m2 = cma(x, lw), bp = m1.map((v, i) => v - m2[i]);
  const der = bp.map((_, i) => i && i < n - 1 ? (bp[i + 1] - bp[i - 1]) / 2 : 0), sq = der.map(v => v * v), mwi = cma(sq, Math.round(.15 * fs));
  let max = 0; for (let i = n * .03 | 0; i < n * .97; i++) max = Math.max(max, mwi[i]);
  const level = thr * max, ref = Math.round(.25 * fs), pk = [];
  for (let i = 1; i < n - 1; i++) if (mwi[i] > level && mwi[i] >= mwi[i - 1] && mwi[i] > mwi[i + 1]) { if (pk.length && i - pk[pk.length - 1] < ref) { if (mwi[i] > mwi[pk[pk.length - 1]]) pk[pk.length - 1] = i; } else pk.push(i); }
  const hw = Math.round(.1 * fs), beats = pk.map(i => { let b = i; for (let k = Math.max(0, i - hw); k <= Math.min(n - 1, i + hw); k++) if (Math.abs(bp[k]) > Math.abs(bp[b])) b = k; return b; });
  const bpm = beats.length > 1 ? 60 * fs * (beats.length - 1) / (beats[beats.length - 1] - beats[0]) : 0;
  return { bp, der, sq, mwi, level, beats, bpm };
}
'''

JS = LST_FN + SM4_FN + ECG_FN + r'''
for (const root of document.querySelectorAll('.play[data-kind]')) {
  const S = JSON.parse(root.dataset.s), $ = q => root.querySelector(q), out = $('.out');
  const pad = n => String(n).padStart(2, '0');
  if (root.dataset.kind === 'bets') {
    const board = $('.board'), rows = $('.rows'), balls = $('.balls'), go = $('.go');
    let mine = [], busy = false, timer;
    const pick5 = () => { const a = []; while (a.length < 5) { const n = 1 + Math.floor(Math.random() * 50); if (!a.includes(n)) a.push(n); } return a.sort((x, y) => x - y); };
    const sync = () => { [...board.children].forEach((b, i) => b.setAttribute('aria-pressed', mine.includes(i + 1))); go.disabled = busy || mine.length !== 5; $('.count').textContent = mine.length + '/5'; };
    for (let n = 1; n <= 50; n++) { const b = document.createElement('button'); b.type = 'button'; b.textContent = pad(n); b.onclick = () => { if (busy) return; const i = mine.indexOf(n); if (i >= 0) mine.splice(i, 1); else if (mine.length < 5) mine.push(n); sync(); }; board.append(b); }
    $('.qp').onclick = () => { if (!busy) { mine = pick5(); sync(); } };
    go.onclick = () => {
      clearInterval(timer); busy = true; sync(); balls.textContent = ''; out.textContent = '';
      const bettors = [[S['You'], [...mine].sort((x, y) => x - y)], ['Ana', pick5()], ['Bruno', pick5()]];
      rows.textContent = '';
      for (const [name, nums] of bettors) { const r = document.createElement('div'); r.className = 'brow'; r.innerHTML = '<span></span>' + nums.map(n => '<i data-n="' + n + '">' + pad(n) + '</i>').join(''); r.firstChild.textContent = name; rows.append(r); }
      const seq = Array.from({ length: 50 }, (_, i) => i + 1).sort(() => Math.random() - .5), drawn = [];
      timer = setInterval(() => {
        const n = seq[drawn.length]; drawn.push(n);
        const ball = document.createElement('b'); ball.textContent = pad(n); if (drawn.length > 5) ball.className = 'extra'; balls.append(ball);
        rows.querySelectorAll('i[data-n="' + n + '"]').forEach(i => i.classList.add('hit'));
        const won = bettors.filter(([, nums]) => nums.every(x => drawn.includes(x)));
        if (drawn.length < 5) return;
        if (won.length || drawn.length >= 29) {
          clearInterval(timer); busy = false; sync();
          won.forEach(([name]) => rows.children[bettors.findIndex(b => b[0] === name)].classList.add('win'));
          out.textContent = !won.length ? S['No winner after the extra balls.'] : won.some(([n]) => n === S['You']) && won.length === 1 ? S['You win! The prize is split if there are several winners.'] : won.map(w => w[0]).join(', ') + ' ' + S['wins! The prize is split if there are several winners.'];
        } else out.textContent = drawn.length === 5 ? S['Nobody has all 5 numbers yet'] + '. ' + S['Extra balls come one at a time until a bet is fully covered'] : out.textContent;
      }, 380);
    };
    sync();
  } else if (root.dataset.kind === 'mem') {
    const pool = $('.pool'), N = 32; let blocks, ids;
    const reset = () => { blocks = [[4, 'A'], [3, 0], [5, 'B'], [6, 0], [3, 'C'], [2, 0], [4, 'D'], [5, 0]].map(([size, id]) => ({ size, id })); out.textContent = ''; draw(); };
    const draw = flash => {
      pool.textContent = '';
      blocks.forEach((b, i) => { const e = document.createElement(b.id ? 'button' : 'div'); e.className = b.id ? 'used' : 'hole'; if (b.id) { e.type = 'button'; e.textContent = b.id; e.title = S['Click an allocated block to free it']; e.onclick = () => { out.textContent = S['Freed {id}'].replace('{id}', b.id); b.id = 0; for (let k = blocks.length - 2; k >= 0; k--) if (!blocks[k].id && !blocks[k + 1].id) { blocks[k].size += blocks[k + 1].size; blocks.splice(k + 1, 1); } draw(); }; } else e.textContent = b.size; const sm = document.createElement('small'); if (b.id) sm.textContent = b.size; e.append(sm); e.style.gridColumn = 'span ' + b.size; if (i === flash) e.classList.add('hit'); pool.append(e); });
      const free = blocks.filter(b => !b.id), used = N - free.reduce((a, b) => a + b.size, 0);
      $('.stats').textContent = S['Used'] + ': ' + used + '   ' + S['Free'] + ': ' + (N - used) + '   ' + S['Largest hole'] + ': ' + Math.max(0, ...free.map(b => b.size)) + '   ' + S['Holes'] + ': ' + free.length;
    };
    $('.go').onclick = () => {
      const n = Math.max(1, Math.min(16, +$('.size input').value || 1)), fit = root.querySelector('input[type=radio]:checked').value;
      const holes = blocks.map((b, i) => [b, i]).filter(([b]) => !b.id && b.size >= n);
      if (!holes.length) { out.textContent = S['No free hole holds {n} blocks (largest hole: {m})'].replace('{n}', n).replace('{m}', Math.max(0, ...blocks.filter(b => !b.id).map(b => b.size))); return; }
      const [b, i] = fit === 'first' ? holes[0] : holes.reduce((p, c) => (fit === 'best' ? c[0].size < p[0].size : c[0].size > p[0].size) ? c : p);
      const used = new Set(blocks.map(x => x.id)); let id; for (let c = 0; c < 26; c++) { const l = String.fromCharCode(65 + (ids = ((ids ?? 3) + 1) % 26)); if (!used.has(l)) { id = l; break; } }
      const at = blocks.slice(0, i).reduce((a, x) => a + x.size, 0);
      blocks.splice(i, 1, { size: n, id }, ...(b.size > n ? [{ size: b.size - n, id: 0 }] : []));
      out.textContent = S['Allocated {id} ({n} blocks) with {s} at block {at}'].replace('{id}', id).replace('{n}', n).replace('{s}', S[{ first: 'First Fit', best: 'Best Fit', worst: 'Worst Fit' }[fit]]).replace('{at}', at + 1);
      draw(i);
    };
    $('.rs2').onclick = reset; reset();
  } else if (root.dataset.kind === 'dog') {
    const stage = $('.stage'), sp = $('.sprite'), FW = 150, FH = 105;
    let x = 40, tx = null, dir = 1, last = performance.now(), still = last, t0 = last;
    const frame = (row, n, ms) => { sp.style.backgroundPosition = '-' + Math.floor((performance.now() - t0) / ms) % n * FW + 'px -' + row * FH + 'px'; };
    stage.onpointermove = stage.onpointerdown = e => { tx = e.clientX - stage.getBoundingClientRect().left - FW / 2; still = performance.now(); };
    (function tick(now) {
      if (stage.getBoundingClientRect().width) {
        const dt = Math.min(.05, (now - last) / 1000), w = stage.clientWidth - FW; tx = tx === null ? null : Math.max(0, Math.min(w, tx));
        if (tx !== null && Math.abs(tx - x) > 14) { dir = tx > x ? 1 : -1; x += dir * Math.min(Math.abs(tx - x), 300 * dt); frame(0, 8, 70); }
        else if (now - still > 3000) frame(1, 3, 500); else frame(2, 6, 160);
        sp.style.transform = 'translateX(' + x + 'px) scaleX(' + dir + ')';
      }
      last = now; requestAnimationFrame(tick);
    })(last);

  } else if (root.dataset.kind === 'lst') {
    const body = $('tbody'), tl = $('.tl'), T = $('.T'), COL = ['#22d3ee', '#ffb224', '#ff4d8d', '#a78bfa', '#4ade80', '#60a5fa'];
    const EX = [[[[2, 4, 4], [5, 10, 10]], 20], [[[2, 4, 4], [1, 6, 6], [3, 12, 12]], 12], [[[3, 8, 4], [3, 8, 4], [2, 8, 6]], 16]];
    const clamp = (v, a, b) => Math.max(a, Math.min(b, Math.round(+v) || a));
    const row = (c, p, d) => { const tr = document.createElement('tr'); tr.innerHTML = '<th></th>' + [c, p, d].map(v => '<td><input type="number" min="1" max="2048" value="' + v + '"></td>').join('') + '<td><button type="button" class="rm" aria-label="' + S['Remove'] + '" title="' + S['Remove'] + '">×</button></td>'; tr.querySelector('.rm').onclick = () => { if (body.children.length > 1) { tr.remove(); run(); } }; body.append(tr); };
    const run = () => {
      [...body.children].forEach((tr, i) => { tr.firstChild.textContent = String.fromCharCode(65 + i); tr.firstChild.style.color = COL[i]; });
      const tasks = [...body.children].map(tr => { const v = [...tr.querySelectorAll('input')].map(x => clamp(x.value, 1, 2048)); return { c: v[0], p: v[1], d: v[2] }; });
      const r = lst(tasks, clamp(T.value, 1, 120)); tl.textContent = '';
      [...r.sched].forEach((ch, i) => { const k = ch.toUpperCase().charCodeAt(0) - 65, e = document.createElement('span'); e.className = 'c' + (ch === '.' ? ' idle' : ch === ch.toLowerCase() ? ' late' : ''); if (ch !== '.') e.style.background = COL[k]; e.textContent = ch === '.' ? '' : ch.toUpperCase(); e.title = 't=' + i; e.style.setProperty('--i', Math.min(i, 60) * 20); const s = document.createElement('small'); s.textContent = i % 5 === 0 ? i : ''; e.append(s); tl.append(e); });
      out.textContent = S['Context switches'] + ': ' + r.cs + '   ' + S['Preemptions'] + ': ' + r.pre;
    };
    root.addEventListener('input', run);
    $('.add').onclick = () => { if (body.children.length < 6) { row(1, 6, 6); run(); } };
    root.querySelectorAll('.ex').forEach(b => b.onclick = () => { const [ts, t] = EX[+b.dataset.ex]; body.textContent = ''; ts.forEach(x => row(...x)); T.value = t; run(); });
    root.querySelector('.ex').click();

  } else if (root.dataset.kind === 'sm4') {
    const kI = $('.k'), pI = $('.p'), ct = $('.ct'), cmp = $('.cmp'), rks = $('.rks'), OFF = '0123456789ABCDEFFEDCBA9876543210', OFFC = '681EDF34D206965E86B3E94F536E4246';
    const words = h => /^[0-9a-fA-F]{32}$/.test(h) ? [0, 1, 2, 3].map(i => parseInt(h.slice(8 * i, 8 * i + 8), 16) >>> 0) : null;
    const bytes = ws => ws.flatMap(w => [w >>> 24, w >>> 16 & 255, w >>> 8 & 255, w & 255]), hx = b => b.toString(16).padStart(2, '0').toUpperCase();
    const rand = () => [...Array(32)].map(() => Math.floor(Math.random() * 16).toString(16)).join('').toUpperCase();
    let timer;
    const cells = (b, ref) => '<span class="by">' + b.map((v, i) => '<i' + (ref && ref[i] !== v ? ' class="d"' : '') + '>' + hx(v) + '</i>').join('') + '</span>';
    const update = () => {
      cmp.textContent = ''; const k = words(kI.value), p = words(pI.value);
      if (!k || !p) { ct.textContent = ''; $('.ok').textContent = ''; out.textContent = S[SM4_ERR]; return null; }
      out.textContent = ''; const c = bytes(sm4enc(sm4keys(k), p)); ct.textContent = c.map(hx).join('');
      $('.ok').textContent = kI.value.toUpperCase() === OFF && pI.value.toUpperCase() === OFF && ct.textContent === OFFC ? '✓ ' + S['Matches the official SM4 test vector'] : '';
      return { k, p, rk: sm4keys(k) };
    };
    const SM4_ERR = 'Enter 32 hex digits for the key and the plaintext, and a mask from 01 to FF';
    kI.oninput = pI.oninput = update; $('.rnd').onclick = () => { kI.value = rand(); update(); };
    $('.go').onclick = () => {
      const s = update(), m = parseInt($('.fm').value, 16); if (!s || !(m >= 1 && m <= 255)) { out.textContent = S[SM4_ERR]; return; }
      const r = +$('.fr').value, j = +$('.fb').value, c = bytes(sm4enc(s.rk, s.p)), f = bytes(sm4enc(s.rk, s.p, { r, m: (m << (24 - 8 * j)) >>> 0 })), x = c.map((v, i) => v ^ f[i]);
      cmp.innerHTML = '<div><em>' + S['Correct'] + '</em>' + cells(c) + '</div><div><em>' + S['Faulty'] + '</em>' + cells(f, c) + '</div><div><em>' + S['Difference'] + '</em>' + cells(x, x.map(() => 0)) + '</div>';
    };
    $('.atk').onclick = () => {
      clearInterval(timer); const s = update(); if (!s) return; rks.textContent = ''; const cell = {};
      for (let r = 31; r >= 28; r--) { const row = document.createElement('div'); row.innerHTML = '<em>rk' + r + '</em>'; for (let j = 0; j < 4; j++) { const e = document.createElement('i'); e.textContent = '256'; row.append(e); cell[r + '' + j] = e; } rks.append(row); }
      const g = sm4attack(s.rk, s.p); let n = 0;
      timer = setInterval(() => {
        const st = g.next();
        if (st.done) { clearInterval(timer); const hexk = st.value.map(hex8).join('').toUpperCase(); out.textContent = (hexk === kI.value.toUpperCase() ? S['Master key recovered'] + ': ' + hexk + ' ✓' : S['The recovered key does not match']) + '  (' + n + ' ' + S['faults used'] + ')'; return; }
        const v = st.value, e = cell[v.r + '' + v.j];
        if (v.done !== undefined) { e.textContent = hx(v.done); e.className = 'ok'; } else { n++; e.textContent = v.count; }
      }, 90);
    };
    update();
  } else if (root.dataset.kind === 'ecg') {
    const X = root.dataset.x.split(',').map(Number), fs = +root.dataset.fs, win = +root.dataset.win, svg = $('.ecgsvg'), pos = $('.pos'), nz = $('.nz'), th = $('.th'), tabs = [...root.querySelectorAll('.stg')];
    let seed = 7; const noise = Array.from(X, () => { const r = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296; return r() + r() + r() - 1.5; });
    let st = 0;
    const draw = () => {
      const o = pos ? +pos.value : 0, w = X.slice(o, o + win), lo = Math.min(...w), hi = Math.max(...w), amp = (hi - lo) * .3 * nz.value / 100;
      const x = w.map((v, i) => v + amp * noise[o + i]), r = ecgpt(x, fs, th.value / 100), sig = Array.from([x, r.bp, r.der, r.sq, r.mwi][st]);
      const a = Math.min(...sig), b = Math.max(...sig), px = i => i / (sig.length - 1) * 640, py = v => 14 + (1 - (v - a) / ((b - a) || 1)) * 180;
      let h = ''; for (let s = 0; s * fs < sig.length; s++) h += '<path d="M' + px(s * fs) + ' 0V204" stroke="#1c2a52"/><text x="' + (px(s * fs) + 3) + '" y="216" fill="#8fa0c7" font-size="10">' + s + ' s</text>';
      h += '<polyline fill="none" stroke="#22d3ee" stroke-width="2" stroke-linejoin="round" points="' + sig.map((v, i) => px(i).toFixed(1) + ',' + py(v).toFixed(1)).join(' ') + '"/>';
      if (st === 4) h += '<path d="M0 ' + py(r.level) + 'H640" stroke="#ffb224" stroke-dasharray="6 5"/>';
      for (const i of r.beats) h += '<path d="M' + px(i) + ' 8V204" stroke="#ff4d8d" stroke-opacity=".55"/><circle cx="' + px(i) + '" cy="' + (st === 0 ? py(x[i]) : 10) + '" r="5" fill="#ff4d8d"/>';
      svg.innerHTML = h;
      out.textContent = r.beats.length ? S['Heart rate'] + ': ' + Math.round(r.bpm) + ' ' + S['bpm'] + '   (' + r.beats.length + ' ' + S['beats'] + ')' : S['No beats found'];
    };
    tabs.forEach(t => t.onclick = () => { st = +t.dataset.st; tabs.forEach(u => u.setAttribute('aria-pressed', u === t)); draw(); });
    root.addEventListener('input', draw); draw();
  } else {
    const svg = $('.ringsvg'), log = $('.log'), src = $('.src'), dst = $('.dst'), N = 4, names = 'ABCD', cx = 130, cy = 120, R = 82;
    const pos = i => [cx + R * Math.sin(i * Math.PI / 2), cy - R * Math.cos(i * Math.PI / 2)];
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const say = (k, v = {}) => { const li = document.createElement('li'); li.textContent = Object.entries(v).reduce((s, [a, b]) => s.replace('{' + a + '}', b), S[k]); log.append(li); while (log.children.length > 7) log.firstChild.remove(); };
    const ns = 'http://www.w3.org/2000/svg', mk = (tag, a, p = svg) => { const e = document.createElementNS(ns, tag); for (const k in a) e.setAttribute(k, a[k]); p.append(e); return e; };
    mk('circle', { cx, cy, r: R, fill: 'none', stroke: '#1c2a52', 'stroke-width': 3 });
    const circles = [...Array(N)].map((_, i) => { const [x, y] = pos(i); const c = mk('circle', { cx: x, cy: y, r: 22, fill: '#0d1326', stroke: '#22d3ee', 'stroke-width': 2 }); const t = mk('text', { x, y: y + 6, 'text-anchor': 'middle', fill: '#e8edff', 'font-size': 17, 'font-weight': 800 }); t.textContent = names[i]; return c; });
    const mover = (g, i, off = 0) => { const [x, y] = pos(i); g.style.transform = 'translate(' + (x + off) + 'px,' + (y - 34 + off) + 'px)'; };
    const tokG = mk('g', { style: 'transition:transform .45s' }); mk('circle', { r: 8, fill: '#ffb224', style: 'filter:drop-shadow(0 0 6px #ffb224)' }, tokG);
    const pkG = mk('g', { style: 'transition:transform .45s;opacity:0' }), pkR = mk('rect', { x: -19, y: -10, width: 38, height: 20, rx: 5, fill: '#22d3ee' }, pkG), pkT = mk('text', { y: 4, 'text-anchor': 'middle', fill: '#06101c', 'font-size': 11, 'font-weight': 800 }, pkG);
    const flash = (i, c) => { circles[i].setAttribute('stroke', c); circles[i].setAttribute('stroke-width', 5); setTimeout(() => { circles[i].setAttribute('stroke', '#22d3ee'); circles[i].setAttribute('stroke-width', 2); }, 900); };
    const pk = (i, label, c) => { pkT.textContent = label; pkR.setAttribute('fill', c); pkG.style.opacity = 1; mover(pkG, i, 0); };
    let at = 0, lost = false, busy = false; const queue = [];
    const fillDst = () => { const s = +src.value; dst.textContent = ''; for (let i = 0; i < N; i++) if (i !== s) dst.append(new Option(names[i], i)); dst.append(new Option(S['Everyone (broadcast)'], 'all')); };
    names.split('').forEach((n, i) => src.append(new Option(n, i))); src.onchange = fillDst; fillDst();
    mover(tokG, 0);
    async function transmit(j) {
      const who = j.dst === 'all' ? S['everyone'] : names[j.dst];
      say('{a} has the token and sends to {b}', { a: names[j.src], b: who }); mover(tokG, j.src, 0); tokG.style.opacity = 0;
      let status = 'ACK'; pk(j.src, 'MSG', '#22d3ee'); await sleep(600);
      for (let k = 1; k <= N; k++) {
        const n = (j.src + k) % N; mover(pkG, n); await sleep(650);
        if (n === j.src) break;
        if (j.dst === 'all' || +j.dst === n) {
          if (j.bad) { status = 'NAK'; flash(n, '#ff4d8d'); say('{n}: CRC32 does not match, marks NAK', { n: names[n] }); pkR.setAttribute('fill', '#ff4d8d'); pkT.textContent = 'NAK'; }
          else { flash(n, '#4ade80'); say('{n}: CRC32 ok, copies the message', { n: names[n] }); pkT.textContent = 'ACK'; pkR.setAttribute('fill', '#4ade80'); }
        }
      }
      if (status === 'NAK') { say('{a} receives NAK and sends the message again', { a: names[j.src] }); j.bad = false; await sleep(500); return transmit(j); }
      say('{a} receives ACK, releases the token', { a: names[j.src] }); await sleep(500); pkG.style.opacity = 0; tokG.style.opacity = 1; at = j.src;
    }
    (async function loop() {
      for (;;) {
        if (!svg.getClientRects().length || lost) { await sleep(300); continue; }
        const j = queue.findIndex(q => q.src === at);
        if (j >= 0) { busy = true; await transmit(queue.splice(j, 1)[0]); busy = false; }
        await sleep(550); if (lost) continue; at = (at + 1) % N; mover(tokG, at);
      }
    })();
    $('.go').onclick = () => { const s = +src.value; queue.push({ src: s, dst: dst.value === 'all' ? 'all' : +dst.value, bad: $('.bad').checked }); say('{a} waits for the token to send to {b}', { a: names[s], b: dst.value === 'all' ? S['everyone'] : names[+dst.value] }); };
    $('.lose').onclick = async () => {
      if (lost || busy) return; lost = true; tokG.style.opacity = 0; say('The token is lost');
      await sleep(2200); say('{a} (monitor) waited too long for the token', { a: 'A' }); await sleep(900); say('{a} creates a new token', { a: 'A' });
      at = 0; mover(tokG, 0); tokG.style.opacity = 1; lost = false;
    };
  }
}
'''
