# Specht1000.github.io

My portfolio: https://specht1000.github.io/

Static site served from the repo root (GitHub Pages, `main`). The three pages (`index.html` in Portuguese, `en.html`, `fr.html`) are generated; edit the sources below, not the HTML.

## Layout

| Path | What it is |
| --- | --- |
| `projects.toml` | Page texts, project cards and the pixel-art banner scenes (`[[pixel]]`) |
| `lang/` | `pt.toml` and `fr.toml`: translations of the English text in `projects.toml` and `tools/build.py` |
| `tools/` | Scripts, run from anywhere: `build.py` (pages, uses `demos.py`), `covers.py` (covers and `capas.zip`), `og_image.py` (share preview, uses `svg.py`), `shirts.py` (jersey photos), `shirts_cut.py` (cut-outs for the 3D wardrobe, needs Python 3.11 + rembg) |
| `style.css`, `fonts/` | Styles and the Archivo font |
| `img/` | Project covers, figures and the share preview (`og.png`) |
| `pixel/` | Pixel-art scenes (`NN.mp4` plus `NN.webp` poster) |
| `videos/` | Project explainer videos |
| `bancada/` | The 3D room opened from the "Entrar no quarto" button (a single `index.html`) |
| `docs/` | PDFs linked from the cards |
| `downloads/` | `capas.zip`, all project covers (made by `tools/covers.py`) |
| `assets/` | Inputs for the scripts: ECG samples, sprites, `football-shirts/` (jersey photos), `covers-src/` (the cover artwork, one `name.webp` per project; `alt/` keeps unused alternates) |
| `_fontes/` | Not in git: zips received, original sprites, old versions |

## Common tasks

- Rebuild the pages: `python tools/build.py` (Python 3.11+).
- Change a jersey photo: replace the file in `assets/football-shirts/`, run `python tools/shirts.py`, and update `shots` in `bancada/index.html` if the file name or background colour changed. For the 3D wardrobe also run `py -3.11 tools/shirts_cut.py` and paste the printed `AR=` list into `shirtAr`.
- Change a cover: replace `assets/covers-src/<project>.webp` (1600 x 1000), then run `python tools/covers.py` (copies them to `img/` and rebuilds `downloads/capas.zip`) and `python tools/build.py`.
- Add pixel-art scenes: copy `NN.mp4` and `NN.webp` into `pixel/`, add a `[[pixel]]` block to `projects.toml` (series and who, in English), add the PT/FR text to `lang/`, then rebuild.
- Add a project video: put the file in `videos/` and map it in `LOCAL_VIDEOS` in `tools/build.py`.

Font: Archivo (SIL Open Font License). ECG samples in `assets/demo_record.txt`: MIT-BIH record 233, PhysioNet, ODC-By 1.0.
