// The contact form's talk with the Gateway, by its contract. Pure: the QA's `novo` step tests it in Node.
//   POST <gateway>/v1/submit/<form key>  { turnstile_token, locale, fields: { name, email | phone, message } }
//   201 { ok } · 422 { error: 'invalid_fields', fields: { <field>: { code, message } } } ('_' or an unknown name too)
//   400 turnstile_missing · 403 turnstile_failed · 429 with Retry-After, 1 to 600 s (5 sends per 10 min, 422s count) · 5xx
//   A refused key (401), a refused origin (403) and a crash (500) come without CORS: here they are a failed fetch.
// The page answers in its own language, so the Gateway's own (Portuguese) messages aren't shown.
export const LIMITES = { name: 120, email: 254, phone: 32, message: 4000 };
export const ESPERA_MAXIMA = 600;
const CAMPO = { name: 'nome', email: 'contato', phone: 'contato', message: 'mensagem' };

export function endereco(gateway, chave) {
  const base = String(gateway || '').trim().replace(/\/+$/, '');
  return base && `${base}/v1/submit/${chave}`;
}

/** An e-mail, or a phone with 8 to 15 digits (visitors write from any country). */
export function contatoValido(v) {
  v = String(v || '').trim();
  if (v.includes('@')) return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
  const digitos = v.replace(/\D/g, '').length;
  return /^\+?[\d\s().-]+$/.test(v) && digitos >= 8 && digitos <= 15;
}

export function pedido({ nome, contato, mensagem }, token) {
  const limpo = (v, n) => String(v || '').trim().slice(0, n);
  const c = String(contato || '').trim().replace(/\s+/g, ' ');
  return {
    turnstile_token: token,
    locale: 'pt-BR', // it only sets the language of its own messages
    fields: {
      name: limpo(nome, LIMITES.name),
      ...(c.includes('@') ? { email: limpo(c, LIMITES.email) } : { phone: limpo(c, LIMITES.phone) }),
      message: limpo(mensagem, LIMITES.message),
    },
  };
}

/** The answer → { tipo: 'enviado' | 'campos' | 'robo' | 'muitos' | 'fora' | 'erro', campos, espera }. */
export function leitura(status, corpo, retryAfter = null) {
  const c = corpo && typeof corpo === 'object' ? corpo : {};
  const r = (tipo, campos = [], espera = 0) => ({ tipo, campos, espera });
  if (status >= 200 && status < 300 && c.ok !== false) return r('enviado');
  if (c.error === 'turnstile_failed' || c.error === 'turnstile_missing') return r('robo');
  if (c.error === 'invalid_fields' || status === 422) {
    const campos = [...new Set(Object.keys(c.fields || {}).map((n) => CAMPO[n]).filter(Boolean))];
    return campos.length ? r('campos', campos) : r('erro'); // nothing the visitor could correct
  }
  if (status === 429) {
    const s = /^\s*\d+\s*$/.test(retryAfter ?? '') ? Number(retryAfter) : (Date.parse(retryAfter) - Date.now()) / 1000;
    return r('muitos', [], Number.isFinite(s) ? Math.min(ESPERA_MAXIMA, Math.max(0, Math.ceil(s))) : 0);
  }
  return r(status >= 500 ? 'fora' : 'erro');
}
