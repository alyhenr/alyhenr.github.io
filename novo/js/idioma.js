// The language screen: two links, one of them already chosen (the last visit's language, or the
// browser's). Arrows or the mouse move the brush stroke; Enter, a click or a tap goes in.
const opcoes = [...document.querySelectorAll('.opcao')];
const [pt, en] = opcoes;

const escolher = (a) => { for (const o of opcoes) o.classList.toggle('escolhida', o === a); };
for (const [i, a] of opcoes.entries()) {
  a.addEventListener('focus', () => escolher(a));
  // moved, not just resting there when the page came up
  a.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' && document.activeElement !== a) a.focus(); });
  a.addEventListener('pointerdown', () => escolher(a));
  a.addEventListener('keydown', (e) => {
    const passo = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    if (passo) { e.preventDefault(); opcoes[(i + passo + opcoes.length) % opcoes.length].focus(); }
  });
  // an old link to a part of the page (/#contato) keeps its part
  a.href += location.hash;
}

let antes = null;
try { antes = localStorage.getItem('idioma'); } catch { /* storage can be off */ }
const portugues = antes ? antes === 'pt' : /^pt\b/i.test(navigator.language || '');
const primeira = portugues ? pt : en;
escolher(primeira);
primeira.focus({ preventScroll: true });

// While the choice is being made, the first painting comes in.
if (!navigator.connection?.saveData) addEventListener('load', () => {
  const tela = matchMedia('(max-aspect-ratio: 13/20)').matches ? 'phone' : 'desktop';
  new Image().src = new URL(`../img/${tela}-montanha.webp`, import.meta.url).href;
});
