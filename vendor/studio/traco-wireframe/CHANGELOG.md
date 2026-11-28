# Changelog

## 1.0.1
_2026-11-13_

- Fixed: every mount logged one `console.error` (`THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN`), from three's depth sort computing a bounding sphere on the lines' 2-component `position`. Both geometries now carry their own endless sphere, so three computes none: a mount writes nothing to the console. Every frame is pixel-identical to 1.0.0 and the plates are 1.0.0's files, unchanged.
- The interface now states what a page that times its warm frames relies on: `update(partial)` always draws again on the next animation frame, inside a `requestAnimationFrame` callback queued at the call, even when nothing changed; `onReady({ firstFrameMs })` fires once, after the second frame. No behaviour changed.
- README: the fallback no longer names a `firstFrameMs` threshold (the page judges the warm frames); the Budget has the warm frame's CPU time at 585 × 1266.

## 1.0.0
_2026-11-12_

- The scene: five beats scrubbed by `progress` (floating chalk segments and threads, the flat plan on a floor grid with dimension marks, the half-built 3/4 view, the phone, the underline), the beat-1 camera drift, `onReady`, `onBeat`, `reducedMotion`, `palette`.
- Plates rendered from the scene (`plates/desktop-0N.jpg`, `plates/phone-0N.jpg`).
