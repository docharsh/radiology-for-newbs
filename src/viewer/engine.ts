import { cache, Enums, eventTarget, imageLoader, init as coreInit, RenderingEngine, setVolumesForViewports, utilities, volumeLoader, type Types } from '@cornerstonejs/core';
import * as cs from '@cornerstonejs/tools';
import { geometry, type Series, type Study } from '../cases';
import type { ToolId } from './lessons';

export type Plane = 'axial' | 'coronal' | 'sagittal';
export const AXIS: Record<Plane, 0 | 1 | 2> = { sagittal: 0, coronal: 1, axial: 2 };
const GROUP = 'readroom', ENGINE = 'readroom-engine';
const MB = cs.Enums.MouseBindings;
/** The linked cursor for triangulation, with a cross big enough to find at a glance in the other views. */
class TriangulateTool extends cs.ReferenceCursors {
  static toolName = 'Triangulate';
  constructor(props = {}) {
    super(props);
    const base = this.renderAnnotation;
    this.renderAnnotation = (ee: Types.IEnabledElement, svg: Parameters<typeof base>[1]) => {
      const done = base(ee, svg), me = this as unknown as { _elementWithCursor: HTMLDivElement | null; _currentCursorWorldPosition: Types.Point3 | null };
      const w = me._currentCursorWorldPosition, v = ee.viewport;
      if (!w || me._elementWithCursor === v.element) return done;
      const [x, y] = v.worldToCanvas(w), o = { color: MARK.idle, lineWidth: 2 }, a = 6, b = 20;
      const id = 'triangulate';
      cs.drawing.drawLine(svg, id, 'up', [x, y - b], [x, y - a], o); cs.drawing.drawLine(svg, id, 'down', [x, y + a], [x, y + b], o);
      cs.drawing.drawLine(svg, id, 'left', [x - b, y], [x - a, y], o); cs.drawing.drawLine(svg, id, 'right', [x + a, y], [x + b, y], o);
      return true;
    };
  }
}
const TOOL_CLASSES = [cs.StackScrollTool, cs.WindowLevelTool, cs.ZoomTool, cs.PanTool, cs.LengthTool, cs.BidirectionalTool, cs.AngleTool, cs.CobbAngleTool, cs.ProbeTool, cs.EllipticalROITool, cs.ArrowAnnotateTool, cs.CrosshairsTool, TriangulateTool];
/** Our names for tools whose library name differs. */
const NAME: Record<string, string> = {};
const round = (v: number, d = 1) => (Math.round(v * 10 ** d) / 10 ** d).toLocaleString('en', { maximumFractionDigits: d });
/** Units by modality: CT values are HU, MRI and ultrasound have none. */
const unit = (u: unknown) => (u === 'HU' ? ' HU' : '');
/** Marks are green while they sit on the image, and red while you draw, drag or select one, so it is clear which one the mouse will change. */
const MARK = { idle: 'rgb(155, 227, 90)', live: 'rgb(255, 82, 82)' };

