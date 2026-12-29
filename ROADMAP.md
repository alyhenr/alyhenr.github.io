# Roadmap — Portfolio

## Queue
- **Connect the new portfolio's contact form to the Gateway** (building, direct) — He asked it on a call (2026-12-28): "connect the gateway [...] so that if someone messages anything we can see it in our inbox".
  Goal: a message sent on the live portfolio reaches Jarvis's inbox.
  In:
  - js/contact-config.js: GATEWAY_URL = https://gateway.alyssonhra99.workers.dev and the real TURNSTILE_SITE_KEY, 0x4AAAAAAG7KDRq7of7MTPdF (public, from ROADMAP's deploy-day chore). The Gateway is live on Cloudflare since 22/12 and lists https://alyhenr.github.io as an allowed origin.
  - Check the form against the Gateway's real contract (its README), including the 422's fields and the 429's Retry-After.
  - Bring the docs in step with the new site being the published one (Jarvis's note of 28/12).
  Out: the look; new fields; sending any real message from a test; publishing (his approval).
  Done when:
  - The QA passes with the Gateway mocked, and no test sends to the real one.
  - The report says plainly what can only be proven on the live site: one real message, sent by him, seen in the inbox. It names the Cloudflare widget's hostname (alyhenr.github.io) as the thing to check if the anti-bot check refuses.
- **Play Studio's painted opening (guache) on the site** (ready) — The climb from the mountain to space becomes the full painted sequence you asked for, instead of a wipe between three stills.
  Goal: scrolling the opening of /pt/ and /en/ plays Studio's painted sequence from vendor/studio/guache/ (0.1.0), forwards and back, with the page's texts and planets in place.
  In:
  - Name the module in `data-src` on `[data-sequencia]` in novo/pt/index.html and novo/en/index.html; novo/js/abertura.js already mounts it.
  - `stageNovo` (.github/stage-site.mjs) publishes only what the page needs from vendor/studio/guache/: index.js, any module it imports and media/ whole. No source/ or previews/.
  - Check that the texts and the planet buttons sit right over the drawings at the three held moments (progress 0 to .08, .44 to .56, .92 to 1), and adjust the page's timing if they don't.
  - QA with the real package: both sizes, Chromium and WebKit, scrolling down, up and in jumps, and the return to the stills when it can't load.
  - Measure the phone's weight again; update ARCHITECTURE.md and DESIGN.md, and remove the matching line from Fixes and chores.
  Out: any edit inside vendor/studio/guache/ (a change goes back to Studio as a new version), new copy or layout, the previous site, publishing (his approval).
  Done when:
  - In /pt/ and /en/, at phone and desktop sizes, the sequence takes over from the stills without a flash and follows the scroll both ways.
  - Texts and planet buttons line up with the drawings at the three held moments, shown in screenshots of both sizes.
  - With reduced motion, Save-Data, a slow connection or a weak phone, no guache file is requested; if the module or its first part fails, the stills stay.
  - The first painting's weight on a phone doesn't grow (0.33 MB today): the sequence loads only after `load`, and its measured total is in ARCHITECTURE.md.
  - The staged site has the module and all its media, and none of Studio's source or previews; the full QA passes.
  - The report says plainly that a real iPhone is untested and gives him the steps to try it on his phone before he approves the push.

## Ideas

## Fixes and chores
- New portfolio, before the push: guache 0.1.0 decodes without end while the page rests on many drawings (28 of 54 rests tried; about 1,000 decodes a second and 124% of a core in Chrome). Asked of Studio on 29/12. When the new version arrives: add to `novo-guache` a check that nothing is decoded at rest on drawings 0 to 26, both ways, in both engines; then see if Safari's limit in `novo/js/abertura.js` is still needed.
- New portfolio: publishing is committed (3d7ec9d, his word of 28/12) and done once the push is live. Waiting on him: which social networks show, and the unfinished works' names.
- Proposed, waiting on the owner's word: remove the previous site's code (root pages, `css/`, `js/` but the form's config, `fonts/`, `img/`, `plugins/`, `vendor/`, the scene's tools, and their checks and flows). The Alvarás policy's word-for-word check reads the root copy today, so it needs another reference first.
- New portfolio: try the climb, with Studio's sequence, on a real iPhone and a budget Android (tested in Chrome and Playwright's WebKit at phone size only). Watch for a pause of about a second the first time each part of the film comes in (at about 20, 35, 60 and 80% of the way up): Playwright's WebKit shows it now and then, inside Studio's module.
- New portfolio: its policy (`novo/privacidade.html`) adds legitimate interest (LGPD art. 7º, IX) for messages that aren't about a job. The owner hasn't confirmed reading it.
- Deploy day for the form: set `GATEWAY_URL` and the real `TURNSTILE_SITE_KEY` in `js/contact-config.js` (nothing else changes; the public site key is `0x4AAAAAAG7KDRq7of7MTPdF`, Managed mode, created 21/12, and Jarvis gives the Worker's address after the Gateway's first deploy), with alyhenr.github.io as the widget's hostname in Cloudflare and the Gateway's allowed origin. The Gateway must list `Retry-After` in `Access-Control-Expose-Headers` (else a 429 shows its message but the button doesn't wait).
- `privacidade.html` was written from the brief and the owner's decisions, without the Gateway's docs/PRIVACY.md text (not in this repo; asked of Jarvis 13/11): bring its wording in line when that text arrives, and confirm 422's per-field shape (the form reads `fields` as an object or a list of `{field, message}`).
- The privacy page is linked from the form's LGPD note only; a "Privacidade" link in every footer is six edits (the Alvarás pages too).
- Pre-existing: on a WebKit phone, `/#contato` (every page's "Pedir orçamento") can land about a screen above the form, because the calculator above it grows after the jump.
- traco-wireframe 1.0.1 is in (28/11): no console error, so the QA allows none. Check the 33 ms warm-frame gate on a real budget Android when one is at hand.
- Firefox Add-ons: the Alvarás page shows "Firefox Add-ons: em revisão" (disabled) and no store link; fill the button when the listing is approved.
- The Alvarás policy's Contato line shows an e-mail (verbatim from alvaras-pg's PRIVACY.md), the one contact left on the site; changing it means editing PRIVACY.md in the extension's repo first, then this copy, with the date in both.

## History
- 2026-12-28: New portfolio in Guache: the painted opening and the site around it
- 2026-12-27: New portfolio: two visual directions for the mountain-to-space scene
- 2026-11-15: Connect the contact form
- 2026-11-15: Scene 1.0.1: the iPhone plays it
- 2026-11-15: Mount the Traço scene
- 2026-11-12: Build the site: Traço
- 2026-11-12: Design directions, round 2
- 2026-11-12: Design directions
- 2026-11-12: Publish only the site
- 2026-11-12: Adopt into our standard
