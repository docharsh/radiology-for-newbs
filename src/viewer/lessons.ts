// What each tool does, its shortcut, and when it helps while reporting.
import type { ModalityId } from '../catalog';
export type ToolId = 'StackScroll' | 'WindowLevel' | 'Zoom' | 'Pan' | 'Length' | 'Bidirectional' | 'Angle' | 'CobbAngle' | 'Probe' | 'EllipticalROI' | 'ArrowAnnotate' | 'Magnify' | 'Crosshairs' | 'Triangulate';
export interface Lesson { name: string; key?: string; how: string; report: string; tryIt: string }
export const TOOLS: Record<ToolId, Lesson> = {
  StackScroll: { name: 'Scroll', key: 'S', how: 'Turn the mouse wheel, drag up or down, or press the arrow keys. Page Up and Page Down move ten slices.', report: 'Follow a tubular structure through several slices before you name it. A vessel continues, a node does not.', tryIt: 'Follow the aorta from the top of the study to the bottom without losing it.' },
  WindowLevel: { name: 'Window', key: 'W', how: 'Drag left or right for width (contrast) and up or down for level (brightness). Number keys pick a preset.', report: 'Read every study on more than one window. A narrow window separates soft tissues, and a wide one shows bone and lung.', tryIt: 'Switch between the presets on one slice and note what disappears each time.' },
  Zoom: { name: 'Zoom', key: 'Z', how: 'Drag up or down. The right mouse button always zooms.', report: 'Enlarge small structures before you measure them, because caliper placement is more accurate.', tryIt: 'Zoom in on one vertebra until you can see the trabeculae, then press R to reset.' },
  Pan: { name: 'Pan', key: 'P', how: 'Drag the image. The middle mouse button always pans.', report: 'Keep the region you are reading in the centre of the screen after you zoom.', tryIt: 'Zoom in, then pan around the outer edge of the body looking only at the soft tissues.' },
  Length: { name: 'Length', key: 'L', how: 'Click and drag from one edge to the other.', report: 'Say which plane and slice you measured in, so the next reader can repeat it.', tryIt: 'Measure the widest diameter of the aorta, perpendicular to its long axis.' },
  Bidirectional: { name: 'Two axes', key: 'B', how: 'Drag the long axis. The short axis is drawn for you and can be adjusted.', report: 'Used for lesions and lymph nodes. Nodes are judged on their short axis.', tryIt: 'Measure any small round structure and compare its long and short axes.' },
  Angle: { name: 'Angle', key: 'A', how: 'Click the first end and the corner, then move the mouse: the angle updates as the second arm follows it. Click to fix it. Drag any end afterwards to adjust it.', report: 'Used for fracture angulation and joint alignment.', tryIt: 'Switch to the sagittal plane and measure the angle between two neighbouring endplates.' },
  CobbAngle: { name: 'Cobb angle', key: 'C', how: 'Draw one line along each endplate. The lines do not need to meet.', report: 'Used for scoliosis on a coronal view and for kyphosis on a sagittal view.', tryIt: 'In the sagittal plane, draw a line on the top of one vertebra and the bottom of another.' },
  Probe: { name: 'HU point', key: 'H', how: 'Click to drop a point. It shows its pixel position and Hounsfield value. Drop as many as you like, and drag one to read a new spot.', report: 'A quick check only. One pixel is noisy, so use a region when the number matters.', tryIt: 'Compare fat, muscle, fluid and bone in one slice.' },
  EllipticalROI: { name: 'HU region', key: 'E', how: 'Drag an ellipse inside the structure. The mean, SD and area update as you draw. Drag an edge point to reshape it or the middle to move it.', report: 'The mean tells you the tissue and the standard deviation tells you the noise. Simple fluid is about 0 to 20 HU and fat is about -100 HU.', tryIt: 'Place a region in the liver and another in the spleen, then compare the means.' },
  ArrowAnnotate: { name: 'Arrow', key: 'T', how: 'Drag from the label position to the finding, then type the text.', report: 'Mark the key image so the referring team can find what you described.', tryIt: 'Mark a structure you are unsure of, and come back to it after the quiz.' },
  Magnify: { name: 'Magnifier', key: 'M', how: 'Hold the mouse button and move over the image.', report: 'A fast look at a small detail without losing your place in the whole image.', tryIt: 'Run the magnifier along the cortex of a bone and look for a break in the line.' },
  Triangulate: { name: 'Triangulate', key: 'G', how: 'Opens a second series beside this one, or the other two planes if the study has one series. Move the mouse over one view and a green cross marks the same point in the others, which jump to that slice.', report: 'Use it to find a finding from one series or plane in another, such as a nodule on thin and thick slices, or a lesion on axial and coronal.', tryIt: 'Pick a different series or plane in the second view, then point at one small structure and check the cross lands on it.' },
  Crosshairs: { name: 'Crosshair', key: 'X', how: 'Works in the three-plane layout. Drag the centre to move all three planes together.', report: 'Confirm every finding in a second plane. A true lesion is present in all three.', tryIt: 'Put the crosshair on a kidney or a vertebra and read it in all three planes.' },
};
/** MRI has no fixed brightness scale, so some lessons differ. */
const MRI: Partial<Record<ToolId, Partial<Lesson>>> = {
  StackScroll: { tryIt: 'Follow one vessel or tendon through the study without losing it. Then change the series and follow it again.' },
  WindowLevel: { report: 'MRI brightness has no fixed unit, so no preset fits every scan. Adjust until muscle looks mid-grey, and use the same settings on both sides before you compare them.', tryIt: 'Pick Dark structures and look at tendons, ligaments or cortex. Then go back to Balanced.' },
  Zoom: { tryIt: 'Zoom in on one joint, disc or ventricle until you can see its edge clearly, then press R to reset.' },
  Length: { tryIt: 'Measure the widest part of any vessel, perpendicular to its long axis.' },
  Probe: { name: 'Signal point', how: 'Click a point to read its signal.', report: 'The number has no unit and changes from scan to scan. Only compare points inside the same series.', tryIt: 'Compare fat, muscle and fluid in one slice. Change the series and compare them again.' },
  EllipticalROI: { name: 'Signal region', how: 'Drag an ellipse inside the structure. Keep clear of its edges.', report: 'Compare the mean with a neighbour in the same slice, such as liver with spleen or marrow with muscle. Say brighter or darker than that tissue, because the number alone means nothing.', tryIt: 'Place one region in muscle and one in the structure you are reading, then compare the means.' },
  Crosshairs: { tryIt: 'Put the crosshair on one small structure and read it in all three planes.' },
};
/** Ultrasound pictures are single views and short clips, stored with the brightest echo near 1000. */
const USG: Partial<Record<ToolId, Partial<Lesson>>> = {
  StackScroll: { how: 'In a clip, turn the mouse wheel or press the arrow keys to step through the frames. Change the view with the View menu.', report: 'Real-time scanning is the strength of ultrasound. Step through a clip frame by frame to follow a duct or vessel.', tryIt: 'Open a clip and step slowly through it, following one vessel from frame to frame.' },
  WindowLevel: { name: 'Gain and contrast', report: 'The sonographer set the brightness (gain) while scanning. Windowing here only changes how the stored picture is shown, so it cannot bring back echoes that were not recorded. Colour Doppler pictures keep their own colours.', tryIt: 'Make the picture darker until only the brightest echoes remain, such as stones, bone and the diaphragm.' },
  Zoom: { tryIt: 'Zoom in on the gallbladder wall or a kidney edge until you can see its layers, then press R to reset.' },
  Length: { how: 'Click and drag from one edge to the other. The scale comes from the scanner.', report: 'Measure ducts inner wall to inner wall and organs along their longest axis. Say which view you measured in.', tryIt: 'Measure the length of a kidney on a long view, then compare it with the number the sonographer recorded.' },
  Probe: { name: 'Echo point', how: 'Click a point to read its brightness on this picture.', report: 'The number has no unit. Only compare points on the same picture.', tryIt: 'Compare bile, liver and the bright wall of the diaphragm.' },
  EllipticalROI: { name: 'Echo region', how: 'Drag an ellipse inside the structure. Keep clear of its edges.', report: 'Compare tissues at the same depth on one picture: the liver should be as bright as or a little brighter than the kidney cortex. A much brighter liver suggests fat, and a kidney brighter than the liver suggests kidney disease.', tryIt: 'Place one region in the liver and one in the kidney cortex next to it and compare the means.' },
};
/** Radiographs are single projections, stored with the densest structure (bone, metal) near 1000. */
const XRAY: Partial<Record<ToolId, Partial<Lesson>>> = {
  StackScroll: { how: 'A radiograph is one picture. Change the view (for example frontal and lateral) with the View menu.', report: 'Always look at a second view at right angles. A fracture or a mass can be hidden on one view.', tryIt: 'Switch between the two views and find the same structure on both.' },
  WindowLevel: { report: 'Brightness here has no fixed unit. Dark is air (low density) and white is bone or metal (high density). Narrow the window to look for a faint fracture line or a pneumothorax edge.', tryIt: 'Pick Bone detail and run your eye along every cortex, then pick Soft tissue and look at the fat planes.' },
  Zoom: { tryIt: 'Zoom in on one cortex until you can follow its line without a break, then press R to reset.' },
  Length: { how: 'Click and drag from one edge to the other.', report: 'A radiograph magnifies whatever is far from the detector, and these pictures have no calibrated scale, so lengths are only approximate. Compare sizes on the same picture, such as the heart against the chest.', tryIt: 'Measure the widest heart diameter and the widest inner chest diameter on the frontal chest view and divide one by the other.' },
  Probe: { name: 'Density point', how: 'Click a point to read its brightness on this picture.', report: 'The number has no unit. Only compare points on the same picture.', tryIt: 'Compare air in the lung, soft tissue and bone.' },
  EllipticalROI: { name: 'Density region', how: 'Drag an ellipse inside the structure. Keep clear of its edges.', report: 'Compare one side with the other on the same picture, such as the two lung bases.', tryIt: 'Place one region in each lung base and compare the means.' },
};
export const lessonFor = (t: ToolId, m?: ModalityId): Lesson => ({ ...TOOLS[t], ...(m === 'mri' ? MRI[t] : m === 'usg' ? USG[t] : m === 'xray' ? XRAY[t] : undefined) });
export interface Preset { name: string; level: number; width: number; use: string }
export const PRESETS: Record<string, Preset> = {
  brain: { name: 'Brain', level: 40, width: 80, use: 'Grey and white matter, ventricles' },
  subdural: { name: 'Subdural', level: 75, width: 215, use: 'Thin blood next to the skull' },
  stroke: { name: 'Stroke', level: 35, width: 35, use: 'Early loss of grey and white difference' },
  soft: { name: 'Soft tissue', level: 40, width: 400, use: 'Organs, muscles, nodes' },
  liver: { name: 'Liver', level: 80, width: 160, use: 'Subtle liver lesions' },
  mediastinum: { name: 'Mediastinum', level: 50, width: 350, use: 'Heart, vessels, nodes' },
  lung: { name: 'Lung', level: -600, width: 1500, use: 'Airways, vessels, lung tissue' },
  bone: { name: 'Bone', level: 450, width: 1800, use: 'Cortex, trabeculae, fractures' },
  sinus: { name: 'Sinus', level: 300, width: 2500, use: 'Thin sinus walls, mucosa against air' },
  temporal: { name: 'Temporal bone', level: 700, width: 4000, use: 'Ossicles, otic capsule, inner ear canals' },
  angio: { name: 'Angiogram', level: 250, width: 700, use: 'Contrast-filled arteries' },
  // MRI scans are stored with their bright tissue near 1000.
  mr: { name: 'Balanced', level: 500, width: 1000, use: 'First look at any series' },
  mrdark: { name: 'Dark structures', level: 200, width: 400, use: 'Tendons, ligaments, cortex, flow gaps' },
  mrbright: { name: 'Bright structures', level: 800, width: 700, use: 'Detail inside fluid and fat' },
  mrwide: { name: 'Low contrast', level: 600, width: 1200, use: 'FLAIR, and any picture that looks too bright' },
  // Ultrasound pictures are stored with the brightest echo near 1000.
  us: { name: 'As scanned', level: 500, width: 1000, use: 'The picture as the sonographer saw it' },
  usdark: { name: 'Darker', level: 600, width: 800, use: 'Bright echoes: stones, walls, calcium' },
  usbright: { name: 'Brighter', level: 350, width: 700, use: 'Faint echoes inside fluid and dark organs' },
  uscontrast: { name: 'More contrast', level: 450, width: 550, use: 'Subtle differences in liver and kidney texture' },
  // Radiographs are stored with the densest structure near 1000.
  xr: { name: 'As exposed', level: 500, width: 1000, use: 'The picture as it was taken' },
  xrbone: { name: 'Bone detail', level: 720, width: 560, use: 'Cortex, trabeculae, fracture lines' },
  xrsoft: { name: 'Soft tissue', level: 600, width: 700, use: 'Fat planes, lung edges, air in the bowel' },
  xrinvert: { name: 'Air detail', level: 250, width: 500, use: 'Faint air: pneumothorax edge, free gas' },
};
