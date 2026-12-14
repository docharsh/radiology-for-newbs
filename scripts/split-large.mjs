// After `vite build`: split every file in dist/cases over the host's 25 MiB limit into 20 MiB parts (name.0, name.1, ...)
// and list them in dist/cases/parts.json, which the viewer reads to join them again. Lossless: the parts are the same bytes.
import { readdirSync, statSync, readFileSync, writeFileSync, unlinkSync } from 'node:fs';
import { join } from 'node:path';
const ROOT = 'dist', LIMIT = 25 * 1024 * 1024, PART = 20 * 1024 * 1024, list = {};
const walk = d => readdirSync(d).flatMap(f => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
for (const p of walk(join(ROOT, 'cases'))) {
  const size = statSync(p).size; if (size <= LIMIT) continue;
  const b = readFileSync(p), n = Math.ceil(size / PART);
  for (let i = 0; i < n; i++) writeFileSync(`${p}.${i}`, b.subarray(i * PART, (i + 1) * PART));
  unlinkSync(p); list['/' + p.slice(ROOT.length + 1).replaceAll('\\', '/')] = n;
}
writeFileSync(join(ROOT, 'cases', 'parts.json'), JSON.stringify(list));
const all = walk(ROOT), big = all.filter(p => statSync(p).size > LIMIT);
console.log(`split ${Object.keys(list).length} files; ${all.length} files in ${ROOT}; over the limit: ${big.length}`);
