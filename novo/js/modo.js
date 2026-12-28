/* Runs in the <head>, before the first paint: which opening this visit gets.
   `vivo`: one sticky stage driven by the scroll. Without it, the paintings stack as three still
   pages: for less motion, data saving, a slow connection or a weak phone. `sem-js` goes away. */
(function () {
  var c = navigator.connection || {};
  var parado = matchMedia('(prefers-reduced-motion: reduce)').matches
    || c.saveData === true || /(^|-)[23]g$/.test(c.effectiveType || '')
    || navigator.deviceMemory <= 2;
  document.documentElement.className = parado ? 'parado' : 'vivo';
})();
