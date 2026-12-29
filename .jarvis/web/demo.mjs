/**
 * The demo a person watches (part of Jarvis's web QA kit; Jarvis-owned: re-applying the pack rewrites this file).
 * kit.mjs loads it only for `--record`, so nothing here can slow or change a QA run.
 *
 * It does two things to a recorded flow, with nothing for the flow to say:
 *  - **It acts like a person.** The flow's own Playwright calls (click, fill, check, hover, a wheel…) scroll smoothly to
 *    their target, travel to it, press, type at a readable speed and leave the result on screen for a moment.
 *  - **It films from outside the page.** Chromium's screencast gives the page's frames with their times; the film is then
 *    drawn frame by frame: the page, the cursor (a fingertip on a phone) and the caption in a band of its own above the
 *    page, so a caption never covers what the step shows. Nothing is added to the page, so no locator or hydration check
 *    can meet it. Loads and `offCamera` parts are cut out, and a long wait with nothing moving is shortened.
 *
 * What it can't film: a second page the flow opens, and the browser's own popups (a native select's list, a file dialog).
 */
import { AsyncLocalStorage } from 'node:async_hooks';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const FPS = 30;
/** How long a result stays before anything else happens, and how long the last one stays. */
const BEAT_MS = 1100;
const LAST_MS = 2200;
/** A still stretch longer than this is a wait nobody needs to watch: it's cut to STILL_KEPT_MS. */
const STILL_MS = 8000;
const STILL_KEPT_MS = 3000;
export const CAPTION_MAX = 90;

const sleep = (ms) => (ms > 0 ? new Promise((r) => setTimeout(r, ms)) : Promise.resolve());
const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
const ease = (x) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);

/** How long a caption takes to read, unhurried. */
export const readingMs = (text) => (text ? clamp(900 + 330 * text.split(/\s+/).length, 1800, 7000) : 0);

/** The captions made from the flow's own actions, when it writes none. */
const WORDS = {
  en: { link: 'Open “{x}”', click: 'Click “{x}”', tap: 'Tap “{x}”', fill: 'Fill in “{x}”', choose: 'Choose “{x}”', check: 'Tick “{x}”', uncheck: 'Untick “{x}”', file: 'Choose a file', hover: 'Point at “{x}”' },
  'pt-BR': { link: 'Abra “{x}”', click: 'Clique em “{x}”', tap: 'Toque em “{x}”', fill: 'Preencha “{x}”', choose: 'Escolha “{x}”', check: 'Marque “{x}”', uncheck: 'Desmarque “{x}”', file: 'Escolha um arquivo', hover: 'Passe por “{x}”' },
};
export const LANGS = Object.keys(WORDS);

/** `pt`, `pt-br` → `pt-BR`; a language with no words here is refused, never silently English. */
export function demoLang(lang) {
  const asked = String(lang ?? 'en').toLowerCase();
  const found = LANGS.find((l) => l.toLowerCase() === asked || l.toLowerCase().split('-')[0] === asked || l === asked.split('-')[0]);
  if (!found) throw new Error(`no demo captions in "${lang}" (${LANGS.join(', ')})`);
  return found;
}

/** A caption as written: one text, or one per language (`{ en: '…', 'pt-BR': '…' }`). */
export function captionText(caption, lang) {
  const text = typeof caption === 'string' ? caption : caption?.[lang];
  if (typeof text !== 'string' || !text.trim()) throw new Error(`the caption ${JSON.stringify(caption)} has no ${lang} text`);
  const line = text.replace(/\s+/g, ' ').trim();
  if (line.length > CAPTION_MAX) throw new Error(`a caption is read at a glance: at most ${CAPTION_MAX} characters, this one has ${line.length}: "${line}"`);
  return line;
}

export const canFilm = () => spawnSync('ffmpeg', ['-version'], { stdio: 'ignore' }).status === 0;

