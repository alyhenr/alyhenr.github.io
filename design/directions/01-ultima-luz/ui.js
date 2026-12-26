const calm = matchMedia('(prefers-reduced-motion: reduce)');
const root = document.documentElement;
const frames = [...document.querySelectorAll('.quadro')];
const openButton = document.querySelector('[data-menu-open]');
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (t) => t * t * (3 - 2 * t);
const outExpo = (t) => (t >= 1 ? 1 : 1 - 2 ** (-10 * t));

/* ---------- the menu: one component, used by the still frame and by the dialog ---------- */
let menus = 0;
function setUpMenu(menu, { onClose, onProject }) {
  const id = `menu-${++menus}`;
  const tabs = [...menu.querySelectorAll('[role=tab]')];
  const live = tabs.filter((t) => !t.hasAttribute('aria-disabled'));
  const box = menu.querySelector('.painel');
  const drone = menu.querySelector('.guia');
  const beam = menu.querySelector('.facho polygon');
  const fade = menu.querySelector('.facho linearGradient');
  fade.id = `${id}-facho`;
  beam.style.fill = `url(#${fade.id})`;
  for (const tab of tabs) {
    tab.id = `${id}-${tab.dataset.op}`;
    const panel = menu.querySelector(`[data-painel=${tab.dataset.op}]`);
    if (!panel) continue;
    panel.id = `${tab.id}-painel`;
    tab.setAttribute('aria-controls', panel.id);
    panel.setAttribute('aria-labelledby', tab.id);
  }
  let current, at, raf;

  // The drone hovers beside the selected option and its lamp lights the panel.
  const place = (x, y) => {
    at = { x, y };
    const m = menu.getBoundingClientRect(), p = box.getBoundingClientRect(), half = drone.getBoundingClientRect().width / 2;
    const l = p.left - m.left, t = p.top - m.top;
    const beside = l > x;
    drone.style.transform = `translate(${x - half}px, ${y - half}px)`;
    // It ends under the panel, so only its long edges are soft. Under the list (phone) it keeps to the right, clear of the options.
    const far = beside ? [[l + 24, t], [l + 24, t + p.height]] : [[l + p.width * .54, t + 24], [l + p.width - 8, t + 24]];
    beam.setAttribute('points', [[x, y], ...far].map((c) => c.join()).join(' '));
    const end = beside ? [l, y] : [x, t];
    for (const [k, v] of Object.entries({ x1: x, y1: y, x2: end[0], y2: end[1] })) fade.setAttribute(k, v);
  };
  const target = () => {
    const m = menu.getBoundingClientRect(), list = tabs[0].parentElement.getBoundingClientRect(), t = current;
    const p = box.getBoundingClientRect(), half = drone.getBoundingClientRect().width / 2;
    const beside = p.left > list.left + 40;
    const x = beside ? (list.right + p.left) / 2 - m.left - half * .4 : list.right - m.left - half - 6;
    return { x, y: list.top - m.top + t.offsetTop + t.offsetHeight / 2 };
  };
  const settle = () => { cancelAnimationFrame(raf); const g = target(); place(g.x, g.y); };

  const select = (tab, { focus = false, jump = false } = {}) => {
    if (!live.includes(tab)) return;
    if (focus) tab.focus();
    if (tab === current && !jump) return;
    current = tab;
    for (const t of tabs) {
      t.setAttribute('aria-selected', t === tab);
      t.tabIndex = t === tab ? 0 : -1;
    }
    for (const p of menu.querySelectorAll('[data-painel]')) p.hidden = p.dataset.painel !== tab.dataset.op;
    box.scrollTop = 0;
    if (jump || calm.matches || !at) return settle();
    const from = at, to = target(), start = performance.now();
    cancelAnimationFrame(raf);
    const step = (now) => {
      const k = outExpo(clamp((now - start) / 520));
      place(from.x + (to.x - from.x) * k, from.y + (to.y - from.y) * k);
      if (k < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    wipe();
  };
  // The light spreads over the panel from the drone's side.
  const wipe = (delay = 0) => {
    if (calm.matches) return;
    const beside = getComputedStyle(menu).gridTemplateColumns.split(' ').length > 1;
    box.animate([{ clipPath: beside ? 'inset(0 100% 0 0 round 14px)' : 'inset(0 0 100% 0 round 14px)' }, { clipPath: 'inset(0 0 0 0 round 14px)' }],
      { duration: 520, delay, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards' });
  };

  const enter = () => menu.querySelector('[data-painel]:not([hidden])').querySelector('button, input')?.focus();
  menu.addEventListener('pointerover', (e) => {
    const tab = e.pointerType === 'mouse' && e.target.closest('[role=tab]');
    if (tab) select(tab);
  });
  menu.addEventListener('click', (e) => {
    const tab = e.target.closest('[role=tab]');
    if (tab) return e.detail === 0 && tab === current ? enter() : select(tab);
    if (e.target.closest('[data-fechar]')) return onClose();
    const project = e.target.closest('[data-planeta]');
    if (project) onProject(project.dataset.planeta);
  });
  menu.addEventListener('keydown', (e) => {
    if (!e.target.matches('[role=tab]')) return;
    const i = live.indexOf(current);
    const next = { ArrowDown: live[(i + 1) % live.length], ArrowUp: live.at(i - 1), Home: live[0], End: live.at(-1) }[e.key];
    if (next) { e.preventDefault(); select(next, { focus: true }); }
    if (e.key === 'ArrowRight') { e.preventDefault(); enter(); }
  });
  menu.querySelector('form').addEventListener('submit', (e) => {
    e.preventDefault();
    const answer = e.target.querySelector('.aviso');
    answer.textContent = 'Só uma demonstração: nada foi enviado.';
    answer.scrollIntoView({ block: 'nearest' });
  });
  addEventListener('resize', () => menu.offsetParent && settle());
  document.fonts.ready.then(() => menu.offsetParent && settle());
  select(tabs.find((t) => t.getAttribute('aria-selected') === 'true'), { jump: true });
  return {
    show(name) {
      select(tabs.find((t) => t.dataset.op === name), { focus: true, jump: true });
      if (calm.matches) return;
      menu.querySelector('.menu-fundo').animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300, easing: 'ease-out' });
      tabs.forEach((t, i) => t.animate([{ transform: 'translateX(-60px)', opacity: 0 }, { transform: 'none', opacity: 1 }],
        { duration: 520, delay: 50 * i, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards' }));
      for (const el of [drone, beam]) el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, delay: 260, fill: 'backwards' });
      wipe(300);
    },
  };
}

const still = document.querySelector('.quadro-menu .menu');
const dialog = document.createElement('dialog');
dialog.className = 'menu-vivo';
dialog.setAttribute('aria-label', 'Menu');
dialog.append(still.cloneNode(true));
document.body.append(dialog);

const goTo = (i) => scrollTo({ top: i / (frames.length - 1) * (root.scrollHeight - innerHeight), behavior: calm.matches ? 'auto' : 'smooth' });
let seen = 0;
const openProjectFromMenu = (name) => { dialog.close(); openProject(name); };
setUpMenu(still, { onClose: () => goTo(0), onProject: (name) => openProject(name) });
const live = setUpMenu(dialog.firstElementChild, { onClose: () => dialog.close(), onProject: openProjectFromMenu });
for (const b of document.querySelectorAll('[data-menu-open]')) b.addEventListener('click', () => {
  dialog.firstElementChild.dataset.cena = frames[seen].dataset.shot === 'menu' ? 'subida' : frames[seen].dataset.shot;
  dialog.showModal();
  live.show('trabalhos');
});

/* ---------- a planet's card ---------- */
const works = {
  jarvis: ['Jarvis', 'Uma empresa de engenharia feita de agentes de IA, rodando num Mac mini.'],
  alvaras: ['Alvarás', 'Uma extensão de navegador para acompanhar o vencimento dos alvarás de obra.'],
  lab: ['Lab', 'Textos curtos sobre engenharia, um assunto cada.'],
};
const card = document.querySelector('.ficha');
function openProject(name, planet) {
  [card.querySelector('h2').textContent, card.querySelector('.ficha-texto').textContent] = works[name];
  card.querySelector('.aviso').textContent = '';
  card.style.cssText = '';
  card.showModal();
  if (matchMedia('(min-aspect-ratio: 4/5)').matches) {
    const p = planet?.getBoundingClientRect();
    const x = p ? p.left + p.width / 2 : innerWidth / 2;
    card.style.left = `${clamp(x - card.offsetWidth / 2, 24, innerWidth - card.offsetWidth - 24)}px`;
    card.style.top = `${clamp(p ? p.bottom + 14 : (innerHeight - card.offsetHeight) / 2, 24, innerHeight - card.offsetHeight - 24)}px`;
    card.style.bottom = 'auto';
  }
  if (!calm.matches) card.animate([{ clipPath: 'inset(0 0 100% 0 round 14px)' }, { clipPath: 'inset(0 0 0 0 round 14px)' }], { duration: 420, easing: 'cubic-bezier(.16,1,.3,1)' });
}
for (const p of document.querySelectorAll('.planeta[data-planeta]')) p.addEventListener('click', () => openProject(p.dataset.planeta, p));
card.addEventListener('click', (e) => {
  if (e.target === card || e.target.closest('[data-fechar]')) card.close();
  if (e.target.closest('[data-ver]')) card.querySelector('.aviso').textContent = 'Na prévia, este botão ainda não abre nada.';
});

/* ---------- the climb ---------- */
document.querySelector('[data-proximo]').addEventListener('click', () => goTo(1));
function draw() {
  const moving = root.classList.contains('sobe');
  const p = clamp(scrollY / Math.max(1, root.scrollHeight - innerHeight)) * (frames.length - 1);
  seen = Math.round(p);
  document.body.classList.toggle('no-menu', p > frames.length - 1.5);
  frames.forEach((f, i) => {
    f.inert = moving && i !== seen;
    if (!moving) return;
    const d = p - i; // -1: the frame before; 0: this one; 1: the next
    // Each frame holds, then the next one comes in over the middle of the way.
    const m = i === 0 ? 1 : smooth(clamp((d + .8) / .6));
    f.classList.toggle('vista', m > 0 && d < .81);
    f.classList.toggle('entrando', m > 0 && m < 1);
    f.style.setProperty('--m', m);
    f.style.setProperty('--t', 1 - smooth(clamp((Math.abs(d) - .14) / .16)));
    // The camera climbs: the world goes down as it leaves and settles from above as it arrives.
    f.style.setProperty('--y', `${d > 0 ? d * 14 : d * 4}%`);
    f.style.setProperty('--z', 1 + (d > 0 ? d * .06 : -d * .1));
  });
}
function setMotion() {
  root.classList.toggle('sobe', !calm.matches);
  if (calm.matches) for (const f of frames) { f.classList.remove('vista', 'entrando'); f.removeAttribute('style'); f.inert = false; }
  draw();
}
calm.addEventListener('change', setMotion);
addEventListener('scroll', draw, { passive: true });
addEventListener('resize', draw);
setMotion();
