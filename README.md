# alyhenr.github.io

My site, in Portuguese and English: a painted climb from a mountaintop to
space, where each planet is something I build, plus the browser extensions I
publish, along with the privacy policy each one needs.

**Live:** <https://alyhenr.github.io>

Hand-written HTML, CSS and vanilla JS. No framework, no build step, no
dependencies: the site's files are served exactly as committed.

---

## Structure

```
novo/                 the site, published at the root of the domain
  index.html          the first screen: Português or English
  pt/  en/            the page, once per language: the climb, the menu, the works, contact
  privacidade.html    the contact form's privacy policy (privacy.html in English)
  plugins/            browser extensions  ← URLs are frozen, see below
  404.html            custom not-found page
  css/cores.css       the fonts and every colour
  css/site.css        everything else
  js/                 the climb, the menu and the form, as ES modules
  img/  fonts/        the paintings and the self-hosted fonts
js/contact-config.js  the form's endpoint and Turnstile site key (the one config place)
```

The other pages and folders at the root (`index.html`, `css/`, `js/`,
`vendor/`…) are the previous site: kept and tested, no longer published.

## Design

"Guache": gouache paintings, cut paper and a red brush stroke. The scroll
climbs from the mountain to space and back; with reduced motion, data saving
or a weak phone, the same paintings stay still. The design is in `DESIGN.md`.

## ⚠️ Frozen URLs

These are submitted to the Chrome Web Store and Firefox Add-ons. A moved or
dead policy URL fails review — not just the first one, every future one:

```
/plugins/
/plugins/alvaras/
/plugins/alvaras/privacidade/
```

They live in `novo/plugins/`. The policy text is a verbatim copy of `PRIVACY.md` in the extension's own
repo. Restyle it freely; **do not reword it**. Reviewers compare it against
the manifest, and any discrepancy is a rejection. Change both files together
and update the date in both.

These pages carry no script: reviewers and crawlers may not run JavaScript.

## Running it locally

```sh
node .github/stage-site.mjs _novo --novo
node .jarvis/serve.mjs 8000 _novo
```

Open <http://localhost:8000>. It serves the site the way Pages does, 404
included.

## Checks

`node .jarvis/qa.mjs` checks every local link, the frozen URLs, that both
languages match, that only the policies show an e-mail, and the pages in
Chromium and WebKit with Playwright. `package.json`
exists only for that; the site itself still has no dependencies.

## Deploying

Push to `main`. The workflow in `.github/workflows/deploy.yml` stages
`novo/` and the form's config with `.github/stage-site.mjs --novo` and
publishes only those to GitHub Pages.
