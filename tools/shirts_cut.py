"""Recorta as fotos de assets/football-shirts: img/shirts/cut/<nome>.webp (frente) e <nome>-b.webp (costas), com transparencia,
para a camisa 3D da colecao. Precisa de Python 3.11 + `pip install rembg onnxruntime numpy scipy pillow`.
Todas as camisas saem no mesmo molde (curto; o do Real Madrid 2023 e de manga longa), alinhado ao cabide da janela.
Ordem = ordem de `shirts` em bancada/index.html. O Bayern usa a foto das costas (a da frente tem o jogador)."""
import os, colorsys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi
from rembg import remove, new_session
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ORDER = ['gremio2018','gremio2020','gremio2021','gremio2025','gremioceleste2023','gremio2019','gremio2026','rm2026','rm2019','rm2023','bayernkane','br1998','barca2015','internazionale2010','flamengo2009','vasco2024','tottenham2025','chape2016','napoli2025','miami2024']
ss = new_session('u2net')
def hsv(a):
    r, g, b = a[..., 0] / 255., a[..., 1] / 255., a[..., 2] / 255.
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b); d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / (mx + 1e-9), mx
def largest(m):
    lab, n = ndi.label(m)
    if n < 2: return m
    s = ndi.sum(m, lab, range(1, n + 1)); return lab == (1 + int(np.argmax(s)))
def cut(n):
    f = [x for x in os.listdir('assets/football-shirts') if x.startswith(n + '.')][0]
    im = Image.open('assets/football-shirts/' + f).convert('RGB'); im.thumbnail((900, 900))
    rgba = np.array(remove(im, session=ss)).astype(np.uint8); rgb = rgba[..., :3]; m = rgba[..., 3] > 128
    h, s, v = hsv(rgb)
    if n in ('gremio2021', 'br1998'):            # tira pele, cabeca e shorts: fica so a camisa
        skin = ((h < 32) | (h > 345)) & (s > .2) & (s < .75) & (v > .3)
        m &= ~ndi.binary_dilation(skin, iterations=1)
        if n == 'br1998':
            cloth = (((h > 38) & (h < 68) & (s > .4)) | ((h > 90) & (h < 170) & (s > .3))) & m
            ys = np.where(cloth.sum(1) > 6)[0]; m &= (np.arange(m.shape[0]) >= ys.min() - 4)[:, None] & (np.arange(m.shape[0]) <= ys.max() + 4)[:, None]
        else:
            ys = np.where(m.sum(1) > 0)[0]; top = ys.min() + int((ys.max() - ys.min()) * .13); m[:top] = False
        m = ndi.binary_opening(m, iterations=2)
    m = ndi.binary_opening(m, structure=np.ones((3, 3)), iterations=5)   # tira gancho e cabide finos
    m = largest(m); m = ndi.binary_fill_holes(m) if n != 'gremio2021' else m
    m = ndi.binary_erosion(m, iterations=1)
    # cor sob os pixels transparentes = cor do vizinho opaco mais proximo (evita franja escura no mipmap)
    idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True)
    rgb = rgb[idx[0], idx[1]]
    a = ndi.gaussian_filter(m.astype(float), .8); a = (np.clip((a - .25) / .5, 0, 1) * 255).astype(np.uint8)
    ys, xs = np.where(m); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    return Image.fromarray(np.dstack([rgb, a]), 'RGBA').crop(box)
# molde unico (coordenadas do viewBox 200x222 do cabide da janela): todas as camisas viram o mesmo corte
SC = 2.5
def bez(p0, p1, p2, n=24): return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]
SHORT = [(70,20),(40,32),(8,66),(32,88),(52,70),(52,205)] + bez((52,205),(100,214),(148,205)) + [(148,70),(168,88),(192,66),(160,32),(130,20)] + bez((130,20),(100,44),(70,20))
LONG = [(70,20),(40,32),(10,165),(38,172),(52,92),(52,205)] + bez((52,205),(100,214),(148,205)) + [(148,92),(162,172),(190,165),(160,32),(130,20)] + bez((130,20),(100,44),(70,20))
def mold(poly):
    m = Image.new('L', (int(200*SC*4), int(222*SC*4)), 0); ImageDraw.Draw(m).polygon([(x*SC*4, y*SC*4) for x, y in poly], fill=255)
    return m.resize((int(200*SC), int(222*SC)), Image.LANCZOS)
def standard(c, poly):
    m = mold(poly); bx = m.getbbox(); w, h = bx[2]-bx[0], bx[3]-bx[1]
    rgb = np.array(c.convert('RGB').resize((w, h), Image.LANCZOS)); al = np.array(c.getchannel('A').resize((w, h), Image.LANCZOS))
    full = np.zeros((m.height, m.width, 3), np.uint8); fa = np.zeros((m.height, m.width), np.uint8)
    full[bx[1]:bx[3], bx[0]:bx[2]] = rgb; fa[bx[1]:bx[3], bx[0]:bx[2]] = al
    idx = ndi.distance_transform_edt(fa < 128, return_distances=False, return_indices=True); full = full[idx[0], idx[1]]   # cor do vizinho onde a foto nao cobre o molde
    yy, xx = np.mgrid[0:m.height, 0:m.width]; u = (xx - (bx[0]+bx[2])/2) / (w/2); v = (yy - bx[1]) / h
    shade = 1 - .16*np.clip(u, -1.2, 1.2)**2 - .07*v + .035*np.sin(xx*.045 + yy*.013) + .03*np.sin(xx*.02 - yy*.04 + 1)   # volume e leves dobras
    full = np.clip(full * shade[..., None], 0, 255).astype(np.uint8)
    # o molde so corta: onde a foto nao tem camisa (manga curta, etc.) a peca fica sem preencher, sem borrao
    keep = ndi.binary_dilation(fa > 128, iterations=4)
    return Image.fromarray(np.dstack([full, (np.array(m) * keep).astype(np.uint8)]), 'RGBA')
os.makedirs('img/shirts/cut', exist_ok=True)
for n in ORDER:
    f = standard(cut(n), LONG if n == 'rm2023' else SHORT); f.save(f'img/shirts/cut/{n}.webp', quality=88, method=6)
    if n == 'bayernkane': f.save(f'img/shirts/cut/{n}-b.webp', quality=88, method=6); continue   # ja e uma foto das costas
    # costas: a frente espelhada e desfocada (sem logos), so as cores e listras; nome e numero entram por cima no navegador
    r, g, b, al = f.split(); rgb = Image.merge('RGB', (r, g, b)).transpose(Image.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(7))
    Image.merge('RGBA', (*rgb.split(), al)).save(f'img/shirts/cut/{n}-b.webp', quality=85, method=6); print(n, flush=True)
