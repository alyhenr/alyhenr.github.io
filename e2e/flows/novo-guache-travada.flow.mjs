// Safari's video stalls (a busy machine): Studio's sequence then moves to WebCodecs, which in guache 0.1.0
// decodes without end and fills the memory in WebKit (gigabytes in seconds). There the stills come back instead.
import { estado, semRede, subirAte } from './_novo.mjs';

export const flow = {
  name: 'the new portfolio: Safari\'s video stalls, and the stills come back',
  engines: ['webkit'],
  // From __travado on, no seek ever reports back; every drawing WebCodecs is asked for is counted.
  init: () => {
    window.__travado = false;
    window.__decodificados = 0;
    const ouvir = HTMLMediaElement.prototype.addEventListener;
    HTMLMediaElement.prototype.addEventListener = function (nome, f, o) {
      return ouvir.call(this, nome, nome === 'seeked' && window.__travado ? () => {} : f, o);
    };
    if (!('VideoDecoder' in window)) return;
    const decodificar = VideoDecoder.prototype.decode;
    VideoDecoder.prototype.decode = function (c) { window.__decodificados++; return decodificar.call(this, c); };
  },
  async run({ page, go, expect, step }) {
    await semRede(page);
    await go('/_novo/pt/');
    await page.waitForFunction(() => document.documentElement.classList.contains('com-sequencia'));
    expect(await page.locator('[data-sequencia] canvas').getAttribute('data-road') === 'video', 'Safari did not start on its video');

    step('no seek reports back: the module gives its video up');
    await page.evaluate(() => { window.__travado = true; });
    await subirAte(page, .15);
    await page.waitForFunction(() => document.querySelector('[data-sequencia]').dataset.falha, null, { timeout: 12_000 });
    expect(await page.locator('[data-sequencia] canvas').count() === 0, 'the sequence was not taken down');

    step('the stills carry the climb, and nothing keeps decoding');
    await subirAte(page, 1);
    const e = await estado(page);
    expect(e.ativo === 'espaco' && await page.locator('[data-quadro="espaco"] picture').evaluate((p) => getComputedStyle(p).visibility) === 'visible', `the last still isn't up: ${JSON.stringify(e)}`);
    const antes = await page.evaluate(() => window.__decodificados);
    await page.waitForTimeout(1000);
    const depois = await page.evaluate(() => window.__decodificados);
    expect(depois === antes && depois <= 24, `WebCodecs went on: ${antes} drawings, then ${depois}`);
  },
};
