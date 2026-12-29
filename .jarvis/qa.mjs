#!/usr/bin/env node
/**
 * The portfolio's QA: a static site (hand-written HTML, CSS, vanilla JS; no build step), so its
 * real checks are these, then the browser flows (e2e/flows/) on a local stand-in for GitHub Pages
 * (.jarvis/serve.mjs), in Chromium and WebKit at desktop and phone sizes.
 *
 *   node .jarvis/qa.mjs                  everything (scope all)
 *   node .jarvis/qa.mjs syntax links     just those steps
 *   node .jarvis/qa.mjs flows | <flow>   the browser flows (all, or by name)
 *
 * Steps:
 *   install      npm ci (tooling only: playwright-core for the QA, three and esbuild for the scene's
 *                bundle; the site itself has no dependencies)
 *   syntax       node --check on every script in js/
 *   links        every local href/src in every page, and every module import and
 *                new URL(…, import.meta.url) in js/, points at a file that exists
 *   tokens       no colour outside css/tokens.css (stylesheets and style attributes)
 *   frozen-urls  the URLs submitted to the browser stores still exist, every page's nav links the
 *                extensions list, the store pages carry no script, and 404.html only uses
 *                root-absolute paths
 *   estimate     the calculator's quotes against the agency's quote rules (vendor/web/prices),
 *                and Pacotes prontos against prices.json
 *   published    checks deploy.yml publishes the new portfolio (stage-site.mjs --novo) and uploads what
 *                it staged; stages the previous site into .qa/site and checks it holds every page, asset and
 *                frozen URL the site links to and none of our files (docs, roadmap, QA, tooling),
 *                and that no page shows a phone number, an e-mail, "sênior" or an app kept off it.
 *                The HTTP checks and the flows run against that folder and the one `novo` stages.
 *   gateway      the contact form's request to the Gateway and its reading of each answer (js/contact.js)
 *   scene        js/scene/traco-wireframe.js is what tools/bundle-scene.mjs makes from Studio's
 *                package and three (pinned), and within the scene's 140 KB gzip budget
 *   rede         cuts the network for every page the flows open (needs install; runs before any flow by itself)
 *   novo         the site the deploy publishes (novo/): staged into .qa/novo, its links, colours, frozen URLs, policy
 *                text, twin languages, timing, Gateway contract and first-load weight
 * There is no lint, typecheck, build or unit test in this codebase: those steps don't exist here.
 * Nothing runs against a live service: every request off the local server is cut (e2e/flows/_rede.mjs),
 * and contact-send answers for the Gateway and Turnstile itself (mocks, in the flow).
 */
import { spawnSync } from 'node:child_process';
import { readdirSync, readFileSync, statSync, existsSync } from 'node:fs';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import vm from 'node:vm';
import { gzipSync } from 'node:zlib';
import { webQa } from './web/kit.mjs';
import { semSaida } from '../e2e/flows/_rede.mjs';
import { stage, stageNovo, SITE_FILES } from '../.github/stage-site.mjs';
import { OUT as SCENE_BUNDLE, check as sceneCheck } from '../tools/bundle-scene.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SKIP_DIRS = new Set(['.git', '.github', '.jarvis', '.qa', 'node_modules', 'e2e', 'docs', '_novo', '_site', 'work']);
/** The site's pages under the repo root of the previous site (design/ holds mockups; novo/, the published site, has its own step). */
const sitePages = (root = ROOT) => pages(root).filter((p) => !/^(design|novo)\//.test(rel(p, root)));
/** Where the `published` step stages the previous site; its flows are served from it. */
const SITE = join(ROOT, '.qa/site');
/** Where the `novo` step stages the new portfolio; its flows see it under /_novo/. */
const NOVO = join(ROOT, '.qa/novo');

/** The store-submitted URLs: moving or deleting these fails every future store review. */
const FROZEN = ['plugins/index.html', 'plugins/alvaras/index.html', 'plugins/alvaras/privacidade/index.html'];

function walk(dir, out = []) {
  for (const e of readdirSync(dir).sort()) {
    if (SKIP_DIRS.has(e) || e.startsWith('.')) continue;
    const p = join(dir, e);
    if (statSync(p).isDirectory()) walk(p, out);
    else out.push(p);
  }
  return out;
}
const rel = (p, root = ROOT) => relative(root, p).split(sep).join('/');
const pages = (root = ROOT) => walk(root).filter((p) => p.endsWith('.html'));
const scripts = () => walk(join(ROOT, 'js')).filter((p) => p.endsWith('.js'));

/** True when a local URL (relative to `fromDir`, or root-absolute) maps to a file served from `root`. */
function resolves(url, fromDir, root = ROOT) {
  const clean = url.split('#')[0].split('?')[0];
  if (!clean) return true;
  let abs = clean.startsWith('/') ? join(root, decodeURIComponent(clean)) : resolve(fromDir, decodeURIComponent(clean));
  if (abs !== root && !abs.startsWith(root + sep)) return false;
  if (existsSync(abs) && statSync(abs).isDirectory()) abs = join(abs, 'index.html');
  return existsSync(abs) && statSync(abs).isFile();
}
const isLocal = (u) => u && !/^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i.test(u);
/** The page's markup without comments and inline scripts (their strings aren't links). */
const markup = (html) => html.replace(/<!--[\s\S]*?-->/g, '').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, (s) => s.match(/^<script\b[^>]*>/i)[0]);
const attrs = (html) => [...markup(html).matchAll(/\b(?:href|src)\s*=\s*["']([^"']*)["']/gi)].map((m) => m[1]);

function syntax() {
  const bad = [];
  for (const f of scripts()) {
    const r = spawnSync(process.execPath, ['--check', f], { cwd: ROOT, encoding: 'utf8' });
    if (r.status !== 0) bad.push(`${rel(f)}: ${String(r.stderr).trim().split('\n').slice(0, 4).join(' | ')}`);
  }
  return bad.length ? `syntax errors:\n${bad.join('\n')}` : undefined;
}

