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


INTERACTIVE = ('bets', 'memory', 'dogs', 'ring', 'lst', 'sm4', 'ecg1', 'ecg2', 'gc', 'droid', 'icobs', 'crossword', 'pallet')


def demo(key, t=lambda s: s):
    if key in INTERACTIVE:
        return interactive(key, t)
    return ''


BETS_S = ['Pick 5 numbers from 1 to 50', 'Random pick', 'Draw', 'You', 'Drawn numbers', 'Extra balls come one at a time until a bet is fully covered',
          'You win! The prize is split if there are several winners.', 'wins! The prize is split if there are several winners.', 'No winner after the extra balls.',
          'Nobody has all 5 numbers yet', 'Ana and Bruno bet at random each time', 'Same rules as the project: 5 numbers drawn, then up to 24 extra balls']
CW_PRESETS = [('5x3 lattice', ['?????', '?.?.?', '?????']), ('5x5 lattice', ['?????', '?.?.?', '?????', '?.?.?', '?????']),
              ('5x5 with a block', ['?????', '?.?.?', '?????', '?.?.?', '???.?']), ('No fill exists, watch it give up', ['??.??', '?.?.?', '?????', '?.?.?', '??.??'])]
CW_S = [n for n, _ in CW_PRESETS] + ['Grid', 'Extra words (separated by spaces)', 'Speed', 'Solve', 'Clear', 'Click a cell to turn it into a block or back',
        'Slot {s}: pattern {p}, {n} candidates', 'words placed', 'backtracks', 'Filled! Every crossing is a valid word.', 'No fill found within {n} steps. Add words or change the blocks.',
        'Same ideas as the project: Trie wildcard search, most crossings first, recursive backtracking. The word list here is a small built-in one.', 'across', 'down']
PAL_S = ['Add a box', 'Run', 'Pause', 'Speed', 'Tasks wait on semaphores', 'Tasks poll the sensors', 'Mode', 'Sensors', 'Actuators', 'Conveyor motor', 'Pusher extended', 'Lift lowered', 'Task', 'State', 'Running', 'Blocked', 'Polling',
         'Queues and semaphores', 'subscribe queue', 'write queue', 'empty', 'Pallets finished', 'Illustrative CPU load', 'Event log',
         'Measured on the real board: RAM 96% with tracing on the first build, 57% after tracing off; 14.6 mA at 48 MHz against 4.1 mA at 8 MHz. The load bar above is only an illustration of blocking against polling.']
ICOBS_S = ['Arrow keys move Pac-Man. If nothing happens, click the game once.', 'Start', 'Background', 'Hard mode (faster, smarter ghosts)', 'Lives', 'Game over. Press Start to play again.',
           'You ate every dot!', 'The maze is stored as one half and mirrored, like the project keeps only part of the map in ROM', 'Left', 'Up', 'Down', 'Right', 'Press an arrow key to start']
GC_SCREENS = [('gc-overview', 'Overview'), ('gc-stats', 'Stats'), ('gc-platinums', 'Platinums'), ('gc-social', 'Social'), ('gc-clock', 'Clock'), ('gc-calendar', 'Calendar'),
              ('gc-alarm', 'Alarm'), ('gc-art', 'Pixel art'), ('gc-white', 'White theme'), ('gc-start', 'Start'), ('gc-wifi', 'Wi-Fi setup')]
GC_HOT = [('gc-overview', 31.1, 6, 6.6, 9.2), ('gc-stats', 51.7, 6, 4, 9.2), ('gc-platinums', 57.6, 6, 5.4, 9.2), ('gc-social', 71.2, 6, 4.4, 9.2)]
GC_S = [l for _, l in GC_SCREENS] + ['A platinum arrives', 'Screens from the app with simulated data. Tap a tab on the screen or pick one below.']
DROID_CMDS = ['HI DROID', 'ATTACK', 'STOP', 'STATUS', 'WHAT WAS THAT', 'OH NO', 'OUCH', 'ROGER ROGER', 'NO', 'ASTRO DROID', 'RANDOM SOUND']
DROID_S = ['Say "Hi ESP"', 'Recognition confidence', 'Beeps (stand-ins for the sound clips)', 'Serial console', 'Type a command, for example help', 'Listening for the wake word',
           'Wake word heard: the ring turns green and command mode stays on', 'Say the wake word first', 'Candidate: {c}, confidence {p}', 'Accepted immediately: {c}',
           'Rejected: confidence {p} is below {t}', 'Low confidence, the ring turns orange: say it again ({n}/3)', 'Candidate changed from {a} to {b}', 'Confirmed three times: {c}',
           'Confirmation expired', 'The droid answers: {c}', 'Same thresholds and confirmation rules as the firmware. The real board plays Battle Droid clips, which are not hosted here.']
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
    if key == 'crossword':
        s = {k: t(k) for k in CW_S}
        npre = len(CW_PRESETS)
        return (f'<div class="play" data-kind="cw" data-s="{esc(json.dumps(s, ensure_ascii=False))}" data-g="{esc(json.dumps([g for _, g in CW_PRESETS]))}"><div class="acts">'
                f'<label class="size">{esc(s["Grid"])} <select class="pre">' + ''.join(f'<option value="{i}">{esc(s[n])}</option>' for i, (n, _) in enumerate(CW_PRESETS)) + '</select></label>'
                f'<label class="size wide">{esc(s[CW_S[npre + 1]])} <input class="xw" spellcheck="false" autocomplete="off"></label>'
                f'<label class="size">{esc(s["Speed"])} <input type="range" class="spd" min="0" max="7" value="3"></label>'
                f'<button type="button" class="go btn solid">{esc(s["Solve"])}</button><button type="button" class="clr">{esc(s["Clear"])}</button></div>'
                f'<div class="cwg"></div><p class="out" role="status" aria-live="polite"></p><p class="stats"></p><p class="hint">{esc(s['Click a cell to turn it into a block or back'])}. {esc(s[CW_S[-3]])}</p></div>')
    if key == 'pallet':
        s = {k: t(k) for k in PAL_S}
        names = ['vTaskRead', 'vTaskWrite', 'vTaskAscenseur', 'vTaskGateAndPusher', 'vTaskBoxGenerator']
        return (f'<div class="play" data-kind="pal" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="acts"><button type="button" class="add btn solid">{esc(s["Add a box"])}</button>'
                f'<button type="button" class="run">{esc(s["Pause"])}</button>'
                f'<label class="size">{esc(s["Mode"])} <select class="mode"><option value="0">{esc(s["Tasks wait on semaphores"])}</option><option value="1">{esc(s["Tasks poll the sensors"])}</option></select></label>'
                f'<label class="size">{esc(s["Speed"])} <input type="range" class="spd" min="1" max="6" value="3"></label></div>'
                f'<div class="palwrap"><svg class="palsvg" viewBox="0 0 520 160" role="img" aria-label="Palletizer"></svg></div>'
                f'<div class="io"><b>{esc(s["Sensors"])}</b>' + ''.join(f'<span data-sn="{n}">{n}</span>' for n in ('S1', 'P_OUT', 'P_BACK', 'L1', 'L_BOT', 'L_TOP')) + f'<b>{esc(s["Actuators"])}</b>' + ''.join(f'<span data-ac="{i}">{esc(s[n])}</span>' for i, n in enumerate(('Conveyor motor', 'Pusher extended', 'Lift lowered'))) + '</div>'
                f'<table class="ptask"><tr><th>{esc(s["Task"])}</th><th>{esc(s["State"])}</th></tr>' + ''.join(f'<tr data-t="{i}"><td>{n}</td><td></td></tr>' for i, n in enumerate(names)) + '</table>'
                f'<p class="stats"></p><div class="cpu"><span>{esc(s["Illustrative CPU load"])}</span><i><b></b></i></div><pre class="log" aria-live="off"></pre><p class="hint">{esc(s[PAL_S[-1]])}</p></div>')
    if key == 'icobs':
        s = {k: t(k) for k in ICOBS_S}
        pad = lambda dr, lab, sym: f'<button type="button" data-d="{dr}" aria-label="{esc(s[lab])}">{sym}</button>'
        return (f'<div class="play" data-kind="icobs" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="acts"><button type="button" class="start btn solid">{esc(s["Start"])}</button>'
                f'<button type="button" class="bgb">{esc(s["Background"])}</button><label class="chk"><input type="checkbox" class="hard"> {esc(s[ICOBS_S[3]])}</label>'
                f'<svg class="seg" viewBox="0 0 90 34" aria-label="score"></svg></div>'
                f'<canvas class="pac" width="532" height="420" tabindex="0" aria-label="Pac-Man"></canvas>'
                f'<div class="dpad">{pad("U", "Up", "▲")}{pad("L", "Left", "◀")}{pad("D", "Down", "▼")}{pad("R", "Right", "▶")}</div>'
                f'<p class="out" role="status" aria-live="polite"></p><p class="hint">{esc(s[ICOBS_S[0]])} {esc(s[ICOBS_S[7]])}.</p></div>')
    if key == 'gc':
        s = {k: t(k) for k in GC_S}
        return (f'<div class="play" data-kind="gc" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="scr nav"><img src="img/gc-overview.webp" alt="" width="1440" height="360">'
                + ''.join(f'<button type="button" class="hot" data-go="{n}" aria-label="{esc(s[dict(GC_SCREENS)[n]])}" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"></button>' for n, x, y, w, h in GC_HOT)
                + f'</div><div class="tabs">'
                + ''.join(f'<button type="button" class="stg" data-i="{n}" aria-pressed="{"true" if n == "gc-overview" else "false"}">{esc(s[l])}</button>' for n, l in GC_SCREENS)
                + f'<button type="button" class="pla">{esc(s["A platinum arrives"])}</button></div><p class="hint">{esc(s[GC_S[-1]])}</p></div>')
    if key == 'droid':
        s = {k: t(k) for k in DROID_S}
        return (f'<div class="play" data-kind="droid" data-s="{esc(json.dumps(s, ensure_ascii=False))}"><div class="dr"><svg class="led" viewBox="0 0 120 120" aria-hidden="true"></svg><div class="dctl"><div class="acts">'
                f'<button type="button" class="wake btn solid">{esc(s[DROID_S[0]])}</button>'
                f'<label class="size">{esc(s[DROID_S[1]])} <input type="range" class="conf" min="5" max="100" value="80"></label><output class="cv">0.80</output>'
                f'<label class="chk"><input type="checkbox" class="snd" checked> {esc(s[DROID_S[2]])}</label></div>'
                f'<div class="cmds">' + ''.join(f'<button type="button" data-c="{c}">{c}</button>' for c in DROID_CMDS) + '</div></div></div>'
                f'<div class="ser"><label class="size wide">{esc(s[DROID_S[3]])} <input class="cin" placeholder="{esc(s[DROID_S[4]])}" autocomplete="off" spellcheck="false"></label></div>'
                f'<ol class="log" role="log" aria-live="polite"></ol><p class="hint">{esc(s[DROID_S[-1]])}</p></div>')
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

