# Última luz: how the pictures are made

Six stills (montanha, subida, espaco; desktop 1920x1200 and phone 860x1862), path-traced in Blender 5.3 Cycles. No photo is pasted in: the range, the terrace, the dusk sky, the planets, the robot and the drone come from these scripts; the inventor is a CC0 base body that `figure.py` poses, dresses (cloth simulation) and gives hair.

## Rerun
`<assets>` is the CC0 cache and `<out>` a scratch folder, both outside the repo. `bl` is `Blender -b --factory-startup -P <script> --`.
```sh
python3 design/tools/fetch-assets.py <assets> --res 2k human <the ids below>
bl figure.py <assets> <out> sit            # then again with: look
bl montanha.py <assets> <out> desktop 100 96   # size (desktop|phone), percent, samples
bl subida.py   <assets> <out> phone   100 200
bl espaco.py   <assets> <out> desktop 100 96   # also writes planets.json here
python grade.py <out>/desktop-montanha.npy desktop-montanha.webp scene=montanha q=90   # numpy, scipy, pillow
```
About a minute per picture on an M2 Pro. For a preview use `40 32`.

## Files
- `mundo.py`: noise, the range as one height function, haze inside the materials, robot, drone, lights, render.
- `terraco.py`: the dressed terrace, shared by montanha and subida. `ceu.py`: the painted dusk sky.
- `grade.py`: exposure, bloom, AgX curve, split tone, vignette, grain.
- `planets.json`: each planet's centre and radius in per cent of the frame (`cx`, `r` of the width; `cy` of the height). Rings reach further: 1.55 r for alvaras, 1.65 r for lab.

## CC0 assets
Poly Haven: food_apple_01, vintage_hand_drill, cross_pein_hammer, hand_plane_no4, pliers, adjustable_wrench, wooden_table_02, metal_toolbox, vintage_oil_lamp, wooden_crate_01, wooden_bucket_01, classic_laptop, namaqualand_boulder_02, namaqualand_boulder_05, rock_moss_set_01, grass_medium_01, aerial_rocks_02, rocky_terrain_02, qwantani_sunset_puresky (montanha's sky).
Blender Studio: human base meshes 1.4.1 (`GEO-body_male_realistic`).
