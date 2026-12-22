"""Draws img/og.png (1200 x 630), the preview shown when the site link is shared. Needs Pillow and Microsoft Edge.

python og_image.py
"""
import os as _os
_os.chdir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..'))  # paths below are relative to the repo root
import os, subprocess, tempfile, time
from PIL import Image
import covers as c

W, H = 1200, 630
TECH = ['stm32', 'esp32', 'raspberrypi', 'freertos', 'c', 'cplusplus', 'python', 'vhdl', 'kicad']
PINS = (440, 470, 500)
CX0, CX1 = 1010, 1130


def tile(x, y, size, href, name, pad=6):
    clip = f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size * .18:.0f}"/></clipPath>'
    return clip + c.rect(x, y, size, size, '#fff', size * .18) + c.image(href, x + pad, y + pad, size - 2 * pad, size - 2 * pad, f'clip-path="url(#{name})"')


def ecg(x0, x1, mid, amp):
    v = [int(s) for s in open('assets/demo_record.txt').read().split(',')]
    seg = v[140:140 + 520]
    lo, hi = min(seg), max(seg)
    return ' '.join(f'{x0 + i * (x1 - x0) / (len(seg) - 1):.1f},{mid + amp - (s - lo) * 2 * amp / (hi - lo):.1f}' for i, s in enumerate(seg))


def banner():
    out = [c.rect(0, 0, W, H, '#060912'), f'<rect width="{W}" height="{H}" fill="url(#glowA)"/><rect width="{W}" height="{H}" fill="url(#glowB)"/>']
    for g in range(0, W, 48):
        out.append(f'<path d="M{g} 0V{H}" stroke="#16213f" stroke-width="1" opacity=".55"/>')
    for g in range(0, H, 48):
        out.append(f'<path d="M0 {g}H{W}" stroke="#16213f" stroke-width="1" opacity=".55"/>')
    line = ecg(520, CX0 - 30, 470, 46)
    out.append(f'<polyline points="{line}" fill="none" stroke="{c.CYAN}" stroke-width="5" stroke-linejoin="round" filter="url(#glow)" opacity=".85"/>')
    out.append(f'<polyline points="{line}" fill="none" stroke="url(#ecgfade)" stroke-width="5" stroke-linejoin="round"/>')
    out.append(f'<path d="M{CX0 - 30} 470H{CX0}" stroke="{c.CYAN}" stroke-width="5"/>')
    for p, ty in ((440, 410), (500, 530)):
        out.append(f'<path d="M{CX0} {p}H{CX0 - 30}L{CX0 - 30 - abs(ty - p)} {ty}H760" fill="none" stroke="{c.CYAN}" stroke-opacity=".35" stroke-width="3"/>')
    out.append(''.join(c.rect(CX0 - 20, p - 6, 20, 12, c.GOLD, 2) for p in PINS))
    out.append(c.rect(CX0, 396, CX1 - CX0, 148, '#0d1326', 16, f'stroke="{c.CYAN}" stroke-width="3"')
               + c.text((CX0 + CX1) / 2, 482, 'MCU', 34, c.SILK, 800, 'middle') + c.circle(CX0 + 22, 418, 5, c.PINK))
    out += [c.text(80, 190, 'Guilherme Martins', 86, c.SILK, 800, stretch=108), c.text(80, 282, 'Specht', 86, c.SILK, 800, stretch=108),
            c.text(80, 346, 'Firmware &amp; Embedded Systems Engineer', 36, c.CYAN, 650),
            c.text(80, 392, 'Microelectronics &amp; Automation at Polytech Montpellier', 24, '#9fb0d3', 450)]
    for i, n in enumerate(TECH):
        out.append(tile(80 + i * 58, 548, 48, c.b64(f'img/tech-{n}.svg', 'image/svg+xml'), f't{n}'))
    return ''.join(out)


DEFS = f'''<defs>
<filter id="glow" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
<radialGradient id="glowA" cx="90%" cy="15%" r="55%"><stop offset="0" stop-color="{c.CYAN}" stop-opacity=".16"/><stop offset="1" stop-color="{c.CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="glowB" cx="5%" cy="105%" r="45%"><stop offset="0" stop-color="{c.PINK}" stop-opacity=".16"/><stop offset="1" stop-color="{c.PINK}" stop-opacity="0"/></radialGradient>
<linearGradient id="ecgfade" gradientUnits="userSpaceOnUse" x1="520" x2="680"><stop offset="0" stop-color="{c.CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{c.CYAN}" stop-opacity="1"/></linearGradient>
</defs>'''

if __name__ == '__main__':
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<style>@font-face{{font-family:A;src:url({c.FONT});font-weight:100 900;font-stretch:62% 125%}}text{{font-family:A,sans-serif}}</style>{DEFS}{banner()}</svg>')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        src, png = os.path.join(tmp, 'o.svg'), os.path.join(tmp, 'o.png')
        open(src, 'w', encoding='utf-8').write(svg)
        subprocess.run([c.EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={tmp}/p', f'--window-size={W},{H}',
                        '--virtual-time-budget=4000', f'--screenshot={png}', 'file:///' + src.replace('\\', '/')], capture_output=True, timeout=120)
        for _ in range(60):
            if os.path.exists(png):
                break
            time.sleep(1)
        time.sleep(1)
        im = Image.open(png).convert('RGB')
    im.save('img/og.png', optimize=True)
    print(im.size)
