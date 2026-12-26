// Guache: the menu, the worlds and the climb between frames. Without this file the page is still
// four complete stills. Nothing here sends anything.
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)');

/* ---- the menu: written once in the last frame, copied into the dialog ---- */
const still = $('[data-menu]');
const screen = $('#menu');
const live = still.cloneNode(true);
for (const el of [live, ...$$('*', live)]) {
  for (const a of ['id', 'aria-controls', 'aria-labelledby']) if (el.hasAttribute(a)) el.setAttribute(a, 'tela-' + el.getAttribute(a));
}
screen.append(live);

function wire(menu, close) {
  const tabs = $$('[role=tab]:not([aria-disabled])', menu);
  const sheet = (tab) => $('#' + tab.getAttribute('aria-controls'));
  const select = (tab, focus) => {
    if (tab.getAttribute('aria-selected') !== 'true') for (const t of tabs) {
      const on = t === tab;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      sheet(t).hidden = !on;
    }
    menu.classList.toggle('em-contato', tab.id.endsWith('contato'));
    if (focus) tab.focus();
  };
  const enter = (tab) => $('button, input', sheet(tab))?.focus();
  let wait;
  for (const tab of tabs) {
    tab.addEventListener('click', () => select(tab));
    // a short pause, so crossing an option on the way to the sheet doesn't change it
    tab.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') wait = setTimeout(select, 110, tab); });
    tab.addEventListener('pointerleave', () => clearTimeout(wait));
    tab.addEventListener('keydown', (e) => {
      const i = tabs.indexOf(tab), n = tabs.length;
      const to = { ArrowDown: (i + 1) % n, ArrowUp: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
      if (to !== undefined) { e.preventDefault(); select(tabs[to], true); }
      if (e.key === 'Enter' || e.key === 'ArrowRight') { e.preventDefault(); select(tab); enter(tab); }
    });
  }
  $('[data-recado]', menu).addEventListener('click', () => { const t = tabs.at(-1); select(t); enter(t); });
  $('[data-fechar]', menu).addEventListener('click', close);
  $('[data-demo]', menu).addEventListener('submit', (e) => {
    e.preventDefault();
    $('.aviso', e.target).textContent = 'Só uma demonstração: nada foi enviado.';
  });
  return { open: () => select(tabs[0], true) };
}
wire(still, () => $('[data-shot=espaco]').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }));
const menu = wire(live, () => screen.close());
for (const b of $$('[data-menu-open]')) b.addEventListener('click', () => {
  // only the frames in view are blurred: a phone shouldn't blur four pictures
  for (const el of $$('.quadro')) el.classList.toggle('borrado', Math.abs(el.getBoundingClientRect().top) < innerHeight - 1);
  screen.showModal();
  menu.open();
});
screen.addEventListener('close', () => {
  for (const el of $$('.quadro')) el.classList.toggle('borrado', false);
});

/* ---- the worlds ---- */
const LINES = {
  jarvis: ['Jarvis', 'Uma empresa de engenharia feita de agentes de IA, rodando num Mac mini.'],
  alvaras: ['Alvarás', 'Uma extensão de navegador para acompanhar o vencimento dos alvarás de obra.'],
  lab: ['Lab', 'Textos curtos sobre engenharia, um assunto cada.'],
};
const card = $('#ficha');
for (const b of $$('[data-mundo]')) b.addEventListener('click', () => {
  [$('h2', card).textContent, $('.linha', card).textContent] = LINES[b.dataset.mundo];
  $('.aviso', card).textContent = '';
  card.showModal();
  // beside the world on a wide screen, on the free half of a phone
  const r = b.getBoundingClientRect(), w = card.offsetWidth, h = card.offsetHeight;
  const phone = innerWidth < 700, y = r.top + r.height / 2;
  const x = phone ? (innerWidth - w) / 2 : r.right + w + 24 < innerWidth ? r.right - 10 : r.left - w + 10;
  const top = phone ? (y > innerHeight / 2 ? 24 : innerHeight - h - 24) : y - h / 2;
  card.style.left = Math.max(16, x) + 'px';
  card.style.top = Math.min(Math.max(16, top), innerHeight - h - 16) + 'px';
});
$('[data-fechar]', card).addEventListener('click', () => card.close());
card.addEventListener('click', (e) => { if (e.target === card) card.close(); });
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-ver]');
  if (b) $('.aviso', b.closest('.papel:not(.enviar)')).textContent = 'Nesta prévia os trabalhos ainda não abrem.';
});

/* ---- the climb: each picture stays put while the next one is painted over it from the top ---- */
const frames = $$('.quadro').map((el) => ({ el, scene: $('.cena', el), box: $('.capa', el) }));
const opener = $('.abrir');
const EDGE = `url("data:image/svg+xml,${encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 2200" preserveAspectRatio="none"><path d="M0 0H1000V1052Q981 1071 948 1060T905 1057Q896 1074 880 1063T860 1060Q846 1068 822 1056T790 1053Q781 1058 765 1046T745 1043Q719 1061 674 1053T615 1050Q606 1066 590 1059T570 1056Q556 1077 532 1066T500 1063Q486 1064 462 1060T430 1057Q404 1041 358 1038T300 1035Q291 1046 275 1041T255 1038Q241 1070 216 1064T185 1061Q171 1062 146 1052T115 1049Q101 1052 76 1040T45 1037Q31 1080 6 1068T0 1065Z"/></svg>')}")`;
let queued = false;
function climb() {
  queued = false;
  const h = innerHeight;
  let last = 0;
  for (const { el, scene, box } of frames) {
    const top = el.getBoundingClientRect().top;
    const t = top / h;                       // 1: just below, 0: at rest, -1: gone
    if (t < .5) last = el;
    const moving = !calm.matches && Math.abs(t) > .002 && Math.abs(t) < 1;
    scene.classList.toggle('movendo', moving);
    el.style.setProperty('--p', moving ? 1 - Math.abs(t) : 1);
    scene.style.transform = moving ? `translateY(${-top}px)` : '';
    scene.style.pointerEvents = moving ? 'none' : '';
    box.style.cssText = moving ? `transform:translateY(${t < 0 ? -t * 9 : -t * 7}%) scale(${1 + Math.abs(t) * .2})` : '';
    const mask = moving && t > 0;
    scene.style.maskImage = mask ? EDGE : '';
    scene.style.maskSize = mask ? '100% 220%' : '';
    scene.style.maskPosition = mask ? `0 ${t * 100}%` : '';
  }
  opener.classList.toggle('some', last?.classList.contains('aberto'));
}
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(climb); } };
addEventListener('scroll', ask, { passive: true });
addEventListener('resize', ask);
addEventListener('load', ask); // the first measure can come before the styles do (WebKit)
calm.addEventListener('change', ask);
climb();
