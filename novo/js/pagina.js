// The page in either language: the opening, the menu and the works, the form.
import { ligarAbertura } from './abertura.js';
import { ligarTelas } from './telas.js';
import { ligarContato } from './contato.js';

try { localStorage.setItem('idioma', document.documentElement.lang.slice(0, 2)); } catch { /* storage can be off */ }

const abertura = ligarAbertura();
ligarTelas();
ligarContato(document.querySelector('[data-contato]'));

// Changing language in the menu keeps the place in the climb.
for (const a of document.querySelectorAll('[data-idioma]')) a.addEventListener('click', (e) => {
  if (a.hasAttribute('aria-current')) { e.preventDefault(); a.closest('dialog').close(); return; }
  try { sessionStorage.setItem('altura', String(abertura.progresso())); } catch { /* same */ }
});
try {
  const altura = sessionStorage.getItem('altura');
  sessionStorage.removeItem('altura');
  if (altura) abertura.irPara(Number(altura), false);
} catch { /* same */ }
