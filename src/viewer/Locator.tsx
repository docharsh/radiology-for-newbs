import { useEffect, useRef, useState } from 'react';
import { geometry, type Study } from '../cases';
import { AXIS, onFill, scalars, volumeKey, type Plane } from './engine';

interface Props { study: Study; series: string; plane: Plane; world: number[]; level: number; width: number; onMove: (world: number[]) => void; onOpen: (p: Plane) => void }
const ALL: Plane[] = ['axial', 'sagittal', 'coronal'], cap = (p: string) => p[0].toUpperCase() + p.slice(1);
/** Small pictures of the other two planes. The line shows the open slice: drag it to move, double-click to open that plane. */
export default function Locator(p: Props) { return <div className="locator" aria-label="Where this slice is">{ALL.filter(x => x !== p.plane).map(x => <Preview key={x} view={x} {...p} />)}</div>; }

function Preview({ study, series, plane, view, world, level, width, onMove, onOpen }: Props & { view: Plane }) {
  const cv = useRef<HTMLCanvasElement>(null), a = AXIS[view], u = a === 0 ? 1 : 0, v = a === 2 ? 1 : 2, up = v === 2;
  const { dims: D, spacing: sp, origin: o } = geometry(study, series), air = study.modality === 'mri' ? 60 : -200, W = D[u] * sp[u], H = D[v] * sp[v];
  // Draw again once every slice has arrived, as the scan may still be loading the first time.
  const [whole, setWhole] = useState(0);
  useEffect(() => onFill((x, f) => { if (f === 1 && x === volumeKey(study.id, series)) setWhole(n => n + 1); }), [study, series]);
  useEffect(() => {
    const vol = scalars.get(volumeKey(study.id, series)), c = cv.current; if (!vol || !c) return;
    const st = [1, D[0], D[0] * D[1]], size = (k: number) => { let n = 0; for (let j = 0; j < D[v]; j += 4) for (let i = 0; i < D[u]; i += 4) if (vol[k * st[a] + j * st[v] + i * st[u]] > air) n++; return n; };
    // The middle slice, unless it misses the body, as it does between two legs.
    let k = D[a] >> 1, best = size(k); const mid = best; let top = k;
    for (let q = D[a] >> 3; q < D[a] * 7 / 8; q += Math.max(1, D[a] >> 5)) { const n = size(q); if (n > best) { best = n; top = q; } }
    if (mid < best * .6) k = top;
    c.width = D[u]; c.height = D[v]; const g = c.getContext('2d')!, im = g.createImageData(D[u], D[v]), px = new Uint32Array(im.data.buffer), lo = level - width / 2;
    for (let j = 0; j < D[v]; j++) { const r = (up ? D[v] - 1 - j : j) * D[u]; for (let i = 0; i < D[u]; i++) { const b = Math.max(0, Math.min(255, (vol[k * st[a] + j * st[v] + i * st[u]] - lo) / width * 255)) | 0; px[r + i] = 0xff000000 | b << 16 | b << 8 | b; } }
    g.putImageData(im, 0, 0);
  }, [study, series, view, level, width, whole]);
  const ax = AXIS[plane], f = (world[ax] - o[ax]) / (D[ax] * sp[ax]), across = ax === v, at = `${Math.max(0, Math.min(1, across && up ? 1 - f : f)) * 100}%`;
  const to = (e: React.PointerEvent) => {
    const b = cv.current!.getBoundingClientRect(); let q = across ? (e.clientY - b.top) / b.height : (e.clientX - b.left) / b.width; if (across && up) q = 1 - q;
    const w = [...world]; w[ax] = o[ax] + Math.max(0, Math.min(D[ax] - 1, q * D[ax])) * sp[ax]; onMove(w);
  };
  return <figure>
    <button onClick={() => onOpen(view)} title={`Open the ${view} plane`}>{cap(view)}</button>
    <div style={{ aspectRatio: `${W}/${H}`, width: `min(100%, ${(W / H * 30).toFixed(1)}dvh)` }} title="Drag the line to move. Double-click to open this plane" onDoubleClick={() => onOpen(view)}
      onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); to(e); }} onPointerMove={e => { if (e.buttons) to(e); }}>
      <canvas ref={cv} aria-label={`${cap(view)} preview`} /><i className={across ? 'across' : 'down'} style={across ? { top: at } : { left: at }} />
    </div>
  </figure>;
}
