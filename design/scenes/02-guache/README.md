# Guache: how the six pictures are made

Everything is modelled and painted by these scripts. No downloaded asset is used, so there is nothing to license: no Poly Haven model, no human base mesh, no HDRI, no texture.

- `formas.py`: shape helpers (tubes, lathes, peaks) and the light and index passes. Its `MATS` list is the material order the painter reads.
- `gente.py`: the inventor (sitting, standing), the robot, the drone, crates, tools, canvas.
- `cenas.py`: the three shots, with a separate camera for desktop and for phone.
- `paleta.py`: five tones for each material, by day and at dusk, and the sky bands.
- `pintar.py`: the painter. Light becomes flat tones, then four layers of dry brush, highlights, ink lines, paper.
- `acentos.py`: hand-placed paint: sun, stars, flight stroke, the pencilled planets.
- `planets.json`: where each world is, for the page. Update it by hand if a planet moves: `cenas.py espaco` writes centre and radius to `<work>/<size>-planetas.json`.

## Rerun
Blender 5.3.1, and Python with `numpy opencv-python-headless OpenEXR`. `<work>` and `<out>` are folders outside the repo.

    Blender -b --factory-startup -P cenas.py -- <work> <montanha|subida|espaco> <desktop|phone> 100 32
    python pintar.py <work> <out> <montanha|subida|espaco> <desktop|phone>
    cwebp -m 6 -q 84 <out>/desktop-montanha.png -o ../../directions/02-guache/scene/desktop-montanha.webp

About 30 seconds a frame on the Mac mini. For a preview use 40 instead of 100: the strokes come out coarser. The seeds are fixed, so a rerun gives the same picture.

`pagina.py` makes the page's brush stroke (written into `index.html`) and the four small crops the menu uses (`scene/mundo-*.webp`, `scene/robo.webp`).
