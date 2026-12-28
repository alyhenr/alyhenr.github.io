// Helpers for the new portfolio's flows (novo/, served under /_novo/ by the QA).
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
  await page.route((url) => !['127.0.0.1', 'localhost'].includes(url.hostname), (r) => { fora.push(r.request().url()); return r.abort(); });
  return fora;
}
