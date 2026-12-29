// The slot for Studio's sequence, with a stand-in module: it gets the size and the progress, the
// stills stay until it is ready, and come back if it falls behind or fails. The real one: novo-guache.
import { subirAte } from './_novo.mjs';

const MODULO = `export function mount(host, o) {
  const c = document.createElement('canvas'); host.append(c);
  window.__seq = { size: o.size, passos: [o.progress], pronto: o.onReady, erro: o.onError, fim: 0 };
  return { update({ progress }) { window.__seq.passos.push(progress); if (!window.__seq.preso) c.dataset.drawing = Math.round(progress * 100); }, destroy() { window.__seq.fim++; } };
}`;

export const flow = {
  name: 'the new portfolio: the slot for the painted sequence',
  async run({ page, go, expect, step, size }) {
    await page.route('**/_novo/pt/', async (r) => {
      const res = await r.fetch();
      return r.fulfill({ response: res, body: (await res.text()).replace(/(data-sequencia data-src=)"[^"]+"/, '$1"../teste/index.js"') });
    });
    await page.route('**/teste/index.js', (r) => r.fulfill({ contentType: 'text/javascript', body: MODULO }));
    const parada = '{ stops: [[0, 0], [1, 100]] }';
    await page.route('**/teste/media/index.js', (r) => r.fulfill({ contentType: 'text/javascript', body: `export const MEDIA = { phone: ${parada}, desktop: ${parada} };` }));
    await go('/_novo/pt/');
    await page.waitForFunction(() => window.__seq);
    step('the stills stay until it is ready');
    const pintura = () => page.locator('[data-quadro="montanha"] picture').evaluate((e) => getComputedStyle(e).visibility);
    expect((await pintura()) === 'visible', 'the still left before the sequence was ready');
    await page.evaluate(() => window.__seq.pronto());
    const naFrente = () => page.waitForFunction(() => document.documentElement.classList.contains('com-sequencia'));
    await naFrente();
    expect((await pintura()) === 'hidden', 'the still covers the sequence');
    step('it follows the scroll both ways');
    for (const p of [.3, .8, .4]) await subirAte(page, p);
    const s = await page.evaluate(() => window.__seq);
    expect(s.size === size, `mounted for ${s.size}`);
    for (const p of [.3, .8, .4]) expect(s.passos.some((x) => Math.abs(x - p) < .01), `never told ${p}: ${s.passos}`);
    step('its next drawings are late: the stills stand in until they come');
    await page.evaluate(() => { window.__seq.preso = true; });
    await subirAte(page, 1);
    await page.waitForFunction(() => !document.documentElement.classList.contains('com-sequencia'));
    expect((await pintura()) === 'visible', 'the planets are named over another moment');
    await page.evaluate(() => { document.querySelector('[data-sequencia] canvas').dataset.drawing = 100; });
    await naFrente();
    step('it fails: the stills are back');
    await page.evaluate(() => window.__seq.erro('teste'));
    expect((await pintura()) === 'visible', 'no still after a failure');
    expect((await page.locator('[data-sequencia] canvas').count()) === 0 && (await page.evaluate(() => window.__seq.fim)) === 1, 'the failed sequence was not taken down');
  },
};
