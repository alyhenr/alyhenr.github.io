// The new portfolio, first screen to last: choose a language, climb to space and come back.
import { estado, quieto, semRede, subirAte } from './_novo.mjs';
import { eTurnstile } from './_rede.mjs';

export const flow = {
  name: 'the new portfolio: a language, the climb both ways, a planet',
  async run({ page, go, expect, shot, step, size }) {
    const fora = await semRede(page);
    step('the first screen is only the choice of language');
    await go('/_novo/');
    expect((await page.locator('a, button').count()) === 2, 'the language screen has more than the two languages');
    await page.keyboard.press('ArrowDown');
    await page.keyboard.press('ArrowUp');
    await page.waitForTimeout(600);
    await shot('idioma');
    await page.getByRole('link', { name: 'Português' }).click();
    await page.waitForURL('**/pt/');
    await page.getByRole('heading', { name: 'No momento, eu brinco com software.' }).waitFor();
    await page.waitForLoadState('load');
    await page.waitForTimeout(1300); // the painted passage from one page to the next
    await shot('montanha');

    step('the scroll climbs, and comes back the same way');
    for (const [p, quadro] of [[.5, 'subida'], [1, 'espaco'], [.5, 'subida'], [0, 'montanha']]) {
      await subirAte(page, p);
      const e = await estado(page);
      expect(e.ativo === quadro, `at ${p} the page shows ${e.ativo}, not ${quadro}`);
      expect(e.textos.filter((t) => t === 1).length === 1 && e.textos.filter((t) => t > 0).length === 1, `at ${p} the texts are ${e.textos}`);
      await page.waitForFunction((q) => { const i = document.querySelector(`[data-quadro="${q}"] img`); return i.complete && i.naturalWidth > 0; }, quadro);
      if (p) await shot(quadro);
    }
    await subirAte(page, .27);
    await shot('entre-dois-quadros');
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'the page scrolls sideways');

    step('a planet opens its work, and Back closes it');
    await subirAte(page, 1);
    await page.getByRole('link', { name: 'Alvarás' }).first().click();
    const ficha = page.getByRole('dialog', { name: 'Alvarás' });
    await ficha.getByRole('link', { name: 'Ver a extensão' }).waitFor();
    await page.waitForTimeout(500);
    await shot('planeta');
    await page.goBack();
    await ficha.waitFor({ state: 'hidden' });
    expect(new URL(page.url()).pathname === '/_novo/pt/', 'Back left the page');
    expect((await estado(page)).ativo === 'espaco', 'closing a work lost the place in space');

    step('at the end there is a way to write to him');
    expect(fora.length === 0, `before the form, the page asked other servers for ${fora.join(', ')}`);
    await page.getByRole('button', { name: 'Enviar mensagem' }).click();
    await page.getByRole('dialog', { name: 'Menu' }).getByLabel('Nome').waitFor();
    if (size === 'desktop') expect(await page.getByLabel('Nome').evaluate((e) => e === document.activeElement), 'the form does not have the focus');
    await quieto(page);
    expect(fora.every(eTurnstile), `the page asked other servers for ${fora.join(', ')}`);
  },
};
