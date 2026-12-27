# 02-guache: scene direction, the motion test
The new portfolio's opening is a painted adventure: an inventor on a mountaintop at the end of the afternoon lifts a drone, and the scroll climbs with it to space. The owner chose this direction on 27/12/2026, with the inventor as he is, moustache included. **This direction covers one short motion test only.** The full scene is not requested: it waits for his ok on the test.

Look: gouache on paper, flat tones and dry brush over a simple 3D scene, cut-by-hand edges, a few ink lines. Status: motion test requested from Studio on 27/12/2026.

## What the test must answer
1. Do the brush strokes hold still from drawing to drawing, or do they flicker?
2. Do the character's hands, cloth and face survive the movement?
3. Does it still look like the approved still?

## The shot
One continuous vertical shot, 860 × 1862, about 5 s (4 to 6), 12 drawings a second: about 60 drawings. It starts on the approved still. Timings are a guide; the order is not.

| Time | What happens |
|---|---|
| 0–0.5 s | The approved still, held: he sits on the crate with the apple and the laptop, the robot peers at him, the drone waits in the grass. |
| 0.5–1.8 s | He leaves the laptop on the crate and stands up. The coat falls, the scarf keeps blowing to the right. The robot's head follows him. |
| 1.8–3.2 s | He bends for the drone, takes it in both hands and lifts it from the chest to above his head. His face turns up with it. |
| 3.2–3.8 s | He lets go. The hands open, the propellers blur, the drone leaves them upward. |
| 3.8–5 s | The camera starts to climb after the drone, easing in. He stays below looking up, getting smaller. End on the move; no landing, no loop. |

- **Acting:** weight first, then speed. He is a tinkerer pleased with his toy, not a superhero. No talking.
- **The apple** can go to the crate or a pocket as he stands: whatever is cheapest and reads clearly.
- **The drone's place:** in the still it sits about 1.7 m from him, towards the camera. One step to it is right. If that costs too much, start it closer and say so in the verdict.
- **Camera:** the still's own (`cenas.py`, `montanha`, phone: 35 mm at (-1.7, -7.4, 1.9)), locked until about 3.8 s, then up. Do not cut.
- **Light:** the same late afternoon to the end. No nightfall, no stars.
- `frames/02-subida-reference.webp` only shows where the climb goes later. It is a different set with a different light: do not try to reach it.

## Frames
- `frames/01-montanha-approved.webp`: the approved still, 860 × 1862. The first drawing must match it, and the video is shown beside it.
- `frames/01-montanha-with-page-text.jpg`: the same with the page's text over it, for context. No text in the test.
- `frames/02-subida-reference.webp`: reference only, see above.

## The 3D source is these scripts
Nothing is too big to attach and nothing has to be downloaded except the tools: the folder models the whole scene in code, with no texture, HDRI, base mesh or `.blend`. `README.md` says what each file does.

- **Tools:** Blender 5.3.1 (`https://download.blender.org/release/Blender5.3/blender-5.3.1-macos-arm64.dmg`, sha256 `06033f8b57a87dc29cd93ad0046cb9b8aabfdcc7f03414bf31d652670da7288f`) and Python with `numpy opencv-python-headless OpenEXR` (checked with 2.5.5, 5.1.0.95 and 3.5.5).
- **Checked on 27/12/2026** from a copy of this folder alone, on the owner's Mac mini: the two commands below rebuild the approved still (mean difference 3 of 255). 18 s to render and 7 s to paint, so about 25 minutes for 60 drawings before any extra pass. Each EXR is 50 MB: delete them as you go.

      Blender -b --factory-startup -P cenas.py -- <work> montanha phone 100 32
      python pintar.py <work> <out> montanha phone

- **Start from:** `gente.py` `inventor()` (sitting) and `inventor_standing()` (standing, holding a controller, which this shot does not have), `drone()`, `robot()`; `cenas.py` `montanha()`.
- `pagina.py`, `planets.json` and the space shot are not needed.

## Why it will flicker if nothing changes
Read from the code, not yet seen in motion:

- **The strokes live on the screen, not on the objects.** `pintar.py` `layer()` drops strokes on a screen grid and reads the colour underneath. When something moves, it slides under still strokes.
- **One change reshuffles everything.** The strokes' tilt, colour shift and stamp come from one random sequence dealt out in order to the strokes that pass the mask (`q[where[...]]`). A small move changes that list, and the strokes get new values.
- **Edges and tones wobble in screen space too.** The cut-by-hand edge, the ragged tone borders and the ink's pressure use screen noise (`fbm`), so they crawl over a moving form.
- **The stroke angle snaps** to 24 steps and follows the normals, so it can jump on a turning form.
- **There is no rig.** Each pose is built from tubes, and `fuse()` remeshes the body, face, coat and hands into new voxels. Rebuilding a pose per drawing changes the surface every time, and hands and face should show it first. Build once and deform, instead.
- **The sky's bands are tied to the picture's height**, not to the camera: they must move with the climb.

What we want: strokes seeded on the surfaces, each keeping its identity, place, colour shift and stamp for the whole shot, with size kept about constant on screen as the camera climbs. The paper grain may stay fixed to the screen. How to get there is Studio's call.

## Rules
- The cheapest honest version first. If it flickers, show it as it is, and say what would fix it and what that costs.
- Phone only. No full sequence, desktop version, space scene, sound or paid service. Nothing published.
- The character's design does not change: hair, goggles, moustache, yellow coat, green scarf. He is original: not a likeness of the owner or of any film's character.
- Colours come from `paleta.py`.

## What comes back
1. The video, playable on an iPhone (MP4, H.264, `yuv420p`, 860 × 1862, no audio track, fast start), on a page the owner opens from his phone, beside the approved still.
2. An honest verdict in two or three lines, in plain words, answering the three questions above.
3. The estimated size on a phone of the full sequence (mountain to space, driven back and forth by the scroll), worked out from this test's measured size per drawing, with the number of drawings assumed. Our own unmeasured guess was 4 to 7 MB.
4. The delivery goes to `portfolio` and to `jarvis`.

Interface, fallback and budget of the final piece are left out on purpose: they belong to the full scene's direction.