/** Where a cursor going from `a` to `b` is at `x` (0 to 1): a slight arc, slow at both ends. */
const along = (a, b, x) => {
  const e = ease(clamp(x, 0, 1));
  const bend = Math.sin(Math.PI * e) * 0.06;
  return { x: a.x + (b.x - a.x) * e - (b.y - a.y) * bend, y: a.y + (b.y - a.y) * e + (b.x - a.x) * bend };
};

/** In the page: brings an element comfortably into view, every scroller around it, at a speed the eye can follow. */
const glide = async (el) => {
  const root = document.scrollingElement ?? document.documentElement;
  const scrollers = [];
  let fixed = false;
  for (let p = el; p && p !== root && p !== document.body; p = p.parentElement ?? p.getRootNode()?.host) {
    const s = getComputedStyle(p);
    if (p !== el && /auto|scroll/.test(s.overflowX + s.overflowY) && (p.scrollHeight > p.clientHeight + 1 || p.scrollWidth > p.clientWidth + 1)) scrollers.push(p);
    if (s.position === 'fixed') {
      fixed = true;
      break;
    }
  }
  if (!fixed) scrollers.push(root);
  for (const p of scrollers) {
    const view = p === root ? { left: 0, top: 0, width: innerWidth, height: innerHeight } : p.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    const by = (start, length, from, room) => {
      const margin = Math.min(96, room * 0.12);
      if (start >= from + margin && start + length <= from + room - margin) return 0;
      return length > room - 2 * margin ? start - from - margin : start + length / 2 - (from + room / 2);
    };
    // Sideways only when it's really out of view: a page rarely scrolls that way.
    const dx = r.left >= view.left && r.right <= view.left + view.width ? 0 : by(r.left, r.width, view.left, view.width);
    const from = { x: p.scrollLeft, y: p.scrollTop };
    const to = { x: Math.min(Math.max(0, from.x + dx), p.scrollWidth - p.clientWidth), y: Math.min(Math.max(0, from.y + by(r.top, r.height, view.top, view.height)), p.scrollHeight - p.clientHeight) };
    const far = Math.hypot(to.x - from.x, to.y - from.y);
    if (far < 2) continue;
    const ms = Math.min(1500, 450 + far * 0.6);
    const t0 = performance.now();
    await new Promise((done) => {
      const frame = () => {
        const x = Math.min(1, (performance.now() - t0) / ms);
        const e = x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2;
        p.scrollTo({ left: from.x + (to.x - from.x) * e, top: from.y + (to.y - from.y) * e, behavior: 'instant' });
        x < 1 ? requestAnimationFrame(frame) : done();
      };
      requestAnimationFrame(frame);
    });
  }
};

/** In the page: what a person would call this element. Its label, never what's typed in it. */
const nameOf = (el) => {
  const text = (n) => (n?.innerText ?? n?.textContent ?? '').replace(/\s+/g, ' ').trim();
  const field = /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) || el.isContentEditable;
  const by = (el.getAttribute('aria-labelledby') ?? '').split(/\s+/).map((id) => text(id && document.getElementById(id))).join(' ').trim();
  const pressed = el.tagName === 'INPUT' && /^(submit|button|reset)$/.test(el.type) ? el.value : '';
  const own = field ? text(el.labels?.[0]) || el.getAttribute('placeholder') : text(el) || el.querySelector('img[alt]')?.alt;
  return { name: el.getAttribute('aria-label')?.trim() || by || pressed || own || el.getAttribute('title') || el.getAttribute('alt') || '', link: Boolean(el.closest('a[href]')), type: el.tagName === 'INPUT' ? el.type : el.tagName.toLowerCase() };
};

/**
 * Films one flow on one page. `phone`: a fingertip instead of a cursor. Make it before the flow's first load;
 * `finish()` once the flow is over (it puts Playwright's own methods back), then `film(browser, to)`.
 */
