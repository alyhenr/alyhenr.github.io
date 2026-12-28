# Roadmap — Portfolio

## Queue
- **New portfolio in Guache: the painted opening and the site around it** (ready, direct) — The owner saw Studio's motion test and approved it: "ficou bem legal por mim, seguimos, vamos avançar com o portfólio" (call, 2026-12-28).
  Goal: the new portfolio, from the chosen Guache direction (design/directions/02-guache), working whole and ready for him to look at.
  Starts from: Studio's motion test and its verdict (the delivery of 2026-12-27), the direction's pitch, and his words in docs/IDEAS.md (the portfolio from scratch, the text about him, its tone, the two languages).
  In:
  - The full scene's direction, sent to Studio as a request: the mountain, the drone's release, the climb and the painted space, driven back and forth by the scroll, one sequence for phone and one for desktop, fixing what the test's verdict named.
  - The site, written from scratch with none of the old code: a first screen that is only the language choice (Portuguese or English), like a small game menu; no top bar and no footer; the game-style menu; works as planets; about him; contact. The language can be changed later in the menu.
  - Copy in both languages from his own words, opening with "No momento, eu brinco com software"; no job title and no list of technologies.
  - The page works with the still paintings first, so it doesn't wait on Studio; the sequence goes in when it arrives.
  - The still version for reduced motion, data saving and slow phones. Keep the extensions' pages and privacy policies at the addresses the stores use, and the contact form's connection.
  Out: publishing or replacing the live site (his word, later); the blog and its agent; moving the character as in a game; a custom domain; paid services.
  Leave for him, without inventing: which social networks appear, and the unfinished works' names; hide what isn't decided.
  Done when:
  - On phone and desktop he can choose a language, scroll the whole opening both ways, open the menu, see the works and reach contact.
  - It is usable with keyboard and with reduced motion, and readable before the sequence loads.
  - The measured weight on a phone is in the report, beside the 4 to 7 MB estimate.
  - The old public links (extensions and policies) still answer.
  - He has a preview link, and nothing has been published.
- **Connect the new portfolio's contact form to the Gateway** (agreed, direct) — He asked it on a call (2026-12-28): "connect the gateway [...] so that if someone messages anything we can see it in our inbox".
  Goal: a message sent on the live portfolio reaches Jarvis's inbox.
  In:
  - js/contact-config.js: GATEWAY_URL = https://gateway.alyssonhra99.workers.dev and the real TURNSTILE_SITE_KEY, 0x4AAAAAAG7KDRq7of7MTPdF (public, from ROADMAP's deploy-day chore). The Gateway is live on Cloudflare since 22/12 and lists https://alyhenr.github.io as an allowed origin.
  - Check the form against the Gateway's real contract (its README), including the 422's fields and the 429's Retry-After.
  - Bring the docs in step with the new site being the published one (Jarvis's note of 28/12).
  Out: the look; new fields; sending any real message from a test; publishing (his approval).
  Done when:
  - The QA passes with the Gateway mocked, and no test sends to the real one.
  - The report says plainly what can only be proven on the live site: one real message, sent by him, seen in the inbox. It names the Cloudflare widget's hostname (alyhenr.github.io) as the thing to check if the anti-bot check refuses.

## Ideas

## Fixes and chores
- New portfolio, when Studio delivers `guache`: name its module in `data-src` on `[data-sequencia]` in `novo/pt/` and `novo/en/`, stage its files (`stageNovo`), check both sizes and measure the phone's weight again.
- New portfolio: publishing is committed (3d7ec9d, his word of 28/12) and done once the push is live. Waiting on him: which social networks show, and the unfinished works' names.
- Proposed, waiting on the owner's word: remove the previous site's code (root pages, `css/`, `js/` but the form's config, `fonts/`, `img/`, `plugins/`, `vendor/`, the scene's tools, and their checks and flows). The Alvarás policy's word-for-word check reads the root copy today, so it needs another reference first.
- New portfolio: try the climb on a real iPhone and a budget Android (tested in Chromium and WebKit at phone size only).
- New portfolio: its policy (`novo/privacidade.html`) adds legitimate interest (LGPD art. 7º, IX) for messages that aren't about a job. The owner hasn't confirmed reading it.
- Deploy day for the form: set `GATEWAY_URL` and the real `TURNSTILE_SITE_KEY` in `js/contact-config.js` (nothing else changes; the public site key is `0x4AAAAAAG7KDRq7of7MTPdF`, Managed mode, created 21/12, and Jarvis gives the Worker's address after the Gateway's first deploy), with alyhenr.github.io as the widget's hostname in Cloudflare and the Gateway's allowed origin. The Gateway must list `Retry-After` in `Access-Control-Expose-Headers` (else a 429 shows its message but the button doesn't wait).
- `privacidade.html` was written from the brief and the owner's decisions, without the Gateway's docs/PRIVACY.md text (not in this repo; asked of Jarvis 13/11): bring its wording in line when that text arrives, and confirm 422's per-field shape (the form reads `fields` as an object or a list of `{field, message}`).
- The privacy page is linked from the form's LGPD note only; a "Privacidade" link in every footer is six edits (the Alvarás pages too).
- Pre-existing: on a WebKit phone, `/#contato` (every page's "Pedir orçamento") can land about a screen above the form, because the calculator above it grows after the jump.
- traco-wireframe 1.0.1 is in (28/11): no console error, so the QA allows none. Check the 33 ms warm-frame gate on a real budget Android when one is at hand.
- Firefox Add-ons: the Alvarás page shows "Firefox Add-ons: em revisão" (disabled) and no store link; fill the button when the listing is approved.
- The Alvarás policy's Contato line shows an e-mail (verbatim from alvaras-pg's PRIVACY.md), the one contact left on the site; changing it means editing PRIVACY.md in the extension's repo first, then this copy, with the date in both.

## History
- 2026-12-27: New portfolio: two visual directions for the mountain-to-space scene
- 2026-11-15: Connect the contact form
- 2026-11-15: Scene 1.0.1: the iPhone plays it
- 2026-11-15: Mount the Traço scene
- 2026-11-12: Build the site: Traço
- 2026-11-12: Design directions, round 2
- 2026-11-12: Design directions
- 2026-11-12: Publish only the site
- 2026-11-12: Adopt into our standard
