// The opening: the scroll through .abertura becomes a progress from 0 to 1, and the page paints
// that moment: with Studio's drawings (data-src on [data-sequencia], loaded after the page) behind the
// texts and the planets, and until they are up, or if they can't be, with the three stills, each
// painted over the last from the top. The sequence's interface: vendor/studio/guache/README.md.
import { desenho, faixa, momento, REPOUSO } from './momento.js';

const raiz = document.documentElement;
const DISSOLVE = 300; // ms: the stills fading over the sequence (site.css, .entrando)
const LONGE = 12; // drawings behind the scroll that still pass for the same moment
const PACIENCIA = 1500; // ms behind before the stills come back: a jump lands well within it (WebKit once took 1.1 s, on a busy machine)
// Safari plays the sequence as a video. When that stalls, guache 0.1.0 moves to WebCodecs, where it can decode
// without end, and WebKit never gives the memory back meanwhile (gigabytes in seconds): the stills stay instead.
const SAFARI = /^Apple/.test(navigator.vendor);

export function ligarAbertura() {
  const abertura = document.querySelector('[data-abertura]');
  const quadros = [...abertura.querySelectorAll('[data-quadro]')];
  const host = abertura.querySelector('[data-sequencia]');
  const calmo = matchMedia('(prefers-reduced-motion: reduce)');
  const emPe = matchMedia('(max-aspect-ratio: 13/20)');
  const vivo = () => raiz.classList.contains('vivo');
  const curso = () => Math.max(1, abertura.offsetHeight - innerHeight);
  const progresso = () => faixa(scrollY, 0, curso());
  let sequencia = null;
  let montagem = 0;
  let pedido = false;
  let desenhoEm = null; // progress → drawing, from the sequence's own table
  let espera = 0; // the timer of a dissolve, or of a late drawing

  function pintar() {
    pedido = false;
    const p = progresso();
    raiz.classList.toggle('no-espaco', p > .9);
    if (!vivo()) {
      for (const q of quadros) {
        const { top, bottom } = q.getBoundingClientRect();
        q.classList.toggle('visto', bottom > 0 && top < innerHeight);
      }
      return;
    }
    const { quadros: estado, ativo } = momento(p);
    quadros.forEach((q, i) => {
      const { r, s, t } = estado[i];
      q.style.setProperty('--r', r.toFixed(4));
      q.style.setProperty('--s', s.toFixed(4));
      q.style.setProperty('--t', t.toFixed(3));
      q.classList.toggle('visto', r > 0 && s < 1);
      q.classList.toggle('ativo', i === ativo);
      q.classList.toggle('mudo', t < .5);
    });
    sequencia?.update({ progress: p });
    acompanhar();
  }
  const pedir = () => { if (!pedido) { pedido = true; requestAnimationFrame(pintar); } };

  function irPara(p, suave = true) {
    scrollTo({ top: p * curso(), behavior: suave && !calmo.matches ? 'smooth' : 'instant' });
    pedir();
  }

  /* Studio's sequence. The stills stay in front until its first drawing is up, and come back if it
     fails or if the part the scroll asks for is still on its way: it would show the nearest drawing
     it has, the mountain under the planets' names. */
  function atrasada() {
    const mostra = Number(host.firstElementChild?.dataset.drawing);
    return Math.abs(mostra - desenhoEm?.(progresso())) > LONGE; // false when either isn't known
  }
  function trocar(classe, ms, depois) {
    raiz.classList.remove('entrando', 'com-sequencia');
    if (classe) raiz.classList.add(classe);
    clearTimeout(espera);
    espera = ms ? setTimeout(() => { espera = 0; depois(); }, ms) : 0;
  }
  const entrar = () => trocar('entrando', DISSOLVE, () => trocar('com-sequencia'));
  let pronta = false;
  let desistir = null; // takes the mounted sequence down, for the stills
  function acompanhar() {
    if (!pronta) return;
    const dentro = raiz.classList.contains('com-sequencia');
    if (!atrasada()) {
      if (dentro) { clearTimeout(espera); espera = 0; }
      else if (!raiz.classList.contains('entrando')) entrar();
    } else if (!dentro) trocar();
    else if (!espera) espera = setTimeout(() => { espera = 0; if (pronta && atrasada()) trocar(); }, PACIENCIA);
  }
  const olheiro = new MutationObserver(() => {
    if (SAFARI && host.firstElementChild?.dataset.road === 'webcodecs') desistir?.('Safari left its video for WebCodecs');
    else acompanhar();
  });

  function desmontar() {
    montagem++;
    pronta = false;
    desistir = null;
    trocar();
    olheiro.disconnect();
    sequencia?.destroy();
    sequencia = null;
    host.replaceChildren();
  }
  async function montar() {
    desmontar();
    if (!host.dataset.src || !vivo()) return;
    const minha = montagem;
    const falhou = (motivo) => { if (minha === montagem) { desmontar(); host.dataset.falha = String(motivo?.message || motivo); } };
    try {
      const modulo = new URL(host.dataset.src, location.href);
      const [{ mount }, { MEDIA }] = await Promise.all([import(modulo.href), import(new URL('media/index.js', modulo).href)]);
      if (minha !== montagem) return;
      const size = emPe.matches ? 'phone' : 'desktop';
      desenhoEm = (p) => desenho(MEDIA[size].stops, p);
      desistir = falhou;
      olheiro.observe(host, { subtree: true, attributeFilter: ['data-drawing', 'data-road'] });
      sequencia = mount(host, {
        size,
        progress: progresso(),
        onReady: () => { if (minha === montagem) { pronta = true; entrar(); } },
        onError: falhou,
      });
    } catch (e) { falhou(e); }
  }

  // Tabbing to something in a still that isn't up brings the page to it.
  quadros.forEach((q, i) => q.addEventListener('focusin', () => {
    if (!vivo() || q.classList.contains('ativo')) return;
    irPara(REPOUSO[i], false);
    // Safari scrolls the focused link into view on its own, just after this event: ours goes last
    requestAnimationFrame(() => irPara(REPOUSO[i], false));
  }));
  calmo.addEventListener('change', () => {
    const p = progresso();
    const parado = calmo.matches || 'leve' in raiz.dataset;
    raiz.classList.toggle('vivo', !parado);
    raiz.classList.toggle('parado', parado);
    irPara(p, false);
    montar();
  });
  emPe.addEventListener('change', montar);
  addEventListener('scroll', pedir, { passive: true });
  addEventListener('resize', pedir);
  pintar();
  if (document.readyState === 'complete') montar();
  else addEventListener('load', montar, { once: true });
  return { progresso, irPara };
}
