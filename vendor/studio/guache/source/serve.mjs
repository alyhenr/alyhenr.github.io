// serves work/guache for a browser, prints the first report: serve.mjs <port>
import { createServer } from 'node:http'; import { readFile } from 'node:fs/promises'; import { extname, join, normalize } from 'node:path';
const root = join(import.meta.dirname, '../../guache'), T = { '.js': 'text/javascript', '.html': 'text/html', '.mp4': 'video/mp4', '.json': 'application/json' };
createServer(async (q, r) => {
  if (q.method === 'POST') { let b = ''; for await (const c of q) b += c; r.end(); console.log(JSON.parse(b).map((x) => JSON.stringify(x)).join('\n')); process.exit(0); }
  try { const p = join(root, normalize(new URL(q.url, 'http://x').pathname)); const b = await readFile(p); r.writeHead(200, { 'content-type': T[extname(p)] ?? 'application/octet-stream', 'cache-control': 'no-store' }); r.end(b); } catch { r.writeHead(404); r.end(); }
}).listen(+process.argv[2], '127.0.0.1'); setTimeout(() => { console.log('no report'); process.exit(1); }, 70000);
