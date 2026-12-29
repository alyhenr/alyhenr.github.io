# Portfolio — product

Alysson's site at alyhenr.github.io, in Portuguese and English: it is him, what he makes for the fun of it, and the home of the browser extensions he publishes (each with the privacy policy the stores require). The look is **Guache** (DESIGN.md): a painted mountaintop, and a climb to space and back as the visitor scrolls. The owner had it published on 28/12/2026, in place of the storefront described at the end.

## Who it's for
- **Peers, recruiters and the curious**: who he is and what he builds, in either language.
- **Anyone who wants to write to him**: a short form.
- **People arriving from a browser store listing** (mostly Brazilian civil engineers, via the Alvarás extension): the extension's page and its privacy policy, at fixed addresses.
- **Store reviewers and crawlers** (Chrome Web Store, Firefox Add-ons), who read the policy URLs, possibly without JavaScript.

## What it does
- **The first screen** (`/`) only asks for the language, like a game's first menu.
- **The climb** (`/pt/`, `/en/`): a painted mountaintop, "No momento, eu brinco com software.", and the scroll plays a painted film both ways: he lifts the drone, it climbs through the clouds, and space opens planet by planet.
- **Works**: in space each planet is a work (Jarvis, Alvarás, Lab) that opens up close. Two more planets are pencilled in, without names.
- **The menu**, game-style, holds the works, a few lines about him, the contact form and the language. No top bar, no footer.
- **Contact by form only**: name, e-mail or phone, message, with a link to its privacy page. It is built to send to the Gateway, behind Cloudflare's Turnstile anti-bot check, and answers in the page's language. While the Gateway's address isn't set, it says the message was not sent. No phone number or e-mail is shown.
- **The still version**: whoever asks for less motion, saves data or has a weak phone gets the same paintings, still. Without JavaScript everything still reads.
- **Extensões** (`/plugins/`) and **Alvarás** (`/plugins/alvaras/`): what the extension does, screenshots, a privacy summary and the store buttons: Chrome Web Store (live) and Firefox (in review). Without scripts.
- **Alvarás's privacy policy** (`/plugins/alvaras/privacidade/`): a verbatim copy of `PRIVACY.md` from the extension's repo (alvaras-pg). Its URL was submitted to the stores and is frozen.
- **The form's privacy policy** (`/privacidade.html`, `/privacy.html`): what the form receives and why, Turnstile, who reads it (the owner only), where it's processed (Cloudflare, possibly abroad), the retention (while a job is open; up to 90 days otherwise; the Gateway's own 30 days at most), the LGPD rights and the e-mail for data requests.
- **A custom 404** at any depth; `/projetos.html` goes to the works.

Not shown until he decides: social networks, the pencilled works' names, the blog.

## Languages
Portuguese (pt-BR) and English, the same page in both. The extensions' pages are in pt-BR.

## Personal data
- No analytics and no cookies. The chosen language is kept in the visitor's own browser.
- The contact form sends a visitor's name, e-mail or phone and message to the Gateway once its address is set; Turnstile loads when the visitor starts using the form.
- The data-request e-mail shows only on the form's policy (both languages) and in the Alvarás policy's Contato section.

## The previous site (in the repo, not published)
The storefront for small-business sites, in pt-BR, in the Traço look. Its code and tests are still at the repo's root; removing them waits for the owner's word.
- **Início**: "Seu site, traço a traço.", Studio's line scene over the four steps of a job, the agency's four packages with prices, a live price calculator, and the contact form with the estimate.
- **Projetos**: Jarvis, Alvarás and the Lab, with live diagrams.
- The same extensions' pages, policies and 404, in its look. Light and dark.
