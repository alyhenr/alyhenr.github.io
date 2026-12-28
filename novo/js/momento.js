// The opening's timing, pure: what is on screen at each progress (0 to 1). The QA tests it in Node.
export const faixa = (v, a, b) => Math.min(1, Math.max(0, (v - a) / (b - a)));

/** What each still shows at a progress: r, how much of it is painted; s, how much the next one covers; t, its text. */
export function momento(p) {
  const r1 = faixa(p, .1, .42), r2 = faixa(p, .58, .9);
  return {
    quadros: [
      { r: 1, s: r1, t: 1 - faixa(p, .08, .18) },
      { r: r1, s: r2, t: Math.min(faixa(p, .34, .44), 1 - faixa(p, .56, .66)) },
      { r: r2, s: 0, t: faixa(p, .82, .92) },
    ],
    ativo: p < .27 ? 0 : p < .75 ? 1 : 2,
  };
}
/** Where each still is at rest. */
export const REPOUSO = [0, .5, 1];