export async function direct(page, { phone, lang }) {
  const words = WORDS[lang];
  const viewport = page.viewportSize();
  const dir = mkdtempSync(join(tmpdir(), 'web-demo-'));
  const frames = [];
  const moves = [];
  const taps = [];
  const hides = []; // from here to its next move the cursor would sit on what the step shows, so it isn't drawn
  const captions = [];
  const cuts = [];
  const undo = [];

  const { width, height } = stage(viewport).page;
  const cdp = await page.context().newCDPSession(page);
  cdp.on('Page.screencastFrame', ({ data, metadata, sessionId }) => {
    const file = join(dir, `${frames.length}.jpg`);
    writeFileSync(file, Buffer.from(data, 'base64'));
    frames.push({ at: (metadata.timestamp ?? Date.now() / 1000) * 1000, file });
    cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: Math.ceil(width), maxHeight: Math.ceil(height), everyNthFrame: 1 });

  let shown = false; // a page has loaded: before that there is nothing to look at
  let cutFrom = Date.now();
  let resultAt = 0;
  let at = phone ? { x: viewport.width * 0.7, y: viewport.height * 0.85 } : { x: viewport.width * 0.6, y: viewport.height * 0.7 };

  /** How much of the film passed since `t`: what was cut wasn't seen, so it's no time to read or look. */
  const seen = (t) => {
    const now = Date.now();
    const hidden = [...cuts, ...(cutFrom ? [[cutFrom, now]] : [])].reduce((sum, [a, b]) => sum + Math.max(0, Math.min(b, now) - Math.max(a, t)), 0);
    return now - t - hidden;
  };
  const settled = () => (shown && resultAt ? sleep(BEAT_MS - seen(resultAt)) : undefined);
  const read = (share) => {
    const last = captions.at(-1);
    return shown && last ? sleep(readingMs(last.text) * share - seen(last.at)) : undefined;
  };

  // One thing at a time, as a person does: a flow's calls wait their turn. What an action calls inside runs at once.
  const inside = new AsyncLocalStorage();
  let line = Promise.resolve();
  const act = (fn) => {
    if (inside.getStore()) return fn();
    const turn = line.catch(() => {}).then(() => inside.run(true, fn));
    line = turn;
    return turn;
  };

  async function say(text, auto) {
    // Its own words win: once the flow writes one caption, the ones made from its actions stop (and go: finish()).
    if (auto && captions.some((c) => !c.auto)) return;
    if ((captions.at(-1)?.text ?? '') === text) return;
    await settled();
    await read(1);
    captions.push({ at: Date.now(), text, auto });
  }

  async function travel(to) {
    const from = at;
    const far = Math.hypot(to.x - from.x, to.y - from.y);
    at = to;
    if (far < 2) return;
    const ms = clamp(350 + far * 0.7, 450, 1100);
    const start = Date.now();
    moves.push({ at: start, ms, from, to });
    if (phone) return sleep(ms);
    for (let now = start; now < start + ms; now = Date.now()) {
      const p = along(from, to, (now - start) / ms);
      await mouse.move(p.x, p.y);
      await sleep(12);
    }
    await mouse.move(to.x, to.y);
  }

  /** Goes to an element: into view, its caption said and read, the cursor on it. Null when it has no box (a hidden input). */
  async function reach(locator, opts, words) {
    if (!opts?.force && !opts?.anyState) await orig.waitFor.call(locator, { state: 'visible', ...(opts?.timeout === undefined ? {} : { timeout: opts.timeout }) });
    const about = await locator.evaluate(nameOf).catch(() => null);
    const text = about && words?.(about);
    // An action with no name a viewer knows takes the last one's words down: they'd be about something else.
    await say(text || '', true);
    await settled();
    await locator.evaluate(glide).catch(() => {});
    await read(0.45);
    const box = await locator.boundingBox().catch(() => null);
    if (box) await travel(opts?.position ? { x: box.x + opts.position.x, y: box.y + opts.position.y } : { x: box.x + box.width / 2, y: box.y + box.height / 2 });
    return about;
  }
  const press = async () => {
    await sleep(160);
    taps.push({ at: Date.now(), ...at });
    await sleep(90);
  };
  const done = (value) => {
    resultAt = Date.now();
    return value;
  };

  const named = (word) => (a) => {
    const name = a.name.length > 44 ? `${a.name.slice(0, 43).replace(/\s+\S*$/, '')}…` : a.name;
    return name ? word(a).replace('{x}', () => name) : null;
  };
  const pressed = named((a) => (a.link ? words.link : phone ? words.tap : words.click));
  const proto = Object.getPrototypeOf(page.locator('html'));
  const orig = {};
  /** Replaces a Playwright method while this page is filmed; another page's calls, and ours, go to the real one. */
  const patch = (target, name, mine, mineOnly = () => true) => {
    const real = target[name];
    const had = Object.hasOwn(target, name);
    target[name] = function (...args) {
      return inside.getStore() || !mineOnly(this) ? real.apply(this, args) : mine.call(this, real.bind(this), ...args);
    };
    undo.push(() => (had ? (target[name] = real) : delete target[name]));
    return real;
  };
  const onLocator = (name, mine) => (orig[name] = patch(proto, name, mine, (l) => l.page() === page));

  const pressing = (say, times = 1) =>
    function (real, opts) {
      if (opts?.trial) return real(opts);
      return act(async () => {
        await reach(this, opts, say);
        for (let i = 0; i < times; i++) await press();
        return done(await real(opts));
      });
    };
  onLocator('click', pressing(pressed));
  onLocator('tap', pressing(pressed));
  onLocator('dblclick', pressing(pressed, 2));
  for (const [name, wanted] of [['check', () => true], ['uncheck', () => false], ['setChecked', (args) => args[0]]]) {
    onLocator(name, function (real, ...args) {
      return act(async () => {
        const on = wanted(args);
        // Already so: Playwright does nothing, and neither do we.
        if ((await this.isChecked().catch(() => null)) === on) return real(...args);
        await reach(this, args.at(-1) && typeof args.at(-1) === 'object' ? args.at(-1) : undefined, named(() => (on ? words.check : words.uncheck)));
        await press();
        return done(await real(...args));
      });
    });
  }
  onLocator('hover', function (real, opts) {
    return act(async () => {
      await reach(this, opts, named(() => words.hover));
      return done(await real(opts));
    });
  });
  onLocator('selectOption', function (real, values, opts) {
    return act(async () => {
      await reach(this, opts, named(() => words.choose));
      await press();
      return done(await real(values, opts));
    });
  });
  onLocator('setInputFiles', function (real, files, opts) {
    return act(async () => {
      // The input itself is usually hidden behind a button: what matters is what the page shows once it has the file.
      await reach(this, { anyState: true }, () => words.file).catch(() => {});
      return done(await real(files, opts));
    });
  });
  onLocator('fill', function (real, value, opts) {
    return act(async () => {
      const about = await reach(this, opts, named(() => words.fill));
      await press();
      await real('', opts).catch(() => {}); // a field that refuses '' (a range) says so again below
      const typed = /^(text|email|password|search|tel|url|textarea|div|p|span)$/.test(about?.type ?? '');
      if (typed && value) {
        hides.push(Date.now() + 350);
        const shownPart = value.slice(0, 160);
        const each = clamp(4500 / shownPart.length, 18, 75);
        // A line break is typed as Enter, which sends a chat's message: such a text grows by filling, not by keys.
        if (value.includes('\n')) for (let i = 4; i < shownPart.length; i += 4) await real(value.slice(0, i), opts).then(() => sleep(each * 4));
        else await orig.pressSequentially.call(this, shownPart, { delay: each });
      }
      // The flow asked for exactly this value: a mask, or a text cut short above, ends the way a QA run's does.
      const now = await this.inputValue().catch(() => null);
      if (now !== value) await real(value, opts);
      return done();
    });
  });
  for (const name of ['pressSequentially', 'type']) {
    onLocator(name, function (real, text, opts) {
      return act(async () => {
        await reach(this, opts, named(() => words.fill));
        await press();
        return done(await real(text, { ...opts, delay: Math.max(opts?.delay ?? 0, clamp(4500 / text.length, 18, 75)) }));
      });
    });
  }
  onLocator('press', function (real, key, opts) {
    return act(async () => {
      await settled();
      await read(0.45); // the words stay: Enter ends what the step before it typed
      return done(await real(key, opts));
    });
  });
  onLocator('dragTo', function (real, target, opts) {
    return act(async () => {
      await reach(this, { ...opts, position: opts?.sourcePosition }, pressed);
      const box = await target.boundingBox().catch(() => null);
      if (!box || phone) return done(await real(target, opts));
      await press();
      await mouse.down();
      await travel(opts?.targetPosition ? { x: box.x + opts.targetPosition.x, y: box.y + opts.targetPosition.y } : { x: box.x + box.width / 2, y: box.y + box.height / 2 });
      await mouse.up();
      return done();
    });
  });
  // What the flow waits for is what the step did: bring it into view, and leave it there for a moment.
  onLocator('waitFor', async function (real, opts) {
    const got = await real(opts);
    if (['hidden', 'detached', 'attached'].includes(opts?.state)) return got;
    await act(async () => {
      if (shown) await this.evaluate(glide).catch(() => {});
      const box = await this.boundingBox().catch(() => null);
      if (moves.length && box && at.x > box.x - 24 && at.x < box.x + box.width && at.y > box.y - 32 && at.y < box.y + box.height) hides.push(Date.now());
      done();
    });
    return got;
  });
  for (const name of ['waitForURL', 'waitForFunction', 'waitForSelector']) patch(page, name, async (real, ...args) => done(await real(...args)));

  // The older calls that take a selector (page.click('#save')) are the same actions on its first match.
  for (const name of ['click', 'dblclick', 'tap', 'fill', 'type', 'press', 'check', 'uncheck', 'setChecked', 'hover', 'selectOption', 'setInputFiles']) {
    patch(page, name, (_real, selector, ...args) => page.locator(selector).first()[name](...args));
  }
  const mouse = { move: page.mouse.move.bind(page.mouse), down: page.mouse.down.bind(page.mouse), up: page.mouse.up.bind(page.mouse), wheel: page.mouse.wheel.bind(page.mouse) };
  const paced = async (fn) => {
    await say('', true);
    await settled();
    await read(0.45);
    return fn();
  };
  patch(page.mouse, 'move', (real, x, y) => act(() => paced(async () => (await travel({ x, y }), real(x, y)))));
  patch(page.mouse, 'click', (real, x, y, opts) => act(() => paced(async () => (await travel({ x, y }), await press(), done(await real(x, y, opts))))));
  patch(page.mouse, 'wheel', (_real, dx, dy) =>
    act(() =>
      paced(async () => {
        const steps = clamp(Math.round(Math.hypot(dx, dy) / 24), 8, 70);
        let gone = 0;
        for (let i = 1; i <= steps; i++) {
          const next = ease(i / steps);
          await mouse.wheel(dx * (next - gone), dy * (next - gone));
          gone = next;
          await sleep(14);
        }
        done();
      }),
    ),
  );
  patch(page.touchscreen, 'tap', (real, x, y) => act(() => paced(async () => (await travel({ x, y }), await press(), done(await real(x, y))))));
  patch(page.keyboard, 'type', (real, text, opts) => act(() => paced(async () => done(await real(text, { ...opts, delay: Math.max(opts?.delay ?? 0, clamp(4500 / text.length, 18, 75)) })))));
  patch(page.keyboard, 'press', (real, key, opts) =>
    act(async () => {
      await settled();
      await read(0.45);
      return done(await real(key, opts));
    }),
  );

  /** Runs something the viewer doesn't see: it's cut out of the film, and nothing in it is paced. */
  const offCamera = (fn) =>
    act(async () => {
      if (cutFrom && shown) return fn(); // inside another one
      // Before anything was done or said there's nothing to finish looking at: a second load opens the film instead.
      if (captions.length || moves.length) {
        await settled();
        await read(1);
      }
      cutFrom ??= Date.now();
      try {
        return await fn();
      } finally {
        await sleep(250); // the page's next frame, so the film comes back on what's there now
        cuts.push([cutFrom, Date.now()]);
        cutFrom = null;
        shown ||= page.url() !== 'about:blank';
        if (!shown) cutFrom = cuts.pop()[0];
        done();
      }
    });
  // Waiting for a page to load is nothing to watch, and a reload is a test's business.
  for (const name of ['goto', 'reload', 'goBack', 'goForward']) patch(page, name, (real, ...args) => offCamera(() => real(...args)));

  return {
    caption: (text) => act(() => say(captionText(text, lang), false)),
    offCamera,
    /** The last result stays on, then Playwright's own methods come back and the screencast stops. */
    async finish() {
      await line.catch(() => {});
      await read(1);
      await sleep(LAST_MS - (resultAt ? seen(resultAt) : 0));
      for (const back of undo.reverse()) back();
      await cdp.send('Page.stopScreencast').catch(() => {});
      this.end = Date.now();
    },
    /** Draws the film into `to` (.mp4); its captions with the second each comes up, or null when no page was ever shown. */
    async film(browser, to) {
      const own = captions.some((c) => !c.auto) ? captions.filter((c) => !c.auto) : captions;
      if (!shown || !frames.length) return null;
      return draw(browser, to, { frames, moves, taps, hides, captions: own, cuts, end: this.end ?? Date.now(), viewport, phone });
    },
    drop: () => rmSync(dir, { recursive: true, force: true }),
  };
}

