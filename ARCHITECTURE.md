# Portfolio — architecture

## Stack
Hand-written HTML, CSS and vanilla JavaScript. No framework, no build step at deploy, no runtime dependencies: the committed files are the site. `package.json` holds tooling only: `playwright-core` for the QA, and `three` and `esbuild` (pinned) for the previous site's one generated file, its scene's bundle (`js/scene/traco-wireframe.js`), which `tools/bundle-scene.mjs` makes by hand and which is committed.

## Where it runs
GitHub Pages, as a user page (repo `alyhenr/alyhenr.github.io`, served at the domain root).
- `.github/workflows/deploy.yml` runs on **every push to `main`** (and by hand), so a push to main is a production deploy.
- It stages the site with `.github/stage-site.mjs _site --novo` and uploads only that folder as the Pages artifact: `novo/` whole, at the domain's root, plus `js/contact-config.js` and Studio's sequence (`vendor/studio/guache/`: `index.js` and `media/`), with dotfiles left out.
- Our docs, design mockups, roadmap, QA and tooling stay in the (public) repo and are never served.
- Pages serves `404.html` for any missing path, at any depth, and keeps that path in the address bar.

There is no backend of its own, no database, no API keys and no environment variables. The contact form posts to the Gateway (a separate service that receives our sites' forms) behind Cloudflare Turnstile; both are set in `js/contact-config.js`. An empty endpoint there switches sending off: the form validates and says the message was not sent.

## The site (`novo/`)
What the deploy publishes. `.github/stage-site.mjs <out> --novo` stages it as it sits at the domain's root, with `js/contact-config.js` and Studio's sequence copied in. Static HTML, CSS and ES modules, no build and no dependencies, and none of the previous site's code.
- **Languages**: `/` only chooses; `/pt/` and `/en/` are twin static pages. The choice is kept in `localStorage` (`idioma`) to have it already chosen next time. Changing it in the menu carries the scroll's progress over in `sessionStorage`.
- **The climb** (`js/abertura.js`): `.abertura` is 480svh tall with a sticky stage. The scroll gives a progress 0–1; `js/momento.js` turns it into how much of each still is painted (`--r`), covered (`--s`) and how visible its text is (`--t`); the CSS does the rest with transforms.
- **Two versions** (`js/modo.js`, before the first paint): `vivo` as above; `parado`, the three stills as plain pages, for reduced motion, Save-Data, 2G/3G or `deviceMemory` ≤ 2. Without JavaScript it is `parado` too, with the menu's sheets and the works laid out below.
- **Studio's sequence** (`vendor/studio/guache/` 0.1.0, its README has the interface): `data-src` on `[data-sequencia]` in both pages names it, and `stageNovo` copies its `index.js` and `media/` to the same path, nothing else of the package. It loads after `load`, only in `vivo`.
  - The stills stay in front until `onReady`, then dissolve into it (`.entrando`, 300 ms, then `.com-sequencia`); `onError` or a failed import puts them back (`data-falha` on the host says why).
  - It comes in five parts, and a part still on its way shows the nearest drawing it has. The page compares the canvas's `data-drawing` with the package's own table (`stops`): more than 12 drawings off for 1.5 s, and the stills stand in until it catches up. `data-drawing` isn't in Studio's README: check it on a new version.
  - In Safari it plays as a video, and if that stalls the module moves to WebCodecs. In 0.1.0 that road can decode without end at rest (its cache drops what it just decoded), and WebKit's memory then grows by gigabytes. So in Safari the page takes the sequence down as soon as the canvas's `data-road` says `webcodecs`, and the stills carry on (flow `novo-guache-travada`). Chrome plays on that road: there the loop costs a core, and the fix is Studio's (asked 29/12).
  - The texts and planets hold where the table holds (0–.08, .44–.56, .92–1); the `novo` step checks that, and the flow `novo-guache` compares the drawings there with the stills.
- **Menu and works** (`js/telas.js`): native `<dialog>`s; each one open is a history entry, so Back closes it. `abertas` is what is on screen and the history follows it, one step at a time, since a step back only lands a moment after it is asked for.
- **The form** (`js/contato.js`, `js/gateway.js`): the same Gateway contract and config as the previous site's form, without the estimate. It answers in the page's language with its own messages, always sends `locale: 'pt-BR'`, and loads Turnstile on the form's first focus.
  - The Gateway's contract (its README and code, by Jarvis, 29/12): 422 `invalid_fields` has `fields` as an object of `{ code, message }` (with neither e-mail nor phone, `one_of_required` on both); 400 `turnstile_missing` and 403 `turnstile_failed` start the check over; 429 has `Retry-After` in whole seconds, 1 to 600 and readable by the page, and the button waits it out, saying how many minutes when it's over one. It takes 5 sends per address in 10 minutes, refused ones included.
  - A refused key (401), a refused origin (403) and a crash (500) come without CORS headers, so the page can't tell them from a cut connection: it says the message couldn't get through.
  - Turnstile's site key works only on the hostnames listed in its Cloudflare widget (alyhenr.github.io), and its secret is the Gateway's.
- **Weight on a phone** (measured 28/12, text gzipped): 0.33 MB to the first painting, unchanged by the sequence, and 0.65 MB with the other two stills. After `load` the sequence adds 6.80 MB (parts of 1.19, 1.58, 2.28, 0.67 and 1.08), 7.46 MB in all; on a desktop it is 13.15 MB. The menu's pictures are 0.12 MB more, when it opens.

## The previous site (repo root, not published)
The Traço storefront, still in the repo and still tested. `.github/stage-site.mjs <out>` without the flag stages it, for the QA only.
- **Pages**: one HTML file per page: `index.html` (Início), `projetos.html`, `privacidade.html` (the form's privacy policy, no script), `plugins/index.html`, `plugins/<slug>/index.html`, `plugins/<slug>/privacidade/index.html` and `404.html`.
  - Each page writes out the shared header (nav: Início, Projetos, Extensões) and footer. There is no script-injected chrome, so every page reads without JavaScript.
  - The store pages (the three `plugins/` pages) carry no script at all.
- **Styles**:
  - `css/tokens.css` holds the `@font-face` rules and every colour, type size, space and motion token, light and dark (`prefers-color-scheme`). The stage set is dark in both modes.
  - `css/site.css` holds the components (header, footer, stage, beats, packages, calculator, quote card, form, diagrams, facts, doc).
  - The fonts are self-hosted in `fonts/` (Anybody variable, and Hanken Grotesk variable 400–600, both latin subset, `font-display: swap`). Only Anybody is preloaded.
- **The stage** (`js/stage.js`, a classic script, home only):
  - It turns the scroll through `.spine` into `progress` 0–1, piecewise per beat section. The hero is 0–.15, Conversa .15–.30, Proposta .30–.50, Sinal .50–.72, Entrega .72–.90 and O site é seu .90–1 (the scene's beats start at 0, .30, .50, .72, .90).
  - It swaps the five plates (`img/plates/`, WebP + JPEG, phone and 1280/1920 desktop) at .30/.50/.72/.90 with a 400 ms crossfade, which is also the reduced-motion version, and drives the "Passo N de 4" counter.
  - The plates are Studio's renders of the scene at each beat's still (`vendor/studio/traco-wireframe/plates/`, resized by `tools/plates.sh`), cropped around the scene's own centre so plate and scene line up when they crossfade.
  - Without JS, plate 1 stays and every beat reads.
  - **Studio's scene** (traco-wireframe 1.0.0, `vendor/studio/traco-wireframe/`, directed in `design/scenes/traco-wireframe.md`):
    - It imports `three` by name, so `tools/bundle-scene.mjs` bundles it with three 0.187.0 into `js/scene/traco-wireframe.js` (138 KB gzip; the budget is 140), the module the stage's `data-scene-src` names.
    - Its interface (its README): `mount(host, { progress, reducedMotion, palette, onReady({ firstFrameMs }), onBeat(n), onError(reason) }) → { update(partial), destroy() }`. `palette` is `{ background, vignette, chalk, dim, grid, amber }`, taken from the tokens.
    - The page imports it after `load` and the first contentful paint, when idle, and only with WebGL 2, no reduced motion, no Save-Data and `deviceMemory > 2`; otherwise the script is never fetched.
    - `onReady` starts the frame test behind the plates: `firstFrameMs` (shader compile, context creation) is recorded, not judged; the stage asks for 7 more frames with `update()`, times each from the frame's start to the end of the scene's draw, skips the first and plays the scene when the median of the other 6 is within 33 ms (`.stage.is-live` fades the plates out); over it, the scene is destroyed and the plates stay (`reason` `slow-frames`). `onBeat` (1–5) drives the counter while the scene is live. `onError`, a failed load, or reduced motion turning on puts the plates back.
    - The scene pauses itself when the tab is hidden or the stage is off screen.
    - `window.TracoStage` exposes `mountScene()`, `refusal()`, `auto` (the page's own mount) and the state (`reason` says why the scene isn't live) for the QA.
- **The calculator and form** (`js/site.js`, a module, home only):
  - It fetches `vendor/web/prices/prices.json` and builds the tier and add-on rows from it.
  - It quotes through `js/estimate.js` (pure; the QA imports it in Node), which calls the agency's `quote()` from `vendor/web/prices/quote.mjs`. The math is the agency's, never ours.
  - "Levar para o contato" and each package's "Quero este" write the estimate line (and its short line, `calcShort`/`packageShort`) into the form, which validates (`validContact`: an e-mail or a phone with DDD).
- **Sending the form** (`js/site.js` with `js/contact.js` and `js/contact-config.js`):
  - `js/contact-config.js` is the one config place: `GATEWAY_URL` , `FORM_KEY` and `TURNSTILE_SITE_KEY`, the real ones.
  - With an endpoint, the form keeps a 65 px box for the Turnstile widget from the start, and loads Cloudflare's script (explicit render, pt-BR, `flexible`) when the form is within 600 px of the screen or touched. The home's first load never fetches it.
  - `js/contact.js` (pure; the QA's `gateway` step tests it in Node) holds the Gateway's contract: `submitUrl`, `submission` (the contact field becomes `email` or `phone`; the estimate's full text goes at the end of `message`, which the Gateway requires, and its short line in the 120-character `estimate`; every field cut to the Gateway's lengths) and `readAnswer` (201, 422 `invalid_fields` with per-field messages as an object or a list, `turnstile_failed` and `turnstile_missing`, 429 with Retry-After, 5xx, others). The Gateway's pt-BR `message` is shown as it comes; ours only fill in for an answer without one, and for a cut connection.
  - While sending, the button is disabled and reads "Enviando…", and a second submit does nothing. After every answer the widget is reset (its token is single-use). A 429 keeps the button disabled for Retry-After (at most 600 s, the Gateway's longest). Success clears the form.
  - Pacotes prontos is static HTML (crawlers, no JS), and the QA compares it with `prices.json`.
- **Diagrams** (`js/flow.js`, Projetos): live SVG architecture diagrams (`[data-flow]`, packets along `path[data-wire]`, a log). They idle off screen, and reduced motion shows a still.
- **Vendored packages** (`vendor/`): `vendor/web/prices/` is the web agency's catalogue (prices 1.1.0); `vendor/studio/traco-wireframe/` is Studio's scene (1.0.0), published only through its bundle and the plates made from it. Neither is edited here: ask the agency or Studio for a change and take the next version.

## Paths
- Links are document-relative, in both sites: nested pages prefix `../`, `../../`, `../../../`.
- `404.html` is the exception: it uses root-absolute paths only (`/css/…`), because Pages serves it at whatever depth was mistyped. A move to a project page (a path prefix) would break it.
- Module scripts resolve their files from `import.meta.url`.

## Data
- The site has no server or database of its own.
- The content lives in the HTML (the previous site's prices in `vendor/web/prices/prices.json`).
- The visitor's browser keeps the chosen language, nothing else past the visit. The contact form's data goes to the Gateway; `privacidade.html` and `privacy.html` say what, why, who sees it, the retention (while the lead's agency job is open; up to 90 days for one that went nowhere; the Gateway itself holds a message until Core pulls it, 30 days at most, and the IP only as a salted hash for hours), processing outside Brazil (Cloudflare), that only the owner answers, Turnstile, and the e-mail for data requests.
- The Alvarás privacy policy page is a verbatim copy of `PRIVACY.md` in the extension's own repo (alvaras-pg).

## QA
`node .jarvis/qa.mjs` runs Jarvis's web kit (`.jarvis/web/kit.mjs`). Its steps:
- `npm ci`.
- JS syntax.
- `scene`: the committed bundle is what `tools/bundle-scene.mjs` makes now, and within 140 KB gzip.
- A local link checker over the pages and the scripts' module imports and `new URL(…, import.meta.url)`.
- `tokens`: no colour outside `css/tokens.css`.
- `novo`: the site, staged into `.qa/novo`: its links and colours, the frozen URLs without scripts, the Alvarás policy word for word, the two languages' structure, the climb's timing, the Gateway's contract, the form's real config and a phone's first load.
- `rede`: cuts the network for every page the flows open (`e2e/flows/_rede.mjs`), since the config names the real Gateway.
- The other checks below are about the previous site, except `published`'s look at deploy.yml.
- The frozen-URL checks: the store pages exist, have no script, and every page's nav links `/plugins/`.
- `estimate`: the calculator's quotes against the agency's rules for the four tiers and every add-on, and Pacotes prontos against `prices.json`.
- `gateway`: the form's request to the Gateway and its reading of each answer (`js/contact.js`).
- `directions`: the rules of the opening's two directions (`design/directions/`) and of the round-2 mocks (`design/history/round-2/`). `design/` is never published.
- `published`:
  - It checks that deploy.yml stages with `--novo` and uploads what it staged, then stages the previous site into `.qa/site`.
  - It checks the staged folder holds every linked page, asset and frozen URL, and none of our files.
  - It checks that no staged page shows a phone, an e-mail, "sênior" or an app kept off the site. The two policies (Alvarás's verbatim Contato line and `privacidade.html`) may show the one data-request e-mail, and `privacidade.html` must name the 90 days, Turnstile and that e-mail.
- Then the HTTP checks (our files 404) and the Playwright flows in `e2e/flows/`, run against `.jarvis/serve.mjs` serving `.qa/novo` under `/_novo/` (the `novo-*` flows) and `.qa/site` at `/`.
  - `serve.mjs` is a zero-dependency stand-in for GitHub Pages: directory index, `.html` fallback, `404.html` with status 404.
  - The flows run in Chromium and WebKit, at desktop and phone sizes.
  - The production site has no separate dev server, so there is no dev pass.
  - `novo-contato` runs the site's form with sending off and then with the repo's own config; `contact` runs the previous one's with sending off, and `contact-send` with a made-up endpoint. They answer for the Gateway and Turnstile themselves (a stub of its explicit-render API), so no test reaches either.

<!-- integrations:start (generated from jarvis.json `integrations` by `jarvis integrations docs`: change the bindings, not this block) -->
## Integrations

| Provider | For | Account | Resource | Environment | Links |
|---|---|---|---|---|---|
| Cloudflare | dns | — | turnstile-portfolio-contact | production | [docs](https://developers.cloudflare.com/turnstile/) · [dashboard](https://dash.cloudflare.com/?to=/:account/turnstile) · [dashboard](https://dash.cloudflare.com) |
<!-- integrations:end -->
