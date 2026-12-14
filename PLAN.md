# ReadRoom: plan and status

## Run it
In this folder: `npm run dev`, then open http://127.0.0.1:5178

## Done: normal CT for all seven regions
| Region | Case | Source | Licence |
|---|---|---|---|
| Brain | Brain without contrast | TotalSegmentator s0103 | CC BY 4.0 |
| Head and neck | CT angiogram | Zenodo 15697196, case 141 | CC BY 4.0 |
| Spine | Whole spine | TotalSegmentator s0790 | CC BY 4.0 |
| Thorax | Chest, soft and sharp kernels | TCIA NLST, 213572 | CC BY 4.0 |
| Abdomen and pelvis | Upper abdomen, portal venous, 0.5 mm | TCIA Pancreas-CT 0044, outlines Zenodo 1169361 | CC BY 3.0, CC BY 4.0 |
| Abdomen and pelvis | Diaphragm to hip joints | TotalSegmentator s0790 | CC BY 4.0 |
| Upper limb | Shoulders | TotalSegmentator s0790 | CC BY 4.0 |
| Upper limb | Forearm, wrist and hand | TotalSegmentator s0790 | CC BY 4.0 |
| Lower limb | Hips and thighs | TotalSegmentator s0685 | CC BY 4.0 |
| Lower limb | Knee, leg, ankle and foot | NLM Visible Human, female | NLM Terms and Conditions (2019) |

Viewer: 13 tools, each with a short lesson, plus window presets, slabs with MIP and MinIP, three planes with crosshair, side-by-side compare, named anatomy, key slices with notes, and a quiz.

## Done: real anatomy beside the CT
- 73 key slices in the ten cases each have a matching photograph of a real body slice, with 639 names and a short note. "Real anatomy" opens first on wide screens, except the spine, which opens in the sagittal plane.
- Source: NLM Visible Human Project, female data set (NLM Terms and Conditions 2019, credited in each case). 67 photographs, 500 MB of originals in `data/raw/vhf-photos`, 9 MB of cropped copies in the site.
- The knee to foot photographs show the same person as the CT. All others show a different person, matched by level by eye.
- Limits: axial only, one older donor, mostly collapsed vessels and airways. No photograph shows a full bladder. The carotid branches and carotid canal are not named because they could not be identified with confidence.

## Done: CT viewer ideas from the reference recording
The recording shows the IMAIOS e-Anatomy brain CT. Only the way it works was borrowed, none of its pictures, names or outlines.
- Small previews of the other two planes, with a slice line to drag. Double-click a preview to open that plane (`Locator.tsx`).
- Names in columns on both sides, coloured by structure. Pointing at one lights it up and dims the rest (`Labels.tsx`).
- Switches for organs, fluid spaces, air spaces, arteries, veins, bones and muscles (`parts.ts`).
- Practice mode: numbers in place of names, click one to check. Points only, or labels off.
- Search for a structure (key `/`), which jumps to the slice where it is largest.
- Colour over outlined structures, with a strength slider. Only 5 of 10 cases have outlines: abdomen, abdomen and pelvis, spine, hips, shoulders. Outlines come from the source data and can be incomplete: the upper abdomen has none for the right kidney, and the pancreas in the abdomen and pelvis case is only partly covered.
- Flip and rotate. The edge letters follow the picture and turn magenta when it is not the usual way round.
- The slice being read is kept when the plane or layout changes.
- Left out: 3D skull, light mode, languages, screenshot button.

## Needs a radiologist
- Every name, note and key slice is a draft. Hand-placed names need the closest look.
- "Normal" is what the datasets say. It is not always right: s1121, s1151 and s0804 were listed as having no pathology and were rejected after looking at them (swollen thigh, groin collections, hip replacement).
- Gaps: no elbow. The hand is 1.5 mm and only good for orientation. The knee to foot case is from a donated body, without contrast.