/** The film's layout for a page: the caption's band above, the page below it, never one over the other. */
export function stage({ width, height }) {
  const tall = height > width;
  const W = tall ? 1080 : 1600;
  const side = tall ? 40 : 32;
  const band = tall ? 280 : 216;
  const scale = tall ? Math.min((W - 2 * side) / width, (2160 - band - side) / height) : (W - 2 * side) / width;
  const H = Math.round((band + height * scale + side) / 2) * 2;
  // The type is sized for a phone's screen, where a landscape film is shown at a quarter of its width.
  return { W, H, scale, font: tall ? 56 : 66, lines: tall ? 3 : 2, caption: { x: side, y: 0, width: W - 2 * side, height: band }, page: { x: (W - width * scale) / 2, y: band, width: width * scale, height: height * scale } };
}

/** The recorded time as the film's: [from, to] stretches kept, in order. */
export function keep(from, to, cuts, marks) {
  const still = [];
  const times = [from, ...marks.filter((t) => t > from && t < to).sort((a, b) => a - b), to];
  for (let i = 1; i < times.length; i++) if (times[i] - times[i - 1] > STILL_MS) still.push([times[i - 1] + STILL_KEPT_MS, times[i] - 400]);
  const kept = [];
  let t = from;
  for (const [a, b] of [...cuts, ...still].sort((x, y) => x[0] - y[0])) {
    if (a > t) kept.push([t, Math.min(a, to)]);
    t = Math.max(t, b);
  }
  if (t < to) kept.push([t, to]);
  return kept;
}

