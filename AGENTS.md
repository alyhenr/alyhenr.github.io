# Portfolio — agent rules

Alysson's site on GitHub Pages, in Portuguese and English, in the Guache look (DESIGN.md, "The site: Guache"): static HTML, CSS and vanilla JS, no build. **The site is `novo/`.** The previous one (Traço) is still at the repo's root, tested but not published. PRODUCT.md says what it is, ARCHITECTURE.md how it's built, docs/MAP.md where things are, README.md is the public repo readme (kept, accurate).

## Commands
- `node .jarvis/qa.mjs`: the full QA (install, syntax, links, tokens, frozen-urls, published, directions, estimate, HTTP checks, Playwright flows in Chromium and WebKit, desktop and phone). Writes `.qa/qa-report.json`.
- `node .jarvis/qa.mjs syntax links tokens frozen-urls published`: the quick static checks (the project's lint); `novo` stages the site into `.qa/novo` the way the deploy does and checks it; `published` checks deploy.yml, and the previous site staged into `.qa/site`.
- `node .jarvis/qa.mjs estimate`: the calculator's unit tests against the agency's quote rules. `gateway`: the contact form's request and answers (`js/contact.js`). `directions`: the design directions' rules (the opening's two and round 2's).
- `node .jarvis/qa.mjs flows` or `node .jarvis/qa.mjs <flow>` (e.g. `contact`): browser flows only.
- `node .github/stage-site.mjs _novo --novo`, then `node .jarvis/serve.mjs 8001 _novo`: the site locally the way Pages serves it. `node .jarvis/serve.mjs 8000`: the previous one.
- First run on a machine: `npx playwright-core@1.53.2 install chromium webkit`.

## The site: `novo/`
- Published since the owner's word of 28/12/2026: deploy.yml stages with `--novo`, and `published` fails without it.
- It shares no code, style or asset with the previous site, except the form's config: `js/contact-config.js`, copied in when it is staged, like Studio's sequence. So look at it staged (Commands). A draft for his devices: `jarvis draft start portfolio _novo`, only when he asks for the link (Core blocks it in a build).
- `pt/index.html` and `en/index.html` are one page in two languages: every change goes in both (`novo` compares their structure). `privacidade.html` and `privacy.html` too, with the date.
- No top bar, no footer, no job title, no list of technologies. His sentence opens it. What he hasn't decided stays hidden: social networks, the unfinished works' names, the blog.
- Checks: `node .jarvis/qa.mjs novo`, and the flows `novo-*` (served under `/_novo/`).

## The previous site (repo root)
- Traço: the root `*.html`, `css/`, `js/`, `fonts/`, `img/`, `plugins/`, `vendor/`. A change there reaches no visitor, except `js/contact-config.js`. It stays, with its tests, until the owner approves its removal.
- The rules marked (previous site) are about it.

## Rules
- **Every push to `main` deploys to production** (`.github/workflows/deploy.yml`), and publishes only what `.github/stage-site.mjs --novo` stages: `novo/` whole, plus `js/contact-config.js` and Studio's sequence (`vendor/studio/guache/`, its module and media). So nothing of ours goes inside `novo/`. The repo itself is public, so nothing secret or private goes in it, ever.
- **Frozen URLs**: `/plugins/`, `/plugins/alvaras/` and `/plugins/alvaras/privacidade/` are submitted to the Chrome Web Store and Firefox Add-ons. Never move or delete them (`novo/plugins/…`; `novo` guards them, and `frozen-urls` the previous site's).
- **Privacy policies are verbatim**: `novo/plugins/<slug>/privacidade/index.html` copies `PRIVACY.md` from the extension's repo word for word, and so does the previous site's `plugins/<slug>/privacidade/` (`novo` compares the two). Restyle freely; never reword. A change goes in all of them together, with the "Última atualização" date updated in each. Each extension has its own policy (a shared generic one is a rejection reason).
- **Policies and extension pages work without JavaScript**: the three `plugins/` pages carry no `<script>` at all (reviewers and crawlers may not run JS). `novo` checks it (`frozen-urls` and `privacy-policy-without-js` for the previous site).
- **Contact is the form only**: no phone number, e-mail or WhatsApp link on any page, and never the word "sênior". The exceptions are the data-request e-mail on the policies: the Alvarás policy's verbatim Contato line, `privacidade.html` and `privacy.html`. `novo` checks it, and `published` for the previous site.
- **Prices come from the agency** (previous site): `vendor/web/prices/` is never edited here. The calculator's math is its `quote()`, and Pacotes prontos in `index.html` must match `prices.json` (`estimate` checks it). A new catalogue version is taken from the delivery hub and replaces the folder.
- **Studio pieces are Studio's**: never build or imitate one: `guache`, the site's painted sequence (DESIGN.md, "The site: Guache"), or the previous site's. Never edit `vendor/studio/guache/` or the traco-wireframe scene (`vendor/studio/traco-wireframe/`, as delivered); a change goes back to Studio as a new version. A new version replaces the folder, then `node tools/bundle-scene.mjs` rebuilds `js/scene/traco-wireframe.js` (never edited by hand) and `sh tools/plates.sh` remakes `img/plates/` from its plates.
- **Colours only from `novo/css/cores.css`**; nothing else hardcodes one (`novo` checks). In the previous site, colours and sizes only from `css/tokens.css` (`tokens`).
- **`404.html` uses root-absolute paths only**; every other page uses relative paths for its depth.
- **No dependencies in the site**: `package.json` is tooling only (playwright-core for the QA; three and esbuild, pinned, for the scene's committed bundle). Don't add a framework or build step without a roadmap item.
- **Never let a test send the contact form anywhere**: the config names the real Gateway, so the QA cuts every request off the local server, in every flow (`e2e/flows/_rede.mjs`, the `rede` step; `novo-rede` proves it's on), and `novo-contato` and `contact-send` answer for the Gateway and Turnstile themselves (route mocks). A flow that opens its own browser calls `semSaida` on its context. A form tried by hand on a local server is stopped only by Turnstile's hostnames: don't submit it.
- **The form's endpoint and Turnstile key live in `js/contact-config.js` only.** They are the real ones (`novo` refuses an empty address or a test key); an empty `GATEWAY_URL` switches sending off and the form says so. Never commit a secret there (the site key is public).

## Adding things
- **An extension**: `novo/plugins/<slug>/index.html` and `novo/plugins/<slug>/privacidade/index.html` (no scripts), and an item in the list in `novo/plugins/index.html`. Once submitted to a store, both paths go in the `FROZEN` list of `.jarvis/qa.mjs` (it is also checked in the previous site while that exists).
- **A work**: a planet and its `#obra-*` dialog, in both `novo/pt/` and `novo/en/`.
- **A page**: anything inside `novo/` is published by itself. In the previous site: copy the header and footer from a page at the same depth, and add it to the `PAGES` list in `e2e/flows/pages.flow.mjs`. A page at the root is staged by itself; a new top-level folder the site uses goes in `SITE_DIRS` in `.github/stage-site.mjs` (and a single vendored file in `SITE_FILES`), or it isn't staged (`published` fails on its links).

## Gotchas
- The HTTP checks and flows run against the staged folders, not the repo: `.qa/novo` (the site, under `/_novo/`) and `.qa/site` (the previous one, at `/`). A file the staging leaves out 404s there.
- Playwright's text and role locators skip `<noscript>` content: use CSS locators there.
- The `links` check reads the pages' `href`/`src` and the scripts' `import`s and `new URL('…', import.meta.url)`, relative to each file.
- Previous site: the header and footer are written out in each of the six pages (no injected chrome): a nav change is six edits.
- The stage drops the scene when its warm frames' median is over 33 ms (`js/stage.js` `timeFrames`; `reason` `slow-frames`); a busy machine's software WebGL can be, so `stage-live` re-mounts with `frameBudgetMs` when the page's own mount fell back for that reason. Any other reason fails it. Don't time the gaps between frames: headless Chromium spaces them 2–135 ms apart on an empty page.
- `published` doesn't scan the minified bundle for phone numbers (three's constants match).
- `scene` (QA step) fails when `js/scene/traco-wireframe.js` isn't what `tools/bundle-scene.mjs` makes, or is over 140 KB gzip: rebundle after `npm ci` (three or the package changed).
- In `novo/js/telas.js`, the history follows the open dialogs one step at a time: `history.back()` lands later, so a second step asked for meanwhile can leave the page.
- In `novo/`, a still's edge is a fixed mask that slides (`site.css`, `.vivo .quadro + .quadro .cena`): animating `mask-position` would repaint every frame.
- Playwright's Chromium has no H.264: there the opening stays on the stills. `comVideo` (`e2e/flows/_novo.mjs`) opens the machine's Chrome for the flow that needs the sequence, and `--record` films in it. In WebKit its films load from `blob:` URLs: a flow that blocks the network lets those through.
- Never run two WebKit pages with the film at once, nor force its WebCodecs road there (`data-road`) without a memory limit: on guache 0.1.0 it passed 4 GB in seconds. Close every browser and simulator you open.
- The site started from zero (the owner, 26/12): reuse no code, style or asset of the previous one in it. `design/directions/` already follows this.
- Round 2's `site.js` and `flow.js` are one file copied into each `design/history/round-2/NN-*/` (the `directions` step fails when they differ).
- The opening's directions pin their frames and move them by the scroll: a test scrolls the page (`scrollBy`), since `scrollIntoView` on a frame does nothing.
- Commit format: a short subject, a blank line, the why.
