// Film -> parts: node encoda.mjs <phone|desktop> <drawings dir> <media dir> <crf> [WxH]. Every part starts on a key drawing and holds one key every 6.
import { execFileSync } from 'node:child_process';
import { readdirSync, readFileSync, statSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
const [size, dir, out, crf, dim] = process.argv.slice(2);
const GROUP = 6, FPS = 12;
const [width, height] = (dim ?? (size === 'phone' ? '860x1862' : '1920x1200')).split('x').map(Number);
const count = readdirSync(dir).filter((f) => /^\d+\.png$/.test(f)).length;
const HELD = size === 'phone' ? 68 : 72, UP = size === 'phone' ? 41 : 44;
const stops = [[0, 0], [.08, 0], [.30, UP], [.385, HELD - 8], [.44, HELD], [.56, HELD], [.92, count - 1], [1, count - 1]];
// a held drawing always opens a group of 6 (so it is a key drawing) and gets more of the weight
const firsts = size === 'phone' ? [0, 18, 44, 80, 108] : [0, 18, 42, 78, 106], held = [0, HELD, count - 1];
if (held.some((n) => (n - firsts.findLast((f) => f <= n)) % GROUP)) throw new Error('a held drawing is not a key drawing');
mkdirSync(out, { recursive: true });
for (const f of readdirSync(out)) if (f.startsWith(size)) rmSync(`${out}/${f}`);
const parts = [], avccs = new Set();
await Promise.all(firsts.map(async (first, i) => {
  const n = (firsts[i + 1] ?? count) - first, file = `${size}-${i + 1}.mp4`, path = `${out}/${file}`;
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-start_number', String(first), '-i', `${dir}/%03d.png`, '-frames:v', String(n), '-an',
    '-vf', `scale=${width}:${height}:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv`,
    '-c:v', 'libx264', '-preset', 'veryslow', '-profile:v', 'high', '-level:v', '4.0', '-crf', crf, '-g', String(GROUP), '-keyint_min', String(GROUP), '-sc_threshold', '0', '-bf', '0', '-refs', '3',
    '-x264-params', ['aq-mode=3:open-gop=0:force-cfr=1', ...held.filter((h) => h >= first && h < first + n).map((h) => `zones=${h - first},${h - first},b=2`)].join(':'), '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-movflags', '+faststart', path]);
  const { packets } = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'packet=pos,size,flags', '-of', 'json', path]));
  if (packets.length !== n) throw new Error(`${file}: ${packets.length} of ${n}`);
  packets.forEach((p, k) => { if (p.flags.startsWith('K') !== (k % GROUP === 0)) throw new Error(`${file}: key at ${k}`); });
  const b = readFileSync(path), at = b.indexOf('avcC'); avccs.add(b.subarray(at + 4, at - 4 + b.readUInt32BE(at - 4)).toString('base64'));
  parts[i] = { file, first, sizes: packets.map((p) => +p.size), offsets: packets.map((p) => +p.pos) };
}));
if (avccs.size !== 1) throw new Error('parts differ in their header');
const avcc = [...avccs][0], h = Buffer.from(avcc, 'base64');
const film = { width, height, fps: FPS, group: GROUP, count, codec: 'avc1.' + h.subarray(1, 4).toString('hex'), avcc, stops, parts };
writeFileSync(`${out}/${size}.json`, JSON.stringify(film));
const all = {}; for (const s of ['phone', 'desktop']) try { all[s] = JSON.parse(readFileSync(`${out}/${s}.json`)); } catch {}
writeFileSync(`${out}/index.js`, `// Written with the films: where each drawing sits in its part.\nexport const MEDIA = ${JSON.stringify(all)};\n`);
const kb = parts.map((p) => statSync(`${out}/${p.file}`).size);
console.log(size, count, film.codec, 'crf', crf, 'parts', kb.map((x) => (x / 1e6).toFixed(2)).join(' + '), '=', (kb.reduce((a, b) => a + b) / 1e6).toFixed(2), 'MB');