CW_FN = r'''class Trie { constructor(){ this.r = {}; } add(w){ let n = this.r; for (const c of w) n = n[c] || (n[c] = {}); n.$ = 1; }
  search(p){ const out = [], rec = (n, i, s) => { if (i === p.length) { if (n.$) out.push(s); return; } const c = p[i]; if (c === '?') { for (const k in n) if (k !== '$') rec(n[k], i + 1, s + k); } else if (n[c]) rec(n[c], i + 1, s + c); }; rec(this.r, 0, ''); return out; } }
function cwslots(g) {
  const R = g.length, C = g[0].length, S = [];
  for (let y = 0; y < R; y++) for (let x = 0; x < C; x++) { if (g[y][x] === '.') continue;
    if ((x === 0 || g[y][x - 1] === '.') && x + 1 < C && g[y][x + 1] !== '.') { let l = 0; while (x + l < C && g[y][x + l] !== '.') l++; S.push({ y, x, dy: 0, dx: 1, l }); }
    if ((y === 0 || g[y - 1][x] === '.') && y + 1 < R && g[y + 1][x] !== '.') { let l = 0; while (y + l < R && g[y + l][x] !== '.') l++; S.push({ y, x, dy: 1, dx: 0, l }); } }
  const cells = s => [...Array(s.l)].map((_, i) => (s.y + s.dy * i) + ',' + (s.x + s.dx * i));
  S.forEach(s => { s.c = cells(s); }); S.forEach(s => { s.k = S.filter(o => o !== s && o.c.some(c => s.c.includes(c))).length; });
  return S.sort((a, b) => b.k - a.k || b.l - a.l);
}
const cwvow = w => [...w].filter(c => 'AEIOU'.includes(c)).length;
function* cwsolve(g, trie, cap) {
  const S = cwslots(g), used = new Set(); let steps = 0;
  const pat = s => s.c.map(c => { const [y, x] = c.split(','); return g[y][x] === '' ? '?' : g[y][x]; }).join('');
  function* rec(i) {
    if (i === S.length) return true;
    const s = S[i], p = pat(s), cands = trie.search(p).filter(w => !used.has(w)).sort((a, b) => cwvow(b) - cwvow(a) || (a < b ? -1 : 1));
    yield { k: 'try', s, p, n: cands.length };
    for (const w of cands) {
      const prev = s.c.map(c => { const [y, x] = c.split(','); return g[y][x]; });
      s.c.forEach((c, j) => { const [y, x] = c.split(','); g[y][x] = w[j]; }); used.add(w);
      yield { k: 'put', s, w }; if (++steps > cap) return false;
      if (yield* rec(i + 1)) return true;
      if (steps > cap) return false;
      used.delete(w); s.c.forEach((c, j) => { const [y, x] = c.split(','); g[y][x] = prev[j]; });
      yield { k: 'back', s, w };
    }
    return false;
  }
  const ok = yield* rec(0);
  return { ok, steps, slots: S.length };
}
'''

