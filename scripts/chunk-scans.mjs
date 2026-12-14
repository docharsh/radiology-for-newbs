// After `vite build`: repack every large scan series in dist/cases into small blocks of slices, so the viewer can show
// the first picture after one block instead of after the whole series, fetch the rest several at a time, and keep them
// cached for good. Lossless: src/viewer/codec.ts packs each block and the viewer unpacks it to the same voxels.
// Writes dist/cases/<case>/z/<series>-<hash>-<n>.bin and lists them in dist/cases/scans.json; the whole .bin is removed
// from dist (public/cases keeps it). Results are kept in .scan-cache, so a rebuild only packs scans that changed.
import { createHash } from 'node:crypto';
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import { MODES, pack, unpack } from '../src/viewer/codec.ts';

const ROOT = 'dist/cases', CACHE = '.scan-cache', BLOCK = 3 * 1024 * 1024, MIN_BYTES = 2 * 1024 * 1024, MIN_SLICES = 8;
const list = {};
let made = 0, reused = 0, before = 0, after = 0;
for (const id of readdirSync(ROOT)) {
  const cj = join(ROOT, id, 'case.json'); if (!existsSync(cj)) continue;
  const study = JSON.parse(readFileSync(cj, 'utf8'));
  for (const s of study.series) {
    const src = join(ROOT, id, s.file), dims = s.dims ?? study.dims;
    if (!existsSync(src) || dims[2] < MIN_SLICES || statSync(src).size < MIN_BYTES || list[`/cases/${id}/${s.file}`]) continue;
    const gz = readFileSync(src), hash = createHash('sha256').update(gz).digest('hex').slice(0, 10), stem = s.file.replace(/\.bin$/, '');
    const key = `${stem}-${hash}`, dir = join(CACHE, id, key), meta = join(dir, 'meta.json');
    if (!existsSync(meta)) {
      const raw = gunzipSync(gz), d = new Int16Array(raw.buffer, raw.byteOffset, raw.length / 2), [w, h, n] = dims, slice = w * h;
      if (d.length !== slice * n) throw new Error(`${src}: ${d.length} voxels, expected ${slice * n}`);
      const per = Math.max(1, Math.round(BLOCK / (slice * 2))), out = { per, files: [], bytes: [], modes: [] };
      rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
      for (let k = 0, z = 0; z < n; k++, z += per) {
        const m = Math.min(per, n - z), part = d.subarray(z * slice, (z + m) * slice);
        // Try each guess quickly, then pack the best one hard.
        const tries = MODES.map(mode => ({ mode, b: pack(part, w, h, m, mode) })).map(t => ({ ...t, size: gzipSync(t.b, { level: 4 }).length }));
        const best = tries.reduce((a, b) => (b.size < a.size ? b : a)), file = `${key}-${k}.bin`, body = gzipSync(best.b, { level: 9 });
        const check = new Int16Array(part.length); unpack(new Uint8Array(gunzipSync(body)), check, w, h, m, best.mode);
        for (let i = 0; i < part.length; i++) if (check[i] !== part[i]) throw new Error(`${src} block ${k}: unpacking does not give back the same voxels`);
        writeFileSync(join(dir, file), body); out.files.push(`z/${file}`); out.bytes.push(body.length); out.modes.push(best.mode);
      }
      writeFileSync(meta, JSON.stringify(out)); made++;
    } else reused++;
    const out = JSON.parse(readFileSync(meta, 'utf8'));
    mkdirSync(join(ROOT, id, 'z'), { recursive: true });
    for (const f of out.files) cpSync(join(dir, f.slice(2)), join(ROOT, id, f));
    list[`/cases/${id}/${s.file}`] = out; before += gz.length; after += out.bytes.reduce((a, b) => a + b, 0);
    rmSync(src);
  }
}
writeFileSync(join(ROOT, 'scans.json'), JSON.stringify(list));
console.log(`packed ${made} series, reused ${reused}; ${(before / 1e6).toFixed(0)} MB became ${(after / 1e6).toFixed(0)} MB (${(100 - after / before * 100).toFixed(0)}% smaller)`);