let ready = false, lastTouched = '';
export function start() {
  if (ready) return;
  coreInit(); cs.init(); cache.setMaxCacheSize(3 * 1024 ** 3);
  // Slices are already in memory, so a request for one is answered from the cache.
  imageLoader.registerImageLoader('rr', id => ({ promise: Promise.resolve(cache.getImage(id)!) }) as never);
  TOOL_CLASSES.forEach(t => cs.addTool(t));
  // Change only the colours and type; the library's other defaults (text visibility, handle size) must stay.
  const S = cs.annotation.config.style, base = (S.getDefaultToolStyles() as { global?: object }).global;
  S.setDefaultToolStyles({ global: { ...base,
    color: MARK.idle, colorHighlighted: MARK.live, colorSelected: MARK.live, colorActive: MARK.live, colorLocked: MARK.idle,
    textBoxColor: MARK.idle, textBoxColorHighlighted: MARK.live, textBoxColorSelected: MARK.live, textBoxColorActive: MARK.live,
    lineWidth: '1.5', textBoxFontSize: '13px', textBoxFontFamily: 'inherit', textBoxBackground: '', textBoxLinkLineDash: '2,3', shadow: true, markerSize: '24',
  } } as never);
  const touch = (e: Event) => { lastTouched = (e as CustomEvent<{ annotation?: { annotationUID?: string } }>).detail.annotation?.annotationUID ?? lastTouched; };
  for (const ev of [cs.Enums.Events.ANNOTATION_COMPLETED, cs.Enums.Events.ANNOTATION_MODIFIED]) eventTarget.addEventListener(ev, touch);
  // For checking the tools from the browser console while developing.
  if (import.meta.env.DEV) Object.assign(window, { __cs: cs });
  ready = true;
}
type Stats = Record<string, number | number[] | string | boolean | undefined>;
const first = (d: { cachedStats: Record<string, Stats> }, id: string) => d.cachedStats[id] ?? {};
/** The words beside each mark, laid out the way a reading-room workstation shows them. */
const TEXT: Record<string, (d: { cachedStats: Record<string, Stats> }, id: string) => string[] | undefined> = {
  Probe: (d, id) => { const { index, value, modalityUnit } = first(d, id) as { index?: number[]; value?: number; modalityUnit?: string }; if (value === undefined || !index) return; return [`X: ${index[0]}  Y: ${index[1]}  ${unit(modalityUnit) ? 'HU' : 'Value'}: ${round(value, 0)}`]; },
  EllipticalROI: (d, id) => { const { mean, stdDev, area, areaUnit, modalityUnit } = first(d, id) as Record<string, number & string>; if (typeof mean !== 'number') return; return [`Mean: ${round(mean)}${unit(modalityUnit)}`, `SD: ${round(stdDev)}${unit(modalityUnit)}`, `Area: ${round(area)} ${areaUnit ?? 'mm²'}`]; },
  Angle: (d, id) => { const { angle } = first(d, id) as { angle?: number }; return angle === undefined || isNaN(angle) ? undefined : [`${round(angle)}°`]; },
  CobbAngle: (d, id) => { const { angle } = first(d, id) as { angle?: number }; return angle === undefined || isNaN(angle) ? undefined : [`${round(angle)}°`]; },
  Length: (d, id) => { const { length, unit: u } = first(d, id) as { length?: number; unit?: string }; return typeof length === 'number' ? [`${round(length)} ${u ?? 'mm'}`] : undefined; },
};

/** Download a packed file with progress, unpacking it in the browser. */
/** On the hosted site, files over the host's size limit are split into numbered parts (see scripts/split-large.mjs); parts.json lists them. */
let partList: Promise<Record<string, number>> | undefined;
const parts = (): Promise<Record<string, number>> => partList ??= fetch('/cases/parts.json').then(r => (r.ok ? r.json() : {}) as Promise<Record<string, number>>).catch(() => ({}));
async function body(url: string): Promise<ReadableStream<Uint8Array>> {
  const n = (await parts())[url];
  const one = async (u: string) => { const r = await fetch(u); if (!r.ok || !r.body) throw new Error(`Could not load ${u} (${r.status})`); return r.body; };
  if (!n) return one(url);
  let i = 0;
  // the parts are fetched one after another and joined into one stream
  return new ReadableStream<Uint8Array>({ async pull(ctl) {
    if (i >= n) { ctl.close(); return; }
    const rd = (await one(`${url}.${i++}`)).getReader();
    for (;;) { const { done, value } = await rd.read(); if (done) break; ctl.enqueue(value); }
  } });
}
export async function download(url: string, bytes: number, onProgress: (f: number) => void) {
  const b = await body(url);
  let got = 0;
  const count = new TransformStream<Uint8Array, Uint8Array>({ transform(c, ctl) { got += c.length; onProgress(Math.min(1, got / bytes)); ctl.enqueue(c); } });
  return new Response(b.pipeThrough(count).pipeThrough(new DecompressionStream('gzip') as unknown as TransformStream<Uint8Array, Uint8Array>)).arrayBuffer();
}

/** Voxel values by volume, for the small plane previews. */
export const scalars = new Map<string, Int16Array>();
/** Colour pictures, such as Doppler ultrasound, are stored as palette numbers. The palette of each volume, as r, g, b from 0 to 255. */
export const palettes = new Map<string, number[]>();
export const volumeKey = (study: string, series: string) => `rr:${study}/${series}`;
export async function loadSeries(study: Study, s: Series, onProgress: (f: number) => void) {
  const id = volumeKey(study.id, s.id);
  if (!cache.getVolume(id)) {
    const buf = await download(`/cases/${study.id}/${s.file}`, s.bytes, onProgress);
    if (cache.getVolume(id)) return id;
    const data = new Int16Array(buf), { dims, spacing, origin } = geometry(study, s.id), mr = study.modality !== 'ct'; scalars.set(id, data); if (s.palette) palettes.set(id, s.palette);
    volumeLoader.createLocalVolume(id, {
      scalarData: data, dimensions: dims, spacing, origin,
      direction: [1, 0, 0, 0, 1, 0, 0, 0, 1],
      metadata: { BitsAllocated: 16, BitsStored: 16, SamplesPerPixel: 1, HighBit: 15, PhotometricInterpretation: 'MONOCHROME2', PixelRepresentation: 1, Modality: study.modality === 'usg' ? 'US' : study.modality === 'xray' ? 'DX' : mr ? 'MR' : 'CT', ImageOrientationPatient: [1, 0, 0, 0, 1, 0], PixelSpacing: [spacing[1], spacing[0]], FrameOfReferenceUID: study.flat ? id : study.id, Columns: dims[0], Rows: dims[1], voiLut: [mr ? { windowWidth: 1000, windowCenter: 500 } : { windowWidth: 400, windowCenter: 40 }], VOILUTFunction: 'LINEAR' } as unknown as Types.Metadata,
    });
  }
  return id;
}
export const purge = () => { scalars.clear(); cache.purgeCache(); };

