// The menu and the works: native dialogs over the painting. Each one open is a step in the
// browser's history, so a phone's Back closes it instead of leaving the site.
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

export function ligarTelas() {
  const dialogos = $$('dialog');
  const menu = $('#menu');
  const abas = $$('[role=tab]', menu);
  const folha = (aba) => document.getElementById(aba.getAttribute('aria-controls'));

  /* ---- open, close, Back ---- */
  // `abertas` is what is on screen, the oldest first; the history follows it. A step back happens a
  // moment after it is asked for, so only one runs at a time: otherwise a menu opened again in that
  // moment is stepped over, and the visitor thrown out of the page.
  let abertas = [];
  let andando = false;
  const pilha = () => history.state?.telas || [];
  function acertar() {
    if (andando) return;
    const passos = pilha();
    let iguais = 0;
    while (iguais < passos.length && passos[iguais] === abertas[iguais]) iguais++;
    // The page never leaves its place behind a dialog. Without this, stepping back restores the old
    // scroll a moment later, under a visitor who has already moved on.
    if (passos.length || abertas.length) history.scrollRestoration = 'manual';
    if (iguais < passos.length) {
      andando = true;
      history.go(iguais - passos.length);
      return;
    }
    for (let n = iguais + 1; n <= abertas.length; n++) {
      history.pushState({ telas: abertas.slice(0, n) }, '');
      history.scrollRestoration = 'manual';
    }
  }
  function abrir(d) {
    if (d.open) return;
    d.showModal();
    abertas = [...abertas.filter((id) => id !== d.id), d.id];
    acertar();
  }
  for (const d of dialogos) {
    d.addEventListener('close', () => {
      if (d.open) return; // opened again before this arrived
      abertas = abertas.filter((id) => id !== d.id);
      acertar();
    });
    d.addEventListener('click', (e) => { if (e.target === d) d.close(); });
    for (const b of $$('[data-fechar]', d)) b.addEventListener('click', () => d.close());
  }
  addEventListener('popstate', () => {
    if (andando) { andando = false; acertar(); return; } // our own step: see what changed meanwhile
    abertas = pilha().filter((id) => document.getElementById(id));
    for (const d of [...dialogos].reverse()) if (d.open && !abertas.includes(d.id)) d.close();
    for (const id of abertas) { const d = document.getElementById(id); if (!d.open) d.showModal(); }
  });
  if (pilha().length) history.replaceState(null, '');
  // On the way out it goes back to normal, so a reload, or Back from an extension's page, keeps its
  // place. (Not in popstate: WebKit restores the scroll just after it.)
  addEventListener('pagehide', () => { history.scrollRestoration = 'auto'; });

  /* ---- the menu's options ---- */
  function escolher(aba, focar) {
    for (const a of abas) {
      const sim = a === aba;
      a.setAttribute('aria-selected', sim);
      a.classList.toggle('escolhida', sim);
      a.tabIndex = sim ? 0 : -1;
      folha(a).hidden = !sim;
    }
    $('.menu', menu).classList.toggle('em-contato', aba.id === 'o-contato');
    if (focar) aba.focus();
  }
  const entrar = (aba) => $('a, input, button', folha(aba))?.focus();
  let espera;
  abas.forEach((aba, i) => {
    aba.addEventListener('click', () => escolher(aba));
    // a short pause, so crossing an option on the way to the sheet doesn't change it
    aba.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') espera = setTimeout(escolher, 110, aba); });
    aba.addEventListener('pointerleave', () => clearTimeout(espera));
    aba.addEventListener('keydown', (e) => {
      const n = abas.length;
      const para = { ArrowDown: (i + 1) % n, ArrowUp: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
      if (para !== undefined) { e.preventDefault(); escolher(abas[para], true); }
      if (e.key === 'Enter' || e.key === 'ArrowRight') { e.preventDefault(); escolher(aba); entrar(aba); }
    });
  });
  escolher(abas[0]);

  function abrirMenu(nome) {
    const aba = abas.find((a) => a.id === `o-${nome}`);
    abrir(menu);
    escolher(aba || abas.find((a) => a.classList.contains('escolhida')), true);
    if (nome === 'contato') entrar(aba);
  }
  for (const b of $$('[data-abrir-menu]')) b.addEventListener('click', () => abrirMenu(b.dataset.abrirMenu));
  $('[data-recado]').addEventListener('click', () => { const aba = $('#o-contato'); escolher(aba); entrar(aba); });
  for (const a of $$('[data-obra]')) a.addEventListener('click', (e) => { e.preventDefault(); abrir($(a.getAttribute('href'))); });

  /* ---- a link to a part of the page: /pt/#contato, /pt/#obra-jarvis ---- */
  const parte = location.hash.slice(1);
  if (parte) {
    history.replaceState(null, '', location.pathname + location.search);
    if (abas.some((a) => a.id === `o-${parte}`)) abrirMenu(parte);
    else if (dialogos.some((d) => d.id === parte && d !== menu)) abrir(document.getElementById(parte));
  }
}
