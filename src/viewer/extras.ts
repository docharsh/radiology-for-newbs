import type { ModalityId, RegionId } from '../catalog';

/** A review order for each kind of study, so nothing is skipped. Ticks are kept per case in the browser. */
const BASE: Record<RegionId, string[]> = {
  brain: ['Midline and symmetry', 'Grey and white matter', 'Ventricles and sulci', 'Basal cisterns', 'Posterior fossa', 'Skull and scalp', 'Sinuses and orbits'],
  headneck: ['Airway', 'Salivary glands', 'Thyroid', 'Vessels', 'Lymph nodes', 'Spaces of the neck', 'Bones and skull base'],
  spine: ['Alignment', 'Vertebral body height', 'Discs', 'Canal and cord', 'Posterior elements', 'Soft tissues around the spine'],
  thorax: ['Airway and trachea', 'Lungs, upper to lower zones', 'Pleura and costophrenic angles', 'Heart size and borders', 'Mediastinum and hila', 'Diaphragm and below it', 'Bones and soft tissues'],
  abdomen: ['Liver', 'Gallbladder and bile ducts', 'Pancreas', 'Spleen', 'Kidneys and adrenals', 'Bowel', 'Aorta and IVC', 'Bladder and pelvic organs', 'Free fluid or free gas', 'Bones'],
  upper: ['Alignment of the joints', 'Each bone, cortex by cortex', 'Joint spaces', 'Soft tissues and fat pads', 'Tendons and muscles'],
  lower: ['Alignment of the joints', 'Each bone, cortex by cortex', 'Joint spaces', 'Soft tissues and effusion', 'Tendons and muscles', 'Vessels'],
};
const OWN: Partial<Record<`${ModalityId}-${RegionId}`, string[]>> = {
  'usg-abdomen': ['Liver texture and size', 'Gallbladder wall and stones', 'Common bile duct width', 'Pancreas', 'Spleen length', 'Right kidney', 'Left kidney', 'Aorta', 'Bladder', 'Free fluid'],
  'usg-headneck': ['Thyroid size and texture', 'Each nodule: make-up, echo level, shape, edge, bright foci', 'Lymph nodes', 'Carotid and jugular vessels'],
  'usg-thorax': ['Chamber sizes', 'Wall thickness and motion', 'Valves', 'Pericardium', 'Pleural spaces'],
  'xray-thorax': ['Projection, rotation and inspiration', 'Airway and trachea', 'Lungs, upper to lower zones, side by side', 'Hila', 'Heart size and borders', 'Mediastinum', 'Costophrenic angles and diaphragm', 'Gas under the diaphragm', 'Bones', 'Soft tissues, lines and tubes'],
  'xray-abdomen': ['Bowel gas pattern', 'Bowel width (3-6-9 rule)', 'Free gas', 'Solid organ outlines', 'Calcification and stones', 'Bones', 'Lines and devices'],
  'xray-spine': ['Alignment lines', 'Vertebral body height', 'Disc spaces', 'Pedicles (frontal view)', 'Sacroiliac joints', 'Soft tissues'],
  'xray-headneck': ['Prevertebral soft tissue', 'Airway', 'Vertebral alignment', 'Mandible and teeth'],
  'xray-brain': ['Vault, both tables', 'Sutures and vascular grooves', 'Sella', 'Sinuses', 'Upper neck'],
  'xray-upper': ['Two views at right angles', 'Alignment of the joints', 'Each cortex', 'Joint spaces', 'Fat pads and soft tissues'],
  'xray-lower': ['Two views at right angles', "Shenton's line and neck cortices", 'Each cortex', 'Joint spaces', 'Effusion and soft tissues'],
};
export const searchPattern = (m: ModalityId, r: RegionId) => OWN[`${m}-${r}`] ?? BASE[r];

/** What the keys and the mouse do, for the ? sheet. */
export const SHORTCUTS: [string, string][] = [
  ['Left drag', 'The chosen tool'],
  ['Right drag', 'Zoom'],
  ['Middle drag', 'Pan'],
  ['Mouse wheel', 'Next or previous slice'],
  ['Two-finger pinch (touch)', 'Zoom and pan'],
  ['Up and Down arrows', 'One slice'],
  ['Page Up and Page Down', 'Ten slices'],
  ['1 to 9', 'Window presets'],
  ['S W Z P L B A C H E T G X M', 'Tools, as shown in the left rail'],
  ['I', 'Invert'],
  ['R', 'Reset the view'],
  ['N', 'Names on or off'],
  ['/', 'Find a structure'],
  ['Space', 'Play or pause a clip'],
  ['Delete', 'Remove the mark under the mouse, or the last one'],
  ['Ctrl Z', 'Clear every mark'],
  ['?', 'This sheet'],
  ['Esc', 'Close this sheet'],
];

/** Progress kept in this browser only. */
export interface Done { best: number; of: number; when: string }
const KEY = 'readroom-progress';
export const progress = (): Record<string, Done> => { try { return JSON.parse(localStorage.getItem(KEY) ?? '{}'); } catch { return {}; } };
export function saveScore(id: string, right: number, of: number) {
  const all = progress(), old = all[id];
  if (!old || right / of >= old.best / old.of) all[id] = { best: right, of, when: new Date().toISOString().slice(0, 10) };
  localStorage.setItem(KEY, JSON.stringify(all));
}
export const ticks = (id: string): string[] => { try { return JSON.parse(localStorage.getItem('readroom-ticks-' + id) ?? '[]'); } catch { return []; } };
export const saveTicks = (id: string, t: string[]) => localStorage.setItem('readroom-ticks-' + id, JSON.stringify(t));
