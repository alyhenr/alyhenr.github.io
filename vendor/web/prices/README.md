# The web agency's price catalogue

`prices.json` is the one source of the agency's prices; `quote.mjs` is the math the agency quotes with. pt-BR labels, whole reais, zero dependencies. The owner of the figures is the web agency: don't edit them here, ask web for a new version.

## What's in prices.json
- `launch`: `{ active, label }`. While `active` is true, show `label` ("preço de lançamento") next to every price.
- `tiers` (the "Pacotes prontos", cheapest first): `id`, `name` (use it as the tier's title), `description`, `pages` (the pages it comes with; missing on Sistema sob medida, which goes by scope), `includes` (short pt-BR lines for a card), `from` (R$, "a partir de"), `timeline_days` (working days) and `timeline` (the text), `quoted_by_scope` (true: show "a partir de" and "orçado pelo escopo", never a closed price).
- `addons`: `price` (R$; `per_unit` means per item, e.g. each extra page) or `percent` (the English version, on the site with its add-ons); `moves_to` names the tier a feature needs (a backend feature lifts a Página única or a Site institucional to Site com recursos, whose price includes one of them).
- `rules`: the warranty (15 days, included), no monthly fee (the client owns the site, the accounts, the hosting and the domain), urgency (+30%, half the timeline), no online stores, what a change after the end costs (from R$ 150). Their pt-BR sentences are ready to show.

## The quote, in a browser or in Node

```js
import { quote, formatBRL } from './quote.mjs';
const prices = await (await fetch('./prices.json')).json();
const q = quote(prices, { tier: 'site-institucional', addons: [{ id: 'pagina-extra', qty: 2 }, 'agendamento-online'], urgent: false });
// q.tier.name, q.lines [{ id, name, amount, included? }], q.total, q.total_text ("R$ 2.800"), q.timeline, q.quoted_by_scope, q.label
```

`loadPrices()` and the CLI need Node (`node quote.mjs` prints the catalogue; `node quote.mjs <tier> [add-on[xN] …] [--urgent]` a quote). The math: the tier's price, plus each add-on (per unit when `per_unit`); a `moves_to` feature lifts the site to that tier, whose price includes the priciest such feature (its line is "(incluído)" at R$ 0); the English version adds 25% of that; urgency adds 30% to everything and halves the days (rounded up). Each step rounds to whole reais. A calculator's result is an estimate: say so, and that the final price comes in the proposal.

## Mapping onto a simple calculator object
`base` = the Página única's `from` (500), `extraPage` = `pagina-extra`'s `price` (150), `features` = the other add-ons, `packages` = `tiers`. Better: call `quote()` so the tier moves and the included feature match what the agency quotes.

Previews: `previews/catalogue.md` (every figure and four example quotes, generated from this version).
