// The contact form: checks it, loads Cloudflare's anti-bot check only when someone starts using
// it, sends to the Gateway and says what happened. While contact-config.js has no Gateway address,
// nothing is sent and the form says so.
import { GATEWAY_URL, FORM_KEY, TURNSTILE_SITE_KEY } from './contact-config.js';
import { contatoValido, endereco, leitura, pedido } from './gateway.js';

const TEXTOS = {
  pt: {
    nome: 'Escreva seu nome.', contato: 'Escreva um e-mail ou um telefone com DDD.', mensagem: 'Escreva a mensagem.',
    campos: 'Falta pouco: veja os campos marcados.',
    desligado: 'O envio ainda não está ligado: sua mensagem não saiu daqui.',
    enviando: 'Enviando…', enviado: 'Recebi! Eu leio tudo e respondo por onde você deixou.',
    esperando: 'Só um instante: a verificação anti-robô está terminando. Tente de novo em alguns segundos.',
    semRobo: 'A verificação anti-robô não carregou. Recarregue a página e tente de novo.',
    robo: 'A verificação anti-robô não passou e já recomeçou. Tente de novo.',
    muitos: 'Muitos envios em pouco tempo. Espere um pouco e tente de novo.',
    muitosMin: (n) => `Muitos envios em pouco tempo. Seu texto continua aqui: tente de novo em ${n} min.`,
    fora: 'O envio não está respondendo agora. Seu texto continua aqui: tente de novo em alguns minutos.',
    rede: 'Não consegui enviar. Seu texto continua aqui: confira a conexão e tente de novo.',
    erro: 'Não deu para enviar. Tente de novo em alguns minutos.',
  },
  en: {
    nome: 'Write your name.', contato: 'Write an e-mail, or a phone number with its area code.', mensagem: 'Write your message.',
    campos: 'Almost there: check the marked fields.',
    desligado: 'Sending isn’t switched on yet: your message hasn’t left this page.',
    enviando: 'Sending…', enviado: 'Got it! I read everything and I’ll reply to the contact you left.',
    esperando: 'One moment: the anti-bot check is finishing. Try again in a few seconds.',
    semRobo: 'The anti-bot check didn’t load. Reload the page and try again.',
    robo: 'The anti-bot check didn’t pass and has started over. Try again.',
    muitos: 'Too many messages in a short time. Wait a little and try again.',
    muitosMin: (n) => `Too many messages in a short time. Your text is still here. Try again in ${n} min.`,
    fora: 'Sending isn’t responding right now. Your text is still here: try again in a few minutes.',
    rede: 'Your message couldn’t get through. Your text is still here: check your connection and try again.',
    erro: 'It couldn’t be sent. Try again in a few minutes.',
  },
};

/** Cloudflare Turnstile. Its token works once: zerar() asks for another. */
function verificacao(el, idioma) {
  let id = null, token = '', falhou = false, carga = null;
  const carregar = () => (carga ||= new Promise((ok, erro) => {
    window.guacheVerifica = ok;
    const s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=guacheVerifica';
    s.onerror = erro;
    document.head.append(s);
  }).then(() => {
    id = window.turnstile.render(el, {
      sitekey: TURNSTILE_SITE_KEY, action: 'contato', language: idioma === 'pt' ? 'pt-br' : 'en', size: 'flexible', theme: 'light',
      callback: (t) => { token = t || ''; falhou = false; },
      'expired-callback': () => { token = ''; },
      'error-callback': () => { token = ''; falhou = true; return true; },
    });
  }).catch(() => { falhou = true; }));
  return { carregar, token: () => token, falhou: () => falhou, zerar() { token = ''; if (id !== null) window.turnstile.reset(id); } };
}

export function ligarContato(form) {
  const idioma = document.documentElement.lang.startsWith('pt') ? 'pt' : 'en';
  const T = TEXTOS[idioma];
  const botao = form.querySelector('[type=submit]');
  const aviso = form.querySelector('[role=status]');
  const url = endereco(GATEWAY_URL, FORM_KEY);
  const robo = url ? verificacao(form.querySelector('[data-verifica]'), idioma) : null;
  const campo = (n) => form.elements.namedItem(n);
  const NOMES = ['nome', 'contato', 'mensagem'];
  let ocupado = false;

  const dizer = (texto, ruim = false) => { aviso.textContent = texto; aviso.classList.toggle('ruim', ruim); };
  const marcar = (n, errado) => {
    form.querySelector(`#e-${n}`).textContent = errado ? T[n] : '';
    if (errado) campo(n).setAttribute('aria-invalid', 'true'); else campo(n).removeAttribute('aria-invalid');
  };
  const recusar = (errados) => {
    for (const n of NOMES) marcar(n, errados.includes(n));
    dizer(T.campos, true);
    if (errados.length) campo(errados[0]).focus();
  };
  for (const n of NOMES) campo(n).addEventListener('input', () => marcar(n, false));
  if (robo) {
    form.querySelector('[data-verifica]').hidden = false; // its room is there from the start: nothing jumps
    form.addEventListener('focusin', robo.carregar, { once: true });
  }

  async function enviar(valores) {
    ocupado = true;
    botao.disabled = true;
    dizer(T.enviando);
    let r;
    try {
      const res = await fetch(url, {
        method: 'POST', credentials: 'omit', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify(pedido(valores, robo.token())), signal: AbortSignal.timeout?.(20000),
      });
      r = leitura(res.status, await res.json().catch(() => null), res.headers.get('Retry-After'));
    } catch { r = { tipo: 'rede', campos: [], espera: 0 }; }
    robo.zerar();
    const soltar = () => { ocupado = false; botao.disabled = false; };
    if (r.espera) setTimeout(soltar, r.espera * 1000); else soltar();
    if (r.tipo === 'campos') return recusar(r.campos);
    if (r.tipo === 'enviado') form.reset();
    dizer(r.tipo === 'muitos' && r.espera > 60 ? T.muitosMin(Math.ceil(r.espera / 60)) : T[r.tipo], r.tipo !== 'enviado');
  }

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (ocupado) return;
    const v = Object.fromEntries(NOMES.map((n) => [n, campo(n).value.trim()]));
    const errados = NOMES.filter((n) => (n === 'contato' ? !contatoValido(v.contato) : !v[n]));
    if (errados.length) return recusar(errados);
    for (const n of NOMES) marcar(n, false);
    if (!url) return dizer(T.desligado, true);
    if (!robo.token()) { robo.carregar(); return dizer(robo.falhou() ? T.semRobo : T.esperando, robo.falhou()); }
    enviar(v);
  });
}
