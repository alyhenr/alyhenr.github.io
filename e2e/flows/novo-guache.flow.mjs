// Studio's real sequence in the opening: it takes over from the stills without a flash, shows the scroll's
// drawing both ways and in jumps, and holds the stills' own picture under the texts and the planets.
import { comVideo, estado, semRede, subirAte } from './_novo.mjs';
import { desenho } from '../../novo/js/momento.js';
import { MEDIA } from '../../vendor/studio/guache/media/index.js';

/** Waits for the sequence, alone in front, on the drawing of this progress. */
const noDesenho = (page, size, p) => page.waitForFunction((n) => document.documentElement.classList.contains('com-sequencia')
    && Number(document.querySelector('[data-sequencia] canvas')?.dataset.drawing) === n, desenho(MEDIA[size].stops, p)).catch(async (e) => {
  throw new Error(`at ${p} the sequence never got to its drawing (${await page.evaluate(() => `${document.documentElement.className} ${document.querySelector('[data-sequencia]').outerHTML}`)}): ${e.message.split('\n')[0]}`);
});

/** How far the drawing is from each approved still, 0 to 255, in blocks of 1/40 of the frame (the paint's grain averages out). */
const diferencas = (page) => page.evaluate(async () => {
  const N = 40;
  const ler = (fonte) => {
    const L = N * 12;
    const c = Object.assign(document.createElement('canvas'), { width: L, height: L });
    const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(fonte, 0, 0, L, L);
    const d = x.getImageData(0, 0, L, L).data, soma = new Float64Array(N * N * 3);
    for (let i = 0; i < L * L; i++) for (let k = 0; k < 3; k++) soma[(((i / L / 12) | 0) * N + (((i % L) / 12) | 0)) * 3 + k] += d[i * 4 + k] / 144;
    return soma;
  };
  const b = ler(document.querySelector('[data-sequencia] canvas'));
  const longe = {};
  for (const q of document.querySelectorAll('[data-quadro]')) {
    const img = q.querySelector('img');
    img.loading = 'eager';
    await img.decode();
    longe[q.dataset.quadro] = ler(img).reduce((n, v, i) => n + Math.abs(v - b[i]), 0) / b.length;
  }
  return longe;
});

const RESTOS = [[0, 'montanha'], [.08, 'montanha'], [.44, 'subida'], [.5, 'subida'], [.56, 'subida'], [.92, 'espaco'], [1, 'espaco']];

