import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { MODALITIES, PATHOLOGY, REGIONS, regionsFor, type ModalityId, type RegionId } from './catalog';
import { listCases, type CaseEntry } from './cases';
import { paintScan } from './scans';
import { progress } from './viewer/extras';
const Viewer = lazy(() => import('./viewer/Viewer'));

const useHash = () => {
  const [h, set] = useState(location.hash);
  useEffect(() => { const f = () => { set(location.hash); scrollTo(0, 0); }; addEventListener('hashchange', f); return () => removeEventListener('hashchange', f); }, []);
  return h.split('/').slice(1);
};
const vars = (color: string) => ({ '--c': color }) as React.CSSProperties;

/** Still at rest. While its card is hovered or focused the picture moves the way that modality does:
 CT scrolls a few slices, MRI turns from T1 to T2, the chest takes a breath, ultrasound speckle lives and the vessel fills with colour. */
/** 0 to 1 and back once per unit of p, resting at each end: a quick switch between two contrasts rather than a long grey blend. */
const hold = (p: number) => { p %= 1; const e = (x: number) => x * x * (3 - 2 * x); return p < .15 ? e(p / .15) : p < .55 ? 1 : p < .7 ? 1 - e((p - .55) / .15) : 0; };
function Scan({ kind }: { kind: string }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const cv = ref.current!, card = cv.parentElement!; paintScan(cv, kind);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    let raf = 0, on = false, t0 = 0, last = -1, amp = 0;
    const tick = (now: number) => {
      const t = (now - t0) / 1000; amp = on ? Math.min(1, amp + .08) : Math.max(0, amp - .08);
      const step = kind === 'ct' || kind === 'usg' ? Math.floor(t * (kind === 'ct' ? 7 : 10)) : Math.floor(t * 30);
      if (step !== last) { last = step;
        const s = kind === 'ct' ? [0, 1, 2, 1, 0, -1, -2, -1][step % 8] / 2 * amp
          : kind === 'usg' ? amp * (.5 + .5 * Math.sin(t * 7.5)) : kind === 'mri' ? amp * hold(t / 3.6) : amp * (.5 - .5 * Math.cos(t * 2.1));
        // CT: slices scroll, then the window flips to bone and back. X-ray: a short exposure flash at the start of each breath.
        const w = kind === 'ct' ? amp * hold(t / 4 + .75) : kind === 'xray' ? amp * Math.max(0, 1 - (t * 2.1 / (2 * Math.PI) % 1) * 4) : 0;
        paintScan(cv, kind, s, kind === 'usg' && amp ? step % 6 : 0, w); }
      if (on || amp > 0) raf = requestAnimationFrame(tick); else { paintScan(cv, kind); raf = 0; }
    };
    const start = () => { on = true; if (!raf) { t0 = performance.now(); last = -1; raf = requestAnimationFrame(tick); } };
    const stop = () => { on = false; };
    const ev: [string, () => void][] = [['pointerenter', start], ['pointerleave', stop], ['focus', start], ['blur', stop]];
    ev.forEach(([n, f]) => card.addEventListener(n, f));
    return () => { cancelAnimationFrame(raf); ev.forEach(([n, f]) => card.removeEventListener(n, f)); };
  }, [kind]);
  return <canvas ref={ref} aria-hidden="true" />;
}
const Landing = () => (
  <main>
    <header>
      <h1 className="brand home" tabIndex={0} aria-label="Radiology for noobs">
        {[['R', 'adiology'], ['F', 'or'], ['N', 'oobs']].map(([a, b]) =>
          <span key={a} className="w" aria-hidden="true"><b>{a}</b><i>{b}</i></span>)}
      </h1>
      <div className="author">
        <p className="byline">by Dr Harsh Kalode</p>
        <a className="linkedin" href="https://www.linkedin.com/in/doctorharsh" target="_blank" rel="noopener noreferrer" aria-label="Dr Harsh Kalode on LinkedIn" title="LinkedIn">
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.36V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>
        </a>
      </div>
    </header>
    <nav className="bands" aria-label="Modalities">
      {Object.entries(MODALITIES).map(([k, m]) => (
        <a key={k} className="band" href={`#/${k}`} style={vars(m.color)} aria-label={`${m.name}, ${m.full}`}>
          <Scan kind={k} /><span className="name">{m.name}</span><span className="full">{m.full}</span>
        </a>))}
    </nav>
    <footer className="home-foot"><a href="#/credits">Credits and licences</a></footer>
  </main>
);
type Credit = { id: string; title: string; modality: string; what: string; text: string; licence: string; url: string };
/** Every source used, grouped by licence. Some sources forbid commercial use, so the site is free and non-commercial. */
function Credits() {
  const [list, set] = useState<Credit[]>([]);
  useEffect(() => { fetch('/cases/credits.json').then(r => r.json()).then(set); }, []);
  const by = new Map<string, Credit[]>();
  list.forEach(c => by.set(c.licence, [...(by.get(c.licence) ?? []), c]));
  return (
    <main className="credits">
      <header className="top"><a className="brand" href="#/" title="Radiology for Newbs" aria-label="Radiology for Newbs, home">RfN</a></header>
      <h1>Credits and licences</h1>
      <p>Radiology for Newbs is a free, non-commercial teaching site. Every scan and picture comes from an openly licensed source, listed below with its licence. Some sources (the CQ500 head CT scans and others marked NC) allow only non-commercial use, and those marked SA must be shared under the same licence. Scans were trimmed, windowed and repacked for the web; labels, text and pins were added for teaching. Nothing here is for diagnosis.</p>
      {[...by].sort(([a], [b]) => a.localeCompare(b)).map(([lic, cs]) => (
        <section key={lic}><h2>{lic}</h2><ul>
          {cs.map((c, i) => <li key={c.id + i}><a href={`#/case/${c.id}`}>{c.title}</a>{c.what ? ` (${c.what.toLowerCase()})` : ''}: {c.text}{c.url && <> <a href={c.url} target="_blank" rel="noreferrer">Source</a></>}</li>)}
        </ul></section>))}
    </main>
  );
}
const SIDE = [
  { tag: 'ct-thorax-hrct', label: 'HRCT', title: 'HRCT: diffuse lung disease', intro: 'Thin-section lung imaging. Start with the normal scan, then compare each pattern with it.' },
  { tag: 'ct-headneck-pns', label: 'CT PNS', title: 'CT PNS: paranasal sinuses', intro: 'Thin bone-window CT of the sinuses. Learn the drainage pathways on the normal scan before reading disease.' },
  { tag: 'ct-headneck-temporal', label: 'CT temporal bone', title: 'CT temporal bone', intro: 'Sub-millimetre bone-window CT of the ear. Find each structure on both sides and compare.' },
  { tag: 'ct-abdomen-cect', label: 'CECT', title: 'CECT: contrast phases', intro: 'Contrast-enhanced abdomen. Learn what each phase shows on the normal scan, then read the cases that need contrast.' },
];
function Modality({ k, r }: { k: ModalityId; r: RegionId }) {
  const m = MODALITIES[k];
  const [cases, setCases] = useState<CaseEntry[]>([]);
  useEffect(() => { listCases().then(setCases); }, []);
  // HRCT (thin-section lung) under CT thorax and CECT (contrast phases) under CT abdomen get their own column.
  const mine = cases.filter(c => c.modality === k && c.region === r);
  const sides = SIDE.filter(s => s.tag.startsWith(`${k}-${r}`)).map(s => ({ ...s, list: mine.filter(c => c.id.includes(s.tag)) })).filter(s => s.list.length), hrct = sides.flatMap(s => s.list);
  const here = mine.filter(c => c.kind !== 'pathology' && !hrct.includes(c));
  const sick = mine.filter(c => c.kind === 'pathology' && !hrct.includes(c));
  const card = (c: CaseEntry) => <a key={c.id} className={c.kind === 'pathology' ? 'normal sick' : 'normal'} href={`#/case/${c.id}`}><strong>{c.title}{badge(c.id)}</strong><span>{c.summary}</span></a>;
  const done = progress(), badge = (id: string) => done[id] && <em className="badge" title={`Whole-case quiz, best score, ${done[id].when}`}>Quiz {done[id].best}/{done[id].of}</em>;
  const planned = PATHOLOGY[k][r].filter(p => !mine.some(c => c.finding === p));
  return (
    <main style={vars(m.color)}>
      <header>
        <a className="brand" href="#/" title="Radiology for Newbs" aria-label="Radiology for Newbs, home">RfN</a>
        <nav aria-label="Modalities">{Object.entries(MODALITIES).map(([j, x]) =>
          <a key={j} href={`#/${j}/${regionsFor(j as ModalityId).includes(r) ? r : regionsFor(j as ModalityId)[0]}`} style={vars(x.color)} aria-current={j === k ? 'page' : undefined}>{x.name}</a>)}</nav>
      </header>
      <div className="split">
        <nav aria-label="Regions"><ul className="regions">{regionsFor(k).map(j =>
          <li key={j}><a href={`#/${k}/${j}`} aria-current={j === r ? 'page' : undefined}>{REGIONS[j]}</a></li>)}</ul></nav>
        <section className="cases">
          <h1>{m.name} {REGIONS[r].toLowerCase()}</h1>
          <div className={hrct.length ? 'cols' : undefined}><div>
          <h2>Normal anatomy</h2>
          {here.map(c => <a key={c.id} className="normal" href={`#/case/${c.id}`}>
            <strong>{c.title}{badge(c.id)}</strong><span>{c.summary}</span></a>)}
          {!here.length && <p>The normal case for this region has not been added yet.</p>}
          {sick.length > 0 && <><h2>Pathology</h2>
          {sick.map(c => <a key={c.id} className="normal sick" href={`#/case/${c.id}`}>
            <strong>{c.title}{badge(c.id)}</strong><span>{c.summary}</span></a>)}</>}
          {planned.length > 0 && <><h2>{sick.length ? 'More pathology planned' : 'Pathology planned for this region'}</h2>
          <ul className="path">{planned.map(p => <li key={p}>{p}</li>)}</ul></>}
          </div>
          {hrct.length > 0 && <div className="hrct">{sides.map(s => <section key={s.tag} aria-label={s.label}><h2>{s.title}</h2>
          <p>{s.intro}</p>
          {s.list.map(card)}</section>)}</div>}</div>
        </section>
      </div>
    </main>
  );
}
export default function App() {
  const [a, b] = useHash();
  useEffect(() => { document.title = a === 'credits' ? 'Credits and licences | RfN' : a && a in MODALITIES ? `${MODALITIES[a as ModalityId].name} | RfN` : 'Radiology for Newbs'; }, [a]);
  const list = a && a in MODALITIES ? regionsFor(a as ModalityId) : [];
  const fixed = list.length && !list.includes(b as RegionId) ? list[0] : null;
  // A region this modality does not have (or none at all) falls back to its first region; say so in the address too.
  useEffect(() => { if (fixed) history.replaceState(null, '', `#/${a}/${fixed}`); }, [a, fixed]);
  if (a === 'credits') return <Credits />;
  if (a === 'case' && b) return <Suspense fallback={<p className="wait">Opening viewer</p>}><Viewer key={b} id={b} /></Suspense>;
  if (list.length) return <Modality k={a as ModalityId} r={fixed ?? b as RegionId} />;
  return <Landing />;
}