export interface Pane { id: string; plane: Plane; volumeId: string; el: HTMLDivElement }
export class Stage {
  engine = new RenderingEngine(ENGINE);
  group = cs.ToolGroupManager.createToolGroup(GROUP)!;
  panes: Pane[] = [];
  constructor() {
    TOOL_CLASSES.forEach(t => this.group.addTool(t.toolName, t === cs.ArrowAnnotateTool ? {
      getTextCallback: (done: (t: string) => void) => done(prompt('Label for this arrow') ?? ''),
    } : t === cs.ZoomTool ? { pinchToZoom: true, pan: true } : t === TriangulateTool ? { positionSync: true, displayThreshold: 1000 } : TEXT[t.toolName] ? { getTextLines: TEXT[t.toolName] } : undefined));
  }
  vp(id: string) { return this.engine.getViewport(id) as Types.IVolumeViewport; }
  async show(panes: Pane[]) {
    this.group.setToolDisabled(cs.CrosshairsTool.toolName);
    this.panes.forEach(p => this.group.removeViewports(ENGINE, p.id));
    this.panes = panes;
    const O = { axial: Enums.OrientationAxis.AXIAL, coronal: Enums.OrientationAxis.CORONAL, sagittal: Enums.OrientationAxis.SAGITTAL };
    this.engine.setViewports(panes.map(p => ({ viewportId: p.id, type: Enums.ViewportType.ORTHOGRAPHIC, element: p.el, defaultOptions: { orientation: O[p.plane], background: [0, 0, 0] as Types.Point3 } })));
    for (const p of panes) { await setVolumesForViewports(this.engine, [{ volumeId: p.volumeId }], [p.id]); this.group.addViewport(p.id, ENGINE); this.paint(p); }
  }
  /** Show a palette picture in its own colours: fixed range, no blending between neighbouring pixels. */
  paint(p: Pane) {
    const pal = palettes.get(p.volumeId), v = this.vp(p.id); if (!pal || !v) return; const name = 'rr-' + p.volumeId, n = pal.length / 3;
    if (!utilities.colormap.getColormap(name)) utilities.colormap.registerColormap({ name, Name: name, ColorSpace: 'RGB', RGBPoints: Array.from({ length: n }, (_, i) => [i, pal[3 * i] / 255, pal[3 * i + 1] / 255, pal[3 * i + 2] / 255]).flat() } as never);
    v.setProperties({ voiRange: { lower: 0, upper: n - 1 } }); v.setProperties({ colormap: { name } } as never); v.setProperties({ interpolationType: Enums.InterpolationType.NEAREST } as never); v.render();
  }
  /** Panes that show palette pictures keep their colours when the window or inversion changes. */
  grey(f: (v: Types.IVolumeViewport) => void) { this.panes.forEach(p => { const v = this.vp(p.id); if (v && !palettes.has(p.volumeId)) { f(v); v.render(); } }); }
  setTool(t: ToolId | null) {
    for (const c of TOOL_CLASSES) if (c !== cs.CrosshairsTool && c !== TriangulateTool) this.group.setToolPassive(c.toolName, { removeAllBindings: true });
    // The linked cursor answers every mouse move while it is on, so it is switched off completely otherwise.
    for (const c of [cs.CrosshairsTool, TriangulateTool]) this.group.setToolDisabled(c.toolName);
    const bind: Record<string, number[]> = { Pan: [MB.Auxiliary], Zoom: [MB.Secondary], StackScroll: [MB.Wheel] };
    if (t && t !== 'Magnify') (bind[t] ??= []).push(MB.Primary);
    // On a touch screen one finger uses the chosen tool, and two fingers pinch to zoom and move the picture.
    for (const [n, b] of Object.entries(bind)) this.group.setToolActive(NAME[n] ?? n, { bindings: [...b.map(mouseButton => ({ mouseButton })), ...(n === 'Zoom' ? [{ numTouchPoints: 2 }] : [])] });
    this.render();
  }
  voi(level: number, width: number) { this.grey(v => v.setProperties({ voiRange: { lower: level - width / 2, upper: level + width / 2 } })); }
  invert(on: boolean) { this.grey(v => v.setProperties({ invert: on })); }
  slab(mm: number, mode: 'avg' | 'max' | 'min') {
    const B = Enums.BlendModes;
    this.each(v => {
      v.setBlendMode(mm ? { avg: B.AVERAGE_INTENSITY_BLEND, max: B.MAXIMUM_INTENSITY_BLEND, min: B.MINIMUM_INTENSITY_BLEND }[mode] : B.COMPOSITE);
      if (mm) v.setSlabThickness(mm); else v.resetSlabThickness();
    });
  }
  /** Move every pane to a point, stopping on the nearest real slice so no picture is a blend of two. */
  goTo(to: Types.Point3) {
    this.panes.forEach(pane => {
      const v = this.vp(pane.id), vol = cache.getVolume(pane.volumeId); if (!v || !vol) return; const a = AXIS[pane.plane], p = [...to] as Types.Point3;
      p[a] = vol.origin[a] + Math.max(0, Math.min(vol.dimensions[a] - 1, Math.round((to[a] - vol.origin[a]) / vol.spacing[a]))) * vol.spacing[a];
      const c = v.getCamera(), n = c.viewPlaneNormal!, f = c.focalPoint!;
      const d = n[0] * (p[0] - f[0]) + n[1] * (p[1] - f[1]) + n[2] * (p[2] - f[2]);
      const mv = (a: Types.Point3): Types.Point3 => [a[0] + n[0] * d, a[1] + n[1] * d, a[2] + n[2] * d];
      v.setCamera({ focalPoint: mv(f), position: mv(c.position!) }); v.render();
    });
  }
  scroll(id: string, delta: number) { utilities.scroll(this.vp(id) as never, { delta, volumeId: this.panes.find(p => p.id === id)!.volumeId }); }
  reset() { this.each(v => { v.resetCamera({ resetPan: true, resetZoom: true, resetToCenter: false } as never); }); }
  /** Leave room beside the picture for the name columns. `mm` is the width of the picture. */
  fit(id: string, mm: number, room: number) {
    const v = this.vp(id), c = v.getCamera(), f = c.focalPoint!, n = c.viewPlaneNormal!, up = c.viewUp!;
    const r = [up[1] * n[2] - up[2] * n[1], up[2] * n[0] - up[0] * n[2], up[0] * n[1] - up[1] * n[0]], a = v.worldToCanvas(f), b = v.worldToCanvas([f[0] + r[0] * 100, f[1] + r[1] * 100, f[2] + r[2] * 100]);
    const wide = Math.hypot(b[0] - a[0], b[1] - a[1]) / 100 * mm; if (wide > room && room > 0) { v.setZoom(v.getZoom() * room / wide); v.render(); }
  }
  flip(sideways: boolean) { this.each(v => { const c = v.getCamera(); v.setCamera(sideways ? { flipHorizontal: !c.flipHorizontal } : { flipVertical: !c.flipVertical }); }); }
  turn() { this.each(v => { const c = v.getCamera(), n = c.viewPlaneNormal!, u = c.viewUp!; v.setCamera({ viewUp: [u[1] * n[2] - u[2] * n[1], u[2] * n[0] - u[0] * n[2], u[0] * n[1] - u[1] * n[0]] }); }); }
  clearMarks() { cs.annotation.state.removeAllAnnotations(); this.render(); }
  /** Remove one mark: the one under the mouse, or else the one drawn or moved last. Returns whether one went. */
  removeOne() {
    const all = cs.annotation.state.getAllAnnotations().filter(a => a.metadata?.toolName !== TriangulateTool.toolName);
    const hit = all.find(a => a.highlighted) ?? all.find(a => a.annotationUID === lastTouched) ?? all.at(-1);
    if (!hit?.annotationUID) return false;
    cs.annotation.state.removeAnnotation(hit.annotationUID); this.render(); return true;
  }
  each(f: (v: Types.IVolumeViewport) => void) { this.panes.forEach(p => { const v = this.vp(p.id); if (v) { f(v); v.render(); } }); }
  render() { if (this.panes.length) this.engine.renderViewports(this.panes.map(p => p.id)); }
  destroy() { cs.annotation.state.removeAllAnnotations(); cs.ToolGroupManager.destroyToolGroup(GROUP); this.engine.destroy(); }
}
