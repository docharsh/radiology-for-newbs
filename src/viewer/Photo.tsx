import { useEffect, useRef, useState } from 'react';
import type { Photo as Shot } from '../cases';
import Labels, { column, type Naming } from './Labels';
import { partOf, type Part } from './parts';

interface Props { id: string; shot: Shot; title: string; away: string; mode: Naming; parts: Part[]; focus: string; shown: string[]; onFocus: (n: string) => void; onPick: (n: string) => void; onGo: () => void }
const HOME = { z: 1, x: 0, y: 0 };

/** A real anatomical slice beside the scan. Wheel to zoom, drag to move, double-click to reset. */
export default function Photo({ id, shot, title, away, mode, parts, focus, shown, onFocus, onPick, onGo }: Props) {
  const box = useRef<HTMLDivElement>(null), drag = useRef<[number, number]>(null);
  const [size, setSize] = useState([0, 0]);
  const [v, setV] = useState(HOME);
  useEffect(() => setV(HOME), [shot.file]);
  useEffect(() => {
    const el = box.current!, ro = new ResizeObserver(() => setSize([el.clientWidth, el.clientHeight])); ro.observe(el);
    const wheel = (e: WheelEvent) => {
      e.preventDefault(); const b = el.getBoundingClientRect(), px = e.clientX - b.left - b.width / 2, py = e.clientY - b.top - b.height / 2;
      setV(o => { const z = Math.min(8, Math.max(1, o.z * (e.deltaY < 0 ? 1.15 : 1 / 1.15))), k = z / o.z; return z === 1 ? HOME : { z, x: px - (px - o.x) * k, y: py - (py - o.y) * k }; });
    };
    el.addEventListener('wheel', wheel, { passive: false });
    return () => { ro.disconnect(); el.removeEventListener('wheel', wheel); };
  }, []);
  const [W, H] = size, fit = Math.min((W - 2 * column(W)) / shot.w, H / shot.h) * v.z, w = shot.w * fit, h = shot.h * fit, left = W / 2 + v.x - w / 2, top = H / 2 + v.y - h / 2;
  const marks = shot.pins.filter(p => parts.includes(partOf(p.name, p.group)))
    .map(p => ({ name: p.name, group: p.group, world: [0, 0, 0] as [number, number, number], size: 0, x: left + p.x / 100 * w, y: top + p.y / 100 * h }))
    .filter(m => m.x > 0 && m.y > 0 && m.x < W && m.y < H);
  const stop = () => { drag.current = null; };
  return (
    <div className="pane photo">
      <div className="view" ref={box} onDoubleClick={() => setV(HOME)}
        onPointerDown={e => { drag.current = [e.clientX, e.clientY]; e.currentTarget.setPointerCapture(e.pointerId); }}
        onPointerMove={e => { const d = drag.current; if (!d) return; const dx = e.clientX - d[0], dy = e.clientY - d[1]; drag.current = [e.clientX, e.clientY]; setV(o => o.z === 1 ? o : { ...o, x: o.x + dx, y: o.y + dy }); }}
        onPointerUp={stop} onPointerCancel={stop}>
        {W > 0 && <img src={`/cases/${id}/${shot.file}`} alt={`Photograph of a real body slice: ${title}`} draggable={false} style={{ left, top, width: w, height: h }} />}
      </div>
      {W > 0 && <Labels marks={marks} w={W} h={H} {...{ mode, focus, shown, onFocus, onPick }} />}
      <span className="info">Photograph: {title}, {shot.same ? 'same person as the CT' : 'a different person'}</span>
      {away && <button className="away" onClick={onGo}>{away}</button>}
    </div>);
}