export const flow = {
  name: 'the new portfolio: Studio\'s painted sequence, both ways',
  async run(api) {
    const { expect, step, shot, size, engine, url } = api;
    const { page, erros, fechar } = await comVideo(api);
    try {
      const fora = await semRede(page);
      // Every frame of the takeover: the drawing must be up whenever a still is fading or gone.
      await page.addInitScript(() => {
        window.__buracos = 0;
        const olhar = () => {
          if (/entrando|com-sequencia/.test(document.documentElement.className)) {
            const c = document.querySelector('[data-sequencia] canvas');
            if (!c || c.style.opacity !== '1' || getComputedStyle(c).visibility !== 'visible') window.__buracos++;
          }
          requestAnimationFrame(olhar);
        };
        requestAnimationFrame(olhar);
      });
      if (page === api.page) await api.go('/_novo/pt/'); else await page.goto(url('/_novo/pt/'));

      step('it takes over from the first still, after the page has loaded');
      await noDesenho(page, size, 0);
      const cedo = await page.evaluate(() => {
        const { loadEventStart } = performance.getEntriesByType('navigation')[0];
        const dela = performance.getEntriesByType('resource').filter((r) => r.name.includes('/guache/'));
        return dela.length ? dela.filter((r) => r.startTime < loadEventStart).map((r) => r.name) : ['nothing at all'];
      });
      expect(cedo.length === 0, `before load it asked for ${cedo}`);

      step('it follows the scroll down and up');
      for (const p of [.2, .5, .85, 1, .7, .3]) { await subirAte(page, p); await noDesenho(page, size, p); }

      step('it follows jumps');
      const pular = (p) => page.evaluate((p) => scrollTo({ top: p * (document.querySelector('[data-abertura]').offsetHeight - innerHeight), behavior: 'instant' }), p);
      for (const p of [1, .3, .75, 0]) { await pular(p); await noDesenho(page, size, p); }
      expect(await page.evaluate(() => window.__buracos === 0), 'the stage was empty for a frame');

      step('the held moments: the still\'s own picture, with its text');
      for (const [p, quadro] of RESTOS) {
        await pular(p);
        await noDesenho(page, size, p);
        const e = await estado(page);
        // the scroll lands on whole pixels, so at the very edge of a moment its text is a hair from full
        expect(e.ativo === quadro && Math.max(...e.textos) > .98 && e.textos.filter((t) => t > .02).length === 1, `at ${p}: ${JSON.stringify(e)}`);
        const d = await diferencas(page);
        const outros = Object.entries(d).filter(([q]) => q !== quadro).map(([, v]) => v);
        expect(d[quadro] < 12 && d[quadro] < Math.min(...outros) / 3, `at ${p} the drawing isn't the still the texts were placed on: ${JSON.stringify(d)}`);
        if (['0', '0.5', '1'].includes(String(p))) {
          if (page === api.page) await shot(`guache-${quadro}`);
          else await page.screenshot({ path: `.qa/screens/novo-guache-chrome-${size}-${quadro}.png` });
        }
      }

      step('a planet opens, and closing it leaves the sequence where it was');
      await page.locator('.m-jarvis').click();
      await page.getByRole('dialog', { name: 'Jarvis' }).getByRole('button', { name: 'Voltar' }).click();
      await noDesenho(page, size, 1);

      step('the window changes shape: the other film, at the same place');
      const outro = size === 'phone' ? 'desktop' : 'phone';
      await page.setViewportSize(outro === 'phone' ? { width: 390, height: 844 } : { width: 1440, height: 900 });
      await page.waitForFunction((o) => document.querySelector('[data-sequencia] canvas')?.width === (o === 'phone' ? 860 : 1920), outro);
      await pular(1);
      await noDesenho(page, outro, 1);
      expect(await page.locator('[data-sequencia] canvas').count() === 1, 'the first film was not taken down');

      step('in English it plays the same');
      await page.setViewportSize(size === 'phone' ? { width: 390, height: 844 } : { width: 1440, height: 900 });
      if (page === api.page) await api.go('/_novo/en/'); else await page.goto(url('/_novo/en/'));
      await noDesenho(page, size, 0);
      await pular(1);
      await noDesenho(page, size, 1);
      expect(fora.length === 0, `the page asked other servers for ${fora}`);
      expect(erros.length === 0, `Chrome reported ${erros.join(', ')}`);
    } finally { await fechar(); }
  },
  // The film for people: up, a pause at each held moment, and back down.
  async demo({ page, go, caption, size }) {
    await semRede(page);
    await go('/_novo/pt/');
    await noDesenho(page, size, 0);
    const rolar = (de, ate, ms) => page.evaluate(([de, ate, ms]) => new Promise((fim) => {
      const curso = document.querySelector('[data-abertura]').offsetHeight - innerHeight, t0 = performance.now();
      const passo = () => {
        const x = Math.min(1, (performance.now() - t0) / ms);
        scrollTo({ top: curso * (de + (ate - de) * x), behavior: 'instant' });
        if (x < 1) requestAnimationFrame(passo); else fim();
      };
      passo();
    }), [de, ate, ms]);
    await caption('The first painting, as before');
    await page.waitForTimeout(1500);
    await caption('Scroll, and he lifts the drone');
    await rolar(0, .3, 5000);
    await caption('Up through the clouds, into dusk');
    await rolar(.3, .5, 4000);
    await page.waitForTimeout(1200);
    await caption('On to space, planet by planet');
    await rolar(.5, 1, 7000);
    await page.waitForTimeout(1500);
    await caption('Scroll back, and it all rewinds');
    await rolar(1, 0, 7000);
    await page.waitForTimeout(1000);
  },
};
