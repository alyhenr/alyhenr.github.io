// The painted opening, played by a number from 0 to 1. No dependencies. See README.md.
import { MEDIA } from "./media/index.js";

const KEEP = 14; // decoded drawings held at once (6 to 9 MB each on the GPU)
const clamp = (x) => Math.min(1, Math.max(0, +x || 0));

/** Which drawing belongs to a progress: straight lines between the film's stops, flat where the page holds. */
function drawingAt(stops, progress) {
  const p = clamp(progress);
  for (let i = 1; i < stops.length; i++) {
    const [p0, d0] = stops[i - 1], [p1, d1] = stops[i];
    if (p <= p1) return Math.round(d0 + ((d1 - d0) * (p - p0)) / (p1 - p0));
  }
  return stops[stops.length - 1][1];
}

export function mount(host, { size = "phone", progress = 0, onReady, onError } = {}) {
  const film = MEDIA[size];
  if (!film) throw new Error(`guache: size must be "phone" or "desktop", not "${size}"`);
  const canvas = document.createElement("canvas");
  canvas.width = film.width;
  canvas.height = film.height;
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = "display:block;width:100%;height:100%;object-fit:cover;object-position:50% 50%;opacity:0";
  const ctx = canvas.getContext("2d", { alpha: false });
  host.append(canvas);

  const abort = new AbortController();
  const parts = film.parts.map((p) => ({ ...p, bytes: null, video: null, url: "" }));
  const cache = new Map(); // drawing -> canvas
  const spare = [];
  let want = drawingAt(film.stops, progress), shown = -1, dir = 1;
  let ready = false, dead = false, raf = 0, busy = false, fetching = false, decoder = null, sink = null, player = null;

  const partOf = (n) => parts.find((p) => n >= p.first && n < p.first + p.sizes.length);
  const groupOf = (n) => { const p = partOf(n), i = n - p.first, a = i - (i % film.group); return { part: p, a, b: Math.min(a + film.group, p.sizes.length) }; };

  function fail(reason) {
    if (dead) return;
    destroy();
    onError?.(reason);
  }

  // ---- what is on screen
  function paint() {
    raf = 0;
    if (dead) return;
    let best = -1;
    for (const n of cache.keys()) if (best < 0 || Math.abs(n - want) < Math.abs(best - want)) best = n;
    if (best < 0 || best === shown || (shown >= 0 && Math.abs(best - want) >= Math.abs(shown - want))) return;
    ctx.drawImage(cache.get(best), 0, 0);
    shown = best;
    canvas.dataset.drawing = best;
    if (!ready && best === want) {
      ready = true;
      canvas.style.opacity = "1";
      onReady?.();
    }
  }
  const look = () => { if (!raf && !dead) raf = requestAnimationFrame(paint); };

  function keep(n, source) {
    let c = cache.get(n) ?? spare.pop();
    if (!c && cache.size >= KEEP) {
      let far = -1;
      for (const k of cache.keys()) if (far < 0 || Math.abs(k - want) > Math.abs(far - want)) far = k;
      c = cache.get(far);
      cache.delete(far);
    }
    if (!c) { c = document.createElement("canvas"); c.width = film.width; c.height = film.height; }
    (c.ctx ??= c.getContext("2d", { alpha: false })).drawImage(source, 0, 0, film.width, film.height);
    cache.set(n, c);
    look();
  }

  // ---- from file to drawings: WebCodecs, a group of drawings at a time
  const codecs = {
    name: "webcodecs",
    config: { codec: film.codec, codedWidth: film.width, codedHeight: film.height, description: Uint8Array.from(atob(film.avcc), (c) => c.charCodeAt(0)), optimizeForLatency: true },
    async test() {
      if (!("VideoDecoder" in globalThis)) return false;
      try { return (await VideoDecoder.isConfigSupported(this.config)).supported === true; } catch { return false; }
    },
    async group({ part, a, b }) {
      if (!decoder || decoder.state === "closed") {
        decoder = new VideoDecoder({ output: (f) => { try { if (!dead) sink?.(f); } finally { f.close(); } }, error: () => {} });
        decoder.configure(this.config);
      }
      let got = 0;
      sink = (f) => { got++; keep(part.first + Math.round((f.timestamp * film.fps) / 1e6), f); };
      for (let i = a; i < b; i++) decoder.decode(new EncodedVideoChunk({ type: i === a ? "key" : "delta", timestamp: Math.round((i * 1e6) / film.fps), data: new Uint8Array(part.bytes, part.offsets[i], part.sizes[i]) }));
      await decoder.flush();
      if (!got) throw new Error("no drawing came out of the decoder");
    },
    has: (g) => { for (let i = g.a; i < g.b; i++) if (!cache.has(g.part.first + i)) return false; return true; },
    drop() { if (decoder && decoder.state !== "closed") decoder.close(); decoder = null; },
  };

  // ---- the same files in a <video>, one seek at a time, for browsers without WebCodecs
  const seeker = {
    name: "video",
    async test() { return document.createElement("video").canPlayType(`video/mp4; codecs="${film.codec}"`) !== ""; },
    async group({ part, only }) {
      let n = only ?? (want >= part.first && want < part.first + part.sizes.length ? want : part.first);
      if (!part.video) {
        const v = (part.video = document.createElement("video"));
        v.muted = v.playsInline = true; v.preload = "auto"; v.src = part.url = URL.createObjectURL(new Blob([part.bytes], { type: "video/mp4" }));
        await heard(v, "loadedmetadata");
      }
      // far behind a fast scroll: the nearest key drawing first (it decodes at once), then the exact one
      const key = part.first + Math.min(Math.round((n - part.first) / film.group), Math.floor((part.sizes.length - 1) / film.group)) * film.group;
      if (shown >= 0 && Math.abs(n - shown) > 4 && !cache.has(key)) n = key;
      const v = part.video, at = (n - part.first + 0.5) / film.fps;
      if (Math.abs(v.currentTime - at) > 1e-3) { const done = heard(v, "seeked"); v.currentTime = at; await done; }
      if (!dead) keep(n, v);
    },
    has: (g) => cache.has(want) || (g.only === undefined && partOf(want) !== g.part),
    drop() { for (const p of parts) { if (p.video) { p.video.removeAttribute("src"); p.video.load(); p.video = null; } if (p.url) URL.revokeObjectURL(p.url); p.url = ""; } },
  };
  const heard = (v, name) => new Promise((ok, no) => {
    const end = (f, x) => () => { clearTimeout(t); v.removeEventListener(name, yes); v.removeEventListener("error", bad); f(x); };
    const yes = end(ok), bad = end(no, new Error(`video ${name} failed`)), t = setTimeout(end(no, new Error(`video ${name} took too long`)), 3000);
    v.addEventListener(name, yes); v.addEventListener("error", bad); if (name === "loadedmetadata") v.load();
  });

  let stumbles = 0;
  async function work() {
    if (busy || dead || !player) return;
    busy = true;
    try {
      for (;;) {
        // the group in view first; then the one ahead, the way the scroll goes
        const here = groupOf(want), next = Math.min(film.count - 1, Math.max(0, dir > 0 ? here.part.first + here.b : here.part.first + here.a - 1));
        const g = [here, groupOf(next)].find((q) => q.part.bytes && !player.has(q)) ?? (here.part.bytes ? null : nearestLoaded());
        if (!g || dead) break;
        try { await player.group(g); stumbles = 0; }
        catch (e) {
          if (dead) return;
          player.drop();
          if (++stumbles < 2) continue;
          if ((player = await pick())) { stumbles = 0; continue; }
          return fail(`can't decode the drawings (${e?.message ?? e})`);
        }
      }
    } finally { busy = false; }
  }
  /** While the wanted part is on its way: the end of a loaded part that lies nearest, once. */
  function nearestLoaded() {
    let best = null;
    for (const p of parts) if (p.bytes) { const n = want < p.first ? p.first : p.first + p.sizes.length - 1; if (!best || Math.abs(n - want) < Math.abs(best - want)) best = n; }
    if (best === null || cache.has(best)) return null;
    return { ...groupOf(best), only: best };
  }

  // Safari seeks a short video at once but is slow to copy WebCodecs' frames; the others are the other way round. Each is the other's fallback.
  const roads = /^Apple/.test(navigator.vendor) ? [seeker, codecs] : [codecs, seeker];
  async function pick() {
    for (let r; (r = roads.shift()); ) if (await r.test()) { canvas.dataset.road = r.name; return r; }
    return null;
  }

  async function load() {
    player = await pick();
    if (dead) return;
    if (!player) return fail("this browser can't play H.264");
    fetchParts();
  }

  /** One part at a time: the one in view first, then the rest in order. */
  async function fetchParts() {
    if (fetching || dead) return;
    fetching = true;
    for (;;) {
      const here = partOf(want), p = here.bytes || here.gone ? parts.find((q) => !q.bytes && !q.gone) : here;
      if (!p) break;
      for (let go = 0; !p.bytes && !p.gone; go++) {
        try {
          const r = await fetch(new URL(`./media/${p.file}`, import.meta.url), { signal: abort.signal });
          if (!r.ok) throw new Error(`${r.status}`);
          p.bytes = await r.arrayBuffer();
        } catch (e) {
          if (dead) return;
          if (go >= 1 && !ready) return fail(`can't load ${p.file} (${e?.message ?? e})`);
          if (go >= 1) p.gone = performance.now(); // once it plays, the nearest drawing stands in
          else await new Promise((ok) => setTimeout(ok, 700));
        }
        if (dead) return;
      }
      work();
    }
    fetching = false;
  }

  function update(next = {}) {
    if (dead || next.progress === undefined) return;
    const n = drawingAt(film.stops, next.progress);
    if (n === want) return;
    dir = n > want ? 1 : -1;
    want = n;
    const p = partOf(n);
    if (p.gone && performance.now() - p.gone > 4000) { p.gone = 0; fetchParts(); } // the connection may be back
    look();
    work();
  }
  function destroy() {
    if (dead) return;
    dead = true;
    abort.abort();
    cancelAnimationFrame(raf);
    codecs.drop(); seeker.drop();
    for (const c of [canvas, ...cache.values()]) c.width = c.height = 0; // Safari frees a canvas's memory only then
    cache.clear();
    for (const p of parts) p.bytes = null;
    canvas.remove();
  }
  load();
  return { update, destroy };
}
