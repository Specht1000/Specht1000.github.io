"""Installs the project covers from assets/covers-src/*.webp into img/ and packs them into downloads/capas.zip.

python tools/covers.py
"""
import os as _os
_os.chdir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..'))  # paths below are relative to the repo root
import os, shutil, zipfile

SRC = 'assets/covers-src'
names = sorted(f for f in os.listdir(SRC) if f.endswith('.webp'))
for f in names:
    shutil.copyfile(f'{SRC}/{f}', f'img/cover-{f}')
# fixed timestamps: an unchanged set gives an identical zip
with zipfile.ZipFile('downloads/capas.zip', 'w', zipfile.ZIP_STORED) as z:
    for f in names:
        z.writestr(zipfile.ZipInfo(f'cover-{f}', (2026, 1, 1, 0, 0, 0)), open(f'{SRC}/{f}', 'rb').read())
print(len(names), 'covers')