/** Every local link in the pages under `root` and in its JS registries; the broken ones. */
function brokenLinks(root = ROOT) {
  const broken = [];
  for (const page of pages(root)) {
    if (root === ROOT && rel(page).startsWith('novo/')) continue; // staged and checked by the `novo` step
    for (const u of attrs(readFileSync(page, 'utf8'))) {
      if (isLocal(u) && !resolves(u, dirname(page), root)) broken.push(`${rel(page, root)} → ${u}`);
    }
  }
  // The scripts' own references: module imports and new URL('…', import.meta.url), relative to
  // the script (the vendored prices the calculator loads live outside js/).
  for (const file of walk(join(root, 'js')).filter((p) => /\.m?js$/.test(p))) {
    const src = readFileSync(file, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
    const refs = [
      ...src.matchAll(/^\s*import\s[^'"]*?from\s*['"]([^'"]+)['"]/gm),
      ...src.matchAll(/\bimport\(\s*['"]([^'"]+)['"]\s*\)/g),
      ...src.matchAll(/new URL\(\s*['"]([^'"]+)['"]\s*,\s*import\.meta\.url/g),
    ].map((m) => m[1]);
    for (const u of refs) if (isLocal(u) && !resolves(u, dirname(file), root)) broken.push(`${rel(file, root)} → ${u}`);
  }
  return broken;
}

function links() {
  const broken = brokenLinks();
  return broken.length ? `${broken.length} local link(s) point at nothing:\n${broken.join('\n')}` : undefined;
}

/** Ours, never the site's: none of it may reach the published folder. */
const NOT_PUBLISHED = new Set([
  'PRODUCT.md', 'ROADMAP.md', 'AGENTS.md', 'ARCHITECTURE.md', 'DESIGN.md', 'README.md', 'CLAUDE.md',
  'docs', 'e2e', 'design', 'novo', '.jarvis', '.qa', '.github', '.git', 'node_modules',
  'package.json', 'package-lock.json', 'jarvis.json',
]);

/** Every file under `dir`, dotfiles included (the staged folder must have none). */
function walkAll(dir, out = []) {
  for (const e of readdirSync(dir).sort()) {
    const p = join(dir, e);
    if (statSync(p).isDirectory()) walkAll(p, out);
    else out.push(p);
  }
  return out;
}

/**
 * The folder the deploy uploads: staged by the deploy's own script, then checked for what the
 * site needs (pages, assets, frozen URLs) and for what must stay in the repo.
 */
function published() {
  const out = [];
  const workflow = readFileSync(join(ROOT, '.github/workflows/deploy.yml'), 'utf8');
  const staged = workflow.match(/run:\s*node \.github\/stage-site\.mjs\s+(\S+)/)?.[1];
  const uploaded = workflow.match(/upload-pages-artifact@[^\n]*\n\s*with:\s*\n\s*path:\s*['"]?([^'"\s]+)/)?.[1];
  if (!staged) out.push('deploy.yml no longer stages the site with node .github/stage-site.mjs <dir>');
  if (!uploaded) out.push('deploy.yml no longer uploads a path with upload-pages-artifact');
  if (staged && uploaded && staged.replace(/\/$/, '') !== uploaded.replace(/\/$/, '')) {
    out.push(`deploy.yml stages into ${staged} but uploads ${uploaded}: the live site would not be the staged folder`);
  }
  if (uploaded && ['.', './'].includes(uploaded)) out.push('deploy.yml uploads the repo root: our docs, roadmap and QA would go public');

  if (!/stage-site\.mjs[^\n]*--novo/.test(workflow)) out.push('deploy.yml must publish the new portfolio (stage-site.mjs with --novo)');

  stage(SITE, ROOT);
  const files = walkAll(SITE).map((f) => rel(f, SITE));
  const ours = files.filter((f) => {
    if (SITE_FILES.includes(f)) return false; // the vendored files the pages load
    const parts = f.split('/');
    return parts.some((p) => NOT_PUBLISHED.has(p) || p.startsWith('.')) || /\.(md|mjs)$/.test(f);
  });
  if (ours.length) out.push(`the staged site holds files of ours that would go public:\n${ours.join('\n')}`);
  for (const f of FROZEN) if (!files.includes(f)) out.push(`${f} is not in the staged site: it was submitted to the browser stores`);
  if (!files.includes('index.html')) out.push('the staged site has no index.html');
  if (!files.includes('404.html')) out.push('the staged site has no 404.html');
  const broken = brokenLinks(SITE);
  if (broken.length) out.push(`${broken.length} link(s) in the staged site point at files it doesn't hold:\n${broken.join('\n')}`);
  out.push(...offSite(SITE, files));
  return out.length ? out.join('\n') : undefined;
}

/**
 * The live site shows no way to reach him outside the form: no phone number, no e-mail, no
 * WhatsApp link; never "sênior"; no app the brief keeps off it. The two exceptions are policies,
 * with the one e-mail for data requests: the Alvarás policy's Contato line (a verbatim copy of the
 * extension's PRIVACY.md, which the stores read) and the site's own privacy page (the form's data,
 * through the Gateway; the owner's decision, 12/11). Every other page stays e-mail free.
 */
const POLICY_CONTACT = 'alyhenr.io@gmail.com';
const POLICY_PAGES = ['plugins/alvaras/privacidade/index.html', 'privacidade.html'];
/** What the site's privacy page must say (the brief's blanks, filled). */
const PRIVACY_PAGE = { file: 'privacidade.html', says: ['90 dias', 'Turnstile', 'política de privacidade da Cloudflare', `mailto:${POLICY_CONTACT}`, 'Última atualização'] };
function offSite(site, files) {
  const out = [];
  if (!files.includes(PRIVACY_PAGE.file)) out.push(`${PRIVACY_PAGE.file} is not in the staged site: the form's privacy policy`);
  else {
    const html = readFileSync(join(site, PRIVACY_PAGE.file), 'utf8');
    for (const s of PRIVACY_PAGE.says) if (!html.includes(s)) out.push(`${PRIVACY_PAGE.file} no longer says "${s}"`);
    if (/<script\b/i.test(html)) out.push(`${PRIVACY_PAGE.file} has a <script>: the policy must read without one`);
  }
  for (const f of files.filter((x) => /\.(html|js|mjs|json|css)$/.test(x))) {
    let src = readFileSync(join(site, f), 'utf8');
    if (POLICY_PAGES.includes(f)) src = src.replaceAll(`mailto:${POLICY_CONTACT}`, '').replaceAll(POLICY_CONTACT, '');
    // The scene's bundle is minified three: its numeric constants (4294967295…) read as phones.
    // It shows no text, so only the word and app checks apply to it.
    const hit = f === SCENE_BUNDLE ? null : src.match(CONTACT);
    if (hit) out.push(`${f}: shows a contact outside the form ("${hit[0]}")`);
    if (/s[êe]nior/i.test(src)) out.push(`${f}: says "sênior" (he is "engenheiro de software")`);
    if (NOT_ON_SITE.test(src)) out.push(`${f}: names an app the brief keeps off the site (${src.match(NOT_ON_SITE)[0]})`);
  }
  return out;
}

/** Colours live in css/tokens.css only: no other stylesheet or style attribute hardcodes one. */
const COLOUR = /#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|oklch|lab|lch)\(/i;
function tokens() {
  const out = [];
  for (const f of walk(join(ROOT, 'css')).filter((p) => p.endsWith('.css') && !p.endsWith('tokens.css'))) {
    readFileSync(f, 'utf8').split('\n').forEach((line, i) => { if (COLOUR.test(line)) out.push(`${rel(f)}:${i + 1}: a colour outside tokens.css: ${line.trim()}`); });
  }
  for (const page of sitePages()) {
    for (const m of readFileSync(page, 'utf8').matchAll(/\bstyle\s*=\s*["']([^"']*)["']/gi)) if (COLOUR.test(m[1])) out.push(`${rel(page)}: a colour in a style attribute (${m[1]})`);
  }
  return out.length ? out.join('\n') : undefined;
}

function frozenUrls() {
  const out = [];
  for (const f of FROZEN) if (!existsSync(join(ROOT, f))) out.push(`${f} is gone: it was submitted to the browser stores`);
  // Every page's header nav links the extensions list (a frozen URL), in static HTML.
  for (const page of sitePages()) {
    const html = readFileSync(page, 'utf8');
    const nav = html.match(/<nav class="site-nav"[^>]*>([\s\S]*?)<\/nav>/)?.[1];
    if (!nav) { out.push(`${rel(page)} has no site nav`); continue; }
    const hrefs = [...nav.matchAll(/href="([^"]+)"/g)].map((m) => m[1]);
    const toPlugins = hrefs.some((u) => (u.startsWith('/') ? join(ROOT, u) : resolve(dirname(page), u)).replace(/\/(index\.html)?$/, '') === join(ROOT, 'plugins'));
    if (!toPlugins) out.push(`${rel(page)}'s nav no longer links the extensions list (/plugins/, a frozen URL)`);
  }
  // The store pages read without JavaScript: they carry no script at all.
  for (const f of FROZEN) {
    if (existsSync(join(ROOT, f)) && /<script\b/i.test(readFileSync(join(ROOT, f), 'utf8'))) out.push(`${f} has a <script>: the store pages must not depend on one`);
  }
  const policy = join(ROOT, 'plugins/alvaras/privacidade/index.html');
  if (existsSync(policy)) {
    const html = readFileSync(policy, 'utf8').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '');
    if (!/<h1[^>]*>\s*Política de Privacidade/.test(html)) out.push('the Alvarás policy has no "Política de Privacidade" heading in its static HTML');
    if (!/Última atualização/.test(html)) out.push('the Alvarás policy lost its "Última atualização" date');
  }
  const notFound = readFileSync(join(ROOT, '404.html'), 'utf8');
  for (const u of attrs(notFound)) if (isLocal(u) && !u.startsWith('/')) out.push(`404.html uses a relative path (${u}): Pages serves it at any depth, so only root-absolute paths work`);
  return out.length ? out.join('\n') : undefined;
}

/**
 * Round 2 of the design directions (design/history/round-2, kept as history, never published): each has
 * its home and its Projetos page with the brief's content, the calculator feeding the contact form,
 * no phone number or e-mail anywhere, a scene direction with key frames for every Studio slot, and
 * the same shared scripts. The estimate logic in site.js is tested here too.
 */
const DIRECTIONS = join(ROOT, 'design/history/round-2');
const REQUIRED_HOME = [
  'O site é seu. Tudo dele é seu.',
  'É uma estimativa. Conte seu objetivo e fechamos o valor juntos.',
  'Pacotes prontos', 'preço de lançamento', 'Conversa', 'Proposta', 'Sinal de 50%', 'Entrega', 'LGPD',
];
const REQUIRED_MARKUP = ['data-calc', 'data-use-estimate', 'data-contact', 'name="nome"', 'name="contato"', 'name="mensagem"', 'name="estimativa"', 'href="projetos.html"', 'src="site.js"'];
const REQUIRED_PROJECTS = ['Jarvis', 'Alvarás', 'https://github.com/alyhenr', 'Lab', 'data-flow'];
const NOT_ON_SITE = /\b(Pipa|Racha|Garantia)\b/;
/** A contact a visitor could use outside the form: what the brief keeps off every direction. */
const CONTACT = /mailto:|tel:|wa\.me|whatsapp\.com|[\w.+-]+@[\w-]+\.[a-z]{2,}|\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b/i;
const text = (html) => html.replace(/<script\b[\s\S]*?<\/script>/gi, ' ').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');

/** site.js's pure logic, loaded the way a page loads it, then asserted. */
function estimateTests(file) {
  const ctx = {};
  vm.runInNewContext(readFileSync(file, 'utf8'), ctx); // no window, no document: only the logic runs
  const S = ctx.Site;
  const C = S.CATALOGUE;
  const out = [];
  const eq = (got, want, what) => { if (got !== want) out.push(`${what}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); };
  eq(S.estimate({ pages: 1, features: [] }).price, C.base.price, 'one page with nothing costs the base');
  eq(S.estimate({ pages: 3, features: [] }).price, C.base.price + 2 * C.extraPage.price, 'each extra page adds its price');
  eq(S.estimate({ pages: 1, features: ['agendamento'] }).price, C.base.price + C.features.agendamento.price, 'a feature adds its price');
  eq(S.estimate({ pages: 1, features: ['agendamento'] }).days, C.base.days + C.features.agendamento.days, 'a feature adds its days');
  eq(S.estimate({ pages: 99, features: [] }).pages, C.maxPages, 'pages are capped at maxPages');
  eq(S.estimate({ pages: 0, features: ['nope'] }).features.length, 0, 'unknown features are ignored');
  for (const [id, p] of Object.entries(C.packages)) {
    const parts = S.estimate({ pages: p.pages, features: p.features });
    if (parts.price < p.price) out.push(`package ${id} (${p.price}) costs more than its parts in the calculator (${parts.price})`);
  }
  const v = C.packages.vitrine;
  const suggested = S.estimate({ pages: v.pages, features: v.features });
  eq(suggested.package && suggested.package.id, 'vitrine', 'a choice a cheaper package covers suggests that package');
  eq(S.estimate({ pages: 1, features: [] }).package, null, 'no package is suggested when none is cheaper');
  const line = S.summary(suggested);
  if (!line.includes('É uma estimativa') || !line.includes(S.money(suggested.price))) out.push(`the form's estimate line misses the figure or the label: ${line}`);
  eq(S.money(1290), 'R$ 1.290', 'money is pt-BR reais');
  eq(S.packageSummary('agenda').startsWith('Pacote Agenda: R$ 1.990'), true, 'a package goes to the form with its price');
  for (const ok of ['ana@exemplo.com.br', '(11) 98765-4321', '+55 11 98765-4321', '1133334444']) eq(S.validContact(ok), true, `accepts ${ok}`);
  for (const bad of ['', 'ana', 'ana@', '12345', '(11) 9876']) eq(S.validContact(bad), false, `refuses "${bad}"`);
  return out;
}

function round2() {
  if (!existsSync(DIRECTIONS)) return;
  const out = [];
  const dirs = readdirSync(DIRECTIONS).filter((d) => /^\d\d-[a-z0-9-]+$/.test(d) && statSync(join(DIRECTIONS, d)).isDirectory());
  if (dirs.length !== 3) out.push(`design/history/round-2 should hold the round's 3 directions, found ${dirs.length}`);
  const shared = {};
  for (const d of dirs) {
    const at = (f) => join(DIRECTIONS, d, f);
    for (const f of ['index.html', 'projetos.html', 'style.css', 'pitch.md', 'site.js']) if (!existsSync(at(f))) out.push(`${d}: no ${f}`);
    if (!existsSync(at('index.html')) || !existsSync(at('projetos.html'))) continue;
    const home = readFileSync(at('index.html'), 'utf8');
    const projects = readFileSync(at('projetos.html'), 'utf8');
    for (const s of REQUIRED_HOME) if (!text(home).includes(s)) out.push(`${d}/index.html: missing "${s}"`);
    for (const s of REQUIRED_MARKUP) if (!home.includes(s)) out.push(`${d}/index.html: missing ${s}`);
    if (!/data-shot=/.test(home)) out.push(`${d}/index.html: no data-shot sections for the showcase`);
    for (const s of REQUIRED_PROJECTS) if (!projects.includes(s)) out.push(`${d}/projetos.html: missing ${s}`);
    for (const [name, html] of [['index.html', home], ['projetos.html', projects], ['site.js', existsSync(at('site.js')) ? readFileSync(at('site.js'), 'utf8') : '']]) {
      const hit = html.match(CONTACT);
      if (hit) out.push(`${d}/${name}: exposes a contact outside the form ("${hit[0]}")`);
      if (NOT_ON_SITE.test(html)) out.push(`${d}/${name}: names an app the brief keeps off the site (${html.match(NOT_ON_SITE)[0]})`);
    }
    for (const m of home.matchAll(/data-studio="([a-z0-9-]+)"/g)) {
      const scene = join(ROOT, 'design/scenes', m[1] + '.md');
      if (!existsSync(scene)) { out.push(`${d}: Studio slot ${m[1]} has no scene direction (design/scenes/${m[1]}.md)`); continue; }
      const md = readFileSync(scene, 'utf8');
      for (const h of ['## Beats', '## Key frames', '## Fallback', '## Performance budget']) if (!md.includes(h)) out.push(`design/scenes/${m[1]}.md: no "${h}"`);
      const frames = join(ROOT, 'design/scenes', m[1], 'frames');
      const pngs = existsSync(frames) ? readdirSync(frames).filter((f) => f.endsWith('.png')) : [];
      if (pngs.length < 2) out.push(`design/scenes/${m[1]}: fewer than 2 key frames`);
    }
    for (const f of ['site.js', 'flow.js']) {
      if (!existsSync(at(f))) continue;
      const src = readFileSync(at(f), 'utf8');
      if (shared[f] === undefined) shared[f] = src;
      else if (shared[f] !== src) out.push(`${d}/${f} differs from ${dirs[0]}/${f}: the shared scripts are copies of one file`);
    }
  }
  if (dirs.length && existsSync(join(DIRECTIONS, dirs[0], 'site.js'))) out.push(...estimateTests(join(DIRECTIONS, dirs[0], 'site.js')));
  return out.length ? out.join('\n') : undefined;
}

/**
 * The directions the owner picks from now (design/directions/NN-slug/: the mountain-to-space opening):
 * two, each with the four key frames as data-shot sections shot on desktop and phone, the menu's
 * options, no top bar, footer or contact outside the form, no name the owner hasn't cleared, and a
 * pitch that says how it would be made, its phone weight and its fallback.
 */
const NOW = join(ROOT, 'design/directions');
const FRAMES = ['montanha', 'subida', 'espaco', 'menu'];
const NOT_CLEARED = /github|instagram|tiktok|youtube|linkedin/i;
function openingDirections() {
  if (!existsSync(NOW)) return;
  const out = [];
  const dirs = readdirSync(NOW).filter((d) => /^\d\d-[a-z0-9-]+$/.test(d));
  if (dirs.length !== 2) out.push(`design/directions should hold 2 directions, found ${dirs.length}`);
  for (const d of dirs) {
    const at = (f) => join(NOW, d, f);
    const missing = ['index.html', 'style.css', 'pitch.md'].filter((f) => !existsSync(at(f)));
    if (missing.length) { out.push(`${d}: no ${missing.join(', ')}`); continue; }
    const html = readFileSync(at('index.html'), 'utf8');
    const pitch = readFileSync(at('pitch.md'), 'utf8');
    const shots = [...html.matchAll(/data-shot="([^"]+)"/g)].map((m) => m[1]);
    if (shots.join() !== FRAMES.join()) out.push(`${d}: its data-shot sections are ${shots.join(', ')}, not ${FRAMES.join(', ')}`);
    for (const size of ['desktop', 'phone']) for (const [i, f] of FRAMES.entries()) {
      if (!existsSync(at(`shots/${size}-0${i + 1}-${f}.jpg`))) out.push(`${d}: no ${size} shot of ${f}`);
    }
    for (const s of ['Trabalhos', 'Sobre', 'Contato e redes', 'Blog']) if (!text(html).includes(s)) out.push(`${d}: the menu misses "${s}"`);
    if (/<(header|footer)\b/i.test(html)) out.push(`${d}: has a header or a footer`);
    for (const [f, src] of [['index.html', html], ['pitch.md', pitch]]) {
      const hit = src.match(CONTACT) || src.match(NOT_ON_SITE) || src.match(NOT_CLEARED) || src.match(/s[êe]nior|curr[íi]culo/i);
      if (hit) out.push(`${d}/${f}: shows "${hit[0]}"`);
    }
    for (const h of ['## Como seria feita', '## Peso no celular', '## Versão parada', '## O que é provisório']) if (!pitch.includes(h)) out.push(`${d}/pitch.md: no "${h}"`);
  }
  return out.length ? out.join('\n') : undefined;
}

function directions() {
  return [round2(), openingDirections()].filter(Boolean).join('\n') || undefined;
}

/**
 * The calculator's quotes against the agency's quote rules (vendor/web/prices 1.1.0's README and
 * CHANGELOG), with the figures worked out by hand: a tier costs its price, a plain add-on adds its
 * price, agendamento or blog lift a smaller site to Site com recursos (which includes one of them),
 * the English version adds 25% of the site, urgency adds 30% last and halves the timeline.
 */
async function estimate() {
  const E = await import(pathToFileURL(join(ROOT, 'js/estimate.js')).href + `?t=${Date.now()}`);
  const prices = JSON.parse(readFileSync(join(ROOT, 'vendor/web/prices/prices.json'), 'utf8'));
  const out = [];
  const eq = (got, want, what) => { if (JSON.stringify(got) !== JSON.stringify(want)) out.push(`${what}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); };
  const q = (choice) => E.quoteFor(prices, choice);

  // The four tiers, alone.
  eq([q({ tier: 'pagina-unica' }).total, q({ tier: 'pagina-unica' }).timeline], [500, 'cerca de 5 dias úteis'], 'Página única alone');
  eq([q({ tier: 'site-institucional' }).total, q({ tier: 'site-institucional' }).timeline], [1200, 'cerca de 10 dias úteis'], 'Site institucional alone');
  eq([q({ tier: 'site-com-recursos' }).total, q({ tier: 'site-com-recursos' }).timeline], [2500, 'cerca de 3 semanas'], 'Site com recursos alone');
  const sob = q({ tier: 'sistema-sob-medida' });
  eq([sob.total, sob.quoted_by_scope, sob.timeline], [5000, true, '5 semanas ou mais'], 'Sistema sob medida starts at R$ 5.000, quoted by scope');
  eq(q({ tier: 'pagina-unica' }).label, 'preço de lançamento', 'every quote carries the launch label');

  // Each plain add-on adds its price to Página única.
  const plain = { 'galeria-gerenciavel': 250, 'formulario-email': 200, 'pagamento-pix-cartao': 1000, 'area-login': 1200, 'video-animado': 350, 'configuracao-dominio': 80, textos: 250 };
  for (const [id, price] of Object.entries(plain)) {
    const r = q({ tier: 'pagina-unica', addons: [id] });
    eq([r.total, r.tier.id], [500 + price, 'pagina-unica'], `Página única + ${id}`);
  }
  // 1.1.0: the form is a plain add-on on any tier, never a move.
  eq(q({ tier: 'site-institucional', addons: ['formulario-email'] }).total, 1400, 'Site institucional + formulário');
  eq(q({ tier: 'site-institucional', addons: ['formulario-email'] }).tier.id, 'site-institucional', 'the form does not move the site');
  // Extra pages, R$ 150 each.
  eq(q({ tier: 'site-institucional', extraPages: 2 }).total, 1500, 'Site institucional + 2 extra pages');
  eq(q({ tier: 'pagina-unica', extraPages: 99 }).lines[1].amount, 150 * E.MAX_EXTRA_PAGES, 'extra pages are capped');
  eq(q({ tier: 'pagina-unica', extraPages: 0 }).lines.length, 1, 'no extra pages, no line');
  // Agendamento and blog move a smaller site to Site com recursos, which includes the priciest one.
  const ag = q({ tier: 'pagina-unica', addons: ['agendamento-online'] });
  eq([ag.total, ag.tier.id, ag.moved_from], [2500, 'site-com-recursos', 'pagina-unica'], 'Página única + agendamento');
  eq(q({ tier: 'site-institucional', addons: ['blog-conteudo-editavel'] }).total, 2500, 'Site institucional + blog');
  eq(q({ tier: 'pagina-unica', addons: ['agendamento-online', 'blog-conteudo-editavel'] }).total, 3000, 'agendamento included, blog charged');
  eq(q({ tier: 'site-com-recursos', addons: ['agendamento-online'] }).total, 2500, 'Site com recursos already includes agendamento');
  eq(q({ tier: 'sistema-sob-medida', addons: ['agendamento-online'] }).total, 5800, 'a bigger tier is never moved down: agendamento is charged');
  // The English version: +25% of the site with its add-ons.
  eq(q({ tier: 'pagina-unica', addons: ['versao-ingles'] }).total, 625, 'Página única in English');
  eq(q({ tier: 'site-institucional', addons: ['galeria-gerenciavel', 'versao-ingles'] }).total, 1813, 'Site institucional + galeria in English (1450 × 1.25, rounded)');
  // Urgency: +30% last, half the timeline.
  const urg = q({ tier: 'site-institucional', urgent: true });
  eq([urg.total, urg.timeline_days, urg.timeline], [1560, 5, 'cerca de 5 dias úteis'], 'Site institucional, urgent');
  eq(q({ tier: 'site-institucional', extraPages: 2, addons: ['galeria-gerenciavel', 'versao-ingles'], urgent: true }).total, 2844, 'everything at once: 1750 → 2188 → 2844');
  eq(q({ tier: 'pagina-unica', addons: ['nao-existe'] }).total, 500, 'an unknown add-on from the page is ignored');

  // The calculator offers every tier and add-on of the catalogue.
  eq(E.plainAddons(prices).length + 1, prices.addons.length, 'the checkboxes and the page stepper cover every add-on');

  // What the form carries.
  const line = E.calcSummary(prices, ag);
  for (const s of ['Site com recursos', 'Agendamento online (incluído)', 'Total R$ 2.500', 'preço de lançamento', 'É uma estimativa.']) {
    if (!line.includes(s)) out.push(`the calculator's form line misses "${s}": ${line}`);
  }
  if (!E.calcSummary(prices, sob).includes('A partir de R$ 5.000')) out.push('the form line for Sistema sob medida does not say "A partir de"');
  eq(E.packageSummary(prices, 'site-institucional'), 'Pacote Site institucional: R$ 1.200 (preço de lançamento), cerca de 10 dias úteis.', 'a package goes to the form with its price');
  eq(E.packageSummary(prices, 'sistema-sob-medida').startsWith('Pacote Sistema sob medida: a partir de R$ 5.000'), true, 'Sistema sob medida goes to the form as "a partir de"');
  for (const ok of ['ana@exemplo.com.br', '(11) 98765-4321', '+55 11 98765-4321', '1133334444']) eq(E.validContact(ok), true, `accepts ${ok}`);
  for (const bad of ['', 'ana', 'ana@', '12345', '(11) 9876']) eq(E.validContact(bad), false, `refuses "${bad}"`);

  // Pacotes prontos is static HTML (it reads without JS): it must say what the catalogue says.
  const home = text(readFileSync(join(ROOT, 'index.html'), 'utf8'));
  for (const t of prices.tiers) {
    for (const s of [t.name, E.tierPrice(t).replace('a partir de', '').trim(), t.timeline, ...t.includes]) {
      if (!home.includes(s)) out.push(`index.html's Pacotes prontos misses "${s}" (tier ${t.id} in prices.json)`);
    }
  }
  // The short line the Gateway's estimate field gets (120 characters at most).
  eq(E.calcShort(ag), 'Calculadora: Site com recursos, total R$ 2.500, cerca de 3 semanas', 'the calculator\'s short line');
  eq(E.calcShort(sob).includes('a partir de R$ 5.000'), true, 'Sistema sob medida\'s short line says "a partir de"');
  eq(E.packageShort(prices, 'site-institucional'), 'Pacote Site institucional: R$ 1.200, cerca de 10 dias úteis', 'a package\'s short line');
  eq(E.packageShort(prices, 'nao-existe'), '', 'an unknown package has no short line');
  for (const t of prices.tiers) {
    if (E.packageShort(prices, t.id).length > 120) out.push(`${t.id}'s short line is over 120 characters`);
    const r = E.quoteFor(prices, { tier: t.id, extraPages: E.MAX_EXTRA_PAGES, addons: E.plainAddons(prices).map((a) => a.id), urgent: true });
    if (E.calcShort(r).length > 120) out.push(`${t.id}'s calculator short line is over 120 characters`);
  }
  return out.length ? out.join('\n') : undefined;
}

/**
 * The contact form's talk with the Gateway (js/contact.js, pure): what it sends, and how it reads
 * each answer of the Gateway's contract (README, "Sending a message"). The browser side is the
 * `contact-send` flow, with the Gateway mocked.
 */
async function gateway() {
  const C = await import(pathToFileURL(join(ROOT, 'js/contact.js')).href + `?t=${Date.now()}`);
  const out = [];
  const eq = (got, want, what) => { if (JSON.stringify(got) !== JSON.stringify(want)) out.push(`${what}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); };

  // Where it posts: nowhere while the endpoint is empty.
  eq(C.submitUrl('', 'pk_x'), '', 'an empty endpoint has no submit URL');
  eq(C.submitUrl('  ', 'pk_x'), '', 'a blank endpoint has no submit URL');
  eq(C.submitUrl('https://gw.example.dev/', 'pk_portfolio_1'), 'https://gw.example.dev/v1/submit/pk_portfolio_1', 'the submit URL');

  // The contact field becomes the Gateway's email or phone.
  eq(C.splitContact(' ana@exemplo.com.br '), { email: 'ana@exemplo.com.br' }, 'an e-mail goes as email');
  eq(C.splitContact('(31)  98765-4321'), { phone: '(31) 98765-4321' }, 'a phone goes as phone, spaces squeezed');

  // The body.
  const sent = C.submission({ nome: ' Marina Duarte ', contato: 'marina@exemplo.com', mensagem: ' Quero agenda. ', estimativa: 'Pacote Agenda: R$ 1.990.', resumo: 'Pacote Agenda: R$ 1.990' }, 'tok');
  eq(sent, { turnstile_token: 'tok', locale: 'pt-BR', fields: { name: 'Marina Duarte', email: 'marina@exemplo.com', message: 'Quero agenda.\n\nEstimativa: Pacote Agenda: R$ 1.990.', estimate: 'Pacote Agenda: R$ 1.990' } }, 'a full request');
  eq(C.submission({ nome: 'Ana', contato: '11987654321', mensagem: 'Oi', estimativa: '' }, 't').fields, { name: 'Ana', phone: '11987654321', message: 'Oi' }, 'no estimate, no estimate field');
  eq(C.submission({ nome: 'Ana', contato: '11987654321', mensagem: '', estimativa: 'Pacote X.', resumo: 'Pacote X' }, 't').fields.message, 'Estimativa: Pacote X.', 'an estimate alone is the message (the Gateway requires one)');
  const long = C.submission({ nome: 'n'.repeat(200), contato: 'a@b.co', mensagem: 'm'.repeat(5000), estimativa: 'e'.repeat(300), resumo: 'r'.repeat(300) }, 't').fields;
  eq([long.name.length, long.message.length, long.estimate.length], [120, 4000, 120], 'every field is cut to the Gateway\'s length');
  eq(long.estimate.endsWith('…'), true, 'a cut estimate ends with "…"');
  eq(C.submission({ nome: 'Ana', contato: 'a@b.co', mensagem: 'Oi', estimativa: 'Calculadora: longa.' }, 't').fields.estimate, 'Calculadora: longa.', 'without a short line the estimate itself goes');

  // The answers.
  eq(C.readAnswer(201, { ok: true, id: 'm_1', message: 'Recebido! Respondo em breve.' }), { kind: 'sent', message: 'Recebido! Respondo em breve.', fields: {}, retryAfter: null }, '201 is sent, with the Gateway\'s message');
  eq(C.readAnswer(201, {}).kind, 'sent', '201 without a body is still sent');
  eq(C.readAnswer(201, {}).message.length > 0, true, '201 without a message has ours');
  const bad = C.readAnswer(422, { ok: false, error: 'invalid_fields', message: 'Confira os campos.', fields: { name: 'Nome muito longo.', email: ['E-mail inválido.'], message: 'Escreva a mensagem.', estimate: 'Estimativa longa.', other: 'x' } });
  eq(bad, { kind: 'fields', message: 'Confira os campos.', fields: { nome: 'Nome muito longo.', contato: 'E-mail inválido.', mensagem: 'Escreva a mensagem.', estimativa: 'Estimativa longa.' }, retryAfter: null }, '422 maps each field\'s message to the form');
  eq(C.readAnswer(422, { ok: false, error: 'invalid_fields', message: 'M', errors: [{ field: 'phone', message: 'Telefone inválido.' }] }).fields, { contato: 'Telefone inválido.' }, '422 as a list of {field, message}');
  eq(C.readAnswer(422, { ok: false, error: 'invalid_fields', message: 'Confira os campos destacados.', fields: { message: { code: 'too_long', message: 'Use no máximo 4000 caracteres.' }, email: { code: 'one_of_required', message: 'Preencha pelo menos um destes campos.' } } }).fields, { mensagem: 'Use no máximo 4000 caracteres.', contato: 'Preencha pelo menos um destes campos.' }, '422 in the Gateway\'s shape: { field: { code, message } }');
  eq(C.readAnswer(400, { ok: false, error: 'turnstile_failed', message: 'Verificação falhou.' }), { kind: 'turnstile', message: 'Verificação falhou.', fields: {}, retryAfter: null }, 'turnstile_failed');
  eq(C.readAnswer(429, { ok: false, error: 'rate_limited', message: 'Calma.' }, '30'), { kind: 'retry', message: 'Calma.', fields: {}, retryAfter: 30 }, '429 with Retry-After');
  eq(C.readAnswer(429, { ok: false, error: 'rate_limited', message: 'Calma.' }, null).retryAfter, null, '429 without Retry-After');
  eq(C.readAnswer(429, {}, '600').retryAfter, 600, 'the Gateway\'s longest wait is kept whole');
  eq(C.readAnswer(400, { ok: false, error: 'turnstile_missing' }).kind, 'turnstile', 'turnstile_missing');
  eq(C.readAnswer(429, {}, '9999').retryAfter, C.MAX_WAIT_S, 'Retry-After is capped');
  eq(C.readAnswer(429, {}, new Date(Date.now() + 20000).toUTCString()).retryAfter > 15, true, 'Retry-After as an HTTP date');
  eq(C.readAnswer(503, { ok: false, error: 'unavailable', message: 'Fora do ar.' }).kind, 'retry', '503 is a retry');
  eq(C.readAnswer(503, { ok: false, error: 'unavailable', message: 'Fora do ar.' }).message, 'Fora do ar.', '503 shows the Gateway\'s message');
  eq(C.readAnswer(502, null).message, C.MESSAGES.unavailable, 'a 5xx without a JSON body has ours');
  eq(C.readAnswer(404, { ok: false, error: 'unknown_form', message: 'Formulário desconhecido.' }).kind, 'error', 'another error');
  eq(C.readAnswer(404, { ok: false, error: 'unknown_form', message: 'Formulário desconhecido.' }).message, 'Formulário desconhecido.', 'another error shows the Gateway\'s message');
  for (const [k, m] of Object.entries(C.MESSAGES)) if (!m || /[@]|\bundefined\b/.test(m)) out.push(`MESSAGES.${k} is empty or odd: ${m}`);
  return out.length ? out.join('\n') : undefined;
}

/**
 * The new portfolio (novo/), staged the way the deploy publishes it at the domain's root.
 */
async function novo() {
  const out = [];
  const eq = (got, want, what) => { if (JSON.stringify(got) !== JSON.stringify(want)) out.push(`${what}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); };
  stageNovo(NOVO, ROOT);
  const read = (f) => readFileSync(join(NOVO, f), 'utf8');
  const files = walkAll(NOVO).map((f) => rel(f, NOVO));

  // Everything the pages, styles and scripts name is there (srcset and url() too).
  out.push(...brokenLinks(NOVO).map((b) => `points at nothing: ${b}`));
  for (const f of files.filter((x) => /\.(html|css)$/.test(x))) {
    const src = read(f).replace(/<!--[\s\S]*?-->|\/\*[\s\S]*?\*\//g, '');
    for (const m of src.matchAll(/\bsrcset="([^"]+)"|url\('([^']+)'\)/g)) {
      const u = m[1] || m[2];
      if (isLocal(u) && !resolves(u, dirname(join(NOVO, f)), NOVO)) out.push(`points at nothing: ${f} → ${u}`);
    }
    if (f !== 'css/cores.css' && COLOUR.test(f.endsWith('.css') ? src : [...src.matchAll(/style="([^"]*)"/g)].join())) out.push(`${f}: a colour outside css/cores.css`);
  }
  for (const f of files.filter((x) => x.endsWith('.js'))) {
    const r = spawnSync(process.execPath, ['--check', join(NOVO, f)], { encoding: 'utf8' });
    if (r.status !== 0) out.push(`${f}: ${r.stderr.trim().split('\n').slice(0, 4).join(' | ')}`);
  }

  // The addresses the stores use, without a script, and the policy word for word.
  const words = (html) => text(html.match(/<article[^>]*>([\s\S]*?)<\/article>/)?.[1] || '').trim();
  for (const f of [...FROZEN, 'privacidade.html', 'privacy.html']) {
    if (!files.includes(f)) { out.push(`${f} is missing`); continue; }
    if (/<script\b/i.test(read(f))) out.push(`${f} has a <script>`);
  }
  const policy = 'plugins/alvaras/privacidade/index.html';
  if (!words(read(policy)) || words(read(policy)) !== words(readFileSync(join(ROOT, policy), 'utf8'))) out.push('the Alvarás policy no longer reads word for word like the published one');
  for (const [f, says] of [['privacidade.html', ['90 dias', '30 dias', 'Turnstile', 'art. 18']], ['privacy.html', ['90 days', '30 days', 'Turnstile', 'art. 18']]]) for (const s of says) if (!read(f).includes(s)) out.push(`${f} no longer says "${s}"`);

  // What he asked for and what is still his to decide.
  const policies = [policy, 'privacidade.html', 'privacy.html'];
  for (const f of files.filter((x) => /\.(html|js|css)$/.test(x))) {
    let src = read(f);
    if (policies.includes(f)) src = src.replaceAll(`mailto:${POLICY_CONTACT}`, '').replaceAll(POLICY_CONTACT, '');
    const hit = src.match(CONTACT) || src.replaceAll('https://alyhenr.github.io', '').match(NOT_CLEARED) || src.match(NOT_ON_SITE) || src.match(/s[êe]nior|engenheiro de software|software engineer/i);
    if (hit) out.push(`${f}: shows "${hit[0]}"`);
    if (/<(header|footer)\b/i.test(src)) out.push(`${f}: has a header or a footer`);
  }
  if (!text(read('pt/index.html')).includes('No momento, eu brinco com software.')) out.push('pt/ no longer opens with his sentence');

  // Two languages, one page: the same elements in the same order.
  const shape = (f) => [...markup(read(f)).matchAll(/<([a-z0-9]+)\b([^>]*)>/gi)].map((m) => `${m[1]}${m[2].match(/\b(?:id|class)="[^"]*"/g)?.join('') || ''}`).filter((t) => t !== 'small');
  const [pt, en] = [shape('pt/index.html'), shape('en/index.html')];
  const at = pt.findIndex((t, i) => t !== en[i]);
  if (at >= 0 || pt.length !== en.length) out.push(`pt/ and en/ differ in structure at ${pt[at]} / ${en[at]}: change both together`);

  // The timing: each rest shows one whole painting and its text, and nothing jumps in between.
  const M = await import(pathToFileURL(join(ROOT, 'novo/js/momento.js')).href);
  M.REPOUSO.forEach((p, i) => {
    const m = M.momento(p);
    eq(m.ativo, i, `the still at rest at ${p}`);
    eq([m.quadros[i].r, m.quadros[i].s, m.quadros[i].t], [1, 0, 1], `still ${i} at rest: whole, uncovered, its text on`);
    eq(m.quadros.filter((q) => q.t > 0).length, 1, `texts showing at ${p}`);
  });
  for (let i = 0; i < 200; i++) {
    const [a, b] = [M.momento(i / 200), M.momento((i + 1) / 200)];
    a.quadros.forEach((q, k) => { for (const v of ['r', 's', 't']) if (Math.abs(q[v] - b.quadros[k][v]) > .08) out.push(`still ${k}'s ${v} jumps at ${i / 200}`); });
  }

  // The Gateway's contract.
  const G = await import(pathToFileURL(join(ROOT, 'novo/js/gateway.js')).href);
  eq(G.endereco('', 'pk'), '', 'no Gateway address, no submit URL');
  eq(G.endereco('https://gw.example.dev/', 'pk_1'), 'https://gw.example.dev/v1/submit/pk_1', 'the submit URL');
  eq(G.pedido({ nome: ' Ana ', contato: ' ana@exemplo.com ', mensagem: ' Oi ' }, 'tok'), { turnstile_token: 'tok', locale: 'pt-BR', fields: { name: 'Ana', email: 'ana@exemplo.com', message: 'Oi' } }, 'a request with an e-mail');
  eq(G.pedido({ nome: 'Ana', contato: '+44 20  7946 0958', mensagem: 'x'.repeat(5000) }, 't').fields.phone, '+44 20 7946 0958', 'a foreign phone');
  eq(G.pedido({ nome: 'Ana', contato: 'a@b.co', mensagem: 'x'.repeat(5000) }, 't').fields.message.length, 4000, 'a long message is cut');
  for (const ok of ['ana@exemplo.com.br', '(11) 98765-4321', '+44 20 7946 0958']) eq(G.contatoValido(ok), true, `accepts ${ok}`);
  for (const no of ['', 'ana', 'ana@', '12345', 'ligue 1198765432']) eq(G.contatoValido(no), false, `refuses "${no}"`);
  eq(G.leitura(201, { ok: true }).tipo, 'enviado', '201');
  eq(G.leitura(201, null).tipo, 'enviado', '201 without a body');
  const um = { code: 'one_of_required', message: 'Preencha pelo menos um destes campos.' };
  eq(G.leitura(422, { ok: false, error: 'invalid_fields', fields: { email: um, phone: um, name: { code: 'required', message: 'x' } } }), { tipo: 'campos', campos: ['contato', 'nome'], espera: 0 }, '422 names the form\'s fields');
  for (const f of [{ _: { code: 'not_text', message: 'x' } }, { cor: { code: 'unknown_field', message: 'x' } }]) eq(G.leitura(422, { ok: false, error: 'invalid_fields', fields: f }).tipo, 'erro', `422 about ${Object.keys(f)}, which the visitor can't fix`);
  eq(G.leitura(403, { ok: false, error: 'turnstile_failed' }).tipo, 'robo', 'turnstile_failed');
  eq(G.leitura(400, { ok: false, error: 'turnstile_missing' }).tipo, 'robo', 'turnstile_missing');
  eq(G.leitura(429, {}, '30'), { tipo: 'muitos', campos: [], espera: 30 }, '429 with Retry-After');
  eq(G.leitura(429, {}, null).espera, 0, '429 without Retry-After');
  eq(G.leitura(429, {}, '600').espera, 600, 'the Gateway\'s longest wait is kept whole');
  eq(G.leitura(429, {}, '9999').espera, G.ESPERA_MAXIMA, 'Retry-After is capped');
  eq([G.leitura(503, null).tipo, G.leitura(404, {}).tipo], ['fora', 'erro'], '5xx and the rest');

  // What is published sends: the real Gateway, and a key that isn't one of Cloudflare's test keys (1x…, 2x…, 3x…).
  const conf = await import(pathToFileURL(join(NOVO, 'js/contact-config.js')).href + `?t=${Date.now()}`);
  if (!/^https:\/\/[a-z0-9.-]+$/.test(conf.GATEWAY_URL)) out.push(`contact-config.js: GATEWAY_URL is "${conf.GATEWAY_URL}", not an https address without a path`);
  if (!/^0x[\w-]{20,}$/.test(conf.TURNSTILE_SITE_KEY)) out.push(`contact-config.js: TURNSTILE_SITE_KEY is "${conf.TURNSTILE_SITE_KEY}", not a real widget's key`);
  if (!/^pk_portfolio_\w+$/.test(conf.FORM_KEY)) out.push(`contact-config.js: FORM_KEY is "${conf.FORM_KEY}"`);

  // Studio's sequence: the module both pages name, with every drawing it fetches, and nothing else of the package.
  const pkg = 'vendor/studio/guache';
  const media = walkAll(join(ROOT, pkg, 'media')).map((f) => rel(f, ROOT));
  eq(files.filter((f) => f.startsWith('vendor/')).sort(), [`${pkg}/index.js`, ...media].sort(), 'what is staged of vendor/');
  for (const f of ['pt/index.html', 'en/index.html']) eq(read(f).match(/data-sequencia data-src="([^"]*)"/)?.[1], `../${pkg}/index.js`, `the sequence ${f} names`);
  if (existsSync(join(NOVO, pkg, 'media/index.js'))) {
    const { MEDIA } = await import(pathToFileURL(join(NOVO, pkg, 'media/index.js')).href);
    for (const [size, limit] of [['phone', 7e6], ['desktop', 14e6]]) {
      const { parts, stops } = MEDIA[size];
      const missing = parts.filter((p) => !files.includes(`${pkg}/media/${p.file}`));
      if (missing.length) { out.push(`the ${size} sequence lacks ${missing.map((p) => p.file)}`); continue; }
      const bytes = parts.reduce((n, p) => n + statSync(join(NOVO, pkg, 'media', p.file)).size, 0);
      if (bytes > limit) out.push(`the ${size} sequence is ${(bytes / 1e6).toFixed(2)} MB, over ${limit / 1e6}`);
      // The texts and the planets sit on drawings that hold still.
      for (const [a, b] of [[0, .08], [.44, .56], [.92, 1]]) {
        const i = stops.findIndex(([p]) => p === a);
        if (i < 0 || stops[i + 1]?.[0] !== b || stops[i + 1][1] !== stops[i][1]) out.push(`the ${size} sequence doesn't hold from ${a} to ${b}: check js/momento.js`);
      }
    }
  }

  // A phone's first load (page, styles, scripts, fonts, the mountain; the sequence comes after `load`): the direction's 0.35 MB.
  const gz = (f) => gzipSync(readFileSync(join(NOVO, f))).length;
  const first = files.filter((f) => /^(js|css)\/|^pt\/index|^img\/(tintas|borda|papel)\.svg$/.test(f)).reduce((n, f) => n + gz(f), 0)
    + files.filter((f) => f.endsWith('.woff2') || f === 'img/phone-montanha.webp').reduce((n, f) => n + statSync(join(NOVO, f)).size, 0);
  if (first > 380e3) out.push(`a phone's first load is ${Math.round(first / 1e3)} KB, over 380`);
  return out.length ? out.join('\n') : undefined;
}

/** Plain HTTP checks against the local Pages stand-in, before the browser flows. */
async function checks(qa, base) {
  await qa.flow('http: the store URLs answer 200 as directories', 'http', async () => {
    const bad = [];
    for (const p of ['/plugins/', '/plugins/alvaras/', '/plugins/alvaras/privacidade/']) {
      const r = await fetch(base + p, { redirect: 'manual' });
      if (r.status !== 200) bad.push(`${p} → ${r.status}`);
    }
    return bad.length ? bad.join('\n') : undefined;
  });
  await qa.flow('http: the new portfolio answers the old public links', 'http', async () => {
    const bad = [];
    for (const p of ['/', '/pt/', '/en/', '/plugins/', '/plugins/alvaras/', '/plugins/alvaras/privacidade/', '/privacidade.html', '/projetos.html']) {
      const r = await fetch(`${base}/_novo${p}`, { redirect: 'manual' });
      if (r.status !== 200) bad.push(`${p} → ${r.status}`);
    }
    return bad.length ? bad.join('\n') : undefined;
  });
  await qa.flow('http: our docs, QA and tooling are not served', 'http', async () => {
    const bad = [];
    for (const p of ['/PRODUCT.md', '/ROADMAP.md', '/AGENTS.md', '/README.md', '/DESIGN.md', '/docs/MAP.md', '/design/final/index.html', '/novo/index.html', '/novo/pt/', '/e2e/flows/home.flow.mjs', '/package.json', '/jarvis.json', '/vendor/web/prices/README.md']) {
      const r = await fetch(base + p, { redirect: 'manual' });
      if (r.status !== 404) bad.push(`${p} → ${r.status}`);
    }
    return bad.length ? `served, but they must stay in the repo:\n${bad.join('\n')}` : undefined;
  });
  await qa.flow('http: a missing page gets the custom 404', 'http', async () => {
    const r = await fetch(base + '/no/such/page');
    const body = await r.text();
    if (r.status !== 404) return `/no/such/page → ${r.status}, expected 404`;
    if (!body.includes('Página não encontrada')) return '/no/such/page did not serve 404.html';
  });
}

/**
 * The form's config names the real Gateway, so no page a flow opens reaches the network: every
 * context both engines open gets `semSaida`. A step, since playwright-core only exists after `install`.
 */
async function rede() {
  const { chromium, webkit } = await import('playwright-core');
  for (const engine of [chromium, webkit]) {
    const launch = engine.launch.bind(engine);
    engine.launch = async (o) => {
      const browser = await launch(o);
      const newContext = browser.newContext.bind(browser);
      browser.newContext = async (options) => semSaida(await newContext(options));
      return browser;
    };
  }
}

// The demo is filmed in the machine's Chrome: Playwright's Chromium has no H.264, so it would film the stills.
if (process.argv.includes('--record')) {
  const { chromium } = await import('playwright-core');
  const launch = chromium.launch.bind(chromium);
  chromium.launch = (o) => launch({ ...o, channel: 'chrome' });
}

const steps = [
  { name: 'install', run: ['npm', 'ci', '--no-audit', '--no-fund'] },
  { name: 'rede', run: rede },
  { name: 'syntax', run: async () => syntax(), onPaths: true },
  { name: 'links', run: async () => links(), onPaths: true },
  { name: 'tokens', run: async () => tokens(), onPaths: true },
  { name: 'frozen-urls', run: async () => frozenUrls(), onPaths: true },
  { name: 'published', run: async () => published(), onPaths: true },
  { name: 'directions', run: async () => directions(), onPaths: true },
  { name: 'estimate', run: estimate, onPaths: true },
  { name: 'gateway', run: gateway, onPaths: true },
  { name: 'novo', run: novo, onPaths: true },
  { name: 'scene', run: () => sceneCheck(), onPaths: true },
];

process.exit(
  await webQa({
    root: ROOT,
    steps,
    need: ['install', 'rede', 'published', 'novo'],
    build: { command: ['node', join(ROOT, '.jarvis/serve.mjs'), '{port}', SITE, NOVO] },
    checks,
  }),
);
