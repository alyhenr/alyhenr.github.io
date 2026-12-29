// The QA's safety net: js/contact-config.js names the real Gateway, so no test page may reach the
// network. qa.mjs puts it on every context it opens, and `comVideo` on its own Chrome's.
// A flow that mocks an address does it with page.route, which answers before this.
const LOCAL = ['127.0.0.1', 'localhost'];

export const deFora = (url) => /^https?:$/.test(url.protocol) && !LOCAL.includes(url.hostname);

/**
 * Cuts every request off the local server (the browser logs it, and the flow fails on that line).
 * Turnstile's script gets an empty answer instead: the previous site's form asks for it by itself
 * when it comes near the screen, in flows that aren't about the form.
 */
export async function semSaida(context) {
  await context.route(deFora, (r) => (r.request().url().startsWith('https://challenges.cloudflare.com/turnstile/')
    ? r.fulfill({ contentType: 'text/javascript', body: '' })
    : r.abort()));
  return context;
}

/** js/contact-config.js with sending off: what the forms do without a Gateway address. */
export const DESLIGADO = "export const GATEWAY_URL = ''; export const FORM_KEY = 'pk_teste'; export const TURNSTILE_SITE_KEY = '1x00000000000000000000AA';";