## Done: normal MRI for six of seven regions
| Region | Case | Source | Licence |
|---|---|---|---|
| Brain | T1, T2, FLAIR, T2* | OpenNeuro ds005752, man of 22 | CC0 |
| Head and neck | Lower neck, T1 | SegThy MRI, volunteer 001 | CC BY |
| Spine | Skull base to L4, T1 and T2 | OpenNeuro ds005616, woman of 39 | CC0 |
| Thorax | Heart, moving pictures in six views and one stack | Stanford xt223hz2438, man of 49 | ODbL 1.0 |
| Abdomen and pelvis | Upper abdomen, T1 in and out of phase, T2 | CHAOS MR case 1, Zenodo 3431873 | CC BY-NC-SA 4.0, non-commercial |
| Abdomen and pelvis | Female pelvis, male pelvis, T2 | PelvicAtlas, Zenodo 23049974 | CC BY 4.0 |
| Lower limb | Left knee, five series | Open Knee(s) oks003, donated knee, woman of 25 | CC BY 4.0 |
| Upper limb | not added: no open scan described as normal was found | | |

- 63 key slices, 403 hand-placed names, and outlines for the abdomen, neck and pelvis. 30 key slices have a matching photograph, borrowed from the CT cases.
- Viewer: each series keeps its own size and position, key slices can be axial, coronal or sagittal and open the right series, Compare has a second series selector, the heart views play, and the tool lessons and window presets differ for MRI.
- Brightness is rescaled so bright tissue sits near 1000. It is not the scanner's own number. The spine was also evened along its length, and its T1 was shifted to line up with T2.
- Limits: the neck starts at the larynx, the spine stops at L4, the heart case is not a full chest MRI, and the knee is a trimmed laboratory specimen. The spine has a small bright spot in T10, most likely a harmless haemangioma, which the case text explains.

## CT pathology
Approved by Harsh on 2026-12-13 (about 4.5 GB of downloads, 05:43 UTC). Each case has findings, signs, a model report, key slices and labels. The readings for the TotalSegmentator scans are my own: that dataset gives only a category such as trauma or inflammation, so a radiologist must check them.

| Region | Case | Source | Licence |
|---|---|---|---|
| Brain | Six bleeds (EDH, SDH, SAH, ICH, IVH, mixed) | CQ500 | CC BY-NC-SA 4.0 |
| Head and neck | Deep neck abscess with IJV not filling | TotalSegmentator s0925 | CC BY 4.0 |
| Spine | T12 compression fracture with vacuum cleft | VerSe 2019 verse026 | CC BY-SA 4.0 |
| Thorax | Spiculated lung nodule | LIDC-IDRI 0001 | CC BY 3.0 |
| Thorax | Aortic dissection, type B | TotalSegmentator s0654 | CC BY 4.0 |
| Thorax | Pneumothorax, pneumomediastinum, contusion | TotalSegmentator s0821 | CC BY 4.0 |
| Abdomen | Hepatocellular carcinoma | HCC-TACE-Seg HCC_001 | CC BY 4.0 |
| Abdomen | Renal tumour | C4KC-KiTS 00000 | CC BY 3.0 |
| Abdomen | Acute pancreatitis with collection | TotalSegmentator s0059 | CC BY 4.0 |
| Lower limb | Pelvic ring fracture | PENGWIN 036 | CC BY 4.0 |

- Not found in open data yet: pulmonary embolism, appendicitis, renal stone, rib and limb fractures (scaphoid, distal radius, humerus, tibial plateau, calcaneus), facial fractures, sinusitis. Nothing for the upper limb.
- 156 screening scans were looked at and deleted. Possible extras seen: s0508 (dissection with aneurysm), s0078 (possible bowel obstruction), s0815 (hip collection), s0712 (possible sacral insufficiency fractures).
- Code: `data/path_ready.py` (read and line up the scans and outlines), `data/path_cases.py` (text), `data/build_path.py` (pack). Bleeds: `data/bleed_cases.py`, `data/build_bleeds.py`.

