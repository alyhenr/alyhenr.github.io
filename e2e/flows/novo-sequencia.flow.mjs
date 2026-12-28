// The slot for Studio's sequence, with a stand-in module: it gets the size and the progress, the
// stills stay until it is ready, and come back if it fails.
import { subirAte } from './_novo.mjs';

const MODULO = `export function mount(host, o) {
  const c = document.createElement('canvas'); host.append(c);
  window.__seq = { size: o.size, passos: [o.progress], pronto: o.onReady, erro: o.onError, fim: 0 };
  return { update({ progress }) { window.__seq.passos.push(progress); }, destroy() { window.__seq.fim++; } };
}`;

export const flow = {
  name: 'the new portfolio: the slot for the painted sequence',
  async run({ page, go, expect, step, size }) {
    await page.route('**/_novo/pt/', async (r) => {
      const res = await r.fetch();
      return r.fulfill({ response: res, body: (await res.text()).replace('data-src=""', 'data-src="../sequencia-teste.js"') });
    });
    await page.route('**/sequencia-teste.js', (r) => r.fulfill({ contentType: 'text/javascript', body: MODULO }));
    await go('/_novo/pt/');
    await page.waitForFunction(() => window.__seq);
    step('the stills stay until it is ready');
    const pintura = () => page.locator('[data-quadro="montanha"] picture').evaluate((e) => getComputedStyle(e).visibility);
    expect((await pintura()) === 'visible', 'the still left before the sequence was ready');
    await page.evaluate(() => window.__seq.pronto());
    expect((await pintura()) === 'hidden', 'the still covers the sequence');
    step('it follows the scroll both ways');
    for (const p of [.3, .8, .4]) await subirAte(page, p);
    const s = await page.evaluate(() => window.__seq);
    expect(s.size === size, `mounted for ${s.size}`);
    for (const p of [.3, .8, .4]) expect(s.passos.some((x) => Math.abs(x - p) < .01), `never told ${p}: ${s.passos}`);
    step('it fails: the stills are back');
    await page.evaluate(() => window.__seq.erro('teste'));
    expect((await pintura()) === 'visible', 'no still after a failure');
    expect((await page.locator('[data-sequencia] canvas').count()) === 0 && (await page.evaluate(() => window.__seq.fim)) === 1, 'the failed sequence was not taken down');
  },
};
