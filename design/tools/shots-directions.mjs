// The key frames of the current directions: every [data-shot] of design/directions/NN-*/index.html,
// at phone (390x844 @2x) and desktop (1440x900) size, into each direction's shots/ (overwritten).
// With --probe <folder> it also opens the menu from the first screen and saves that there, to
// compare the working menu with the drawn menu frame.
//   node design/tools/shots-directions.mjs [--probe <folder>] [NN-slug ...]
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { join, dirname } from 'node:path';
import { mkdirSync, readdirSync } from 'node:fs';

const REPO = join(dirname(fileURLToPath(import.meta.url)), '../..');
const ROOT = join(REPO, 'design/directions');
const { chromium } = createRequire(join(REPO, 'package.json'))('playwright-core');
const args = process.argv.slice(2);
const probe = args[0] === '--probe' ? args.splice(0, 2)[1] : null;
const dirs = args.length ? args : readdirSync(ROOT).filter((d) => /^\d\d-/.test(d));
const sizes = {
  phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  desktop: { viewport: { width: 1440, height: 900 } },
};

const browser = await chromium.launch();
await Promise.all(dirs.flatMap((dir) => Object.entries(sizes).map(async ([size, opts]) => {
  const shots = join(ROOT, dir, 'shots');
  mkdirSync(shots, { recursive: true });
  const page = await (await browser.newContext({ ...opts, reducedMotion: 'reduce' })).newPage();
  const fail = (why) => { console.error('✗', dir, size, why); process.exitCode = 1; };
  page.on('pageerror', (e) => fail(e.message));
  await page.goto(pathToFileURL(join(ROOT, dir, 'index.html')).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  if (wide > 0) fail(`scrolls sideways by ${wide}px`);
  let n = 0;
  for (const el of await page.$$('[data-shot]')) {
    const file = `${size}-${String(++n).padStart(2, '0')}-${await el.getAttribute('data-shot')}.jpg`;
    await el.scrollIntoViewIfNeeded();
    await page.waitForTimeout(400);
    await el.screenshot({ path: join(shots, file), type: 'jpeg', quality: 88 });
    console.log('✓', dir, file);
  }
  if (probe) {
    mkdirSync(probe, { recursive: true });
    await page.evaluate(() => scrollTo(0, 0));
    await page.locator('[data-menu-open]').first().click();
    await page.waitForTimeout(900);
    await page.screenshot({ path: join(probe, `${dir}-${size}-menu-live.jpg`), type: 'jpeg', quality: 80 });
  }
})));
await browser.close();
