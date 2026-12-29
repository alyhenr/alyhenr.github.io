// node blender.ts <script.py> [args…]: runs a bpy script in the pinned Blender through Studio's openBlender.
import { openBlender } from "../../../packages/blender/src/index.ts";
const [script, ...args] = process.argv.slice(2);
const b = await openBlender({ room: { minFreePercent: 25, maxLoad: 60 } });
try { const r = await b.run(script, { args, timeoutMs: 580_000, needMb: 4000 }); console.log(r.log.split("\n").filter((l) => /^(#|Error|Traceback)|File "/.test(l)).join("\n")); console.log(`${r.seconds.toFixed(1)} s, peak ${r.peakMemoryMb} MB`); }
finally { await b.close(); }
