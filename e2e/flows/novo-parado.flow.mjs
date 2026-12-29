// Less motion: the three paintings stack as still pages, Studio's sequence is never asked for.
import { pedidosDeGuache, semRede } from './_novo.mjs';

export const flow = {
  name: 'the new portfolio with reduced motion',
  context: { reducedMotion: 'reduce' },
  async run({ page, go, expect, shot, step }) {
    await semRede(page);
    const pedidos = pedidosDeGuache(page);
    await go('/_novo/pt/');
    step('three still pages, every text readable');
    expect(await page.evaluate(() => document.documentElement.className.includes('parado')), 'the page is not in its still version');
    const alturas = await page.locator('.quadro').evaluateAll((qs) => qs.map((q) => Math.round(q.getBoundingClientRect().top / innerHeight)));
    expect(alturas.join() === '0,1,2', `the stills sit at ${alturas}`);
    for (const t of ['No momento, eu brinco com software.', 'A gente está sempre aprendendo.', 'Cada planeta é um trabalho.']) {
      const h = page.getByRole('heading', { name: t });
      await h.scrollIntoViewIfNeeded();
      expect(await h.evaluate((e) => getComputedStyle(e.parentElement).opacity === '1'), `"${t}" is not readable`);
    }
    await page.locator('[data-quadro="espaco"]').scrollIntoViewIfNeeded();
    await page.evaluate(() => scrollTo(0, document.body.scrollHeight));
    await page.locator('[data-quadro="espaco"] img').evaluate((i) => i.decode());
    await shot('espaco-parado');
    step('planets, menu and contact work the same');
    await page.locator('.m-jarvis').click();
    await page.getByRole('dialog', { name: 'Jarvis' }).getByRole('button', { name: 'Voltar' }).click();
    await page.getByRole('button', { name: 'Enviar mensagem' }).click();
    await page.getByLabel('Mensagem', { exact: true }).waitFor();
    expect(await page.evaluate(() => document.getAnimations().length === 0), 'something still moves');
    expect(pedidos.length === 0, `the still version asked for ${pedidos}`);
  },
};
