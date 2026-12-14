import type { ModalityId, RegionId } from './catalog';
export interface CaseEntry { id: string; modality: ModalityId; region: RegionId; title: string; summary: string; kind?: 'normal' | 'pathology'; finding?: string }
type Triple = [number, number, number];
export type PlaneId = 'axial' | 'coronal' | 'sagittal';
export interface Outlines { file: string; bytes: number; names: Structure[]; by: string }
export interface Series {
  id: string; name: string; file: string; bytes: number; preset?: string;
  /** Size and position, when the series does not share those of the study. */
  dims?: Triple; spacing?: Triple; origin?: Triple;
  /** What the series shows, the plane it was scanned in, and which pins belong to it. */
  about?: string; plane?: PlaneId; group?: string; labels?: Outlines;
  /** Moving pictures: the time of each frame in ms. Tilted views: edge letters to show in place of the usual ones. */
  ms?: number[]; ends?: Record<string, string>;
  /** Colour pictures: the values are palette numbers, and this lists r, g, b (0 to 255) for each. */
  palette?: number[];
}
/** A key slice. `z` is the position along the axis of its plane, which is axial unless stated. */
export interface Level { name: string; z: number; note: string; preset?: string; focus: string[]; plane?: PlaneId; series?: string;
  /** A measuring exercise: what to measure with the Length tool, the reference length in mm, and the usual range. */
  measure?: { what: string; mm: number; normal: string } }
export interface Structure { id: number; name: string; group: Group }
export interface Pin { name: string; group: Group; p: Triple; r?: number; in?: string }
export type Group = 'Organs' | 'Vessels' | 'Bones' | 'Muscles' | 'Findings';
export interface Study extends CaseEntry {
  dims: Triple; spacing: Triple; origin: Triple;
  series: Series[]; presets: string[]; contrast: string; normality: string;
  /** Pathology cases: what the scan shows, the report a resident should write, and the signs to look for. */
  findings?: string; report?: string; signs?: string[];
  labels?: Outlines;
  pins: Pin[]; levels: Level[]; slab?: number; plane?: PlaneId;
  /** Single tilted views, as in heart MRI, with no other planes to open. */
  flat?: boolean;
  scan: Record<string, string>;
  credits: { what: string; text: string; licence: string; url: string }[];
}
export interface Photo { file: string; w: number; h: number; note: string; same: boolean; pins: { name: string; group: Group; x: number; y: number }[] }
/** Size and position of one series. */
export const geometry = (s: Study, id: string) => { const q = s.series.find(x => x.id === id); return { dims: q?.dims ?? s.dims, spacing: q?.spacing ?? s.spacing, origin: q?.origin ?? s.origin }; };
const get = async <T,>(url: string): Promise<T> => {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.json();
};
let index: Promise<CaseEntry[]> | undefined;
export const listCases = () => (index ??= get<CaseEntry[]>('/cases/index.json').catch(() => []));
export const getStudy = (id: string) => get<Study>(`/cases/${id}/case.json`);
/** Photographs of real body slices, one per key slice, or null where none matches. Studies without them return an empty list. */
export const getPhotos = (s: CaseEntry) => get<(Photo | null)[]>(`/cases/${s.id}/photos.json`).catch(() => [] as (Photo | null)[]);
