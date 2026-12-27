# Roadmap — Portfolio

## Queue
- **New portfolio: two visual directions for the mountain-to-space scene** (ready) — The owner is rebuilding the portfolio from zero as an immersive page; the scene has to impress as stills before anything is built.
  Goal: the designer draws the new portfolio's opening in two distinct directions, so the owner picks one before Studio and a build make it. His own words are in docs/IDEAS.md (call of 26/12).
  The concept, agreed: late afternoon, an open-air workshop on a mountaintop; an inventor (a tinkerer) sits with a notebook, worn hand tools and a small robot beside him, eating an apple. Scrolling makes him lift a drone and the camera climbs with it; the mountain shrinks, night falls, and it reaches space, where each project is a planet that opens the work.
  In: direction 1, realistic and cinematic; direction 2, illustrated. Each has four key frames, on desktop and phone: the mountain, the drone's climb, space with the project planets, and the menu open.
  In: the menu, game-like (big, few options, an animated panel over the blurred scene, a Call of Duty feel): Trabalhos, Sobre, Contato e redes; Blog has its place reserved. It is one tap away from the first second.
  In: a few short pt-BR lines about him, as draft copy, and a note per direction on how it would be made (3D, generated footage moved by the scroll, or a mix), its weight on a phone, and its still version for reduced motion or weak devices.
  Rules: no top bar and no footer; no technology lists, skills, CV or job-seeker tone; easy to use, with contact quick to reach. The character is original: the adventure mood of Avatar only, none of its characters or designs, and not a likeness made from a photo of the owner. Keep it distinct from Pop Garage's garage and mascot.
  Projects in the frames: only those already public on today's site, else neutral placeholders. Never name Lightkiln, the clip channels or the social profiles: whether they show is still his decision.
  Out: building the scene or the site, any change to the live site, the blog tool, free walking of the character. For the later build: packages, prices and the calculator leave only once Pop Garage is live, and the Alvarás pages and privacy policy keep their addresses.
  Chosen (the owner, call of 27/12): Guache (`02-guache`), with the inventor as he is, moustache included; Última luz is not. First comes a short Studio motion test (`design/scenes/02-guache.md`, asked of Studio 27/12); the scene and the site wait for his ok on it.
  Done when:
  - Two directions are in design/directions in the showcase layout, each with the four key frames on desktop and phone, and the preview opens on his phone.
  - Each frame is presentable as a still, and the menu and contact are clear without instructions.
  - Each direction states how it would be made, its phone weight and its fallback.
  - The report recommends one direction and why, and says plainly what in the frames is a placeholder.
  - The live site's files are unchanged.

## Ideas

## Fixes and chores
- Deploy day for the form: set `GATEWAY_URL` and the real `TURNSTILE_SITE_KEY` in `js/contact-config.js` (nothing else changes; the public site key is `0x4AAAAAAG7KDRq7of7MTPdF`, Managed mode, created 21/12, and Jarvis gives the Worker's address after the Gateway's first deploy), with alyhenr.github.io as the widget's hostname in Cloudflare and the Gateway's allowed origin. The Gateway must list `Retry-After` in `Access-Control-Expose-Headers` (else a 429 shows its message but the button doesn't wait).
- `privacidade.html` was written from the brief and the owner's decisions, without the Gateway's docs/PRIVACY.md text (not in this repo; asked of Jarvis 13/11): bring its wording in line when that text arrives, and confirm 422's per-field shape (the form reads `fields` as an object or a list of `{field, message}`).
- The privacy page is linked from the form's LGPD note only; a "Privacidade" link in every footer is six edits (the Alvarás pages too).
- Pre-existing: on a WebKit phone, `/#contato` (every page's "Pedir orçamento") can land about a screen above the form, because the calculator above it grows after the jump.
- traco-wireframe 1.0.1 is in (28/11): no console error, so the QA allows none. Check the 33 ms warm-frame gate on a real budget Android when one is at hand.
- Firefox Add-ons: the Alvarás page shows "Firefox Add-ons: em revisão" (disabled) and no store link; fill the button when the listing is approved.
- The Alvarás policy's Contato line shows an e-mail (verbatim from alvaras-pg's PRIVACY.md), the one contact left on the site; changing it means editing PRIVACY.md in the extension's repo first, then this copy, with the date in both.

## History
- 2026-11-15: Connect the contact form
- 2026-11-15: Scene 1.0.1: the iPhone plays it
- 2026-11-15: Mount the Traço scene
- 2026-11-12: Build the site: Traço
- 2026-11-12: Design directions, round 2
- 2026-11-12: Design directions
- 2026-11-12: Publish only the site
- 2026-11-12: Adopt into our standard