## MRI pathology
Harsh asked for MRI pathology on 2026-12-13 ("start mri now") and pre-approved the download size at 07:06 UTC ("size is pre approved - download it"). One or two patients were taken from each source. Built with `data/mri_path_ready.py` (read, line up, trim, outlines), `data/mri_path_cases.py` (teaching text) and `data/build_mri_path.py` (pack).

| Case | Source | Licence |
|---|---|---|
| Glioblastoma, left temporal | UPenn-GBM 00019 via NCI Imaging Data Commons, AIMI radiologist-corrected outlines | CC BY 4.0 |
| Acute left MCA infarct | ISLES 2022 case 0081 | CC BY 4.0 |
| Multiple sclerosis | Mendeley MS dataset (Muslim 2022), patient 40 | CC BY 4.0 |
| Vestibular schwannoma | VS-SEG 001 (TCIA) | CC BY 4.0 |
| Oropharyngeal cancer with nodes | HNTS-MRG 2024 patient 99 | CC BY-NC 4.0 |
| L3-L4 disc extrusion | SPIDER patient 4 | CC BY 4.0 |
| Dilated and hypertrophic cardiomyopathy | ACDC patients 001 and 022 | CC BY-NC-SA 4.0, non-commercial research and teaching only |
| Prostate cancer, PI-RADS 4 | PROSTATEx 0031 with zone outlines | CC BY 3.0 |
| Sarcoma of the arm and of the thigh | Soft-tissue-Sarcoma STS_005 and STS_001 (TCIA) | CC BY 3.0 |

Limits:
- The MS files had no position data, so slice gap and pixel size are estimated and left and right are not confirmed. The case says so.
- Some readings (oropharynx subsite, MS T1 black holes, the prostate lesion on T2) are read from the images, not from the dataset. A radiologist should check all the text.
- Not built yet: breast cancer (Duke 001 and 005 downloaded), liver lesion (TCGA-LIHC scan showed no clear lesion), meningioma, knee and shoulder tears (no open dataset without an agreement or a no-derivatives licence).

## USG abdomen and pelvis

Harsh asked for normal and pathology ultrasound of the abdomen and pelvis on 2026-12-13 and pre-approved the download. All pictures come from the Clinical Ultrasound Image Repository (MONAI team, AWS open data), CC BY-NC 4.0, non-commercial use: https://registry.opendata.aws/clinical-ultrasound-image-data/. Raw zips are in data/raw/usg/cuir/zips (about 4 GB, 30 studies); the text is in data/usg_cases.py and data/build_usg.py packs it.

| Case | Study | Kind |
|---|---|---|
| Normal kidneys, liver and bladder | A178416 | normal |
| Normal pregnancy at 13 weeks | O6732 | normal |
| Gallstones | A10173 | pathology |
| Fatty liver | A10565 | pathology |
| Cirrhosis with a large spleen | A12126 | pathology |
| Liver cysts | A71855 | pathology |
| Simple renal cyst | A161518 | pathology |
| Solid renal mass | A12427 | pathology |
| Twin pregnancy | O1547 | pathology |

Ultrasound shows as single views and clips (flat mode). Colour Doppler is kept in colour as palette numbers. The pictures still carry the scanner's own labels and calipers; no patient names were found in them. Diagnoses come from the clinical record, so the renal mass and twin chorionicity rest partly on it.

Not built yet: hydronephrosis and ureteric stone (studies A10444 and A11412 were downloaded but show no clear dilatation), appendicitis, free fluid, normal second trimester (O2015, O1709 downloaded), early pregnancy failure (O5512).

## USG head and neck, thorax, upper limb, lower limb

Harsh asked on 2026-12-13 for normal and pathology ultrasound of the other regions (downloads pre-approved). The text is in data/usg_more.py; data/prep_usg.py prepares pictures that do not come from the clinical repository into data/raw/usg/prep.

