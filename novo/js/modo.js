/* Runs in the <head>, before the first paint: which opening this visit gets.
   `vivo`: one sticky stage driven by the scroll. Without it, the paintings stack as three still
   pages: for less motion, data saving, a slow connection or a weak phone. `sem-js` goes away. */
(function () {
  var c = navigator.connection || {};
  var leve = c.saveData === true || /(^|-)[23]g$/.test(c.effectiveType || '')
    || navigator.deviceMemory <= 2;
  var parado = leve || matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.className = parado ? 'parado' : 'vivo';
  if (leve) document.documentElement.dataset.leve = ''; // stays still even if the motion setting changes
})();
