import type { Mark } from './anatomy';
import { colourOf } from './parts';
export interface Placed extends Mark { x: number; y: number }
export type Naming = 'names' | 'points' | 'practice' | 'off';
/** Width kept free on each side for names. Narrow panes put names over the picture instead. */
export const column = (w: number) => w >= 600 ? Math.min(190, Math.round(w * .21)) : 0;
interface Props { marks: Placed[]; w: number; h: number; dim?: boolean; mode?: Naming; focus?: string; shown?: string[]; onFocus?: (n: string) => void; onPick?: (n: string) => void; onWheel?: (d: number) => void }
/** Atlas-style labels: names down both sides, joined to the structure by a line of the same colour. */
export default function Labels({ marks, w, h, dim, mode: asked = 'names', focus, shown, onFocus, onPick, onWheel }: Props) {
  if (asked === 'off') return null;
  // A pane too narrow for names on both sides (side by side in Compare, or a small screen) shows points; hovering one names it.
  const mode = asked === 'names' && w < 380 ? 'points' : asked;
  const col = column(w), side = (left: boolean) => marks.filter(m => (m.x < w / 2) === left);
  const sides = [side(true), side(false)], most = Math.max(...sides.map(s => s.length), 1);
  const row = Math.max(16, Math.min(25, (h - 90) / most)), size = Math.min(15, row * .76), fit = Math.floor((h - 80) / row);
  const order = sides.map(s => [...s.filter(m => m.name === focus), ...s.filter(m => m.name !== focus)].slice(0, fit).sort((a, b) => a.y - b.y));
  const lit = !!focus && marks.some(m => m.name === focus);
  return <svg className={`labels${dim ? ' dim' : ''}${lit ? ' lit' : ''}`} width={w} height={h}>{order.map((L, s) => {
    const left = s === 0, ys = L.map(m => m.y);
    for (let i = 0; i < ys.length; i++) ys[i] = Math.max(ys[i], i ? ys[i - 1] + row : 44);
    for (let i = ys.length - 1, lim = h - 44; i >= 0; i--) { ys[i] = Math.min(ys[i], lim); lim = ys[i] - row; }
    return L.map((m, i) => {
      const no = i + 1 + (left ? 0 : order[0].length), hidden = mode === 'practice' && !shown?.includes(m.name), full = hidden ? String(no) : m.name;
      const long = !!col && full.length * size * .46 > col - 34, cut = long && row >= 22 ? full.split('').reduce((b, c, q) => c === ' ' && Math.abs(q - full.length / 2) < Math.abs(b - full.length / 2) ? q : b, -99) : -1;
      const two = cut > 0, fs = two ? Math.min(size, 12) : col ? Math.max(10.5, Math.min(size, (col - 34) / (full.length * .46))) : size, most = col ? Math.floor((col - 34) / (fs * .46)) : Math.max(6, Math.floor((w / 2 - 40) / (fs * .52))), text = !two && full.length > most ? full.slice(0, most - 1).trimEnd() + '…' : full, y = ys[i];
      const edge = col || 34 + text.length * size * .52, X = (v: number) => left ? v : w - v;
      return <g key={m.name + i} className={m.name === focus ? 'lab on' : 'lab'} style={{ color: hidden ? 'var(--cream)' : colourOf(m.name, m.group) }}
        role={onPick && 'button'} onPointerEnter={() => onFocus?.(m.name)} onPointerLeave={() => onFocus?.('')} onPointerDown={e => e.stopPropagation()} onClick={() => onPick?.(m.name)} onWheel={e => onWheel?.(Math.sign(e.deltaY))}>
        <title>{hidden ? `${no}. Click to see the name` : m.name}</title>
        {(mode !== 'points' || (asked === 'names' && m.name === focus)) && <>
          <polyline points={col ? `${X(edge)},${y - row * .36} ${X(edge)},${y + row * .36}` : ''} />
          <polyline points={`${X(edge)},${y} ${col ? `${X(edge + 12)},${y} ` : ''}${m.x},${m.y}`} />
          {!col && <rect className="pill" x={left ? 24 : w - 32 - text.length * fs * .52} y={y - fs * .62} width={text.length * fs * .52 + 8} height={fs * 1.3} rx={3} />}
          <text x={col ? X(edge - 6) : X(28)} y={y + size * .34} fontSize={fs} textAnchor={left === !!col ? 'end' : 'start'}>{two ? [full.slice(0, cut), full.slice(cut + 1)].map((t, q) => <tspan key={q} x={X(edge - 6)} y={y + (q ? 10.5 : -2)}>{t}</tspan>) : text}</text>
        </>}
        <circle className="hit" cx={m.x} cy={m.y} r={9} /><circle cx={m.x} cy={m.y} r={mode === 'points' ? 4 : 2.5} />
      </g>;
    });
  })}</svg>;
}
