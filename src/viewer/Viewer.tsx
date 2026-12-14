import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Enums, eventTarget, type Types } from '@cornerstonejs/core';
import { Enums as ToolEnums } from '@cornerstonejs/tools';
import { MODALITIES, REGIONS } from '../catalog';
import { geometry, getPhotos, getStudy, listCases, type Level, type Photo as Shot, type Study } from '../cases';
import { Atlas } from './anatomy';
import { AXIS, download, filled, loadSeries, onFill, purge, Stage, start, volumeKey, type Pane, type Plane } from './engine';
import Find from './Find';
import Labels, { column, type Naming, type Placed } from './Labels';
import Lens from './Lens';
import Locator from './Locator';
import Photo from './Photo';
import { PARTS, PART_LABEL, partOf, type Part } from './parts';
import { lessonFor, PRESETS, TOOLS, type ToolId } from './lessons';
/** Tools that link views of one body, so they do nothing on single pictures such as ultrasound. */
const LINKED: ToolId[] = ['Crosshairs', 'Triangulate'];
import { ToolIcon } from './Icons';
import { progress as scores, saveScore, saveTicks, searchPattern, SHORTCUTS, ticks } from './extras';

type Layout = 'anatomy' | 'single' | 'planes' | 'compare';
type Tab = 'anatomy' | 'study';
/** `from` is another study shown beside this one, such as the normal case beside a pathology case. */
interface PaneSpec { id: string; plane: Plane; series: string; plain?: boolean; from?: Study }
const keyOf = (p: PaneSpec) => p.from ? '@' + p.series : p.series;
interface Quiz { target?: string; said?: string; ok?: boolean; right: number; asked: number; queue?: { level: number; name: string }[]; missed?: { level: number; name: string }[]; done?: boolean }
interface Readout { slice: number; total: number; world: number[]; marks: Placed[]; w: number; h: number; ends: [string, string, string, string] }
const MEASURE: ToolId[] = ['Length', 'Bidirectional', 'Angle', 'CobbAngle', 'Probe', 'EllipticalROI', 'ArrowAnnotate'];
const NAMING: [Naming, string][] = [['names', 'Names'], ['points', 'Points'], ['practice', 'Practice'], ['off', 'Off']];
/** Letters for the four edges, read from the camera so they stay right after a flip or turn. */
const ENDS = (up: number[], n: number[]): [string, string, string, string] => {
  const letter = (d: number[]) => { const a = [0, 1, 2].reduce((b, i) => Math.abs(d[i]) > Math.abs(d[b]) ? i : b, 0); return [['R', 'L'], ['A', 'P'], ['I', 'S']][a][d[a] > 0 ? 1 : 0]; }, neg = (d: number[]) => d.map(x => -x);
  const right = [up[1] * n[2] - up[2] * n[1], up[2] * n[0] - up[0] * n[2], up[0] * n[1] - up[1] * n[0]]; return [letter(up), letter(right), letter(neg(up)), letter(neg(right))];
};
const USUAL: Record<Plane, string> = { axial: 'ALPR', coronal: 'SLIR', sagittal: 'SPIA' };
const PLANES: Plane[] = ['axial', 'coronal', 'sagittal'];
/** The centre of a series, moved to a key slice. */
const middle = (s: Study, series: string, l: Level) => { const g = geometry(s, series), w = [0, 1, 2].map(i => g.origin[i] + g.dims[i] * g.spacing[i] / 2); w[AXIS[l.plane ?? 'axial']] = l.z; return w; };

