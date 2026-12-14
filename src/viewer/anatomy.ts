import { geometry, type Group, type Pin, type Structure, type Study } from '../cases';
import { AXIS, type Plane } from './engine';
import { colourOf, partOf, type Part } from './parts';
export interface Mark { name: string; group: Group; world: [number, number, number]; size: number }
const PIN_TOLERANCE = 3; // mm either side of the slice a hand-placed pin stays visible

/** Looks up structure names for one series, from its label volume and from hand-placed pins. */
export class Atlas {
  private byId = new Map<number, Structure>();
  private memo = new Map<string, Mark[]>();
  private s: ReturnType<typeof geometry>; private pins: Pin[]; private names: Structure[]; private all?: { name: string; group: Group }[];
  constructor(study: Study, series: string, private lab?: Uint8Array) {
    const q = study.series.find(x => x.id === series); this.s = geometry(study, series); this.names = (q?.labels ?? study.labels)?.names ?? [];
    this.pins = study.pins.filter(p => !p.in || p.in === q?.group); this.names.forEach(n => this.byId.set(n.id, n));
  }
  /** Thick slices need more room, so a pin is never lost between two of them. */
  private near(a: 0 | 1 | 2) { return Math.max(PIN_TOLERANCE, this.s.spacing[a] / 2 + .1); }
  index(plane: Plane, w: ArrayLike<number>) { const a = AXIS[plane]; return Math.max(0, Math.min(this.s.dims[a] - 1, Math.round((w[a] - this.s.origin[a]) / this.s.spacing[a]))); }
  at(w: ArrayLike<number>): Structure | undefined {
    if (!this.lab) return;
    const i = [0, 1, 2].map(a => Math.round((w[a] - this.s.origin[a]) / this.s.spacing[a])), [X, Y, Z] = this.s.dims;
    if (i[0] < 0 || i[1] < 0 || i[2] < 0 || i[0] >= X || i[1] >= Y || i[2] >= Z) return;
    return this.byId.get(this.lab[i[0] + X * (i[1] + Y * i[2])]);
  }
  nearestPin(plane: Plane, w: ArrayLike<number>) {
    let best: Mark | undefined, d = Infinity;
    for (const p of this.pins) {
      if (Math.abs(p.p[AXIS[plane]] - w[AXIS[plane]]) > this.near(AXIS[plane])) continue;
      const q = Math.hypot(p.p[0] - w[0], p.p[1] - w[1], p.p[2] - w[2]);
      if (q < d && q <= (p.r ?? 12)) { d = q; best = { name: p.name, group: p.group, world: p.p, size: 1 }; }
    }
    return best;
  }
  nameAt(plane: Plane, w: ArrayLike<number>) { return this.nearestPin(plane, w)?.name ?? this.at(w)?.name; }
  marks(plane: Plane, w: ArrayLike<number>): Mark[] {
    const a = AXIS[plane], k = this.index(plane, w), key = plane + k;
    const pins = this.pins.filter(p => Math.abs(p.p[a] - w[a]) <= this.near(a)).sort((p, q) => Math.abs(p.p[a] - w[a]) - Math.abs(q.p[a] - w[a])).filter((p, i, all) => all.findIndex(q => q.name === p.name) === i).map(p => ({ name: p.name, group: p.group, world: p.p, size: 1e6 }) as Mark);
    let m = this.memo.get(key);
    if (!m) { m = this.lab ? this.scan(a, k) : []; this.memo.set(key, m); if (this.memo.size > 400) this.memo.delete(this.memo.keys().next().value!); }
    const pinned = new Set(pins.map(p => p.name));
    return [...pins, ...m.filter(x => !pinned.has(x.name))];
  }
  get coloured() { return !!this.lab; }
  /** Every structure that can be searched for, with its group. */
  list() {
    if (this.all) return this.all;
    // A sliver at the edge of the scan has a label but nothing to see, so it is left out.
    const n = new Uint32Array(256); if (this.lab) for (let o = 0; o < this.lab.length; o++) n[this.lab[o]]++;
    const seen = new Map<string, Group>(); for (const x of [...this.pins, ...this.names.filter(x => n[x.id] > 40)]) if (!seen.has(x.name)) seen.set(x.name, x.group); return this.all = [...seen].map(([name, group]) => ({ name, group })).sort((p, q) => p.name.localeCompare(q.name));
  }
  /** A point inside the structure, on the slice of this plane where it is largest. */
  find(name: string, plane: Plane): number[] | undefined {
    const a0 = AXIS[plane], pins = this.pins.filter(p => p.name === name), pin = pins.find(p => Math.abs((p.p[a0] - this.s.origin[a0]) / this.s.spacing[a0] % 1) < .02) ?? pins[0]; if (pin) return pin.p;
    const id = this.names.find(n => n.name === name)?.id, L = this.lab; if (!id || !L) return;
    const [X, Y] = this.s.dims, a = AXIS[plane], n = new Uint32Array(this.s.dims[a]);
    for (let o = L.indexOf(id); o >= 0; o = L.indexOf(id, o + 1)) n[a === 0 ? o % X : a === 1 ? Math.floor(o / X) % Y : Math.floor(o / (X * Y))]++;
    let k = 0; n.forEach((c, i) => { if (c > n[k]) k = i; }); if (!n[k]) return;
    const w = [0, 0, 0]; w[a] = this.s.origin[a] + k * this.s.spacing[a]; return this.marks(plane, w).find(m => m.name === name)?.world;
  }
  /** Outlined regions of one slice as a see-through picture, one colour per structure. */
  paint(plane: Plane, w: ArrayLike<number>, parts: Part[], focus: string, alpha: number): ImageData | undefined {
    if (!this.lab) return; const a = AXIS[plane], D = this.s.dims, st = [1, D[0], D[0] * D[1]], u = a === 0 ? 1 : 0, v = a === 2 ? 1 : 2, base = this.index(plane, w) * st[a];
    const lut = new Uint32Array(256), names = [...this.byId.values()], lit = !!focus && this.marks(plane, w).some(n => n.name === focus);
    for (const n of names) { if (!parts.includes(partOf(n.name, n.group))) continue; const c = parseInt(colourOf(n.name, n.group).slice(1), 16), t = n.name === focus ? Math.max(.6, alpha) : lit ? alpha * .25 : alpha; lut[n.id] = Math.round(t * 255) << 24 | (c & 255) << 16 | (c & 0xff00) | c >> 16; }
    const im = new ImageData(D[u], D[v]), px = new Uint32Array(im.data.buffer);
    for (let j = 0, q = 0; j < D[v]; j++) for (let i = 0, o = base + j * st[v]; i < D[u]; i++, o += st[u]) px[q++] = lut[this.lab[o]];
    return im;
  }
  private scan(a: 0 | 1 | 2, k: number): Mark[] {
    const [X, Y, Z] = this.s.dims, L = this.lab!, st = [1, X, X * Y], D = [X, Y, Z], u = a === 0 ? 1 : 0, v = a === 2 ? 1 : 2, base = k * st[a];
    const n = new Uint32Array(256), su = new Float64Array(256), sv = new Float64Array(256);
    for (let j = 0; j < D[v]; j++) for (let i = 0, o = base + j * st[v]; i < D[u]; i++, o += st[u]) { const c = L[o]; if (c) { n[c]++; su[c] += i; sv[c] += j; } }
    const bd = new Float64Array(256).fill(Infinity), bu = new Uint16Array(256), bv = new Uint16Array(256);
    for (let j = 0; j < D[v]; j++) for (let i = 0, o = base + j * st[v]; i < D[u]; i++, o += st[u]) {
      const c = L[o]; if (!c) continue; const q = (i - su[c] / n[c]) ** 2 + (j - sv[c] / n[c]) ** 2; if (q < bd[c]) { bd[c] = q; bu[c] = i; bv[c] = j; }
    }
    const out: Mark[] = [], area = this.s.spacing[u] * this.s.spacing[v];
    for (let c = 1; c < 256; c++) { const s = this.byId.get(c); if (!s || n[c] * area < 25) continue;
      const i = [0, 0, 0]; i[a] = k; i[u] = bu[c]; i[v] = bv[c];
      out.push({ name: s.name, group: s.group, size: n[c] * area, world: i.map((x, r) => this.s.origin[r] + x * this.s.spacing[r]) as [number, number, number] }); }
    return out.sort((p, q) => q.size - p.size);
  }
}
