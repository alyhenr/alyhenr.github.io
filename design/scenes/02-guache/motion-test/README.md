# Guache motion test (2026-12-27)
Open `index.html`: the video beside the approved still. `source/` is how it was made, on top of the direction's own scripts; it is not a package and nothing here is meant for `vendor/`.

- `source/anim.py` (inside Blender 5.3.1): builds the approved scene once, bends that same geometry, writes the light, a point-sampled pass of triangle ids, and the moved vertices per drawing. `blender.ts` runs it through Studio's `openBlender`.
- `source/pinta.py`: `pintar.py`'s layers with every stroke pinned to a triangle. `--tela` paints with new strokes on the screen each drawing, for comparison.
- `source/mede.py`: how much the paint changes on a surface between drawings. `source/folha.py`: the flat-colour animatic.
- Python: `numpy==2.5.5 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5`. The scripts expect the direction's folder at `work/guache-src/02-guache`.
- Cost on the M2 Pro: about 10 s a drawing to render (11.6 GB at its peak), about 4 s to paint; 60 drawings took about 3.1 GB of temporary files.
