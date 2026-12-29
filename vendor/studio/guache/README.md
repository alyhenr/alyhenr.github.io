# guache

The portfolio's painted opening: one sequence of drawings, moved both ways by a number from 0 to 1 (the page's scroll). A drawn sequence and a small ES module, no dependencies. Version 0.1.0 (CHANGELOG.md).

## Entry point

```js
import { mount } from "./vendor/studio/guache/index.js";

const opening = mount(host, { size: "phone", progress: 0, onReady, onError });
opening.update({ progress: 0.42 }); // every frame, in jumps or backwards
opening.destroy();
```

`host` is an empty element with a size of its own. The module puts one `<canvas aria-hidden="true">` in it: `width` and `height` 100%, `object-fit: cover`, centred. It never listens to the scroll, plays no sound and draws no text.

| Option | Type | What it does |
| --- | --- | --- |
| `size` | `"phone"` or `"desktop"` | 860 × 1862 or 1920 × 1200. To change it, `destroy()` and mount again. |
| `progress` | 0 to 1 | Where to start. The part that holds it loads first. |
| `onReady()` | once | The drawing for the current progress is on screen: hide the still now. Until then the canvas is transparent. |
| `onError(reason)` | at most once | It can't play (no H.264, or the first part can't load). The canvas is already gone: keep the stills. |

**Loading.** Five files a size, one after another, the one in view first. A part that hasn't come shows the nearest drawing that has; one that fails after `onReady` is tried again when the scroll comes back to it, and raises no error.

**Serving.** `index.js` finds `media/` through `import.meta.url`, so keep the folder whole and out of a bundler that moves files (serve it as static files, or make the bundler copy `media/*.mp4`). The files are read whole with `fetch`: no byte ranges needed. A Content-Security-Policy needs `media-src blob:` for Safari's road.

## Progress and drawings

| `progress` | Drawing, phone | Drawing, desktop | What it shows |
| --- | --- | --- | --- |
| 0 to .08 | 0 | 0 | **the mountain, held**: the first approved still |
| .08 to .30 | 1 to 41 | 1 to 44 | laptop down, apple in the pocket, he stands, takes the drone, lifts it, lets go |
| .30 to .44 | 42 to 67 | 45 to 71 | up through the bank of cloud, afternoon to dusk |
| .44 to .56 | 68 | 72 | **the climb, held**: the second still |
| .56 to .92 | 69 to 137 | 73 to 141 | into the dark; Alvarás, Jarvis, Lab, then the two in pencil |
| .92 to 1 | 138 | 142 | **the space, held**: the third still, where `planets.json` puts the buttons |

The table lives in `media/index.js` (`stops`), so a beat can be moved without touching a drawing.

## How it plays

The drawings are H.264 with a key drawing every 6 and no B-frames. Two roads show them, and each is the other's fallback:

- **Safari (iPhone, iPad, Mac)**: a hidden `<video>` made from the loaded part, sought to the drawing and copied to the canvas.
- **The others**: `VideoDecoder` (WebCodecs), six drawings at a time, the group ahead prepared the way the scroll goes. At most 14 drawings are kept in memory.

When nothing changes it does nothing: no timer, no animation frame.

## Measured

| Size, MB | Part 1 | 2 | 3 | 4 | 5 | Total |
| --- | --- | --- | --- | --- | --- | --- |
| phone | 1.19 | 1.58 | 2.28 | 0.67 | 1.08 | **6.80 MB** |
| desktop | 2.01 | 2.40 | 4.77 | 1.50 | 2.47 | **13.15 MB** |

- **Budget:** phone at most 7 MB, first part 1.5 MB; desktop at most 14 MB; script at most 15 KB gzipped (it is 5.3 KB, table included). All met. To go lighter: the phone at crf 29 is 5.1 MB and the finest dry brush softens; the desktop at crf 27 is 9.2 MB.
- **Safari's engine, in the iPhone 16 Pro simulator (iOS 26.5) on a Mac M2 Pro, a page scrolling by itself:** the phone's film top to bottom in 10 s kept 17 ms a frame (worst 24), half the time on the exact drawing and at most 3 behind; back up in 5 s at most 4 behind; a 1.5 s flick, 11 behind while it moves; any jump lands in 57 to 101 ms, to the right drawing (checked by its pixels). The desktop's film: up to 157 ms a jump.
- **Chrome on the same Mac (headless):** the exact drawing at every frame, down in 8 s and up in 4 s; no long task over 50 ms.
- **Not tried on a real iPhone.** The simulator uses the Mac's processor and decoder: it shows that the road works and is right, not how fast a phone is. `previews/try.html` has a meter for that try (serve the folder, open it on the phone, scroll).
- **Against the approved stills** (mean difference of 255, and pixels more than 24 apart), as the module shows them: phone 6.7 (0.9%), 5.1 (0.3%), 4.2 (0.5%); desktop 5.7 (0.8%), 4.9 (0.5%), 3.8 (0.4%). What differs is the paint's grain and his far arm, rebuilt at its full length. The planets are where `planets.json` says: the last drawing's geometry is the still's.

## The figure's three fixes: an honest verdict

1. **The light on him: better, not gone.** Each surface now carries its light and changes it over several drawings. From one drawing to the next, the repainted part of the moving figure fell from 23% to 18% as he stands and from 29% to 22% as he lifts; as he lets go it hardly moved (25% to 24%). Slower light than this flattened the coat. (Measured on half-size drawings, before the last changes to the coat.)
2. **The hands: done on the phone, half seen on the desktop.** They hang open, close until the fingers touch the drone's body, hold it overhead and open over four drawings. On the desktop he turns his back to pick the drone up, so that grip is hidden until he comes round.
3. **The coat: a real improvement, the weakest of the three.** It is simulated as cloth, falls when he stands, sways and stays open over the waistcoat. With his arms up, the front edge ripples and the right hip bulges: it still has something of soft clay.

Also weak, if you stop on it: one drawing where the cloud covers his head and not yet his coat (phone 47); the drone passing close to the Lab's dome (phone 123 to 126, desktop 126); its rotors crossing his collar on the way up (desktop 34); his moustache, which reads as a frown with the head thrown back.

## How it was made

`source/` has every script, on top of the direction's own (`02-guache/`): `figura.py` (skeleton, hands), `pano.py` (the coat), `roteiro.py` (the clock, the cloud, the drone's flight), `ato1.py` and `ato23.py` (each drawing's poses), `monta.py` and `rende.py` (inside Blender 5.3.1), `luz.py` and `pinta.py` (the slow light, the painter), `junta.py` (the joins), `franja.py` (the cloud's brushed edge), `encoda.mjs` (the parts). `final.sh` runs the whole pass. The page needs none of it.

`assets.json` lists the assets: all original, UNLICENSED.
