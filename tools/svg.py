"""SVG drawing helpers (and the Edge path) shared by tools/og_image.py."""
import os as _os
_os.chdir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..'))  # paths below are relative to the repo root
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