| Region | Case | Source | Licence |
|---|---|---|---|
| Head and neck | Normal thyroid and neck vessels (3D sweep) | SegThy, TU Munich, volunteer 001 | CC BY |
| Head and neck | Benign thyroid nodule | TN5000 images 000152, 000153 (biopsy proven) | CC BY 4.0 |
| Head and neck | Malignant thyroid nodule | TN5000 images 000270, 000738 (biopsy proven) | CC BY 4.0 |
| Thorax | Normal echocardiogram | CUIR C152866 | CC BY-NC 4.0 |
| Thorax | Dilated cardiomyopathy | CUIR C9347 | CC BY-NC 4.0 |
| Thorax | Severe aortic stenosis | CUIR C7835 | CC BY-NC 4.0 |
| Thorax | Pleural effusion | CUIR A12938 | CC BY-NC 4.0 |
| Upper limb | Normal shoulder and arm | Wikimedia Commons (RSatUSZ; M. Haggstrom) | CC BY-SA 4.0; CC0 |
| Upper limb | Partial supraspinatus tear | Wikimedia Commons (RSatUSZ) | CC BY-SA 3.0 |
| Upper limb | Biceps rupture | Wikimedia Commons (M. Haggstrom) | CC0 |
| Lower limb | Normal femoral vein compression | ThrombUS+ dataset 1 (Zenodo) | CC BY 4.0 |
| Lower limb | Deep vein thrombosis | ThrombUS+; Commons (M. Haggstrom) | CC BY 4.0; CC0 |
| Lower limb | Baker cyst | Wikimedia Commons (Intermedichbo) | CC BY-SA 3.0 |
| Lower limb | Achilles tendon rupture | Wikimedia Commons (Hellerhoff) | CC BY-SA 3.0 |

Caveats: TN5000 and Commons pictures have no pixel size, so measurements there are approximate. Echo and limb pins follow standard anatomy and were placed by eye; the clips move, so a pin can drift off its structure on other frames. Downloaded but not used: echo C162892, C157393, C87418, C11012, C9860, C43957 (ASD), C151228, C117631, C4838, C6863; ThrombUS test set (no labels).

## X-ray, all regions
Built on 2026-12-13 after Harsh asked for "complete xray, both normal and pathologies" with downloads pre-approved. 25 cases from Wikimedia Commons pictures (CC0, CC BY, CC BY-SA, and public domain), credited in each case. Text is in `data/xray_cases.py`, cropping in `data/prep_xray.py`, pictures in `data/raw/xray/commons` (with `meta.json`), packed by `data/build_usg.py`.

| Region | Normal | Pathology |
|---|---|---|
| Skull | Lateral skull | Skull fracture, myeloma (lytic lesions) |
| Head and neck | Lateral neck (airway, prevertebral soft tissue) | Retropharyngeal swelling, mandibular fracture (OPG) |
| Spine | Lumbar spine AP and lateral | Compression fracture, ankylosing spondylitis |
| Thorax | Chest PA and lateral | Pneumothorax, heart failure, pleural effusion, lobar pneumonia |
| Abdomen | Supine abdomen | Small bowel obstruction, free gas, staghorn calculus |
| Upper limb | Shoulder (Grashey) and lateral elbow | Colles fracture, supracondylar fracture |
| Lower limb | Hip AP, knee AP and lateral | Neck of femur fracture, Weber B ankle fracture, knee osteoarthritis |

Limits:
- The pictures are JPEG or PNG copies, not DICOM, so the sizes on the Length tool are estimates (no calibrated scale), and window changes only stretch the 8-bit picture.
- Some pathology pictures carry the author's arrows. The compression fracture is a photograph of a film. The second effusion and consolidation pictures come from other patients.
- "Normal" pictures are teaching images whose uploader gives no diagnosis; no abnormality was seen.
- Still missing because Wikimedia kept refusing the downloads: scoliosis, shoulder dislocation, normal wrist and ankle. Epiglottitis and enlarged adenoids were dropped (pictures too poor).