CW_WORDS = {"3": ["ACE", "ACT", "ADD", "AGE", "AGO", "AID", "AIM", "AIR", "ALL", "AND", "ANT", "ANY", "APE", "ARC", "ARE", "ARM", "ART", "ASH", "ASK", "ATE", "AWE", "BAD", "BAG", "BAN", "BAR", "BAT", "BAY", "BED", "BEE", "BET", "BIG", "BIT", "BOW", "BOX", "BOY", "BUD", "BUG", "BUS", "BUT", "BUY", "CAB", "CAN", "CAP", "CAR", "CAT", "COW", "CRY", "CUP", "CUT", "DAD", "DAY", "DEN", "DIG", "DIM", "DOG", "DOT", "DRY", "DUE", "EAR", "EAT", "EGG", "END", "EYE", "FAN", "FAR", "FAT", "FED", "FEE", "FEW", "FIG", "FIT", "FIX", "FLY", "FOG", "FOR", "FOX", "FUN", "GAP", "GAS", "GEL", "GET", "GOD", "GOT", "GUN", "GUT", "GUY", "HAD", "HAM", "HAS", "HAT", "HAY", "HER", "HID", "HIM", "HIP", "HIS", "HIT", "HOT", "HOW", "HUB", "HUG", "ICE", "INK", "INN", "ION", "ITS", "JAM", "JAR", "JAW", "JOB", "JOY", "KEY", "KID", "KIT", "LAB", "LAP", "LAW", "LAY", "LEG", "LET", "LID", "LIE", "LIP", "LOG", "LOT", "LOW", "MAD", "MAN", "MAP", "MAT", "MAY", "MEN", "MET", "MIX", "MUD", "MUG", "NAP", "NET", "NEW", "NOD", "NOR", "NOT", "NOW", "NUT", "OAK", "ODD", "OFF", "OIL", "OLD", "ONE", "OUR", "OUT", "OWL", "PAD", "PAN", "PAY", "PEA", "PEN", "PET", "PIE", "PIG", "PIN", "PIT", "POT", "PUB", "PUT", "RAD", "RAN", "RAT", "RAW", "RAY", "RED", "RIB", "RID", "RIM", "RIP", "ROD", "ROW", "RUB", "RUG", "RUN", "SAD", "SAT", "SAW", "SAY", "SEA", "SEE", "SET", "SHE", "SHY", "SIN", "SIP", "SIR", "SIT", "SIX", "SKI", "SKY", "SLY", "SON", "SPY", "SUN", "TAB", "TAG", "TAN", "TAP", "TAX", "TEA", "TEN", "THE", "TIE", "TIN", "TIP", "TOE", "TON", "TOO", "TOP", "TOY", "TRY", "TUB", "TWO", "USE", "VAN", "VAT", "WAS", "WAX", "WAY", "WEB", "WED", "WET", "WHO", "WHY", "WIN", "WIT", "WON", "YES", "YET", "YOU", "ZIP"], "4": ["ABLE", "ACID", "ALSO", "AREA", "ARMY", "ATOM", "AUNT", "BACK", "BAKE", "BALL", "BAND", "BANK", "BASE", "BATH", "BEAM", "BEAR", "BEAT", "BELL", "BELT", "BEND", "BEST", "BIKE", "BIRD", "BITE", "BLUE", "BOAT", "BODY", "BOLD", "BOLT", "BONE", "BOOK", "BOOT", "BORN", "BOSS", "BOWL", "BULB", "BURN", "BUSH", "BUSY", "CAFE", "CAKE", "CALM", "CAME", "CAMP", "CARD", "CARE", "CART", "CASE", "CASH", "CAST", "CELL", "CHIP", "CITY", "CLAY", "CLIP", "CLUB", "COAL", "COAT", "CODE", "COIN", "COLD", "COME", "COOK", "COOL", "COPY", "CORD", "CORE", "CORN", "COST", "CREW", "CROP", "CUBE", "CUTE", "DARK", "DATA", "DATE", "DAWN", "DAYS", "DEAD", "DEAF", "DEAL", "DEAR", "DEEP", "DEER", "DESK", "DIAL", "DICE", "DIET", "DIRT", "DISH", "DISK", "DOCK", "DOES", "DOME", "DONE", "DOOR", "DOSE", "DOWN", "DRAW", "DREW", "DROP", "DRUM", "DUCK", "DUST", "DUTY", "EACH", "EARN", "EASE", "EAST", "EASY", "EDGE", "ELSE", "EVEN", "EVER", "FACE", "FACT", "FAIL", "FAIR", "FALL", "FARM", "FAST", "FATE", "FEAR", "FEED", "FEEL", "FEET", "FELL", "FELT", "FERN", "FILE", "FILL", "FILM", "FIND", "FINE", "FIRE", "FIRM", "FISH", "FIVE", "FLAG", "FLAT", "FLOW", "FOAM", "FOLD", "FOLK", "FOOD", "FOOT", "FORK", "FORM", "FORT", "FOUR", "FREE", "FROM", "FUEL", "FULL", "FUND", "GAIN", "GAME", "GATE", "GEAR", "GIFT", "GIRL", "GIVE", "GLAD", "GLOW", "GOAL", "GOAT", "GOLD", "GOLF", "GOOD", "GRAB", "GRAY", "GREW", "GRID", "GRIN", "GROW", "GULF", "HAIR", "HALF", "HALL", "HAND", "HANG", "HARD", "HARM", "HATE", "HAVE", "HEAD", "HEAL", "HEAR", "HEAT", "HELD", "HELP", "HERB", "HERE", "HERO", "HIDE", "HIGH", "HILL", "HINT", "HOLD", "HOLE", "HOLY", "HOME", "HOOD", "HOOK", "HOPE", "HORN", "HOST", "HOUR", "HUGE", "HUNT", "HURT", "IDEA", "INCH", "IRON", "ITEM", "JAZZ", "JOIN", "JOKE", "JUMP", "JUNE", "JURY", "JUST", "KEEN", "KEEP", "KEPT", "KICK", "KIND", "KING", "KISS", "KNEE", "KNEW", "KNOW", "LACK", "LADY", "LAKE", "LAMP", "LAND", "LANE", "LAST", "LATE", "LAWN", "LAZY", "LEAD", "LEAF", "LEAN", "LEFT", "LEND", "LESS", "LIFE", "LIFT", "LIKE", "LIME", "LINE", "LINK", "LION", "LIST", "LIVE", "LOAD", "LOAN", "LOCK", "LOFT", "LONG", "LOOK", "LOOP", "LORD", "LOSE", "LOSS", "LOST", "LOUD", "LOVE", "LUCK", "LUNG", "MADE", "MAIL", "MAIN", "MAKE", "MALE", "MALL", "MANY", "MARK", "MASK", "MASS", "MATE", "MATH", "MEAL", "MEAN", "MEAT", "MEET", "MELT", "MENU", "MERE", "MILD", "MILK", "MILL", "MIND", "MINE", "MINT", "MISS", "MODE", "MOLD", "MOOD", "MOON", "MORE", "MOST", "MOVE", "MUCH", "MUST", "NAIL", "NAME", "NAVY", "NEAR", "NEAT", "NECK", "NEED", "NEST", "NEWS", "NEXT", "NICE", "NINE", "NODE", "NONE", "NOON", "NORM", "NOSE", "NOTE", "NOUN", "OVEN", "OVER", "PACE", "PACK", "PAGE", "PAID", "PAIN", "PAIR", "PALM", "PARK", "PART", "PASS", "PAST", "PATH", "PEAK", "PEAR", "PEEL", "PICK", "PILE", "PINE", "PINK", "PIPE", "PLAN", "PLAY", "PLOT", "PLUG", "PLUS", "POEM", "POET", "POLE", "POLL", "POND", "PONY", "POOL", "POOR", "PORT", "POSE", "POST", "POUR", "PRAY", "PULL", "PULP", "PUMP", "PURE", "PUSH", "QUIT", "RACE", "RACK", "RAIL", "RAIN", "RANK", "RARE", "RATE", "READ", "REAL", "REAR", "RELY", "RENT", "REST", "RICE", "RICH", "RIDE", "RING", "RISE", "RISK", "ROAD", "ROCK", "ROLE", "ROLL", "ROOF", "ROOM", "ROOT", "ROPE", "ROSE", "RULE", "RUSH", "SAFE", "SAGE", "SAIL", "SALT", "SAME", "SAND", "SAVE", "SEAT", "SEED", "SEEK", "SEEM", "SEEN", "SELF", "SELL", "SEND", "SENT", "SHED", "SHIP", "SHOE", "SHOP", "SHOT", "SHOW", "SHUT", "SICK", "SIDE", "SIGN", "SILK", "SING", "SINK", "SITE", "SIZE", "SKIN", "SKIP", "SLAM", "SLIM", "SLIP", "SLOW", "SNAP", "SNOW", "SOAP", "SOIL", "SOLD", "SOLE", "SOME", "SONG", "SOON", "SORT", "SOUL", "SOUP", "SPIN", "SPOT", "STAR", "STAY", "STEM", "STEP", "STIR", "STOP", "SUCH", "SUIT", "SURE", "SWIM", "TAIL", "TAKE", "TALE", "TALK", "TALL", "TANK", "TAPE", "TASK", "TEAM", "TEAR", "TELL", "TEND", "TENT", "TERM", "TEST", "TEXT", "THAN", "THAT", "THEM", "THEN", "THEY", "THIN", "THIS", "THUS", "TIDE", "TIDY", "TILE", "TILL", "TIME", "TINY", "TIRE", "TOAD", "TOLD", "TOLL", "TOMB", "TONE", "TOOK", "TOOL", "TORN", "TOUR", "TOWN", "TRAP", "TREE", "TRIM", "TRIP", "TRUE", "TUBE", "TUNE", "TURN", "TWIN", "TYPE", "UNIT", "UPON", "URGE", "USED", "USER", "VAST", "VERY", "VIEW", "VINE", "VOID", "VOTE", "WAGE", "WAIT", "WAKE", "WALK", "WALL", "WANT", "WARM", "WARN", "WASH", "WAVE", "WEAK", "WEAR", "WEEK", "WELL", "WENT", "WERE", "WEST", "WHAT", "WHEN", "WHOM", "WIDE", "WIFE", "WILD", "WILL", "WIND", "WINE", "WING", "WIRE", "WISE", "WISH", "WITH", "WOOD", "WOOL", "WORD", "WORE", "WORK", "WORM", "WORN", "WRAP", "YARD", "YARN", "YEAR", "YELL", "ZERO", "ZONE"], "5": ["ABOUT", "ABOVE", "ABUSE", "ACTOR", "ADAPT", "ADMIT", "ADOPT", "ADULT", "AFTER", "AGAIN", "AGENT", "AGREE", "AHEAD", "ALARM", "ALBUM", "ALERT", "ALIKE", "ALIVE", "ALLOW", "ALONE", "ALONG", "ALTER", "AMONG", "ANGEL", "ANGER", "ANGLE", "ANGRY", "APART", "APPLE", "APPLY", "ARENA", "ARGUE", "ARISE", "ARMOR", "ASIDE", "ASSET", "AUDIO", "AVOID", "AWAKE", "AWARD", "AWARE", "BADLY", "BAKER", "BASIC", "BASIS", "BEACH", "BEGAN", "BEGIN", "BEING", "BELOW", "BENCH", "BIRTH", "BLACK", "BLADE", "BLAME", "BLANK", "BLAST", "BLAZE", "BLEED", "BLEND", "BLESS", "BLIND", "BLOCK", "BLOOD", "BLOOM", "BOARD", "BOAST", "BONUS", "BOOST", "BOOTH", "BOUND", "BRAIN", "BRAND", "BRASS", "BRAVE", "BREAD", "BREAK", "BREED", "BRICK", "BRIDE", "BRIEF", "BRING", "BROAD", "BROKE", "BROWN", "BRUSH", "BUILD", "BUILT", "BUNCH", "BURST", "BUYER", "CABIN", "CABLE", "CANDY", "CARRY", "CARVE", "CATCH", "CAUSE", "CHAIN", "CHAIR", "CHALK", "CHARM", "CHART", "CHASE", "CHEAP", "CHECK", "CHEEK", "CHEER", "CHESS", "CHEST", "CHIEF", "CHILD", "CHILL", "CHINA", "CHIPS", "CHOIR", "CHOSE", "CHUNK", "CIVIL", "CLAIM", "CLASS", "CLEAN", "CLEAR", "CLERK", "CLICK", "CLIFF", "CLIMB", "CLOCK", "CLOSE", "CLOTH", "CLOUD", "CLOWN", "COACH", "COAST", "COULD", "COUNT", "COURT", "COVER", "CRACK", "CRAFT", "CRANE", "CRASH", "CRAWL", "CRAZY", "CREAM", "CRIME", "CRISP", "CROSS", "CROWD", "CROWN", "CRUEL", "CRUSH", "CURVE", "CYCLE", "DAILY", "DAIRY", "DANCE", "DEALT", "DEATH", "DEBUT", "DELAY", "DEPTH", "DEVIL", "DIARY", "DIRTY", "DOUBT", "DOZEN", "DRAFT", "DRAIN", "DRAMA", "DRANK", "DRAWN", "DREAM", "DRESS", "DRIED", "DRIFT", "DRILL", "DRINK", "DRIVE", "DROVE", "EAGER", "EAGLE", "EARLY", "EARTH", "EIGHT", "ELBOW", "ELECT", "ELITE", "EMPTY", "ENEMY", "ENJOY", "ENTER", "ENTRY", "EQUAL", "ERROR", "ESSAY", "EVENT", "EVERY", "EXACT", "EXIST", "EXTRA", "FAITH", "FALSE", "FANCY", "FAULT", "FEAST", "FENCE", "FEVER", "FIBER", "FIELD", "FIFTH", "FIFTY", "FIGHT", "FINAL", "FIRST", "FLAME", "FLASH", "FLEET", "FLESH", "FLOAT", "FLOOD", "FLOOR", "FLOUR", "FLUID", "FLUSH", "FOCUS", "FORCE", "FORGE", "FORTH", "FORTY", "FORUM", "FOUND", "FRAME", "FRANK", "FRAUD", "FRESH", "FRONT", "FROST", "FRUIT", "FULLY", "FUNNY", "GHOST", "GIANT", "GIVEN", "GLASS", "GLOBE", "GLORY", "GLOVE", "GRACE", "GRADE", "GRAIN", "GRAND", "GRANT", "GRAPE", "GRAPH", "GRASP", "GRASS", "GRAVE", "GREAT", "GREEN", "GREET", "GRIEF", "GRILL", "GRIND", "GROSS", "GROUP", "GROWN", "GUARD", "GUESS", "GUEST", "GUIDE", "HABIT", "HAPPY", "HARSH", "HEART", "HEAVY", "HEDGE", "HELLO", "HENCE", "HONEY", "HONOR", "HORSE", "HOTEL", "HOUSE", "HUMAN", "HUMOR", "HURRY", "IDEAL", "IMAGE", "IMPLY", "INDEX", "INNER", "INPUT", "IRONY", "ISSUE", "IVORY", "JEANS", "JOINT", "JUDGE", "JUICE", "KNIFE", "KNOCK", "KNOWN", "LABEL", "LABOR", "LARGE", "LASER", "LATER", "LAUGH", "LAYER", "LEARN", "LEASE", "LEAST", "LEAVE", "LEGAL", "LEMON", "LEVEL", "LIGHT", "LIMIT", "LINEN", "LIVER", "LOBBY", "LOCAL", "LOGIC", "LOOSE", "LOVER", "LOWER", "LOYAL", "LUCKY", "LUNCH", "MAGIC", "MAJOR", "MAKER", "MARCH", "MATCH", "MAYBE", "MAYOR", "MEANT", "MEDAL", "MEDIA", "MERIT", "METAL", "METER", "MIGHT", "MINOR", "MINUS", "MIXED", "MODEL", "MONEY", "MONTH", "MORAL", "MOTOR", "MOUNT", "MOUSE", "MOUTH", "MOVIE", "MUSIC", "NAKED", "NERVE", "NEVER", "NEWLY", "NIGHT", "NOBLE", "NOISE", "NORTH", "NOVEL", "NURSE", "OCCUR", "OCEAN", "OFFER", "OFTEN", "OLIVE", "ONION", "OPERA", "ORBIT", "ORDER", "ORGAN", "OTHER", "OUGHT", "OUTER", "OWNER", "PAINT", "PANEL", "PANIC", "PAPER", "PARTY", "PASTA", "PATCH", "PAUSE", "PEACE", "PEARL", "PHASE", "PHONE", "PHOTO", "PIANO", "PIECE", "PILOT", "PITCH", "PIZZA", "PLACE", "PLAIN", "PLANE", "PLANT", "PLATE", "PLAZA", "POINT", "POLAR", "PORCH", "POUND", "POWER", "PRESS", "PRICE", "PRIDE", "PRIME", "PRINT", "PRIOR", "PRIZE", "PROOF", "PROUD", "PROVE", "PULSE", "PUNCH", "PUPIL", "QUEEN", "QUEST", "QUICK", "QUIET", "QUITE", "QUOTE", "RADIO", "RAISE", "RANGE", "RAPID", "RATIO", "REACH", "REACT", "READY", "REALM", "REBEL", "REFER", "RELAX", "REPLY", "RIDER", "RIDGE", "RIFLE", "RIGHT", "RIGID", "RISKY", "RIVAL", "RIVER", "ROAST", "ROBIN", "ROBOT", "ROCKY", "ROMAN", "ROUGH", "ROUND", "ROUTE", "ROYAL", "RURAL", "SAINT", "SALAD", "SAUCE", "SCALE", "SCARE", "SCENE", "SCOPE", "SCORE", "SCOUT", "SCREW", "SENSE", "SERVE", "SEVEN", "SHADE", "SHAKE", "SHALL", "SHAPE", "SHARE", "SHARP", "SHEEP", "SHEET", "SHELF", "SHELL", "SHIFT", "SHINE", "SHIRT", "SHOCK", "SHOOT", "SHORE", "SHORT", "SHOWN", "SIGHT", "SILLY", "SINCE", "SIXTH", "SIXTY", "SKILL", "SKIRT", "SLEEP", "SLICE", "SLIDE", "SLOPE", "SMALL", "SMART", "SMELL", "SMILE", "SMOKE", "SNAKE", "SOLAR", "SOLID", "SOLVE", "SORRY", "SOUND", "SOUTH", "SPACE", "SPARE", "SPEAK", "SPEED", "SPELL", "SPEND", "SPICE", "SPILL", "SPINE", "SPLIT", "SPOKE", "SPORT", "SPRAY", "SQUAD", "STACK", "STAFF", "STAGE", "STAIR", "STAKE", "STAMP", "STAND", "STARE", "START", "STATE", "STEAK", "STEAL", "STEAM", "STEEL", "STEEP", "STICK", "STILL", "STOCK", "STONE", "STOOD", "STORE", "STORM", "STORY", "STOVE", "STRIP", "STUCK", "STUDY", "STUFF", "STYLE", "SUGAR", "SUITE", "SUPER", "SWEET", "SWEPT", "SWIFT", "SWING", "SWORD", "TABLE", "TASTE", "TEACH", "TEASE", "TEETH", "THANK", "THEME", "THERE", "THICK", "THING", "THINK", "THIRD", "THOSE", "THREE", "THREW", "THROW", "THUMB", "TIGER", "TIGHT", "TIMER", "TIRED", "TITLE", "TOAST", "TODAY", "TOKEN", "TOOTH", "TOPIC", "TOTAL", "TOUCH", "TOUGH", "TOWEL", "TOWER", "TOXIC", "TRACE", "TRACK", "TRADE", "TRAIL", "TRAIN", "TRAIT", "TREAT", "TREND", "TRIAL", "TRIBE", "TRICK", "TRIED", "TROOP", "TRUCK", "TRULY", "TRUNK", "TRUST", "TRUTH", "TWICE", "TWIST", "UNCLE", "UNDER", "UNION", "UNITY", "UNTIL", "UPPER", "UPSET", "URBAN", "USAGE", "USUAL", "VALID", "VALUE", "VALVE", "VIDEO", "VIRUS", "VISIT", "VITAL", "VOCAL", "VOICE", "VOTER", "WAGON", "WAIST", "WASTE", "WATCH", "WATER", "WEIGH", "WEIRD", "WHALE", "WHEAT", "WHEEL", "WHERE", "WHICH", "WHILE", "WHITE", "WHOLE", "WHOSE", "WIDOW", "WIDTH", "WOMAN", "WORLD", "WORRY", "WORSE", "WORST", "WORTH", "WOULD", "WOUND", "WRIST", "WRITE", "WRONG", "YACHT", "YOUNG", "YOUTH"]}

