// The sequence can't come: the module or its first part fails, and the stills carry the climb. In
// Playwright's Chromium, which has no H.264, the untouched package is a third way of failing.
import { estado, semRede, subirAte } from './_novo.mjs';

export const flow = {
  name: 'the new portfolio: the stills stay when the sequence can\'t load',
  allow: [/Failed to load resource|status of 404|Failed to fetch dynamically|Importing a module script failed/],
  async run({ page, go, expect, step, shot }) {
    await semRede(page);
    // a dropped connection, not a 404: the page guards count a script's 404 as a broken page
    const casos = [['the module', '**/guache/index.js'], ['its first part', '**/guache/media/*-1.mp4']];
    for (const [nome, alvo] of casos) {
      step(`${nome} fails`);
      const corta = (r) => alvo.endsWith('.js') ? r.fulfill({ contentType: 'text/javascript', body: 'throw new Error("teste")' }) : r.fulfill({ status: 404 });
      await page.route(alvo, corta);
      await go('/_novo/pt/');
      await page.waitForFunction(() => document.querySelector('[data-sequencia]').dataset.falha);
      expect(await page.evaluate(() => !/entrando|com-sequencia/.test(document.documentElement.className) && !document.querySelector('[data-sequencia] canvas')), 'the sequence is still there');
      for (const [p, quadro] of [[.5, 'subida'], [1, 'espaco'], [0, 'montanha']]) {
        await subirAte(page, p);
        expect((await estado(page)).ativo === quadro, `at ${p} the page doesn't show ${quadro}`);
        expect(await page.locator(`[data-quadro="${quadro}"] picture`).evaluate((e) => getComputedStyle(e).visibility === 'visible' && getComputedStyle(e).opacity === '1'), `the still ${quadro} is hidden`);
      }
      await shot(`sem-${alvo.endsWith('.js') ? 'modulo' : 'parte'}`);
      await page.unroute(alvo, corta);
    }
  },
};