## Bug list and teaching features (2026-12-13, from Harsh's two lists)

- A region that has no cases now changes the address too (for example #/usg/spine becomes #/usg/abdomen). The landing modality cards are labelled links.
- Scroll is greyed out and the S key does nothing on a single picture. Compare panes switch labels to points when narrow, and names sit on a dark backing.
- Tools fit the modality: no slice-linked tools on pictures, Cobb angle only on spine. Ultrasound shows Gain and Contrast instead of W/L. The air-space chip no longer catches the renal sinus.
- Measuring exercise: on views with a recorded measurement, draw a Length line and see how far you are from the sonographer's value and the normal range.
- Search pattern checklist per region (ticks saved in the browser), "Write your report" box and "Compare with the model report".
- "Normal beside it" in a pathology case loads the normal case of that region in the second pane.
- "Quiz me on the whole case": up to 12 structures across the key slices, score summary, "review missed", best score saved in the browser and shown as a badge on case cards.
- "?" opens a shortcut sheet. Touch: pinch to zoom, two fingers to pan. On narrow screens the teaching panel is a bottom sheet that can be hidden.
- Clips have a frame slider beside Play. The only colour Doppler clip is the aortic valve; the ureteric jet is a still in the source.
- Thyroid sweep and long view now carry the SegThy outlines (thyroid, carotid, jugular). Other ultrasound sources only give boxes or class labels, so they keep named points.

## CT tool changes from Harsh's videos

On 2026-12-13 Harsh sent four PACS screen recordings (angle, area ellipse, HU, triangulation). Added: a Triangulate tool (key G) that marks the same point in a second series or the other planes and moves them to that slice; live text on angle, HU region (Mean, SD, Area) and HU point (X, Y, HU); marks green when placed and red when active; Delete removes the mark under the mouse or the last one.

## Next
1. Upper limb MRI if an open scan turns up; X-ray scoliosis, shoulder dislocation, normal wrist and ankle.
2. More CT and MRI pathology for the gaps above, then X-ray and USG pathology.

## How it is built
- React, TypeScript, Vite and Cornerstone3D (MIT licence). Cases are static files, about 760 MB in `public/cases`. No server or login.
- Raw scans are in `data/raw`. `data/build_case.py` packs each one using the teaching text in `data/cases`. Restart `npm run dev` after adding a case.
- Text for the neck and limb cases is in `data/write_cases.py`.
- MRI: `data/fetch_mri.py` (download), `data/mri_ready.py` (trim, even, line up), `data/mri_cases.py` (names and notes), `data/build_mri.py` (pack). `data/ready` is a cache and can be deleted.
- Photographs: `data/photo_picks.py` (level for each key slice), `data/fetch_photos.py` (download), `data/build_photos.py` (crop), `data/photo_names.py` (names and notes, writes `photos.json`).

## Colours, from the reference image
Black background. CT amber, MRI magenta, X-ray rose, USG teal, with cream text. The artwork itself is not used in the site.

## Later changes (2026-12-13, evening)

- Homepage cards animate only on hover or focus (CT slice scroll and bone window, MRI T1 to T2, X-ray breath and exposure flash, USG speckle and Doppler pulse); other cards dim; reduced motion turns it off.
- The tool lesson sits under the tool list in the left rail; the Tool lesson tab is gone.
- Find a structure is a combobox (src/viewer/Find.tsx): click, focus or the down arrow opens the full list; picking replaces the current structure.
- Key slices is a drop-down with previous and next buttons; only the chosen slice's note shows.
- New cases from open data (data/more_cases.py): USG hydronephrosis, appendicitis, free fluid, abnormal nodes, carotid stenosis, normal infant hip (two babies), upper limb vein thrombosis; X-ray shoulder dislocation (two patients) and lumbar scoliosis.
- HRCT thorax: a normal 1 mm NLST scan (ct-thorax-hrct) plus picture cases for UIP, NSIP, emphysema (with a lobule drawing) and bronchiectasis, all CC BY-SA from Wikimedia Commons. They show in their own HRCT section on the CT thorax page.
- No suitable open data found for USG pneumothorax or consolidation, neonatal brain or spine, or a dysplastic infant hip. Only the thyroid has USG outlines (SegThy).

## CECT abdomen (2026-12-14, Harsh asked; downloads pre-approved)

- Own column on the CT abdomen page (cases whose id contains ct-abdomen-cect), like HRCT on CT thorax.
- Normal phases: ct-abdomen-cect, C4KC-KiTS patient KiTS-00000 (CC BY 3.0), plain, late arterial and delayed series resampled to one 2.5 mm grid by data/prep_cect.py. The patient's small right renal tumour is the existing renal tumour case.
- Colorectal liver metastasis: ct-abdomen-cect-1-liver-mets, TCIA Colorectal-Liver-Metastases CRLM-CT-1001 (CC BY 4.0), portal venous, with liver, vessel and tumour outlines.
- Appendicitis, aneurysm and bowel cases: screening TotalSegmentator subjects labelled inflammation, vascular, bleeding or other in the abdomen (caecum crops and aorta size) with a scratch script.
- Found by screening: probable acute appendicitis (TotalSegmentator s0721, our reading only, labelled inflammation) and a 6.5 cm infrarenal AAA on CTA (s1374), cases ct-abdomen-cect-2-appendicitis and ct-abdomen-cect-3-aaa. Other AAA candidates: s1383, s1390, s0045. s0238 (17-year-old) shows a thick-walled ascending colon, a possible colitis case.
- No openly licensed CT appendicitis set with confirmed diagnoses was found (AOCR 2024 is on Kaggle behind a login and licence check).

## CT PNS and temporal bone (2026-12-14)
- Normal CT temporal bone `ct-headneck-temporal`: CQ500-CT-93 right and left 0.21 mm bone reconstructions joined by `data/prep_tbone.py` (raw/tbone/cq93.nii.gz). 7 key slices, two coronal.
- Normal CT PNS `ct-headneck-pns`: CQ500-CT-298 thin bone series, 4 key slices (OMC coronal first).
- Pathology `ct-headneck-pns-1-crs`: NasalSeg P004 (CC BY 4.0, Zenodo 13893419), bilateral maxillary mucosal thickening, with NasalSeg air-space outlines.
- Rejected: CQ500-CT-313 left maxillary opacity (could be orbital floor injury, not safe to call sinusitis).
- No open temporal bone pathology confirmed yet (CQ500 reads do not cover ears). Candidates to screen: CQ500 fracture scans 397, 66, 16, 455.
- New presets `sinus` (L300 W2500) and `temporal` (L700 W4000). build_case.py now takes coronal level pins (x,z) and F: finding pins. App.tsx SIDE now supports several side sections per region.

## Priority X-ray and USG cases (2026-12-14)
- X-ray thorax: xray-thorax-5-lobar-collapse, -6-tuberculosis, -7-lung-mass (Commons, CC BY-SA, CC BY, CC0, PD; pictures in data/raw/xray/more2).
- USG: usg-headneck-5-tirads (TN5000, CC BY 4.0, TI-RADS points are ours), usg-abdomen-0-fetal-views (FETAL_PLANES_DB, CC BY 4.0), usg-abdomen-11-ovarian-cysts, -12-ectopic-pregnancy, -13-liver-abscess (Commons).
- DVT already covered by usg-lower-1-dvt (ThrombUS+, CC BY 4.0).
- Not found openly: a central hilar lung mass, a temporal bone pathology scan, fetal anomalies (only normal planes).
- Licence note: all CQ500-based CT cases (bleeds, PNS and temporal bone normals) are CC BY-NC-SA, not commercially usable.