PAL_FN = r'''function palSim() {
  const s = { tick: 0, boxes: [], conv: true, pusher: 0, pT: 0, platform: false, lift: 0, lT: 0, pallet: 0, full: 0, done: 0, subQ: [], subs: [], cmdQ: [], sem: { gp: false, asc: false }, gp: 'S1', asc: 'L1', log: [], hist: [], state: {}, use: {} };
  const sensor = id => ({ S1: s.boxes.some(b => b.x === 7), P_OUT: s.pusher === 2, P_BACK: s.pusher === 0, L1: s.platform && s.lift === 0, L_BOT: s.lift === 2, L_TOP: s.lift === 0 })[id];
  const say = m => { s.log.push('[' + s.tick + '] ' + m); if (s.log.length > 9) s.log.shift(); };
  const NEXT = {
    gp: { S1: ['push', 'P_OUT', 'OUT'], OUT: ['retract', 'P_BACK', 'BACK'], BACK: [null, 'S1', 'S1'] },
    asc: { L1: ['lower', 'L_BOT', 'DOWN'], DOWN: ['raise', 'L_TOP', 'UP'], UP: [null, 'L1', 'L1'] } };
  const subscribe = (who, id) => { s.subQ.push({ who, id }); say((who === 'gp' ? 'GateAndPusher' : 'Ascenseur') + ': xQueueSend(xSubcribeQueue, ' + id + '), xSemaphoreTake -> Blocked'); };
  const run = who => {
    const [cmd, sub, nxt] = NEXT[who][s[who]]; s[who] = nxt; s.use[who] += 2;
    if (cmd) { s.cmdQ.push(cmd); say((who === 'gp' ? 'GateAndPusher' : 'Ascenseur') + ': command "' + cmd + '" -> write queue'); }
    subscribe(who, sub);
  };
  s.init = () => { subscribe('gp', 'S1'); subscribe('asc', 'L1'); };
  s.step = (period, polling) => {
    s.use = { read: 0, write: 0, asc: 0, gp: 0, gen: 0 }; 
    if (s.tick % period === 0 && !s.boxes.some(b => b.x === 0)) { s.boxes.push({ x: 0 }); s.use.gen += 1; say('BoxGenerator: vTaskDelayUntil, new box'); }
    s.addNow && ((s.addNow = false), !s.boxes.some(b => b.x === 0) && (s.boxes.push({ x: 0 }), s.use.gen += 1));
    s.use.read += 1;
    if (polling) {
      for (const who of ['gp', 'asc']) { s.use[who] += 3; const sub = s.subQ.find(q => q.who === who) || s.subs.find(q => q.who === who); if (!sub) continue; if (sensor(sub.id)) { s.subQ = s.subQ.filter(q => q !== sub); s.subs = s.subs.filter(q => q !== sub); run(who); } }
    } else {
      s.subs.push(...s.subQ); s.subQ = [];
      for (const sub of [...s.subs]) if (sensor(sub.id)) { s.subs.splice(s.subs.indexOf(sub), 1); s.sem[sub.who] = true; s.use.read += 1; say('vTaskRead: ' + sub.id + ' -> xSemaphoreGive(' + (sub.who === 'gp' ? 'xSemGateAndPusher' : 'xSemAscenseur') + ')'); }
    }
    while (s.cmdQ.length) { const c = s.cmdQ.shift(); s.use.write += 1; say('vTaskWrite: UART DMA frame "' + c + '"'); if (c === 'push') { s.conv = false; s.pT = 2; } else if (c === 'retract') { s.pT = 0; s.conv = true; } else if (c === 'lower') s.lT = 2; else s.lT = 0; }
    if (!polling) for (const who of ['asc', 'gp']) if (s.sem[who]) { s.sem[who] = false; run(who); }
    if (s.pusher !== s.pT) { s.pusher += Math.sign(s.pT - s.pusher); if (s.pusher === 2) { const b = s.boxes.find(b => b.x === 7); if (b && !s.platform && s.lift === 0) { s.boxes.splice(s.boxes.indexOf(b), 1); s.platform = true; } } }
    if (s.lift !== s.lT) { s.lift += Math.sign(s.lT - s.lift); if (s.lift === 2 && s.platform) { s.platform = false; s.pallet++; if (s.pallet === 4) { s.full = 3; say('Pallet full: removed'); } } }
    if (s.full && --s.full === 0) { s.pallet = 0; s.done++; }
    if (s.conv) for (const b of [...s.boxes].sort((a, c) => c.x - a.x)) if (b.x < 7 && !s.boxes.some(o => o.x === b.x + 1)) b.x++;
    const total = Object.values(s.use).reduce((a, c) => a + c, 0); s.cpu = Math.min(100, total * 10);
    s.hist.push({ ...s.use }); if (s.hist.length > 48) s.hist.shift(); s.tick++;
  };
  s.sensor = sensor; s.init();
  return s;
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

JS = PAL_FN + LST_FN + SM4_FN + ECG_FN + CW_FN + 'const CWW = ' + json.dumps(CW_WORDS) + ';\n' + r'''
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




  } else if (root.dataset.kind === 'cw') {
    const PRE = JSON.parse(root.dataset.g), grid = $('.cwg'), stats = $('.stats'), pre = $('.pre'), spd = $('.spd'), RATE = [2, 5, 12, 30, 80, 250, 800, 4000];
    const base = new Trie(); for (const n in CWW) CWW[n].forEach(w => base.add(w));
    let g, gen = null, timer = null, cur = null, placed = 0, backs = 0, cells = [];
    const load = () => { stop(); g = PRE[+pre.value].map(r => [...r].map(c => c === '.' ? '.' : '')); placed = backs = 0; cur = null; out.textContent = ''; stats.textContent = ''; build(); };
    const stop = () => { clearInterval(timer); gen = null; };
    const build = () => {
      grid.textContent = ''; grid.style.gridTemplateColumns = 'repeat(' + g[0].length + ',max-content)'; cells = [];
      g.forEach((row, y) => row.forEach((c, x) => { const b = document.createElement('button'); b.type = 'button'; b.onclick = () => { if (gen) return; g[y][x] = g[y][x] === '.' ? '' : '.'; paint(); }; grid.append(b); cells.push(b); }));
      paint();
    };
    const paint = flash => g.forEach((row, y) => row.forEach((c, x) => { const b = cells[y * g[0].length + x]; b.className = c === '.' ? 'blk' : ''; b.textContent = c === '.' ? '' : c; if (cur && cur.c.includes(y + ',' + x)) b.classList.add(flash || 'cur'); }));
    const show = () => { stats.textContent = placed + ' ' + S['words placed'] + '   ' + backs + ' ' + S['backtracks']; };
    $('.go').onclick = () => {
      stop(); g.forEach(r => r.forEach((c, i) => { if (c !== '.') r[i] = ''; })); placed = backs = 0; out.textContent = '';
      const trie = new Trie(); for (const n in CWW) CWW[n].forEach(w => trie.add(w)); (root.querySelector('.xw').value.toUpperCase().match(/[A-Z]{2,}/g) || []).forEach(w => trie.add(w));
      const CAP = 20000; gen = cwsolve(g, trie, CAP);
      timer = setInterval(() => {
        for (let k = 0, n = Math.max(1, Math.round(RATE[+spd.value] * .05)); k < n && gen; k++) {
          const st = gen.next();
          if (st.done) { const r = st.value; gen = null; clearInterval(timer); cur = null; paint(); show(); out.textContent = r.ok ? S['Filled! Every crossing is a valid word.'] : S['No fill found within {n} steps. Add words or change the blocks.'].replace('{n}', CAP); return; }
          const e = st.value; cur = e.s;
          if (e.k === 'try') { out.textContent = S['Slot {s}: pattern {p}, {n} candidates'].replace('{s}', (e.s.y + 1) + ',' + (e.s.x + 1) + ' ' + (e.s.dx ? S['across'] : S['down'])).replace('{p}', e.p).replace('{n}', e.n); }
          else if (e.k === 'put') placed++; else backs++;
        }
        if (gen) { paint(cur && 'cur'); show(); }
      }, 50);
    };
    $('.clr').onclick = load; pre.onchange = load; load();

  } else if (root.dataset.kind === 'pal') {
    const svg = $('.palsvg'), rows = root.querySelectorAll('.ptask tr[data-t]'), stats = $('.stats'), logEl = $('.log'), bar = $('.cpu b'), runB = $('.run'), mode = $('.mode'), spd = $('.spd');
    let sim = palSim(), running = true, tm = null;
    const MS = [900, 450, 220, 110, 55, 25];
    const draw = () => {
      let h = '<rect x="10" y="100" width="352" height="10" fill="#2a3340"/>';
      for (let i = 0; i < 8; i++) h += '<line x1="' + (10 + i * 44) + '" y1="100" x2="' + (10 + i * 44) + '" y2="110" stroke="#0b0f14"/>';
      h += '<circle cx="' + (10 + 7 * 44 + 22) + '" cy="88" r="3" fill="' + (sim.sensor('S1') ? '#ffb224' : '#3a4656') + '"/><text x="' + (10 + 7 * 44 + 22) + '" y="132" text-anchor="middle" fill="#8a97a8" font-size="9">S1</text>';
      for (const b of sim.boxes) h += '<rect x="' + (14 + b.x * 44) + '" y="72" width="36" height="28" rx="3" fill="#22d3ee"/>';
      h += '<rect x="' + (366 + sim.pusher * 10) + '" y="72" width="8" height="28" fill="#ff4d8d"/><rect x="' + (358) + '" y="82" width="' + (sim.pusher * 10 + 8) + '" height="8" fill="#ff4d8d" opacity=".5"/>';
      const ly = 100 + sim.lift * 22;
      h += '<rect x="410" y="' + (ly - 6) + '" width="50" height="6" fill="#a78bfa"/>' + (sim.platform ? '<rect x="416" y="' + (ly - 34) + '" width="38" height="28" rx="3" fill="#22d3ee"/>' : '');
      h += '<rect x="400" y="30" width="4" height="120" fill="#2a3340"/><text x="480" y="30" fill="#8a97a8" font-size="9" text-anchor="middle">pallet</text>';
      for (let i = 0; i < sim.pallet; i++) h += '<rect x="468" y="' + (140 - i * 20) + '" width="24" height="18" rx="2" fill="#22d3ee"/>';
      h += '<rect x="462" y="158" width="36" height="2" fill="#a78bfa"/>';
      svg.innerHTML = h;
      root.querySelectorAll('[data-sn]').forEach(e => e.classList.toggle('on', !!sim.sensor(e.dataset.sn)));
      root.querySelectorAll('[data-ac]').forEach(e => e.classList.toggle('on', [sim.conv, sim.pT === 2, sim.lT === 2][+e.dataset.ac]));
      const u = sim.use, poll = mode.value === '1', act = [u.read > 0, u.write > 0, u.asc > 0, u.gp > 0, u.gen > 0];
      rows.forEach((r, i) => { const st = i === 0 ? S.Running : act[i] ? S.Running : (poll && (i === 2 || i === 3)) ? S.Polling : S.Blocked; r.children[1].textContent = st; r.children[1].className = st === S.Running ? 'on' : st === S.Polling ? 'poll' : ''; });
      stats.textContent = S['subscribe queue'] + ': [' + (sim.subQ.concat(sim.subs).map(q => q.id).join(', ') || S.empty) + ']   ' + S['write queue'] + ': [' + (sim.cmdQ.join(', ') || S.empty) + ']   ' + S['Pallets finished'] + ': ' + sim.done;
      bar.style.width = sim.cpu + '%'; logEl.textContent = sim.log.slice(-6).join('\n');
    };
    const tick = () => { sim.step(8, mode.value === '1'); draw(); };
    const go = () => { clearInterval(tm); if (running) tm = setInterval(tick, MS[+spd.value - 1]); };
    $('.add').onclick = () => { sim.addNow = true; };
    runB.onclick = () => { running = !running; runB.textContent = running ? S.Pause : S.Run; go(); };
    mode.onchange = () => { sim = palSim(); draw(); };
    spd.oninput = go; draw(); go();
    new MutationObserver(() => { clearInterval(tm); if (root.closest('dialog').open && running) go(); }).observe(root.closest('dialog'), { attributes: true, attributeFilter: ['open'] });
  } else if (root.dataset.kind === 'icobs') {
    const HALF = ["##########", "#.........", "#.##.####.", "#.........", "#.##.#.###", "#....#....", "####.# ###", "####.# ...", "####.# ###", "#.........", "#.##.####.", "#..#......", "##.#.#.###", "#....#....", "##########"], M0 = HALF.map(r => r + [...r.slice(0, 9)].reverse().join('')), R = M0.length, Cn = M0[0].length, K = 28, cv = $('.pac'), g = cv.getContext('2d');
    const BG = ['#000000', '#06143a', '#1a0638', '#062a1a'], COL = ['#ff4d4d', '#ff8ad8', '#22d3ee', '#ffb224'], DIRS = { U: [0, -1], D: [0, 1], L: [-1, 0], R: [1, 0] };
    const KEY = { ArrowUp: 'U', ArrowDown: 'D', ArrowLeft: 'L', ArrowRight: 'R', w: 'U', s: 'D', a: 'L', d: 'R' };
    let M, pac, ghosts, score, lives, dots, state = 'idle', bg = 0, want = null, last = performance.now(), clock = 0;
    const open = (x, y) => M[y] && M[y][x] !== undefined && M[y][x] !== '#';
    const mk = (x, y) => ({ x, y, dx: 0, dy: 0, t: 0, moving: false });
    const seg = () => { const on = { 0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' }, P = { a: [3, 0, 12, 3], b: [15, 3, 3, 12], c: [15, 17, 3, 12], d: [3, 29, 12, 3], e: [0, 17, 3, 12], f: [0, 3, 3, 12], g: [3, 14.5, 12, 3] };
      $('.seg').innerHTML = String(score % 10000).padStart(4, '0').split('').map((n, i) => Object.entries(P).map(([k, [x, y, w, h]]) => '<rect x="' + (x + i * 22) + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="1" fill="' + (on[n].includes(k) ? '#ffb224' : '#2a2a3a') + '"/>').join('')).join(''); };
    const spawn = () => { pac = mk(9, 9); ghosts = [7, 8, 10, 11].map((x, i) => ({ ...mk(x, 7), c: COL[i], i })); want = null; };
    const reset = () => { M = M0.map(r => r.split('')); dots = M.flat().filter(c => c === '.').length; score = 0; lives = 3; spawn(); seg(); state = 'play'; out.textContent = S['Lives'] + ': 3'; };
    const dir = (e, [dx, dy]) => { if (e.moving && e.dx === -dx && e.dy === -dy) { e.x += e.dx; e.y += e.dy; e.dx = dx; e.dy = dy; e.t = 1 - e.t; } };
    const press = d => { want = d; if (state !== 'play') reset(); const v = DIRS[d]; dir(pac, v); };
    const step = (e, dt, speed, choose) => {
      let rem = dt * speed;
      while (rem > 0) {
        if (!e.moving) { const v = choose(e); if (!v) break; e.dx = v[0]; e.dy = v[1]; e.moving = true; e.t = 0; }
        const need = 1 - e.t;
        if (rem >= need) { e.x += e.dx; e.y += e.dy; e.t = 0; e.moving = false; rem -= need; if (e === pac) eat(); } else { e.t += rem; rem = 0; }
      }
    };
    const eat = () => { if (M[pac.y][pac.x] === '.') { M[pac.y][pac.x] = ' '; score += 10; dots--; seg(); if (!dots) { state = 'won'; out.textContent = S['You ate every dot!']; } } };
    const pchoose = e => { const w = want && DIRS[want]; if (w && open(e.x + w[0], e.y + w[1])) return w; return e.dx || e.dy ? (open(e.x + e.dx, e.y + e.dy) ? [e.dx, e.dy] : null) : null; };
    const gchoose = e => {
      const hard = $('.hard').checked, opts = Object.values(DIRS).filter(([dx, dy]) => open(e.x + dx, e.y + dy) && !(dx === -e.dx && dy === -e.dy && (e.dx || e.dy)));
      if (!opts.length) return [-e.dx, -e.dy];
      const aim = e.i === 1 ? [pac.x + 3 * pac.dx, pac.y + 3 * pac.dy] : [pac.x, pac.y];
      if (Math.random() > (hard ? (e.i < 2 ? .95 : .75) : (e.i < 2 ? .7 : .4))) return opts[Math.floor(Math.random() * opts.length)];
      return opts.reduce((b, o) => Math.hypot(e.x + o[0] - aim[0], e.y + o[1] - aim[1]) < Math.hypot(e.x + b[0] - aim[0], e.y + b[1] - aim[1]) ? o : b);
    };
    const at = e => [e.x + e.dx * e.t, e.y + e.dy * e.t];
    const draw = () => {
      g.fillStyle = BG[bg]; g.fillRect(0, 0, cv.width, cv.height);
      for (let y = 0; y < R; y++) for (let x = 0; x < Cn; x++) { const c = M[y][x]; if (c === '#') { g.fillStyle = '#1b2cc8'; g.fillRect(x * K + 2, y * K + 2, K - 4, K - 4); } else if (c === '.') { g.fillStyle = '#e8edff'; g.beginPath(); g.arc(x * K + K / 2, y * K + K / 2, 3, 0, 7); g.fill(); } }
      const [px, py] = at(pac), ang = Math.atan2(pac.dy, pac.dx) || 0, mouth = .15 + .25 * Math.abs(Math.sin(clock * 12));
      g.fillStyle = '#ffb224'; g.beginPath(); g.moveTo(px * K + K / 2, py * K + K / 2); g.arc(px * K + K / 2, py * K + K / 2, K / 2 - 2, ang + mouth, ang + 2 * Math.PI - mouth); g.fill();
      for (const gh of ghosts) { const [x, y] = at(gh), cx = x * K + K / 2, cy = y * K + K / 2; g.fillStyle = gh.c; g.beginPath(); g.arc(cx, cy - 2, K / 2 - 3, Math.PI, 0); g.lineTo(cx + K / 2 - 3, cy + K / 2 - 3); for (let k = 0; k < 3; k++) g.lineTo(cx + K / 2 - 3 - (k + 1) * (K - 6) / 3, cy + K / 2 - 3 - (k % 2 ? 0 : 4)); g.lineTo(cx - K / 2 + 3, cy + K / 2 - 3); g.fill(); g.fillStyle = '#fff'; g.fillRect(cx - 7, cy - 6, 5, 6); g.fillRect(cx + 2, cy - 6, 5, 6); }
      if (state !== 'play') { g.fillStyle = '#000a'; g.fillRect(0, cv.height / 2 - 24, cv.width, 48); g.fillStyle = '#fff'; g.font = '700 20px sans-serif'; g.textAlign = 'center'; g.fillText(state === 'idle' ? S['Press an arrow key to start'] : state === 'won' ? S['You ate every dot!'] : S['Game over. Press Start to play again.'], cv.width / 2, cv.height / 2 + 7); }
    };
    (function tick(now) {
      const dt = Math.min(.05, (now - last) / 1000); last = now; clock += dt;
      if (cv.getClientRects().length) {
        if (state === 'play') {
          const hard = $('.hard').checked; step(pac, dt, 5.5, pchoose); ghosts.forEach(gh => step(gh, dt, hard ? 5.2 : 4.2, gchoose));
          if (state === 'play') for (const gh of ghosts) { const a = at(gh), b = at(pac); if (Math.hypot(a[0] - b[0], a[1] - b[1]) < .6) { lives--; out.textContent = lives ? S['Lives'] + ': ' + lives : S['Game over. Press Start to play again.']; if (lives) spawn(); else state = 'over'; break; } }
        }
        draw();
      }
      requestAnimationFrame(tick);
    })(last);
    document.addEventListener('keydown', e => { const k = KEY[e.key] || KEY[e.key.toLowerCase?.()]; if (!k || !cv.getClientRects().length) return; e.preventDefault(); press(k); });
    let sw = null;
    cv.addEventListener('pointerdown', e => { sw = [e.clientX, e.clientY]; });
    cv.addEventListener('pointerup', e => { if (!sw) return; const dx = e.clientX - sw[0], dy = e.clientY - sw[1]; sw = null; if (Math.max(Math.abs(dx), Math.abs(dy)) > 24) press(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'R' : 'L') : (dy > 0 ? 'D' : 'U')); });
    root.querySelectorAll('.dpad button').forEach(b => b.onpointerdown = e => { e.preventDefault(); press(b.dataset.d); });
    $('.start').onclick = () => { reset(); cv.focus(); }; $('.bgb').onclick = () => { bg = (bg + 1) % BG.length; };
    M = M0.map(r => r.split('')); dots = 1; spawn(); score = 0; lives = 3; seg();
  } else if (root.dataset.kind === 'gc') {
    const img = $('.scr img'), scr = $('.scr'), btns = [...root.querySelectorAll('.stg')], NAV = ['gc-overview', 'gc-stats', 'gc-platinums', 'gc-social', 'gc-notice'];
    let cur = 'gc-overview', timer;
    const show = n => { img.src = 'img/' + n + '.webp'; scr.classList.toggle('nav', NAV.includes(n)); };
    const go = n => { clearTimeout(timer); cur = n; show(n); btns.forEach(b => b.setAttribute('aria-pressed', b.dataset.i === n)); };
    btns.forEach(b => b.onclick = () => go(b.dataset.i));
    root.querySelectorAll('.hot').forEach(b => b.onclick = () => go(b.dataset.go));
    $('.pla').onclick = () => { clearTimeout(timer); show('gc-notice'); timer = setTimeout(() => show(cur), 4500); };
    [...btns.map(b => b.dataset.i), 'gc-notice'].forEach(n => { new Image().src = 'img/' + n + '.webp'; });
  } else if (root.dataset.kind === 'droid') {
    const NAMES = ['HI DROID', 'ATTACK', 'STOP', 'STATUS', 'WHAT WAS THAT', 'OH NO', 'OUCH', 'ROGER ROGER', 'NO', 'ASTRO DROID', 'RANDOM SOUND'];
    const SOUNDS = ['blast-em', 'charge', 'cut-chatter', 'dont-even-think', 'hold-it', 'huh', 'my-programming', 'no', 'oh-no', 'ouch', 'prepare-fire', 'problem', 'roger-roger', 'said-hold-it', 'scream', 'stupid-astro-droid', 'surrender-jedi', 'uh-oh', 'what-was-that', 'youre-welcome'], W = {'hi droid': 0, attack: 1, stop: 2, status: 3, 'what was that': 4, 'oh no': 5, ouch: 6, 'roger roger': 7, 'no droid': 8, 'astro droid': 9, 'random sound': 10, random: 10};
    const log = $('.log'), led = $('.led'), conf = $('.conf'), ns = 'http://www.w3.org/2000/svg';
    const dots = [...Array(24)].map((_, i) => { const c = document.createElementNS(ns, 'circle'); c.setAttribute('cx', 60 + 46 * Math.cos(i * Math.PI / 12)); c.setAttribute('cy', 60 + 46 * Math.sin(i * Math.PI / 12)); c.setAttribute('r', 6); led.append(c); return c; });
    const paint = c => dots.forEach(d => { d.setAttribute('fill', { off: '#1c2a52', green: '#4ade80', orange: '#ff8a1a' }[c]); d.style.filter = c === 'off' ? '' : 'drop-shadow(0 0 5px ' + (c === 'green' ? '#4ade80' : '#ff8a1a') + ')'; });
    const say = (k, v = {}, raw) => { const li = document.createElement('li'); li.textContent = Object.entries(v).reduce((s, [a, b]) => s.replace('{' + a + '}', b), raw ? k : S[k]); if (raw) li.className = 'cons'; log.append(li); while (log.children.length > 10) log.firstChild.remove(); };
    let awake = false, pend = null, cnt = 0, pendT = 0, orange = false, ac;
    const beep = i => { if (!$('.snd').checked) return; ac = ac || new AudioContext(); const t = ac.currentTime; for (let k = 0; k < 3; k++) { const o = ac.createOscillator(), g = ac.createGain(); o.type = 'square'; o.frequency.value = 220 + (i * 53 + k * 97) % 500; g.gain.value = .04; o.connect(g).connect(ac.destination); o.start(t + k * .11); o.stop(t + k * .11 + .09); } };
    const sfx = k => { if (!$('.snd').checked) return; ac = ac || new AudioContext(); const T = { wake: [['sine', 440], ['sine', 660], ['sine', 880]], cand: [['triangle', 520]], low: [['sawtooth', 330], ['sawtooth', 280]], bad: [['square', 130], ['square', 110]], ok: [['sine', 523], ['sine', 784]], ask: [['triangle', 600], ['triangle', 600]] }[k], t = ac.currentTime; T.forEach(([ty, f], j) => { const o = ac.createOscillator(), g = ac.createGain(); o.type = ty; o.frequency.value = f; g.gain.setValueAtTime(.05, t + j * .12); g.gain.exponentialRampToValueAtTime(.001, t + j * .12 + .11); o.connect(g).connect(ac.destination); o.start(t + j * .12); o.stop(t + j * .12 + .12); }); };
    const reset = off => { pend = null; cnt = 0; pendT = 0; if (off && orange) { paint('off'); orange = false; } };
    const confirm = (c, p) => {
      if (p >= .55) { say('Accepted immediately: {c}', { c }); sfx('ok'); reset(true); return true; }
      if (p < .14) { say('Rejected: confidence {p} is below {t}', { p: p.toFixed(2), t: '0.14' }); sfx('bad'); return false; }
      if (pend && Date.now() - pendT > 18000) { say('Confirmation expired'); reset(true); }
      if (!pend || pend !== c) { if (pend) say('Candidate changed from {a} to {b}', { a: pend, b: c }); pend = c; cnt = 1; pendT = Date.now(); paint('orange'); orange = true; say('Low confidence, the ring turns orange: say it again ({n}/3)', { n: 1 }); sfx('low'); return false; }
      cnt++; pendT = Date.now(); say('Low confidence, the ring turns orange: say it again ({n}/3)', { n: cnt }); sfx('ask');
      if (cnt >= 3) { say('Confirmed three times: {c}', { c }); sfx('ok'); reset(true); return true; } return false;
    };
    $('.wake').onclick = () => { awake = true; reset(true); paint('green'); say('Wake word heard: the ring turns green and command mode stays on'); sfx('wake'); };
    root.querySelectorAll('.cmds button').forEach(b => b.onclick = () => {
      const c = b.dataset.c, p = conf.value / 100; if (!awake) { say('Say the wake word first'); return; }
      say('Candidate: {c}, confidence {p}', { c, p: p.toFixed(2) }); sfx('cand');
      if (confirm(c, p)) { say('The droid answers: {c}', { c }); setTimeout(() => beep(NAMES.indexOf(c)), 350); }
    });
    conf.oninput = () => { $('.cv').textContent = (conf.value / 100).toFixed(2); };
    $('.cin').onkeydown = e => {
      if (e.key !== 'Enter') return; e.preventDefault(); const inp = e.target, c = inp.value.trim().toLowerCase(); inp.value = ''; if (!c) return; say('> ' + c, {}, true);
      if (c in W) { say('Playing ' + NAMES[W[c]], {}, true); beep(W[c]); }
      else if (c === 'help') ['Serial commands:', '  hi droid | attack | stop | status | what was that', '  oh no | ouch | roger roger | no droid | astro droid', '  random sound | sounds | play <asset-name> | help', '  volume up | volume down'].forEach(l => say(l, {}, true));
      else if (c === 'sounds') say(SOUNDS.join(', '), {}, true);
      else if (c.startsWith('play ')) { if (SOUNDS.includes(c.slice(5))) { say('Playing ' + c.slice(5), {}, true); beep(c.length); } else say("Use 'sounds' to list valid asset names.", {}, true); }
      else if (c === 'volume up' || c === 'volume down') say(c === 'volume up' ? 'Volume up' : 'Volume down', {}, true);
      else { say('Unknown command: ' + c, {}, true); say("Type 'help' for the command list.", {}, true); }
    };
    paint('off'); say('Listening for the wake word');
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
