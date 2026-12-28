# 02-guache: scene direction, the full opening
The new portfolio opens as a painted adventure: an inventor on a mountaintop at the end of the afternoon lifts a drone, and the scroll climbs with it to space, where each work is a planet. The scroll drives the painting, forwards and back.

Status: requested from Studio on 28/12/2026 as the package `guache`. It follows the motion test of 27/12, which the owner approved ("ficou bem legal por mim, seguimos"). The test's scripts and verdict are in `02-guache/motion-test/`; the test's own direction is this file's version of 27/12 in git.

Look: gouache on paper, flat tones and dry brush over a simple 3D scene, cut-by-hand edges, a few ink lines. Strokes pinned to the surfaces, 12 drawings a second, as in the test.

## What to make
Two sequences of the same story, each framed for its screen (not a crop of the other):

| Size | Frame | Used when |
|---|---|---|
| `phone` | 860 × 1862 | the window's aspect ratio is 13/20 or narrower |
| `desktop` | 1920 × 1200 | everything else |

About 144 drawings each (12 s at 12 a second). More or fewer is Studio's call, inside the budget.

## Beats
`progress` goes from 0 to 1 with the scroll. The three held moments are where the page puts its text, so they must sit still there. Between them the split is a guide; the order is not.

| Progress | What happens |
|---|---|
| 0–.08 | **Mountain, held.** The approved still: he sits on the crate with the apple and the laptop, the robot peers at him, the drone waits. |
| .08–.30 | He puts the laptop on the crate, the apple goes to his coat pocket, he stands, takes the drone in both hands, lifts it over his head and lets go. The robot's head follows. (The test's shot.) |
| .30–.44 | The camera climbs after the drone, through a bank of cloud. The cloud covers the frame like a wide brush stroke, and behind it the light turns from afternoon to dusk. This is where the mountain set gives way to the climb set: no cut may show. |
| .44–.56 | **Climb, held.** The approved second still: the drone above the guava clouds with its stroke of paint behind it, the inventor and the robot small on the summit, the first stars. The drone may hover; nothing else needs to move. |
| .56–.92 | The camera goes up with the drone past the last band of dusk into the dark. Stars, the violet nebula, then the planets come in one after another: Alvarás, Jarvis, Lab, and the two still in pencil. |
| .92–1 | **Space, held.** The approved third still, exactly: the page's planet buttons are placed on it (`planets.json`). |

## Key frames
In `02-guache/frames/`, the approved stills the page uses today: `phone-1-montanha`, `phone-2-subida`, `phone-3-espaco`, and the same three for `desktop`. The drawings at progress 0, .5 and 1 must match them. The scripts that made them are in `02-guache/` (`README.md`; `cenas.py` has a camera for each size).

## What to fix from the test
Its verdict named these. They are new work on the figure, not on the painter:
1. **Light patches on him** still redraw when he turns fast: let the light on him change more slowly than his pose.
2. **The grip on the drone is loose:** model hand poses for gripping, holding overhead and opening.
3. **The coat moves like soft clay:** simulate the cloth, with folds. The scarf is good as it is.

Accepted from the test, keep: two quick steps instead of one, the apple in the pocket, his far arm rebuilt at full length, the camera pulling back a little as it climbs.

The desktop set differs: the drone waits on a crate to his right, close to him. Fewer steps are fine.

## Interface
An ES module with no dependencies, `vendor/studio/guache/index.js`:

    mount(host, { size, progress, onReady, onError }) → { update({ progress }), destroy() }

- `host`: an empty element that fills the stage. The module puts its canvas or video in it, `object-fit: cover`, centred: the same crop as the page's stills.
- `size`: `'phone'` or `'desktop'`. When the window crosses the breakpoint the page destroys and mounts again.
- `progress`: 0–1, as often as once per display frame, in jumps, forwards or backwards. The module shows the nearest drawing it has; it never blocks the scroll.
- `onReady()`: once, when the drawing for the current progress is on screen. Until then the page shows its stills, so nothing flashes.
- `onError(reason)`: it can't play. The page goes back to its stills.
- Media files resolve from `import.meta.url`. It loads in parts, the first beats first; a part that hasn't arrived shows the nearest drawing that has.
- It pauses its own work when nothing changes. No text, no sound, no listeners on the page's scroll.
- `aria-hidden`: the page describes the pictures.

The format is Studio's call. The test points to H.264 with a keyframe every 6 drawings. **Scrubbing on a real iPhone was not checked in the test**: say what was measured, and where.

## Fallback
The page's own: the three stills, with a painted wipe between them. With reduced motion, data saving, a slow connection or a weak phone the module is never loaded and the stills stack as plain pages. The module needs no fallback of its own beyond `onError`.

## Performance budget
- Phone: 7 MB for the whole sequence at most, about 5.5 expected (measured in the test: 38 KB a drawing). First part to `onReady`: 1.5 MB at most.
- Desktop: 14 MB at most.
- No long task over 50 ms while scrolling; the module's script 15 KB gzip at most.
- If the budget and the paint disagree, show both and say what each costs.

## Rules
- The character does not change: hair, goggles, moustache, yellow coat, green scarf. He is original: not a likeness of the owner or of any film's character.
- Colours come from `paleta.py`. No downloaded asset, no paid service, nothing published.

## What comes back
The package `guache` (target `vendor/studio/guache`): the module, the two sequences, README, CHANGELOG. With it, previews the owner can watch on his phone, the measured size of each part, and an honest verdict on the three fixes.
