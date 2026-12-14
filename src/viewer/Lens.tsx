import { useEffect, useRef, useState } from 'react';

const SIZE = 220, POWER = 2.5;

/** Magnifier: hold the mouse button on the scan to enlarge what is under it. Cornerstone's own one does not run on volume views. */
export default function Lens({ host }: { host: () => HTMLElement | null | undefined }) {
  const out = useRef<HTMLCanvasElement>(null);
  const [at, setAt] = useState<[number, number] | null>(null);
  useEffect(() => {
    const el = host(); if (!el) return; let on = false;
    const draw = (e: PointerEvent) => {
      const src = el.querySelector('canvas'), dst = out.current; if (!src || !dst) return;
      const b = src.getBoundingClientRect(), k = src.width / b.width, x = e.clientX - b.left, y = e.clientY - b.top, part = SIZE / POWER * k;
      dst.width = dst.height = SIZE * devicePixelRatio;
      const g = dst.getContext('2d')!; g.fillStyle = '#000'; g.fillRect(0, 0, dst.width, dst.height);
      g.drawImage(src, x * k - part / 2, y * k - part / 2, part, part, 0, 0, dst.width, dst.height); setAt([x, y]);
    };
    const down = (e: PointerEvent) => { if (e.button) return; on = true; draw(e); };
    const move = (e: PointerEvent) => { if (on) draw(e); };
    const up = () => { on = false; setAt(null); };
    el.addEventListener('pointerdown', down); el.addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
    return () => { el.removeEventListener('pointerdown', down); el.removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); };
  // The pane stays the same for the life of this lens, so listen once.
  }, []);
  return <canvas ref={out} className="lens" hidden={!at} style={at ? { left: at[0] - SIZE / 2, top: at[1] - SIZE / 2, width: SIZE, height: SIZE } : undefined} />;
}