export default function Viewer({ id }: { id: string }) {
  const [study, setStudy] = useState<Study>();
  const [error, setError] = useState('');
  const [progress, setProgress] = useState(0);
  const [loaded, setLoaded] = useState<string[]>([]);
  const [fill, setFill] = useState(1); // how much of the open series has arrived, while the rest loads behind the picture
  const [layout, setLayout] = useState<Layout>('single');
  const [plane, setPlane] = useState<Plane>('axial');
  const [series, setSeries] = useState('');
  const [second, setSecond] = useState(''); // the series beside it in Compare
  const [pace, setPace] = useState(0); // moving pictures: 0 stopped, 1 real speed, 3 slow
  const [tool, setTool] = useState<ToolId>('WindowLevel');
  const [preset, setPreset] = useState('');
  const [tab, setTab] = useState<Tab>('anatomy');
  const [naming, setNaming] = useState<Naming>('names');
  const [shown, setShown] = useState<string[]>([]); // names already uncovered in practice
  const [focus, setFocus] = useState('');
  const [found, setFound] = useState(''); // structure the search landed on
  const [tint, setTint] = useState(30);
  const [parts, setParts] = useState<Part[]>(PARTS.slice(0, 7));
  const [inverted, setInverted] = useState(false);
  const [slab, setSlab] = useState<{ mm: number; mode: 'avg' | 'max' | 'min' }>({ mm: 0, mode: 'avg' });
  const [read, setRead] = useState<Record<string, Readout>>({});
  const [hover, setHover] = useState('');
  const [level, setLevel] = useState(-1);
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [panel, setPanel] = useState(innerWidth > 900);
  const [other, setOther] = useState<Study>(); // the normal case of this region, for Compare
  const [normalId, setNormalId] = useState('');
  const [measured, setMeasured] = useState<number | null>(null);
  const [help, setHelp] = useState(false);
  const [ticked, setTicked] = useState<string[]>(() => ticks(id));
  const [mine, setMine] = useState('');
  const [model, setModel] = useState(false);
  const [photos, setPhotos] = useState<(Shot | null)[]>([]);
  const stage = useRef<Stage>(null);
  const atlases = useRef<Record<string, Atlas>>({});
  const outlines = useRef(new Map<string, Uint8Array>()); // by file, because series can share one
  const els = useRef<Record<string, HTMLDivElement | null>>({});
  const tints = useRef<Record<string, HTMLCanvasElement | null>>({});
  const search = useRef<HTMLInputElement>(null);
  const active = useRef('a');
  const away = useRef(false); // the photograph was put away for a slice that has none
  const hushed = useRef(false); // names were cut to points for a clear comparison
  const before = useRef<Layout>('single'); // layout to return to after a quiz
  const cross = useRef<number[]>(null); // the point the resident is reading, kept when the plane or layout changes

  /** Fetch one series with the names that belong to it. */
  const bring = async (s: Study, sid: string, tell: (f: number) => void, key = sid, at?: number) => {
    const q = s.series.find(x => x.id === sid)!, lab = q.labels ?? s.labels, need = lab && !outlines.current.has(s.id + lab.file), total = q.bytes + (need ? lab.bytes : 0); let a = 0, b = 0;
    await Promise.all([loadSeries(s, q, f => { a = f * q.bytes; tell((a + b) / total); }, at),
      need && download(`/cases/${s.id}/${lab.file}`, lab.bytes, f => { b = f * lab.bytes; tell((a + b) / total); }).then(d => outlines.current.set(s.id + lab.file, new Uint8Array(d)))]);
    atlases.current[key] ??= new Atlas(s, sid, lab && outlines.current.get(s.id + lab.file));
  };
  // Load the study once.
  useEffect(() => {
    let gone = false;
    (async () => {
      try {
        start();
        const s = await getStudy(id), ph = await getPhotos(s); if (gone) return;
        // Open on the first key slice that has a photograph, unless the study is read in another plane.
        const beside = ph.some(Boolean) && !s.plane && innerWidth > 900, n = beside ? ph.findIndex(Boolean) : 0, l = s.levels[n], q = s.series.find(x => x.id === l?.series) ?? s.series[0];
        setPhotos(ph); if (beside) setLayout('anatomy');
        setStudy(s); setSeries(q.id); setPreset(l?.preset ?? (l?.series && q.preset) ?? s.presets[0]); setPlane(l?.plane ?? s.plane ?? 'axial'); if (l?.plane) cross.current = middle(s, q.id, l); if (s.region === 'upper' || s.region === 'lower' || s.modality === 'mri') setParts(PARTS); setSlab({ mm: s.slab ?? 0, mode: 'avg' }); setLevel(s.levels.length ? n : -1); document.title = `${s.title} | RfN`;
        // Start loading at the opening key slice, so it is the first to show.
        const g = geometry(s, q.id), at = l && (l.plane ?? 'axial') === 'axial' ? Math.round((l.z - g.origin[2]) / g.spacing[2]) : undefined;
        await bring(s, q.id, f => !gone && setProgress(f), q.id, at); if (gone) return;
        stage.current = new Stage(); setLoaded([q.id]);
        if (s.kind === 'pathology') listCases().then(all => { if (!gone) setNormalId(all.find(c => c.modality === s.modality && c.region === s.region && c.kind !== 'pathology')?.id ?? ''); });
      } catch (e) { if (!gone) setError(e instanceof Error ? e.message : String(e)); }
    })();
    return () => { gone = true; stage.current?.destroy(); stage.current = null; atlases.current = {}; outlines.current.clear(); purge(); };
  }, [id]);
  // Follow the series on screen as its remaining slices arrive.
  useEffect(() => { const v = study && series ? volumeKey(study.id, series) : ''; setFill(filled.get(v) ?? 1); return onFill((x, f) => { if (x === v) setFill(f); }); }, [study, series, loaded.length]);

  const specs = useMemo<PaneSpec[]>(() => {
    if (layout === 'planes') return PLANES.map((p, i) => ({ id: 'abc'[i], plane: p, series }));
    if (layout === 'compare') {
      // The normal case beside a pathology case: the view with the same name if it has one, else its first key slice.
      if (second === '@normal' && other) { const same = other.series.find(s => s.id === series), q = same ?? other.series.find(s => s.id === other.levels[0]?.series) ?? other.series[0]; return [{ id: 'a', plane, series }, { id: 'b', plane: (q.plane as Plane | undefined) ?? plane, series: q.id, from: other }]; }
      const alt = (study?.series.find(s => s.id === second && s.id !== series) ?? study?.series.find(s => s.id !== series))?.id;
      return [{ id: 'a', plane, series }, { id: 'b', plane, series: alt ?? series, plain: !alt }];
    }
    return [{ id: 'a', plane, series }];
  }, [layout, plane, series, second, study, other]);
  /** Tools that make sense here: no linked cursors on single pictures, and the Cobb angle only for the spine. */
  const fits = (t: ToolId) => !(study?.flat && LINKED.includes(t)) && !(t === 'CobbAngle' && study?.region !== 'spine');
  // A plain radiograph or a still ultrasound picture has one slice: the Scroll tool has nothing to do there.
  const oneSlice = specs.every(s => read[s.id]?.total === 1);
  useEffect(() => { if (oneSlice && tool === 'StackScroll') setTool('WindowLevel'); }, [oneSlice, tool]);

  // Colour the outlined regions, laid over the picture with the same zoom and position.
  const paint = useRef<(s: PaneSpec) => void>(() => {});
  paint.current = s => {
    const c = tints.current[s.id], v = stage.current?.vp(s.id), el = els.current[s.id], A = atlases.current[keyOf(s)]; if (!c || !v || !el || !study) return;
    const r = devicePixelRatio, w = Math.round(el.clientWidth * r), h = Math.round(el.clientHeight * r); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    const g = c.getContext('2d')!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); if (!A?.coloured) return;
    const at = v.getCamera().focalPoint!, lit = focus || found; if (quiz || s.plain || naming === 'off' || (!tint && !lit)) return;
    const im = A.paint(s.plane, at, parts, naming === 'practice' && !shown.includes(lit) ? '' : lit, tint / 100); if (!im) return;
    const G = geometry(s.from ?? study, s.series), a = AXIS[s.plane], i = a === 0 ? 1 : 0, j = a === 2 ? 1 : 2, pt = (x: number, y: number) => { const p = [...at] as Types.Point3; p[i] = G.origin[i] + (x - .5) * G.spacing[i]; p[j] = G.origin[j] + (y - .5) * G.spacing[j]; return v.worldToCanvas(p).map(q => q * r); };
    const o = pt(0, 0), x = pt(im.width, 0), y = pt(0, im.height), t = document.createElement('canvas'); t.width = im.width; t.height = im.height; t.getContext('2d')!.putImageData(im, 0, 0);
    g.setTransform((x[0] - o[0]) / im.width, (x[1] - o[1]) / im.width, (y[0] - o[0]) / im.height, (y[1] - o[1]) / im.height, o[0], o[1]); g.drawImage(t, 0, 0);
  };
  // Wide slices sit above their photograph, so the names keep a column of their own.
  const shots = photos.filter(p => !!p), wide = layout === 'anatomy' && shots.length > 0 && shots.reduce((t, p) => t + p.w / p.h, 0) / shots.length > 1.25;
  const room = useCallback(() => { const st = stage.current; if (!st || !study || (layout !== 'single' && layout !== 'anatomy')) return; const s = specs[0], el = els.current[s.id], a = AXIS[s.plane], i = a === 0 ? 1 : 0, G = geometry(study, s.series); if (el) st.fit(s.id, G.dims[i] * G.spacing[i], el.clientWidth - 2 * column(el.clientWidth) - 24); }, [study, layout, specs]);

  const update = useCallback((s: PaneSpec) => {
    const v = stage.current?.vp(s.id), el = els.current[s.id], A = atlases.current[keyOf(s)], S = s.from ?? study; if (!v || !el || !A || !S) return;
    const a = AXIS[s.plane], w = [...(cross.current ?? v.getCamera().focalPoint!)]; w[a] = v.getCamera().focalPoint![a]; if (cross.current) cross.current = w;
    const k = A.index(s.plane, w), N = geometry(S, s.series).dims[a], cine = !!S.series.find(x => x.id === s.series)?.ms, W = el.clientWidth, H = el.clientHeight;
    const marks = A.marks(s.plane, w).map(m => { const [x, y] = v.worldToCanvas(m.world); return { ...m, x, y }; }).filter(m => m.x > 0 && m.y > 0 && m.x < W && m.y < H);
    setRead(r => ({ ...r, [s.id]: { slice: a === 2 && !cine ? N - k : k + 1, total: N, world: w, marks, w: W, h: H, ends: ENDS(v.getCamera().viewUp!, v.getCamera().viewPlaneNormal!) } }));
    paint.current(s);
  }, [study]);

  // Build the panes whenever the layout changes.
  useEffect(() => {
    const st = stage.current; if (!st || !study || !loaded.length) return;
    let gone = false, due = 0; const off: (() => void)[] = [];
    // Names are placed one frame after the picture settles, so a resize cannot leave them behind.
    const later = () => { cancelAnimationFrame(due); due = requestAnimationFrame(() => { if (!gone) specs.forEach(update); }); };
    const at = cross.current ?? (study.levels[0] && middle(study, series, study.levels[0])); cross.current = null; // ignore the opening slices until the panes have moved
    (async () => {
      for (const s of specs) { const k = keyOf(s); if (!loaded.includes(k)) { setProgress(0); await bring(s.from ?? study, s.series, f => !gone && setProgress(f), k); if (gone) return; setLoaded(l => [...l, k]); } }
      await st.show(specs.map(s => ({ id: s.id, plane: s.plane, volumeId: volumeKey((s.from ?? study).id, s.series), el: els.current[s.id]! }) satisfies Pane));
      if (gone) return;
      room();
      for (const s of specs) {
        const el = els.current[s.id]!;
        for (const ev of [Enums.Events.IMAGE_RENDERED, Enums.Events.CAMERA_MODIFIED]) { el.addEventListener(ev, later); off.push(() => el.removeEventListener(ev, later)); }
      }
      go(at ?? st.vp('a').getCamera().focalPoint!);
      const p = PRESETS[preset || study.presets[0]]; st.voi(p.level, p.width); st.invert(inverted); st.slab(slab.mm, slab.mode);
      st.setTool(quiz ? null : tool === 'Crosshairs' ? 'WindowLevel' : tool);
      if (tool === 'Crosshairs') setTool('WindowLevel');
    })().catch(e => setError(String(e)));
    const ro = new ResizeObserver(() => { st.engine.resize(true, true); later(); }); specs.forEach(s => els.current[s.id] && ro.observe(els.current[s.id]!));
    return () => { gone = true; ro.disconnect(); off.forEach(f => f()); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [specs, loaded.length > 0, study]);

  // The Length tool reports each finished line, for the measuring exercise on key slices that have one.
  useEffect(() => {
    const f = (e: Event) => {
      const a = (e as CustomEvent<{ annotation?: { metadata?: { toolName?: string }; data?: { cachedStats?: Record<string, { length?: number }> } } }>).detail.annotation;
      if (a?.metadata?.toolName !== 'Length') return;
      setTimeout(() => { const v = Object.values(a.data?.cachedStats ?? {})[0]?.length; if (typeof v === 'number' && v > 0) setMeasured(v); }, 60);
    };
    const E = [ToolEnums.Events.ANNOTATION_COMPLETED, ToolEnums.Events.ANNOTATION_MODIFIED];
    E.forEach(x => eventTarget.addEventListener(x, f)); return () => E.forEach(x => eventTarget.removeEventListener(x, f));
  }, []);
  useEffect(() => setMeasured(null), [level]);
  const go = (w: ArrayLike<number>) => { cross.current = Array.from(w); stage.current?.goTo(cross.current as Types.Point3); };
  useEffect(() => { specs.forEach(s => paint.current(s)); }, [specs, focus, found, parts, tint, naming, shown, quiz]);
  const reset = () => { stage.current?.reset(); room(); };
  const pick = (t: ToolId) => {
    if (t === 'Crosshairs' && layout !== 'planes') { setLayout('planes'); setTool('WindowLevel'); return; }
    // Triangulation needs a second view: another series beside this one, or the other planes when there is only one series.
    if (t === 'Triangulate' && layout !== 'planes' && layout !== 'compare') { setQuiz(null); setLayout(study && study.series.length > 1 ? 'compare' : 'planes'); setTool(t); return; }
    setQuiz(null); setTool(t); stage.current?.setTool(t);
  };
  const usePreset = (p: string) => { setPreset(p); stage.current?.voi(PRESETS[p].level, PRESETS[p].width); };
  const move = useCallback((d: number) => { const ids = layout === 'compare' ? ['a', 'b'] : [active.current]; ids.forEach(i => stage.current?.vp(i) && stage.current.scroll(i, d)); }, [layout]);
  const openLevel = (i: number) => {
    const l = study!.levels[i], p = l.plane ?? 'axial', q = study!.series.find(x => x.id === l.series); setLevel(i); setPace(0);
    if (q && q.id !== series) setSeries(q.id);
    if (layout === 'anatomy' && p !== 'axial') { away.current = true; setLayout('single'); }
    else if (layout === 'single' && away.current && photos[i]) setLayout('anatomy');
    if (plane !== p && layout !== 'planes') setPlane(p);
    usePreset(l.preset ?? q?.preset ?? study!.presets[0]);
    const w = [...(read.a?.world ?? [0, 0, 0])]; w[AXIS[p]] = l.z; go(q && q.id !== series && study!.flat ? middle(study!, q.id, l) : w);
  };
  const openSeries = (sid: string) => {
    const s = study!.series.find(x => x.id === sid)!, i = study!.flat ? study!.levels.findIndex(l => l.series === sid) : -1; if (i >= 0) { openLevel(i); return; }
    setSeries(sid); if (s.preset) setPreset(s.preset); if (s.plane && layout !== 'planes') open(s.plane);
  };
  const changeSlab = (n: Partial<typeof slab>) => { const s = { ...slab, ...n }; setSlab(s); stage.current?.slab(s.mm, s.mode); };

  const open = (p: Plane) => { if (layout === 'anatomy' && p !== 'axial') setLayout('single'); setPlane(p); };
  const reveal = (n: string) => { if (naming === 'practice') setShown(shown.includes(n) ? shown.filter(x => x !== n) : [...shown, n]); else setFound(found === n ? '' : n); };
  const names = useMemo(() => loaded.includes(series) ? atlases.current[series]?.list() ?? [] : [], [loaded, series]);
  const has = useMemo(() => PARTS.filter(p => names.some(n => partOf(n.name, n.group) === p) || photos.some(x => x?.pins.some(n => partOf(n.name, n.group) === p))), [names, photos]);
  const seek = (q: string) => {
    const t = q.trim().toLowerCase(), n = t && (names.find(x => x.name.toLowerCase() === t) ?? names.find(x => x.name.toLowerCase().includes(t))); if (!n || quiz) return false;
    const at = atlases.current[series]?.find(n.name, plane); if (!at) return false;
    const p = partOf(n.name, n.group); if (!parts.includes(p)) setParts([...parts, p]); if (naming !== 'names') setNaming('names');
    setFocus(''); setFound(n.name); go(at); return true;
  };

  // Quiz: name a structure on this slice and ask the resident to click it.
  const visible = (r?: Readout) => (r?.marks ?? []).filter(m => parts.includes(partOf(m.name, m.group)));
  const ask = (q = quiz) => {
    const list = visible(read.a).filter(m => m.name !== q?.target && m.size > 60);
    if (!list.length) { setQuiz({ right: q?.right ?? 0, asked: q?.asked ?? 0 }); return; }
    setQuiz({ target: list[Math.floor(Math.random() * list.length)].name, right: q?.right ?? 0, asked: q?.asked ?? 0 });
  };
  const startQuiz = () => { before.current = layout; setLayout('single'); stage.current?.setTool(null); setTab('anatomy'); ask({ right: 0, asked: 0 }); };
  const stopQuiz = () => { setQuiz(null); setLayout(before.current); stage.current?.setTool(tool); };
  const worldAt = (s: PaneSpec, e: React.PointerEvent) => { const v = stage.current?.vp(s.id); if (!v) return; const b = els.current[s.id]!.getBoundingClientRect(); return v.canvasToWorld([e.clientX - b.left, e.clientY - b.top]); };
  const answer = (s: PaneSpec, e: React.PointerEvent) => {
    if (!quiz?.target || quiz.said || e.button) return; const w = worldAt(s, e); if (!w) return;
    // Outlined structures answer by area; structures with only a point count when the click is close to it.
    const b = els.current[s.id]!.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top;
    const near = (read[s.id]?.marks ?? []).map(m => ({ m, d: Math.hypot(m.x - x, m.y - y) })).filter(o => o.d < 30).sort((p, q) => p.d - q.d);
    const area = atlases.current[keyOf(s)]?.nameAt(s.plane, w), ok = area === quiz.target || near.some(o => o.m.name === quiz.target && o.d < 30);
    const said = ok ? quiz.target : area ?? near[0]?.m.name ?? 'an unlabelled area';
    const miss = ok || !quiz.queue ? quiz.missed : [...(quiz.missed ?? []), { level, name: quiz.target }];
    setQuiz({ ...quiz, said, ok, missed: miss, asked: quiz.asked + 1, right: quiz.right + (ok ? 1 : 0) });
  };
  /** Whole-case quiz: one question for each named structure on each key slice, up to twelve. */
  const startCaseQuiz = () => {
    if (!study) return; const all = study.levels.flatMap((l, i) => [...new Set(l.focus)].map(name => ({ level: i, name })));
    const pick = all.length > 12 ? all.filter((_, i) => i % Math.ceil(all.length / 12) === 0) : all; if (!pick.length) return;
    before.current = layout; setLayout('single'); stage.current?.setTool(null); setTab('anatomy'); setNaming('names');
    nextCase({ right: 0, asked: 0, queue: pick, missed: [] });
  };
  const nextCase = (q: Quiz) => {
    const [n, ...rest] = q.queue ?? [];
    if (!n) { if (study) saveScore(study.id, q.right, q.asked); setQuiz({ ...q, target: undefined, said: undefined, queue: [], done: true }); return; }
    openLevel(n.level); setQuiz({ ...q, target: n.name, said: undefined, ok: undefined, queue: rest });
  };

  // Moving pictures. Every pane follows the same frame, so two views beat together.
  const cine = study?.series.find(x => x.id === series)?.ms;
  useEffect(() => {
    if (!pace || !cine || !study) return; const g = geometry(study, series), n = cine.length; let k = Math.round(((cross.current?.[2] ?? 0) - g.origin[2]) / g.spacing[2]);
    const t = setInterval(() => { k = (k + 1) % n; go([cross.current?.[0] ?? 0, cross.current?.[1] ?? 0, g.origin[2] + k * g.spacing[2]]); }, (cine[n - 1] - cine[0]) / (n - 1) * pace);
    return () => clearInterval(t);
  }, [pace, cine, series, study]);

  useEffect(() => {
    const f = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).matches('input,textarea,select')) return;
      if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'z') { e.preventDefault(); stage.current?.clearMarks(); return; }
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const k = e.key.toLowerCase(), st = stage.current; if (!st || !study) return;
      const step: Record<string, number> = { arrowup: -1, arrowdown: 1, pageup: -10, pagedown: 10 };
      if (k in step) { e.preventDefault(); move(step[k]); return; }
      const n = +k; if (n >= 1 && n <= study.presets.length) { usePreset(study.presets[n - 1]); return; }
      if (k === ' ' && cine && !(e.target as HTMLElement).matches('button')) { e.preventDefault(); setPace(v => v ? 0 : 1); return; }
      if ((k === 'delete' || k === 'backspace') && st.removeOne()) { e.preventDefault(); return; }
      if (k === 'r') { reset(); return; }
      if (e.key === '?' || (k === '/' && e.shiftKey)) { setHelp(h => !h); return; }
      if (k === 'escape' && help) { setHelp(false); return; }
      if (k === '/') { e.preventDefault(); search.current?.focus(); return; }
      if (k === 'i') { setInverted(v => { st.invert(!v); return !v; }); return; }
      if (k === 'n') { setNaming(v => v === 'off' ? 'names' : 'off'); return; }
      const t = (Object.keys(TOOLS) as ToolId[]).find(x => TOOLS[x].key?.toLowerCase() === k); if (t && fits(t) && !(t === 'StackScroll' && oneSlice)) pick(t);
    };
    addEventListener('keydown', f); return () => removeEventListener('keydown', f);
  });

  if (error) return <main className="wait"><p>This study could not be opened. {error}</p><a href="#/">Back to the start</a></main>;
  const busy = !loaded.length || specs.some(s => !loaded.includes(keyOf(s)));
  const m = study && MODALITIES[study.modality], lesson = lessonFor(tool, study?.modality), P = PRESETS[preset], now = study?.series.find(x => x.id === series);
  const marksHere = visible(read.a);
  // Ultrasound readers think in gain and contrast, so the window is shown against the study's first preset.
  const gain = (p: { level: number; width: number }) => { const b = PRESETS[study!.presets[0]], g = Math.round((b.level - p.level) / b.width * 100); return `Gain ${g > 0 ? '+' : ''}${g}%  Contrast ${Math.round(b.width / p.width * 100)}%`; };
  // The photograph follows the scan: show the one for the nearest key slice and say how far away it is.
  const here = read.a?.world[2], chosen = study?.levels[level];
  const pictured = photos.flatMap((p, i) => p ? [i] : []);
  const near = !pictured.length ? -1 : photos[level] && (here === undefined || (chosen && Math.abs(chosen.z - here) < 1.5)) ? level
    : pictured.reduce((b, i) => Math.abs(study!.levels[i].z - (here ?? 0)) < Math.abs(study!.levels[b].z - (here ?? 0)) ? i : b);
  const gap = near >= 0 && here !== undefined ? Math.round(Math.abs(study!.levels[near].z - here)) : 0;
  return (
    <main className="viewer" onPointerMove={e => { if (focus && !(e.target as Element).closest('.lab')) setFocus(''); }} style={{ '--c': m?.color ?? 'var(--amber)' } as React.CSSProperties}>
      <header>
        <a className="brand" href="#/" title="Radiology for Newbs" aria-label="Radiology for Newbs, home">RfN</a>
        {study && <a className="back" href={`#/${study.modality}/${study.region}`}>{m!.name} {REGIONS[study.region].toLowerCase()}</a>}
        <h1>{study?.title}</h1>
        {names.length > 0 && <Find ref={search} names={names} value={found} disabled={!!quiz} onPick={seek} onClear={() => setFound('')} />}
        <div className="layouts" role="group" aria-label="Layout">
          {([...(shots.length ? [['anatomy', 'Real anatomy']] : []), ['single', study?.flat ? 'One view' : 'One plane'], ...(study?.flat ? [] : [['planes', 'Three planes']]), ['compare', 'Compare']] as [Layout, string][]).map(([l, n]) =>
            <button key={l} aria-pressed={layout === l} onClick={() => {
              away.current = false; if (quiz) stopQuiz();
              // Two series side by side are there to be compared, so start with points. Names are one click away.
              if (l === 'compare' && m?.name === 'MRI' && naming === 'names') { hushed.current = true; setNaming('points'); } else if (l !== 'compare' && hushed.current) { hushed.current = false; if (naming === 'points') setNaming('names'); }
              if (l === 'anatomy' && now?.plane && now.plane !== 'axial') openLevel(near); else if (l === 'anatomy' && plane !== 'axial') setPlane('axial'); setLayout(l); }}>{n}</button>)}
          {normalId && <button aria-pressed={second === '@normal' && layout === 'compare'} title="Show the normal case of this region beside this one" onClick={() => {
            if (second === '@normal' && layout === 'compare') { setSecond(''); setLayout('single'); return; }
            if (quiz) stopQuiz(); if (!other) getStudy(normalId).then(setOther); setSecond('@normal'); setLayout('compare'); }}>Normal beside it</button>}
          <button aria-pressed={panel} onClick={() => setPanel(!panel)}>Teaching panel</button>
          <button className="helpkey" aria-label="Keyboard and mouse shortcuts" title="Shortcuts (?)" onClick={() => setHelp(true)}>?</button>
        </div>
      </header>
      <div className="bar">
        <div role="group" aria-label="Window presets">{study?.presets.map((p, i) => <button key={p} aria-pressed={preset === p} title={`${PRESETS[p].use}. Key ${i + 1}`} onClick={() => usePreset(p)}>{PRESETS[p].name}</button>)}</div>
        {layout !== 'planes' && !study?.flat && <div role="group" aria-label="Plane">{PLANES.map(p => <button key={p} aria-pressed={plane === p} onClick={() => setPlane(p)}>{p[0].toUpperCase() + p.slice(1)}</button>)}</div>}
        {study && study.series.length > 1 && <div className="box" role="group" aria-label="Series">
          <label>{study.flat ? 'View' : 'Series'} <select value={series} onChange={e => { e.target.blur(); openSeries(e.target.value); }}>{study.series.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}</select></label>
          {study && layout === 'compare' && second !== '@normal' && study.series.length > 2 && <label>Beside it <select value={specs[1].series} onChange={e => { e.target.blur(); setSecond(e.target.value); }}>{study.series.filter(s => s.id !== series).map(s => <option key={s.id} value={s.id}>{s.name}</option>)}</select></label>}
        </div>}
        {cine && <div role="group" aria-label="Clip" className="clip"><button aria-pressed={pace === 1} title="Space bar" onClick={() => setPace(pace === 1 ? 0 : 1)}>{pace === 1 ? 'Pause' : 'Play'}</button><button aria-pressed={pace === 3} onClick={() => setPace(pace === 3 ? 0 : 3)}>{pace === 3 ? 'Pause' : 'Play slowly'}</button>
          <input type="range" aria-label="Frame" min={1} max={cine.length} value={read.a?.slice ?? 1} onChange={e => { setPace(0); const g = geometry(study!, series); go([cross.current?.[0] ?? 0, cross.current?.[1] ?? 0, g.origin[2] + (+e.target.value - 1) * g.spacing[2]]); }} /></div>}
        {!study?.flat && <div className="box" role="group" aria-label="Slab"><label>Slab <select value={slab.mm} onChange={e => { changeSlab({ mm: +e.target.value }); e.target.blur(); }}><option value={0}>Thin</option>{[5, 10, 20, 40].map(x => <option key={x} value={x}>{x} mm</option>)}</select></label>
          {slab.mm > 0 && <label>Show <select value={slab.mode} onChange={e => { changeSlab({ mode: e.target.value as 'avg' }); e.target.blur(); }}><option value="avg">Average</option><option value="max">Brightest (MIP)</option><option value="min">Darkest (MinIP)</option></select></label>}
        </div>}
      </div>
      <div className="rail"><nav className="tools" aria-label="Tools">
        {(Object.keys(TOOLS) as ToolId[]).filter(fits).map(t => <button key={t} aria-pressed={!quiz && tool === t} onClick={() => pick(t)} disabled={t === 'StackScroll' && oneSlice} title={t === 'StackScroll' && oneSlice ? 'This view is a single picture, so there is nothing to scroll. Use the View menu to change pictures.' : undefined}><ToolIcon name={t} /><span>{lessonFor(t, study?.modality).name}</span><kbd>{TOOLS[t].key}</kbd></button>)}
        <button aria-pressed={inverted} onClick={() => { setInverted(!inverted); stage.current?.invert(!inverted); }}><ToolIcon name="Invert" /><span>Invert</span><kbd>I</kbd></button>
        <button title="Swaps the sides of the picture. Check the edge letters" onClick={() => stage.current?.flip(true)}><ToolIcon name="FlipSide" /><span>Flip sideways</span></button>
        <button title="Turns the picture upside down. Check the edge letters" onClick={() => stage.current?.flip(false)}><ToolIcon name="FlipUp" /><span>Flip upright</span></button>
        <button title="Quarter turn. Check the edge letters" onClick={() => stage.current?.turn()}><ToolIcon name="Rotate" /><span>Rotate</span></button>
        <button onClick={reset}><ToolIcon name="Reset" /><span>Reset view</span><kbd>R</kbd></button>
        <button title="Clears every mark. To remove one, point at it and press Delete. Delete with the mouse elsewhere removes the last mark." onClick={() => stage.current?.clearMarks()}><ToolIcon name="Clear" /><span>Clear marks</span><i className="keys"><kbd>Ctrl</kbd><kbd>Z</kbd></i></button>
      </nav>
        {/* The lesson for the tool in use sits under the tool list and follows the tool. */}
        <section className="lesson" aria-live="polite" aria-label="Tool lesson">
          <h2>{lesson.name} <kbd>{lesson.key}</kbd></h2>
          <h3>How to use it</h3><p>{lesson.how}</p><h3>When you report</h3><p>{lesson.report}</p><h3>Try it now</h3><p>{lesson.tryIt}</p>
          {tool === 'WindowLevel' && study && <><h3>Presets for this study</h3><dl>{study.presets.map((p, i) => <div key={p}><dt>{i + 1}. {PRESETS[p].name}, W {PRESETS[p].width} L {PRESETS[p].level}</dt><dd>{PRESETS[p].use}</dd></div>)}</dl></>}
        </section>
      </div>
      {study && !busy && !study.flat && layout !== 'planes' && read.a && <Locator study={study} series={series} plane={plane} world={read.a.world} level={P.level} width={P.width} onMove={go} onOpen={open} />}
      <section className={`stage ${layout}${wide ? ' wide' : ''}`}>
        {specs.map(s => { const r = read[s.id], q = (s.from ?? study)?.series.find(x => x.id === s.series); return (
          <div className="pane" key={s.id} onPointerDown={e => { active.current = s.id; answer(s, e); }}
            onPointerMove={e => { if (e.buttons || quiz) return; const w = worldAt(s, e); setHover(w ? atlases.current[keyOf(s)]?.nameAt(s.plane, w) ?? '' : ''); }} onPointerLeave={() => setHover('')}>
            <div className={`view ${quiz ? 'asking' : ''}`} ref={e => { els.current[s.id] = e; }} onContextMenu={e => e.preventDefault()} />
            <canvas className="tint" ref={e => { tints.current[s.id] = e; }} />
            {tool === 'Magnify' && !quiz && <Lens key={s.id} host={() => els.current[s.id]} />}
            {r && <>
              {!quiz && !s.plain && <Labels marks={visible(r)} w={r.w} h={r.h} dim={MEASURE.includes(tool)} mode={naming} focus={focus || found} shown={shown} onFocus={setFocus} onPick={reveal} onWheel={d => { active.current = s.id; move(d); }} />}
              {quiz?.said && quiz.target && <Labels marks={r.marks.filter(x => x.name === quiz.target)} w={r.w} h={r.h} />}
              {r.ends.map((t, i) => <b key={i} className={`end e${i}${t === USUAL[s.plane][i] ? '' : ' turned'}`}>{q?.ends?.[t] ?? t}</b>)}
              <span className="info">{q?.ms ? `${q.name}, frame ${r.slice}/${r.total}, ${Math.round(q.ms[r.slice - 1] ?? 0)} ms` : `${study!.flat ? 'Slice' : s.plane[0].toUpperCase() + s.plane.slice(1)} ${r.slice}/${r.total}${s.from ? `, normal case: ${q!.name}` : study!.series.length > 1 ? `, ${q!.name}` : ''}`}</span>
              {P && <span className="info right">{study!.modality === 'usg' ? gain(P) : `W ${P.width} L ${P.level}`}</span>}
            </>}
          </div>); })}
        {layout === 'anatomy' && study && photos[near] && <Photo id={study.id} shot={photos[near]!} title={study.levels[near].name} mode={quiz ? 'off' : naming} parts={parts} focus={focus || found} shown={shown} onFocus={setFocus} onPick={reveal} onGo={() => openLevel(near)}
          away={plane !== 'axial' ? 'Photographs are axial. Go to the matching slice' : gap > 2 ? `${gap} mm from this level. Go to the matching slice` : ''} />}
        {!busy && fill < 1 && <div className="filling" role="status">Loading the other slices {Math.round(fill * 100)}%<progress value={fill} /></div>}
        {busy && <div className="loading"><p>Loading {study?.title ?? 'study'}</p><progress value={progress} /></div>}
        {help && <div className="help" role="dialog" aria-modal="true" aria-label="Shortcuts" onClick={() => setHelp(false)}>
          <div onClick={e => e.stopPropagation()}><h2>Shortcuts</h2><dl>{SHORTCUTS.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl><button className="main" autoFocus onClick={() => setHelp(false)}>Close</button></div>
        </div>}
        <output className="hover">{quiz || naming === 'practice' ? '' : hover}</output>
      </section>
      {panel && <aside>
        <button className="sheetclose" onClick={() => setPanel(false)}>Hide the teaching panel</button>
        <div className="tabs" role="tablist">{(['anatomy', 'study'] as Tab[]).map(t => <button key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)}>{{ anatomy: 'Anatomy', study: 'About this case' }[t]}</button>)}</div>
        {tab === 'anatomy' && study && <div className="body">
          {quiz?.done ? <div className="quiz">
            <p className="ask">You found <strong>{quiz.right} of {quiz.asked}</strong>.</p>
            {quiz.missed?.length ? <><p>Review the ones you missed:</p><ul className="missed">{quiz.missed.map(x => <li key={x.level + x.name}><button onClick={() => { setQuiz(null); setLayout(before.current); stage.current?.setTool(tool); openLevel(x.level); setFound(x.name); }}>{x.name}</button></li>)}</ul></> : <p className="ok">Every one right.</p>}
            <button className="main" onClick={startCaseQuiz}>Try the case again</button>
            <button onClick={stopQuiz}>End quiz</button>
          </div> : quiz ? <div className="quiz">
            {quiz.queue && <p className="tip">Case quiz: question {quiz.asked + (quiz.said ? 0 : 1)}, {quiz.queue.length} left after this.</p>}
            <p className="ask">{quiz.target ? <>Click the <strong>{quiz.target}</strong></> : 'Nothing to ask on this slice. Scroll to another level.'}</p>
            {quiz.said && <p className={quiz.ok ? 'ok' : 'no'}>{quiz.ok ? 'Correct.' : `That is ${quiz.said}. The ${quiz.target} is marked now.`}</p>}
            <p>{quiz.right} of {quiz.asked} correct</p>
            <button className="main" onClick={() => quiz.queue ? nextCase(quiz.said ? quiz : { ...quiz, asked: quiz.asked + 1, missed: [...(quiz.missed ?? []), { level, name: quiz.target! }] }) : ask()}>{quiz.queue ? (quiz.said ? 'Next question' : 'Skip this one') : quiz.said ? 'Ask another' : 'Skip this one'}</button>
            <button onClick={stopQuiz}>End quiz</button>
          </div> : <button className="main quizkey" onClick={startQuiz}><span aria-hidden="true" className="dot" />Quiz me on this slice</button>}
          {!quiz && study.levels.some(l => l.focus.length) && <button className="casequiz" onClick={startCaseQuiz}>Quiz me on the whole case{scores()[study.id] ? `, best ${scores()[study.id].best} of ${scores()[study.id].of}` : ''}</button>}
          <div className="keyhead"><h2>Key slices</h2>
            <button aria-label="Previous key slice" title="Previous key slice" disabled={level <= 0} onClick={() => openLevel(level - 1)}>‹</button>
            <button aria-label="Next key slice" title="Next key slice" disabled={level >= study.levels.length - 1} onClick={() => openLevel(level + 1)}>›</button>
          </div>
          <div className="keypick">
            <select aria-label="Key slice" value={level} onChange={e => { e.target.blur(); openLevel(+e.target.value); }}>
              {level < 0 && <option value={-1}>Choose a key slice ({study.levels.length})</option>}
              {study.levels.map((l, i) => <option key={l.name} value={i}>{i + 1}. {l.name}</option>)}
            </select>
          </div>
          <div className="levels">{study.levels.map((l, i) => level === i && <div key={l.name}><p>{l.note}</p>{l.focus.length > 0 && naming !== 'practice' && <p>Find: {l.focus.join(', ')}.</p>}{photos[i] && naming !== 'practice' && <p>In the photograph: {photos[i]!.note}</p>}{l.measure && !quiz && <div className="exercise"><p><strong>Measure it yourself.</strong> Choose Length (L) and measure {l.measure.what}.</p>{measured !== null ? <p className={Math.abs(measured - l.measure.mm) / l.measure.mm <= .1 ? 'ok' : 'no'}>{(measured / 10).toFixed(1)} cm. The sonographer recorded {(l.measure.mm / 10).toFixed(1)} cm, so yours is {Math.round(Math.abs(measured - l.measure.mm) / l.measure.mm * 100)}% {measured >= l.measure.mm ? 'longer' : 'shorter'}{Math.abs(measured - l.measure.mm) / l.measure.mm <= .1 ? ', within 10%. Good.' : '. Find the two ends again and redraw.'} {l.measure.normal}</p> : <p className="tip">Your answer appears here as soon as you finish the line.</p>}</div>}</div>)}</div>
          {[...new Set(specs.map(s => s.series))].map(x => study.series.find(s => s.id === x)).map(s => s?.about && <div key={s.id} className="about"><h2>{s.name}</h2><p>{s.about}</p>{s.plane && s.plane !== plane && layout !== 'planes' && <p className="tip">This series was scanned in the {s.plane} plane, so other planes look coarse.</p>}</div>)}
          {cine && !atlases.current[series]?.coloured && <p className="tip">Names belong to one frame of the clip. They hide on the other frames.</p>}
          {!quiz && <>
            <h2>Labels <kbd>N</kbd></h2>
            <div className="chips" role="group" aria-label="Labels">{NAMING.map(([k, t]) => <button key={k} aria-pressed={naming === k} onClick={() => { setNaming(k); setShown([]); setFound(''); }}>{t}</button>)}</div>
            {naming === 'practice' && <p className="tip">Name each number to yourself, then click it to check.</p>}
            {atlases.current[series]?.coloured ? <><label className="tintbar">Colour <input type="range" min={0} max={70} value={tint} onChange={e => setTint(+e.target.value)} /></label><p className="tip">Colour shows the outlines that came with the scan. They can miss part of an organ, so trust the picture over the colour. Structures with no outline have only a point.</p></> : loaded.length > 0 && <p className="tip">This scan has named points but no outlined regions, so there is no colour to show.</p>}
          </>}
          <h2>Structures</h2>
          <div className="parts">{[['All', has.every(p => parts.includes(p)), () => setParts(has.every(p => parts.includes(p)) ? [] : PARTS)] as const, ...has.map(p => [PART_LABEL[p] ?? p, parts.includes(p), () => setParts(parts.includes(p) ? parts.filter(x => x !== p) : [...parts, p])] as const)].map(([t, on, go]) =>
            <button key={t} role="switch" aria-checked={on} onClick={go}><span>{t}</span><i /></button>)}</div>
          {!quiz && naming !== 'practice' && <><h2>On this slice</h2><p>{marksHere.length ? [...new Set(marksHere.map(x => x.name))].join(', ') : 'No named structures here yet.'}</p></>}
          {!quiz && <><h2>Search pattern</h2><p className="tip">Look at each in turn and tick it off. Ticks are kept in this browser.</p>
            <ul className="pattern">{searchPattern(study.modality, study.region).map(p => <li key={p}><label><input type="checkbox" checked={ticked.includes(p)} onChange={() => { const n = ticked.includes(p) ? ticked.filter(x => x !== p) : [...ticked, p]; setTicked(n); saveTicks(study.id, n); }} /> {p}</label></li>)}</ul>
            {ticked.length > 0 && <button className="linkish" onClick={() => { setTicked([]); saveTicks(study.id, []); }}>Clear the ticks</button>}
            {study.report && <><h2>Write your report</h2>
              <textarea className="mine" rows={5} value={mine} onChange={e => setMine(e.target.value)} aria-label="Your report" placeholder="Findings, then a one-line conclusion" />
              <button onClick={() => setModel(!model)}>{model ? 'Hide the model report' : 'Compare with the model report'}</button>
              {model && <blockquote className="model">{study.report}</blockquote>}</>}</>}
        </div>}
        {tab === 'study' && study && <div className="body">
          <h2>{study.title}</h2><p>{study.summary}</p><h3>Contrast</h3><p>{study.contrast}</p>{study.kind === 'pathology' ? <><h3>Findings</h3><p>{study.findings}</p>{study.signs && <><h3>Signs to look for</h3><ul>{study.signs.map(x => <li key={x}>{x}</li>)}</ul></>}<h3>How to report it</h3><p>{study.report}</p><h3>About the patient and the reads</h3><p>{study.normality}</p></> : <><h3>Why it counts as normal</h3><p>{study.normality}</p></>}
          <p className="draft">Teaching draft. Names and notes have not been checked by a radiologist yet. Not for diagnosis.</p>
          <h3>Scan</h3><dl>{Object.entries(study.scan).map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
          {shots.length > 0 && <><h3>Anatomy photographs</h3><p>{shots[0].same ? 'They show the same donor as this CT, at the same levels.' : `They show a different person from this ${m!.name}, matched by level. Expect differences in build, age and position.`} The donor was a 59-year-old woman. Her body was frozen and photographed one thin slice at a time. The bright blue areas inside the body are filler in empty spaces, not anatomy.</p></>}
          <h3>Credits</h3>{study.credits.map(c => <p key={c.what}>{c.what}: {c.text} <a href={c.url} target="_blank" rel="noreferrer">Source</a>, {c.licence}.</p>)}
          {shots.length > 0 && <p>Anatomy photographs: Visible Human Project, female data set, courtesy of the U.S. National Library of Medicine. Cropped and labelled for teaching. <a href="https://www.nlm.nih.gov/research/visible/visible_human.html" target="_blank" rel="noreferrer">Source</a>, NLM terms.</p>}
        </div>}
      </aside>}
    </main>
  );
}
