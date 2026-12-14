import { forwardRef, useEffect, useId, useMemo, useRef, useState } from 'react';

interface Props { names: { name: string }[]; value: string; disabled?: boolean; onPick: (name: string) => boolean; onClear: () => void }

/** "Find a structure": a combobox whose list always opens in full on click, focus or the down arrow,
 so a second structure can be picked straight after the first without clearing the box. Typing filters the list. */
const Find = forwardRef<HTMLInputElement, Props>(function Find({ names, value, disabled, onPick, onClear }, ref) {
  const [text, setText] = useState(value), [typed, setTyped] = useState(false), [isOpen, setOpen] = useState(false), [active, setActive] = useState(0);
  const id = useId(), list = useRef<HTMLUListElement>(null), box = useRef<HTMLDivElement>(null);
  useEffect(() => { if (!typed) setText(value); }, [value, typed]);
  const shown = useMemo(() => {
    const q = typed ? text.trim().toLowerCase() : '';
    if (!q) return names;
    const starts = names.filter(n => n.name.toLowerCase().startsWith(q)), has = names.filter(n => !starts.includes(n) && n.name.toLowerCase().includes(q));
    return [...starts, ...has];
  }, [names, text, typed]);
  useEffect(() => { list.current?.children[active]?.scrollIntoView({ block: 'nearest' }); }, [active, isOpen]);
  const show = () => { if (disabled) return; const i = names.findIndex(n => n.name === value); setActive(Math.max(0, i)); setTyped(false); setOpen(true); };
  const pick = (n?: string) => { if (!n) return; if (onPick(n)) { setText(n); setTyped(false); setOpen(false); } };
  useEffect(() => {
    if (!isOpen) return;
    const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) { setOpen(false); setTyped(false); setText(value); } };
    addEventListener('pointerdown', away); return () => removeEventListener('pointerdown', away);
  }, [isOpen, value]);
  return (
    <div className="find" ref={box}>
      <input ref={ref} className="seek" role="combobox" aria-expanded={isOpen} aria-controls={id} aria-autocomplete="list" aria-label="Find a structure" placeholder="Find a structure"
        aria-activedescendant={isOpen && shown[active] ? `${id}-${active}` : undefined} disabled={disabled} value={text} autoComplete="off" spellCheck={false}
        onFocus={e => { e.currentTarget.select(); show(); }} onClick={() => { if (!isOpen) show(); }}
        onChange={e => { setText(e.target.value); setTyped(true); setActive(0); setOpen(true); if (!e.target.value) onClear(); }}
        onKeyDown={e => {
          if (e.key === 'ArrowDown') { e.preventDefault(); if (!isOpen) show(); else setActive(a => Math.min(shown.length - 1, a + 1)); }
          else if (e.key === 'ArrowUp') { e.preventDefault(); if (isOpen) setActive(a => Math.max(0, a - 1)); }
          else if (e.key === 'Enter') { e.preventDefault(); pick(isOpen ? shown[active]?.name : text); }
          else if (e.key === 'Escape') { e.preventDefault(); if (isOpen) { setOpen(false); setTyped(false); setText(value); } else { setText(''); onClear(); e.currentTarget.blur(); } }
          else if (e.key === 'Tab') setOpen(false);
        }} />
      {value && !isOpen && <button className="findclear" aria-label="Clear the structure" onClick={() => { setText(''); onClear(); }}>×</button>}
      {isOpen && <ul id={id} ref={list} role="listbox" className="findlist" aria-label="Structures">
        {shown.length ? shown.map((n, i) => <li key={n.name} id={`${id}-${i}`} role="option" aria-selected={i === active} className={n.name === value ? 'now' : undefined}
          onPointerDown={e => e.preventDefault()} onPointerMove={() => setActive(i)} onClick={() => pick(n.name)}>{n.name}</li>)
          : <li className="none" role="presentation">No structure with that name in this study</li>}
      </ul>}
    </div>
  );
});
export default Find;
