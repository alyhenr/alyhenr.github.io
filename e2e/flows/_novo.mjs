// Helpers for the new portfolio's flows (novo/, served under /_novo/ by the QA).
import { chromium } from 'playwright-core';
import { semSaida } from './_rede.mjs';

export const quieto = (page) => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));

/** Scrolls the climb to a progress over 40 frames, the way a visitor's scroll does. */
export async function subirAte(page, p) {
  await page.evaluate(async (p) => {
    const a = document.querySelector('[data-abertura]');
    const de = scrollY, ate = p * (a.offsetHeight - innerHeight);
    for (let i = 1; i <= 40; i++) {
      scrollTo({ top: de + (ate - de) * (i / 40), behavior: 'instant' });
      await new Promise((r) => requestAnimationFrame(r));
    }
  }, p);
  await quieto(page);
}

/** The still in charge and how opaque each text is. */
export const estado = (page) => page.evaluate(() => ({
  ativo: document.querySelector('.quadro.ativo')?.dataset.quadro,
  textos: [...document.querySelectorAll('.fala')].map((f) => Number(getComputedStyle(f).opacity)),
}));

/** Nothing leaves the machine. Returns the list of what tried to. */
export async function semRede(page) {
  const fora = [];
  await page.route((url) => url.protocol !== 'blob:' && !['127.0.0.1', 'localhost'].includes(url.hostname), (r) => { fora.push(r.request().url()); return r.abort(); });
  return fora;
}

/** The list, kept up to date, of what the page asks for of Studio's sequence. */
export function pedidosDeGuache(page) {
  const lista = [];
  page.on('request', (r) => { if (r.url().includes('/vendor/studio/guache/')) lista.push(r.url().split('/guache/')[1]); });
  return lista;
}

/**
 * A page that can play the sequence. Playwright's Chromium has no H.264, so there it opens the machine's
 * own Chrome (the visitors' one) with the same screen; WebKit, or a run already in Chrome, keeps its page.
 */
export async function comVideo({ page, engine, size }) {
  if (engine !== 'chromium' || await page.evaluate(() => document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028"') !== '')) return { page, erros: [], fechar: async () => {} };
  // its own server, to end its process at once: Chrome's close() and kill() now and then never return after playing video
  const servidor = await chromium.launchServer({ channel: 'chrome', args: ['--mute-audio'] });
  const chrome = await chromium.connect(servidor.wsEndpoint());
  const outra = await chrome.newPage(size === 'phone'
    ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
    : { viewport: { width: 1440, height: 900 } });
  await semSaida(outra.context());
  outra.setDefaultTimeout(15_000);
  const erros = [];
  outra.on('pageerror', (e) => erros.push(e.message));
  outra.on('console', (m) => { if (m.type() === 'error') erros.push(m.text()); });
  return { page: outra, erros, fechar: async () => { servidor.process().kill('SIGKILL'); } };
}