async function draw(browser, to, { frames, moves, taps, hides, captions, cuts, end, viewport, phone }) {
  const kept = keep(cuts[0]?.[1] ?? frames[0].at, end, cuts, [...frames.map((f) => f.at), ...moves.map((m) => m.at), ...captions.map((c) => c.at)]);
  const total = kept.reduce((n, [a, b]) => n + b - a, 0);
  const layout = stage(viewport);
  const ctx = await browser.newContext({ viewport: { width: 400, height: 300 } });
  const ffmpeg = spawn(
    'ffmpeg',
    ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-movflags', '+faststart', to],
    { stdio: ['pipe', 'ignore', 'pipe'] },
  );
  let said = '';
  ffmpeg.stderr.on('data', (c) => (said += c));
  ffmpeg.stdin.on('error', () => {}); // it left early: its exit code says so
  const exit = new Promise((r) => ffmpeg.on('close', r).on('error', () => r(1)));
  const starts = [];
  try {
    const easel = await ctx.newPage();
    await easel.evaluate(setUp, { layout, phone });
    let last = { key: null, jpeg: null };
    let span = 0;
    let before = 0;
    let frame = 0;
    let caption = -1;
    let drawn = -1;
    for (let n = 0; n * (1000 / FPS) < total; n++) {
      const film = (n * 1000) / FPS;
      while (span < kept.length - 1 && film >= before + kept[span][1] - kept[span][0]) before += kept[span][1] - kept[span++][0];
      const t = kept[span][0] + film - before;
      while (frame < frames.length - 1 && frames[frame + 1].at <= t) frame++;
      while (caption < captions.length - 1 && captions[caption + 1].at <= t) starts[++caption] = film;
      const move = moves.findLast((m) => m.at <= t);
      const tap = taps.findLast((p) => p.at <= t);
      const pos = move ? along(move.from, move.to, (t - move.at) / move.ms) : (moves[0]?.from ?? null);
      const sinceTap = tap ? t - tap.at : Infinity;
      // A finger is there only while it does something; a cursor always.
      const sinceMove = move ? t - move.at - move.ms : Infinity;
      const hide = hides.findLast((h) => h <= t && h > (move?.at ?? 0));
      const there = !phone ? clamp(1 - (hide ? (t - hide) / 200 : 0), 0, 1) : !move ? 0 : clamp(Math.min((t - move.at) / 200, 1 - (Math.min(sinceMove, sinceTap) - 500) / 250), 0, 1);
      const state = {
        cursor: pos && there > 0 ? { x: Math.round(pos.x * 10) / 10, y: Math.round(pos.y * 10) / 10, alpha: Math.round(there * 10) / 10 } : null,
        ripple: sinceTap < 500 ? { x: tap.x, y: tap.y, p: Math.round(sinceTap / 25) / 20 } : null,
        caption: caption < 0 ? '' : captions[caption].text,
        fade: caption < 0 ? 1 : clamp(Math.round((film - starts[caption]) / 33) / 6, 0.15, 1),
      };
      const key = JSON.stringify([frame, state]);
      if (key !== last.key) {
        const image = frame === drawn ? null : readFileSync(frames[frame].file).toString('base64');
        drawn = frame;
        last = { key, jpeg: Buffer.from(await easel.evaluate((a) => window.paint(a), { image, ...state }), 'base64') };
      }
      if (!ffmpeg.stdin.write(last.jpeg)) await Promise.race([new Promise((r) => ffmpeg.stdin.once('drain', r)), exit]);
      if (ffmpeg.exitCode !== null) break;
    }
  } finally {
    ffmpeg.stdin.end();
    await ctx.close().catch(() => {});
  }
  if ((await exit) !== 0) throw new Error(`ffmpeg could not write the demo: ${said.trim().split('\n').at(-1)}`);
  return captions.map((c, i) => ({ at: +((starts[i] ?? total) / 1000).toFixed(1), text: c.text })).filter((c, i) => c.text && starts[i] !== undefined);
}

