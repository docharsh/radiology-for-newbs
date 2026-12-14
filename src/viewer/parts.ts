import type { Group } from '../cases';
/** Finer groups than the case files use, so a resident can switch on only veins or only air spaces. */
export type Part = 'Findings' | 'Organs' | 'Fluid spaces' | 'Air spaces' | 'Arteries' | 'Veins' | 'Bones' | 'Muscles';
export const PARTS: Part[] = ['Findings', 'Organs', 'Fluid spaces', 'Air spaces', 'Arteries', 'Veins', 'Bones', 'Muscles'];
export const PART_LABEL: Partial<Record<Part, string>> = { Arteries: 'Arteries and vessel pairs' };
export function partOf(name: string, group: Group): Part {
  if (group === 'Vessels') return /vein|vena|azygos|sinus|portal/i.test(name) ? 'Veins' : /atri|ventric/i.test(name) ? 'Organs' : 'Arteries';
  if (group !== 'Organs') return group as Part;
  if (/(lateral|third|fourth) ventricle|cistern|fissure(?! for)|(frontal|temporal) horn|thecal|cerebrospinal/i.test(name)) return 'Fluid spaces';
  return /bronch|trachea|carina|airway|(frontal|maxillary|sphenoid|ethmoid|paranasal|piriform) sinus|air cell|pharynx|vestibule/i.test(name) && !/renal|carotid|coronary/i.test(name) ? 'Air spaces' : 'Organs';
}
const SHADES: Record<Part, string[]> = {
  Findings: ['#ff3b3b', '#ff8a3d', '#ffd23f'],
  Organs: ['#e69a05', '#d35a9d', '#a9bf5c', '#b493e6', '#7fcf9a', '#dda58c'],
  'Fluid spaces': ['#8fd3ff', '#a9c4ff'], 'Air spaces': ['#cfd8dc', '#a8bcc4'],
  Arteries: ['#ff6f61', '#f28b6b'], Veins: ['#6fa3f5', '#8c8ff0'],
  Bones: ['#ecd2b4', '#c9ab84', '#fbeeda'], Muscles: ['#58b8be', '#3d9aa8', '#86d6cf'],
};
// Left and right share a colour, and neighbours in a study get different ones.
const given = new Map<string, string>(), used = {} as Record<Part, number>;
export function colourOf(name: string, group: Group) {
  const p = partOf(name, group), k = p + name.toLowerCase().replace(/\b(right|left)\b/g, '').replace(/\s+/g, ' ').trim();
  let c = given.get(k); if (!c) { const n = used[p] ?? 0; used[p] = n + 1; c = SHADES[p][n % SHADES[p].length]; given.set(k, c); }
  return c;
}
// Common organs keep the same colour in every study, whatever is opened first.
['Liver', 'Stomach', 'Spleen', 'Kidney', 'Pancreas', 'Gallbladder', 'Brainstem', 'Spinal cord', 'Cerebellar hemisphere', 'Colon', 'Oesophagus', 'Heart'].forEach(n => colourOf(n, 'Organs'));
