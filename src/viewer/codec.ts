// Lossless packing for scan slices, shared by the build script (scripts/chunk-scans.mjs) and the viewer.
// Each voxel is stored as its difference from a guess made from voxels already known, so most numbers are small,
// then the low bytes and the high bytes are kept apart. gzip shrinks that far better than the plain values.
// Every voxel comes back exactly as it was. Only syntax that Node can strip is used here, so Node can import this file.

/** How the guess is made: 0 the voxel to the left, 1 the median edge guess (left, above and above-left), 2 the same voxel in the slice before. */
export const MODES = [0, 1, 2];

const guess = (d: Int16Array, i: number, x: number, y: number, z: number, w: number, s: number, mode: number): number => {
  if (mode === 2 && z > 0) return d[i - s];
  if (y === 0) return x ? d[i - 1] : 0;
  if (x === 0) return d[i - w];
  const a = d[i - 1];
  if (mode === 0) return a;
  const b = d[i - w], c = d[i - w - 1], hi = a > b ? a : b, lo = a > b ? b : a;
  return c >= hi ? lo : c <= lo ? hi : a + b - c;
};

/** Pack n slices of w by h voxels. */
export function pack(d: Int16Array, w: number, h: number, n: number, mode: number): Uint8Array {
  const s = w * h, len = s * n, out = new Uint8Array(len * 2);
  let i = 0;
  for (let z = 0; z < n; z++) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++, i++) {
    const r = ((d[i] - guess(d, i, x, y, z, w, s, mode)) << 16) >> 16, q = ((r << 1) ^ (r >> 15)) & 0xffff;
    out[i] = q & 255; out[len + i] = q >> 8;
  }
  return out;
}

/** Unpack into d, which holds exactly the n slices. */
export function unpack(b: Uint8Array, d: Int16Array, w: number, h: number, n: number, mode: number): void {
  const s = w * h, len = s * n;
  if (b.length !== len * 2) throw new Error(`Slice block is ${b.length} bytes, expected ${len * 2}`);
  let i = 0;
  for (let z = 0; z < n; z++) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++, i++) {
    const q = b[i] | (b[len + i] << 8);
    d[i] = guess(d, i, x, y, z, w, s, mode) + ((q >>> 1) ^ -(q & 1));
  }
}

/** A series stored as blocks of slices. Paths are relative to the case folder. */
export interface Chunked { per: number; files: string[]; bytes: number[]; modes: number[] }