/** In the drawing page: `paint(state)` draws one frame of the film and returns it as a JPEG (base64). */
function setUp({ layout, phone }) {
  const { W, H, page, scale, font, lines, caption } = layout;
  const canvas = Object.assign(document.createElement('canvas'), { width: W, height: H });
  const g = canvas.getContext('2d');
  let picture = null;

  const wrap = (text, size) => {
    g.font = `600 ${size}px -apple-system, "SF Pro Display", "Helvetica Neue", "Segoe UI", Roboto, Arial, sans-serif`;
    const out = [''];
    for (const word of text.split(' ')) {
      const longer = out.at(-1) ? `${out.at(-1)} ${word}` : word;
      if (g.measureText(longer).width <= caption.width || !out.at(-1)) out[out.length - 1] = longer;
      else out.push(word);
    }
    return out;
  };
  const rounded = (x, y, w, h, r) => {
    g.beginPath();
    g.roundRect(x, y, w, h, r);
  };

  window.paint = async ({ image, cursor, ripple, caption: text, fade }) => {
    if (image) {
      const img = new Image();
      img.src = `data:image/jpeg;base64,${image}`;
      await img.decode();
      picture = img;
    }
    g.globalAlpha = 1;
    g.fillStyle = '#14161b';
    g.fillRect(0, 0, W, H);

    if (text) {
      let size = font;
      let rows = wrap(text, size);
      while (rows.length > lines && size > font * 0.75) rows = wrap(text, (size -= 2));
      g.globalAlpha = fade;
      g.fillStyle = '#ffffff';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      const step = size * 1.24;
      rows.forEach((row, i) => g.fillText(row, W / 2, caption.y + caption.height / 2 + (i - (rows.length - 1) / 2) * step));
      g.globalAlpha = 1;
    }

    g.save();
    rounded(page.x, page.y, page.width, page.height, phone ? 36 : 16);
    g.clip();
    g.fillStyle = '#ffffff';
    g.fillRect(page.x, page.y, page.width, page.height);
    if (picture) g.drawImage(picture, page.x, page.y, page.width, page.height);
    g.translate(page.x, page.y);
    if (ripple) {
      const k = 1 - (1 - ripple.p) ** 3;
      g.globalAlpha = 1 - ripple.p;
      g.beginPath();
      g.arc(ripple.x * scale, ripple.y * scale, (phone ? 40 : 14) + k * (phone ? 70 : 44), 0, 2 * Math.PI);
      g.lineWidth = phone ? 10 : 7;
      g.strokeStyle = '#ffffff';
      g.stroke();
      g.lineWidth = phone ? 6 : 4;
      g.strokeStyle = '#2f6bff';
      g.stroke();
      g.globalAlpha = 1;
    }
    if (cursor) {
      g.translate(cursor.x * scale, cursor.y * scale);
      const down = ripple && ripple.p < 0.35;
      g.globalAlpha = cursor.alpha;
      if (phone) {
        g.beginPath();
        g.arc(0, 0, down ? 32 : 40, 0, 2 * Math.PI);
        g.fillStyle = down ? 'rgba(20, 22, 27, 0.55)' : 'rgba(20, 22, 27, 0.35)';
        g.fill();
        g.lineWidth = 5;
        g.strokeStyle = 'rgba(255, 255, 255, 0.95)';
        g.stroke();
      } else {
        const s = down ? 2 : 2.3;
        g.scale(s, s);
        g.shadowColor = 'rgba(0, 0, 0, 0.4)';
        g.shadowBlur = 8;
        g.shadowOffsetY = 3;
        const arrow = new Path2D('M0 0 L0 16.5 L3.9 12.9 L6.4 18.7 L9.2 17.5 L6.7 11.8 L12 11.4 Z');
        g.lineJoin = 'round';
        g.lineWidth = 2.4;
        g.strokeStyle = '#ffffff';
        g.stroke(arrow);
        g.shadowColor = 'transparent';
        g.fillStyle = '#14161b';
        g.fill(arrow);
      }
    }
    g.restore();
    return canvas.toDataURL('image/jpeg', 0.92).split(',')[1];
  };
}
