"""assets/football-shirts/* -> img/shirts/*.webp (max 640px) e imprime [arquivo, cor do fundo] para o carrossel de camisas (bancada/index.html, const shots)."""
import glob, os, statistics
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.makedirs('img/shirts', exist_ok=True)
for f in sorted(glob.glob('assets/football-shirts/*')):
    im = Image.open(f).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
    w, h = im.size; px = im.load()
    edge = [px[x, y] for x in range(w) for y in (0, h - 1)] + [px[x, y] for y in range(h) for x in (0, w - 1)]
    col = '#%02x%02x%02x' % tuple(int(statistics.median(c[i] for c in edge)) for i in range(3))
    im.thumbnail((640, 640)); n = os.path.splitext(os.path.basename(f))[0]
    im.save(f'img/shirts/{n}.webp', quality=82); print(n, col)
