// The opening: the scroll through .abertura becomes a progress from 0 to 1, and the page paints
// that moment. Today with the three stills, each painted over the last from the top; when Studio's
// sequence is there (data-src on [data-sequencia]), with its drawings, behind the same texts and
// planets. Its interface: design/scenes/02-guache.md.
import { faixa, momento, REPOUSO } from './momento.js';

const raiz = document.documentElement;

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
    });
    sequencia?.update({ progress: p });
  }
  const pedir = () => { if (!pedido) { pedido = true; requestAnimationFrame(pintar); } };

  function irPara(p, suave = true) {
    scrollTo({ top: p * curso(), behavior: suave && !calmo.matches ? 'smooth' : 'instant' });
    pedir();
  }

  /* Studio's sequence. The stills stay in front until its first drawing is up, and come back if it fails. */
  function desmontar() {
    montagem++;
    raiz.classList.remove('com-sequencia');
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
      const { mount } = await import(new URL(host.dataset.src, location.href).href);
      if (minha !== montagem) return;
      sequencia = mount(host, {
        size: emPe.matches ? 'phone' : 'desktop',
        progress: progresso(),
        onReady: () => { if (minha === montagem) raiz.classList.add('com-sequencia'); },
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
    raiz.classList.toggle('vivo', !calmo.matches);
    raiz.classList.toggle('parado', calmo.matches);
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
