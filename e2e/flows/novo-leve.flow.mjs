// Data saving, a slow connection or a weak phone: the still version, and no byte of the sequence.
import { pedidosDeGuache, semRede } from './_novo.mjs';

export const flow = {
  name: 'the new portfolio on a light visit asks for no sequence',
  init: [() => {
    const caso = new URLSearchParams(location.search).get('caso');
    const finge = (k, v) => Object.defineProperty(Navigator.prototype, k, { configurable: true, get: () => v });
    if (caso === 'economia') finge('connection', { saveData: true, effectiveType: '4g' });
    if (caso === 'lenta') finge('connection', { saveData: false, effectiveType: '3g' });
    if (caso === 'fraco') finge('deviceMemory', 2);
  }],
  async run({ page, go, expect, step }) {
    await semRede(page);
    const pedidos = pedidosDeGuache(page);
    for (const caso of ['economia', 'lenta', 'fraco']) for (const lingua of ['pt', 'en']) {
      step(`${caso}, ${lingua}`);
      await go(`/_novo/${lingua}/?caso=${caso}`);
      // the visitor's motion setting going on and off again doesn't make it a heavy visit
      await page.emulateMedia({ reducedMotion: 'reduce' });
      await page.emulateMedia({ reducedMotion: 'no-preference' });
      await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
      await page.waitForTimeout(400);
      expect(await page.evaluate(() => document.documentElement.classList.contains('parado')), 'the page is moving');
      expect(pedidos.length === 0, `it asked for ${pedidos}`);
    }
  },
};
