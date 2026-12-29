// The new portfolio's form: checks, says when sending is off, and with the repo's own config sends
// and shows each answer in the page's language. The Gateway and Turnstile are answered for here:
// nothing leaves the machine.
import { FORM_KEY, GATEWAY_URL, TURNSTILE_SITE_KEY } from '../../js/contact-config.js';
import { DESLIGADO } from './_rede.mjs';

const TURNSTILE = `(() => { let n = 0, o; const dar = () => setTimeout(() => o.callback('tok-' + ++n), 20);
  window.turnstile = { render(el, opts) { o = opts; window.__sitekey = o.sitekey; el.textContent = 'anti-robô (teste)'; dar(); return 'w'; }, reset: dar };
  window.guacheVerifica(); })();`;
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type, accept', 'Access-Control-Expose-Headers': 'Retry-After' };

export const flow = {
  name: 'the new portfolio: the contact form',
  allow: [/Failed to load resource/],
  async run({ page, go, expect, shot, step }) {
    const fora = [], posts = [], enderecos = new Set();
    let resposta;
    await page.route((u) => u.protocol !== 'blob:' && !['127.0.0.1', 'localhost'].includes(u.hostname), (r) => { fora.push(r.request().url()); return r.abort(); });

    step('while sending is off: it checks the fields and says nothing was sent');
    await page.route('**/js/contact-config.js', (r) => r.fulfill({ contentType: 'text/javascript', body: DESLIGADO }));
    await go('/_novo/pt/#contato');
    const form = page.locator('[data-contato]');
    const aviso = form.locator('[role=status]');
    await form.getByRole('button', { name: 'Enviar' }).click();
    await form.getByText('Escreva seu nome.').waitFor();
    expect(await form.getByLabel('Nome').evaluate((e) => e === document.activeElement), 'the first wrong field is not focused');
    await page.waitForTimeout(600);
    await shot('campos');
    const encher = async (nomes) => {
      await form.getByLabel(nomes[0], { exact: true }).fill('Marina Duarte');
      await form.getByLabel(nomes[1]).fill('marina@exemplo.com.br');
      await form.getByLabel(nomes[2], { exact: true }).fill('Adorei o drone.');
    };
    await encher(['Nome', 'E-mail ou telefone', 'Mensagem']);
    await form.getByRole('button', { name: 'Enviar' }).click();
    await aviso.getByText('sua mensagem não saiu daqui').waitFor();
    expect(fora.length === 0, `the form called ${fora}`);

    step('with the config the site is published with (the Gateway mocked), in English');
    await page.unroute('**/js/contact-config.js');
    await page.route('https://challenges.cloudflare.com/**', (r) => r.fulfill({ contentType: 'text/javascript', body: TURNSTILE }));
    await page.route(`${GATEWAY_URL}/**`, (r) => {
      if (r.request().method() === 'OPTIONS') return r.fulfill({ status: 204, headers: CORS });
      enderecos.add(r.request().url());
      posts.push(r.request().postDataJSON());
      return resposta === 'rede' ? r.abort('failed') : r.fulfill({ status: resposta.status, headers: { ...CORS, ...resposta.headers }, contentType: 'application/json', body: JSON.stringify(resposta.body) });
    });
    await go('/_novo/');
    await go('/_novo/en/#contato');
    await encher(['Name', 'E-mail or phone', 'Message']);
    await form.getByText('anti-robô (teste)').waitFor();
    expect((await page.evaluate(() => window.__sitekey)) === TURNSTILE_SITE_KEY, 'the anti-bot check did not get the config\'s key');
    const mandar = async (r, texto) => {
      resposta = r;
      await page.waitForTimeout(80);
      await form.getByRole('button', { name: 'Send' }).click();
      await aviso.getByText(texto).waitFor();
    };
    await mandar({ status: 422, body: { ok: false, error: 'invalid_fields', fields: { email: { code: 'invalid_email', message: 'Inválido.' } } } }, 'check the marked fields');
    expect((await form.getByLabel('E-mail or phone').getAttribute('aria-invalid')) === 'true', 'the refused field is not marked');
    await mandar({ status: 403, body: { ok: false, error: 'turnstile_failed' } }, 'has started over');
    await mandar('rede', 'couldn’t get through');
    await mandar({ status: 503, body: { ok: false } }, 'isn’t responding');
    expect((await form.getByLabel('Message', { exact: true }).inputValue()) === 'Adorei o drone.', 'a failure lost the text');
    await mandar({ status: 429, headers: { 'Retry-After': '1' }, body: { ok: false } }, 'Too many messages');
    expect(await form.getByRole('button', { name: 'Send' }).isDisabled(), 'the button does not wait out Retry-After');
    await page.waitForFunction(() => !document.querySelector('[data-contato] [type=submit]').disabled);
    await mandar({ status: 201, body: { ok: true, id: 'm' } }, 'Got it!');
    await shot('enviado');
    expect((await form.getByLabel('Name', { exact: true }).inputValue()) === '', 'the form was not cleared');
    step('a long wait says how long, and holds the button');
    await encher(['Name', 'E-mail or phone', 'Message']);
    await mandar({ status: 429, headers: { 'Retry-After': '540' }, body: { ok: false, error: 'rate_limited' } }, 'Try again in 9 min');
    await page.waitForTimeout(300);
    expect(await form.getByRole('button', { name: 'Send' }).isDisabled(), 'the button does not hold for a long Retry-After');

    await shot('espera');

    expect([...enderecos].join() === `${GATEWAY_URL}/v1/submit/${FORM_KEY}`, `posted to ${[...enderecos]}`);
    expect(new Set(posts.map((p) => p.turnstile_token)).size === posts.length, 'a token was used twice');
    expect(posts.at(-1).fields.email === 'marina@exemplo.com.br' && posts.at(-1).fields.message === 'Adorei o drone.', JSON.stringify(posts.at(-1)));
    expect(fora.length === 0, `the page called ${fora}`);
  },
};
