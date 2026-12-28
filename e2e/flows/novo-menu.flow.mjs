// The new portfolio's menu with the keyboard alone, and the other language from inside it.
import { estado, semRede, subirAte } from './_novo.mjs';

export const flow = {
  name: 'the new portfolio: the menu by keyboard, and the change of language',
  async run({ page, go, expect, shot, step }) {
    await semRede(page);
    await go('/_novo/');
    step('the language with the keyboard');
    await page.getByRole('link', { name: 'Português' }).focus();
    await page.keyboard.press('Enter');
    await page.waitForURL('**/pt/');
    await page.waitForFunction(() => document.querySelector('.quadro.ativo'));
    await page.waitForTimeout(1300);

    step('the menu: arrows choose, Enter goes in, Esc closes');
    await page.getByRole('button', { name: 'Menu' }).focus();
    await page.keyboard.press('Enter');
    const menu = page.getByRole('dialog', { name: 'Menu' });
    await menu.waitFor();
    const abas = { Trabalhos: 'trabalhos', Sobre: 'sobre', Contato: 'contato', Idioma: 'idioma' };
    for (const [nome, id] of Object.entries(abas)) {
      expect(await menu.getByRole('tab', { name: nome }).evaluate((e) => e === document.activeElement && e.getAttribute('aria-selected') === 'true'), `${nome} is not the chosen option`);
      expect(await menu.locator(`#${id}`).isVisible(), `${nome}'s sheet is hidden`);
      expect((await menu.locator('[role=tabpanel]:visible').count()) === 1, 'more than one sheet shows');
      await page.waitForTimeout(700);
      await shot(`menu-${id}`);
      expect(await page.evaluate(() => { const t = document.querySelector('.tela'); return t.scrollWidth <= t.clientWidth; }), `${nome} is wider than the screen`);
      await page.keyboard.press('ArrowDown');
    }
    await page.keyboard.press('Enter'); // back on Trabalhos: into its sheet
    expect(await page.evaluate(() => document.activeElement.getAttribute('href') === '#obra-jarvis'), 'Enter did not go into the works');
    await page.keyboard.press('Enter');
    const ficha = page.getByRole('dialog', { name: 'Jarvis' });
    await ficha.waitFor();
    await page.keyboard.press('Escape');
    await ficha.waitFor({ state: 'hidden' });
    expect(await menu.isVisible(), 'Esc on a work closed the menu too');
    await page.keyboard.press('Escape');
    await menu.waitFor({ state: 'hidden' });

    step('scrolling right after closing the menu stays where it went');
    const altura = await page.evaluate(async () => {
      const fim = document.querySelector('[data-abertura]').offsetHeight - innerHeight;
      document.querySelector('.abrir').click();
      await new Promise((r) => setTimeout(r, 60));
      document.querySelector('#menu').close();
      scrollTo({ top: fim, behavior: 'instant' });
      await new Promise((r) => setTimeout(r, 250));
      return scrollY / fim;
    });
    expect(altura > .99, `closing the menu threw the page back to ${altura}`);
    await subirAte(page, 0);

    step('tabbing to a planet brings space up');
    await page.locator('.m-lab').focus();
    await page.waitForFunction(() => document.querySelector('.quadro.ativo')?.dataset.quadro === 'espaco');

    step('the other language, at the same height');
    await subirAte(page, .5);
    await page.getByRole('button', { name: 'Menu' }).click();
    await menu.getByRole('tab', { name: 'Idioma' }).click();
    await menu.getByRole('link', { name: 'English' }).click();
    await page.waitForURL('**/en/');
    await page.getByRole('heading', { name: 'We’re always learning.' }).waitFor();
    await page.waitForFunction(() => document.querySelector('.quadro.ativo')?.dataset.quadro === 'subida');
    expect((await estado(page)).textos[1] === 1, 'the climb did not keep its place');
    await page.waitForTimeout(1300);
    await shot('english');
    await go('/_novo/');
    expect((await page.locator('.escolhida').innerText()).trim() === 'English', 'the last language is not the one already chosen');

    step('a link straight to a part');
    await go('/_novo/en/#contato');
    await page.getByLabel('E-mail or phone').waitFor();
  },
};
