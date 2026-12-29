// The published config names the real Gateway: this proves the QA's own net (_rede.mjs) is on, with no
// route of the flow's own. It never tries the Gateway: were the net off, these two addresses get no message.
export const flow = {
  name: 'the QA lets no page out to the network',
  sizes: ['desktop'],
  allow: [/Failed to load resource/],
  async run({ page, go, expect }) {
    await go('/_novo/');
    const saiu = await page.evaluate(() => fetch('https://example.com/', { mode: 'no-cors' }).then(() => true, () => false));
    expect(!saiu, 'a request off the local server went out');
    const robo = await page.evaluate(() => new Promise((ok) => {
      const s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      s.onload = () => ok(typeof window.turnstile);
      s.onerror = () => ok('error');
      document.head.append(s);
    }));
    expect(robo === 'undefined', `Turnstile's script came from Cloudflare (${robo})`);
  },
};
