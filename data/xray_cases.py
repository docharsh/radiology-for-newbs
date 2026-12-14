"""Radiograph cases. Imported by build_usg.py, which packs them like the ultrasound pictures (flat cases).
Pictures are prepared by prep_xray.py and named ('npz', 'xr-<name>'). Pins are in pixels of the downloaded file (before crop and scaling)."""
import json, os
from usg_cases import CASES, V, L
HERE = os.path.dirname(os.path.abspath(__file__))
_META = {**json.load(open(HERE + '/raw/xray/commons/meta.json', encoding='utf8')), **json.load(open(HERE + '/raw/xray/more/meta.json', encoding='utf8')), **json.load(open(HERE + '/raw/xray/more2/meta.json', encoding='utf8'))}
XP = ['xr', 'xrbone', 'xrsoft', 'xrinvert']
PRE = {'skull-lat': 'sk-n2', 'skull-frac': 'sk-f2', 'skull-myeloma': 'sk-m1', 'neck-lat': 'hn-n1', 'neck-retro': 'hn-r1',
       'chest-pa': 'th-n1', 'chest-lat': 'th-n2', 'chest-ptx': 'th-p1', 'chest-chf': 'th-h3', 'chest-effusion-lat': 'th-e2'}

def C(key):
    m = _META[key]
    return {'what': 'Image', 'text': f'Wikimedia Commons, "{m["title"]}", by {m["by"] or "an unnamed author"}. Shown as a teaching picture; it has no calibrated scale, so lengths are approximate.', 'licence': m['lic'], 'url': m['url']}

def X(id, pic, name, about, preset='xr'): return V(id, ('npz', 'xr-' + pic), name, about, preset)

def x(id, region, **k): CASES.append({'id': id, 'modality': 'xray', 'presets': XP, 'region': region, 'contrast': 'None.', **k})

# ---------------- Skull (shown under Brain) ----------------
x('xray-brain', 'brain', kind='normal', title='Normal lateral skull', summary='A normal skull from the side: vault, sinuses, sella, jaw and upper neck.',
  findings='The skull vault has a smooth inner and outer table with no lucent line or hole. The sella turcica (the seat of the pituitary gland) is normal in size. The frontal sinus is aerated. The jaw and the upper cervical spine are normal.',
  signs=['On a lateral skull, look at the vault, the sella, the sinuses, the face and the upper neck, in that order.',
         'Normal lines that can mimic a fracture: sutures (zig-zag, with dense edges), vascular grooves (branching, tapering, with a soft edge).',
         'A fracture line is sharp, straight or angled, dark all the way through, and does not branch like a vessel.',
         'CT has replaced skull radiographs for head injury. Skull films are still used for a skeletal survey, for implants, and to show lytic lesions.'],
  report='Lateral skull: normal vault, no fracture or lytic lesion. Normal sella turcica. Paranasal sinuses aerated. Conclusion: normal skull radiograph.',
  normality='A teaching picture of a skull described as a normal lateral view by its author.',
  scan={'Projection': 'Lateral'}, credits=[C('sk-n2')],
  series=[X('lat', 'skull-lat', 'Skull, lateral', 'The skull seen from the left side, face to the left.')],
  levels=[L('Lateral skull', 'lat', 'Trace the inner and outer tables of the vault, then look at the sella, the sinuses and the upper neck.', 'B:Skull vault 783,215; O:Frontal sinus 254,626; B:Sella turcica 790,975; B:Mandible 293,1448; B:C2 vertebra 841,1409')])

x('xray-brain-1-skull-fracture', 'brain', kind='pathology', finding='Skull fracture', title='Linear skull fracture', summary='A sharp dark line running down from the vertex on a frontal skull view.',
  findings='A sharp, dark, irregular line runs down and outward from the vertex across the parietal bone on one side. It is darker and sharper than a vessel groove and does not follow the course of a suture.',
  signs=['A linear fracture is a sharp, dark line that does not taper or branch like a vascular groove, and is not where a suture should be.',
         'A depressed fracture shows as a denser area where bone fragments overlap.',
         'A fracture crossing the groove of the middle meningeal artery raises the risk of an extradural haematoma. Get a CT.',
         'In a child, a fracture can widen over months (growing fracture) if the dura is torn.'],
  report='Frontal skull: linear lucency extending from the vertex across the parietal bone, in keeping with a linear skull fracture. Conclusion: linear skull fracture; CT head recommended to assess for intracranial injury.',
  normality='A teaching picture of a skull fracture. The diagnosis is the author\'s.',
  scan={'Projection': 'Frontal (PA)'}, credits=[C('sk-f2')],
  series=[X('pa', 'skull-frac', 'Skull, frontal', 'The skull seen from the front.')],
  levels=[L('Fracture line', 'pa', 'Follow the sharp dark line down from the top of the skull. Compare it with the smooth, branching vessel grooves nearby.', 'F:Fracture line 257,250')])

x('xray-brain-2-myeloma', 'brain', kind='pathology', finding='Lytic skull lesions', title='Multiple myeloma of the skull', summary='Many small, round, punched-out holes in the skull vault.',
  findings='The skull vault is speckled with many small, round, well-defined lucencies of similar size, without a sclerotic rim. This is the raindrop pattern of multiple myeloma.',
  signs=['Myeloma: many small, round, punched-out holes of similar size, with no dense rim (raindrop skull).',
         'Metastases are more varied in size and shape and may have irregular edges.',
         'Other causes of a lucent skull lesion: epidermoid, haemangioma, Langerhans cell histiocytosis, burr holes, and normal venous lakes.',
         'Myeloma lesions are often cold on a bone scan, so a skeletal survey, CT or MRI is used.'],
  report='Lateral skull: multiple small well-defined punched-out lucencies throughout the calvarium. Conclusion: appearances in keeping with multiple myeloma.',
  normality='A teaching picture of multiple myeloma. The diagnosis is the author\'s.',
  scan={'Projection': 'Lateral'}, credits=[C('sk-m1')],
  series=[X('lat', 'skull-myeloma', 'Skull, lateral', 'The skull from the side, face to the right.', 'xrbone')],
  levels=[L('Punched-out holes', 'lat', 'Look closely at the vault: it is speckled with many small round holes. Bone detail makes them easier to see.', 'F:Punched-out lucencies 260,230', preset='xrbone')])

# ---------------- Head and neck ----------------
x('xray-headneck', 'headneck', kind='normal', title='Normal lateral neck', summary='The airway and the soft tissue in front of the cervical spine.',
  findings='The airway is a dark column in front of the spine, of even width. The soft tissue between the front of the vertebrae and the airway is thin. The cervical vertebrae are aligned.',
  signs=['Prevertebral soft tissue: no more than about 7 mm at C2 and about 22 mm at C6 in an adult. A wider band suggests swelling: abscess, haematoma or a fracture.',
         'Check the airway for narrowing, a foreign body, or a swollen epiglottis (thumb sign).',
         'Follow three smooth lines down the spine: the front and back of the vertebral bodies and the line of the spinous process bases.'],
  report='Lateral soft tissue neck: normal prevertebral soft tissue thickness. Airway patent. Normal cervical alignment. Conclusion: normal.',
  normality='A 20-year-old man; the image is described as a normal cervical spine by its source.',
  scan={'Projection': 'Lateral'}, credits=[C('hn-n1')],
  series=[X('lat', 'neck-lat', 'Neck, lateral', 'The neck from the side, face to the right.', 'xrsoft')],
  levels=[L('Airway and soft tissue', 'lat', 'The airway is the dark column. The thin grey band between it and the spine is the prevertebral soft tissue.', 'O:Airway 878,710; O:Prevertebral soft tissue 675,710; B:C2 vertebra 493,608; B:C1 anterior arch 442,335; B:C5 vertebral body 442,1116', preset='xrsoft')])

x('xray-headneck-1-retropharyngeal', 'headneck', kind='pathology', finding='Retropharyngeal swelling', title='Retropharyngeal abscess', summary='A thick band of soft tissue in front of the upper cervical spine pushing the airway forward.',
  findings='The prevertebral soft tissue in front of C2 to C4 is much thicker than normal and pushes the airway forward. This was a retropharyngeal abscess.',
  signs=['Measure the prevertebral soft tissue at C2: over about 7 mm in an adult is abnormal.',
         'Gas in the swelling suggests an abscess with gas-forming bacteria or a perforation.',
         'Take the film in extension and during inspiration: neck flexion and crying make normal tissue look thick in a child.',
         'CT with contrast confirms an abscess and shows how far it spreads.'],
  report='Lateral soft tissue neck: marked widening of the prevertebral soft tissues at C2 to C4 with anterior displacement of the airway. Conclusion: retropharyngeal swelling, in keeping with the known abscess; CT recommended.',
  normality='A teaching picture of a retropharyngeal abscess; the arrow is the author\'s.',
  scan={'Projection': 'Lateral'}, credits=[C('hn-r1')],
  series=[X('lat', 'neck-retro', 'Neck, lateral', 'The neck from the side, face to the right. The red arrow is the author\'s.', 'xrsoft')],
  levels=[L('Swelling', 'lat', 'Compare the thick band in front of the spine with the thin band on the normal case.', 'F:Prevertebral swelling 1490,2200; O:Airway pushed forward 1640,2000; B:C3 vertebral body 1260,2160', preset='xrsoft')])

# ---------------- Thorax ----------------
x('xray-thorax', 'thorax', kind='normal', title='Normal chest radiograph', summary='A normal frontal and lateral chest: heart, lungs, mediastinum, diaphragm and bones.',
  findings='The trachea is central. The heart is not enlarged. The mediastinum is not widened. Both lungs are clear, with normal vessels fading toward the edges. Both hemidiaphragms are smooth, and the costophrenic angles are sharp. The bones are intact.',
  signs=['A system: airway, breathing (lungs and pleura), circulation (heart and mediastinum), diaphragm, everything else (bones, soft tissue, lines).',
         'Cardiothoracic ratio on a PA film: heart width over inner chest width, normally under 0.5.',
         'The right hemidiaphragm is usually a little higher than the left. The gastric bubble lies under the left.',
         'On the lateral view, the space behind the sternum and the space behind the heart should be dark; the spine should get darker as you go down.'],
  report='PA and lateral chest: trachea central. Heart size normal. Lungs clear. No pleural effusion or pneumothorax. Bones intact. Conclusion: normal chest radiograph.',
  normality='A 21-year-old woman with chest pain after a sports collision; the radiographs were reported as normal.',
  scan={'Projection': 'PA and lateral'}, credits=[C('th-n1'), C('th-n2')],
  series=[X('pa', 'chest-pa', 'Chest, PA', 'Frontal view taken from back to front. The patient\'s right is on the image left.'),
          X('lat', 'chest-lat', 'Chest, lateral', 'Side view, front of the chest to the left.')],
  levels=[L('Mediastinum', 'pa', 'The trachea runs down the middle. The aortic knuckle bulges on the left above the heart.', 'O:Trachea 969,613; V:Aortic knuckle 1091,809; O:Left heart border 1373,1471; O:Right heart border 736,1471'),
          L('Lungs and diaphragm', 'pa', 'Both lungs are equally dark. The hila sit at about the same level. The costophrenic angles are sharp.', 'V:Right hilum 711,1054; V:Left hilum 1226,1030; O:Right hemidiaphragm 490,1815; O:Gastric air bubble 1275,1962; O:Right costophrenic angle 208,1753; B:Right clavicle 319,343'),
          L('Lateral view', 'lat', 'The heart sits in front, the spine behind. The space behind the heart is dark, and the spine gets darker toward the bottom.', 'O:Heart 545,1772; O:Trachea 899,954; B:Thoracic spine 1445,1635')])

x('xray-thorax-1-pneumothorax', 'thorax', kind='pathology', finding='Pneumothorax', title='Spontaneous pneumothorax', summary='Air around the left lung: a thin white lung edge with no lung markings beyond it.',
  findings='On the left, a thin white line (the visceral pleura) runs parallel to the chest wall. Beyond it there are no lung markings. The left lung is smaller than the right. The mediastinum is not shifted.',
  signs=['Look for the pleural line: a thin white edge with no vessels beyond it, usually at the apex in an upright patient.',
         'Do not mistake a skin fold for a pneumothorax: a skin fold is a broad edge that often runs outside the chest, and vessels continue beyond it.',
         'Tension pneumothorax: the mediastinum shifts away and the diaphragm flattens. It is a clinical emergency, treated before the film.',
         'In a supine patient, air collects in front and low: look for a deep, dark costophrenic angle (deep sulcus sign).'],
  report='PA chest: left pneumothorax with a visible visceral pleural line. No mediastinal shift. Right lung clear. Conclusion: left-sided spontaneous pneumothorax.',
  normality='A young man with a spontaneous pneumothorax. The diagnosis is the author\'s.',
  scan={'Projection': 'PA'}, credits=[C('th-p1')],
  series=[X('pa', 'chest-ptx', 'Chest, PA', 'Frontal view. The patient\'s left is on the image right (marked L).', 'xrinvert')],
  levels=[L('Lung edge', 'pa', 'Follow the thin white line of the lung edge on the left. Outside it, the chest is dark with no vessels.', 'F:Pneumothorax (no lung markings) 820,150; F:Lung edge 800,195', preset='xrinvert')])

x('xray-thorax-2-heart-failure', 'thorax', kind='pathology', finding='Cardiac failure', title='Congestive heart failure', summary='A big heart, upper lobe vessels, Kerley B lines and fluid.',
  findings='The heart is enlarged, with a cardiothoracic ratio over 0.5. Vessels to the upper lobes are as wide as those to the lower lobes (upper lobe diversion). Thin horizontal lines reach the edge of the lower zones (Kerley B lines). There is fluid in the right fissure and a small right effusion. Sternotomy wires show a previous bypass operation.',
  signs=['Signs in order of severity: big heart, upper lobe blood diversion, Kerley B lines and thick fissures, then fluid around the hila (bat wing) and pleural effusions.',
         'Kerley B lines: short, thin, horizontal lines at the lung edge, at the bases.',
         'Cardiothoracic ratio is only reliable on a PA film. An AP film magnifies the heart.',
         'Compare with old films: a change in heart size matters more than one number.'],
  report='PA chest: cardiomegaly. Upper lobe blood diversion, Kerley B lines and fluid in the horizontal fissure, with a small right effusion. Median sternotomy wires. Conclusion: congestive cardiac failure with interstitial pulmonary oedema.',
  normality='An 83-year-old man with previous coronary bypass surgery and breathlessness. The findings are the author\'s.',
  scan={'Projection': 'PA'}, credits=[C('th-h3')],
  series=[X('pa', 'chest-chf', 'Chest, PA', 'Frontal view. The patient\'s right is on the image left.')],
  levels=[L('Big heart', 'pa', 'The heart is more than half the width of the chest.', 'F:Enlarged heart 720,700'),
          L('Congested lungs', 'pa', 'The upper lobe vessels are prominent and short horizontal lines reach the edge of the left base.', 'F:Upper lobe blood diversion 811,363; F:Kerley B lines 1060,650; F:Fluid in the fissure 239,582', preset='xrsoft')])

x('xray-headneck-2-mandible-fracture', 'headneck', kind='pathology', finding='Mandibular fracture', title='Fracture of the mandible', summary='A dark line through the body of the jaw on a panoramic radiograph.',
  findings='A thin, minimally displaced lucent line crosses the body of the right mandible near the angle (arrow). The other side of the jaw is intact on this view.',
  signs=['The orthopantomogram (OPG) shows the whole mandible on one picture. It is the first test for a jaw injury.',
         'The mandible is a ring with the skull base: it often breaks in two places. After finding one fracture, look hard for a second, often the opposite condyle or angle.',
         'Common sites: condyle, angle, body and the midline (symphysis).',
         'A fracture through a tooth socket is an open fracture.'],
  report='OPG: minimally displaced fracture of the right mandibular body near the angle. No second fracture identified on this view. Conclusion: right mandibular body fracture; check the condyles and consider CT.',
  normality='A teaching picture from a dental practice; the arrow and the diagnosis are the author\'s.',
  scan={'Projection': 'Orthopantomogram (panoramic)'}, credits=[C('hn-j1')],
  series=[X('opg', 'jaw-opg', 'Jaw, panoramic', 'The whole jaw spread out flat. The patient\'s right is on the image left. The arrow is the author\'s.', 'xrbone')],
  levels=[L('Fracture', 'opg', 'Follow the lower border of the jaw on the image left until it is crossed by a thin dark line.', 'F:Mandibular fracture 320,555', preset='xrbone')])

x('xray-thorax-3-pleural-effusion', 'thorax', kind='pathology', finding='Pleural effusion', title='Large pleural effusion', summary='A white-out of the left chest pushing the heart to the right, and a meniscus on a lateral view.',
  findings='The left hemithorax is almost completely white. The trachea and heart are pushed to the right, away from the fluid, which shows that this is fluid and not a collapsed lung. In a second patient, the lateral view shows fluid filling the back of the chest with a curved upper edge (meniscus).',
  signs=['A small effusion blunts the costophrenic angle. About 200 ml is needed on a PA film, and less on a lateral (posterior angle) or ultrasound.',
         'The upper edge curves up at the side (meniscus).',
         'White-out of one side: if the mediastinum moves away, think effusion; if it moves toward, think collapse; if it stays central, think consolidation or a mix.',
         'Ultrasound confirms fluid and guides drainage.'],
  report='Large left pleural effusion with near complete opacification of the left hemithorax and contralateral mediastinal shift. Conclusion: large left pleural effusion; drainage and fluid analysis advised.',
  normality='Frontal: a 77-year-old woman. Lateral: an upright lateral chest from another patient. The diagnoses are the authors\'.',
  scan={'Projection': 'AP and lateral'}, credits=[C('th-e1'), C('th-e2')],
  series=[X('ap', 'chest-effusion', 'Chest, AP', 'Frontal view. The patient\'s right is on the image left.'),
          X('lat', 'chest-effusion-lat', 'Chest, lateral (another patient)', 'Side view. The arrow is the author\'s.')],
  levels=[L('White-out', 'ap', 'The left chest is white, and the heart and trachea are pushed toward the right.', 'F:Large left pleural effusion 900,500; F:Mediastinum pushed to the right 560,420; O:Right lung 260,450'),
          L('Meniscus', 'lat', 'On the lateral view the fluid fills the back of the chest with a curved upper edge.', 'F:Pleural effusion 330,600')])

x('xray-thorax-4-consolidation', 'thorax', kind='pathology', finding='Consolidation', title='Lobar pneumonia', summary='A dense white right upper lobe sharply limited by the horizontal fissure.',
  findings='The right upper zone is white (consolidated), and its lower edge is sharp and straight along the horizontal fissure. Air-filled bronchi show as dark branches inside the white lung (air bronchograms). The volume of the lobe is preserved. In a second patient, consolidation sits next to the right heart border.',
  signs=['Consolidation: white lung with air bronchograms, and little or no loss of volume.',
         'A sharp edge along a fissure places it in one lobe. Right upper lobe: above the horizontal fissure.',
         'Silhouette sign: right middle lobe consolidation hides the right heart border; lingula hides the left heart border; lower lobes hide the diaphragm.',
         'Repeat the film in 6 to 8 weeks in an older smoker to make sure a tumour is not hiding behind it.'],
  report='Dense consolidation of the right upper lobe bounded inferiorly by the horizontal fissure, with air bronchograms. Conclusion: right upper lobe pneumonia.',
  normality='Right upper lobe: an 89-year-old woman. Second example: a 67-year-old man. The diagnoses are the authors\'.',
  scan={'Projection': 'PA'}, credits=[C('th-c2'), C('th-c1')],
  series=[X('pa', 'chest-rul', 'Chest, PA', 'Frontal view. The patient\'s right is on the image left.'),
          X('pa2', 'chest-pneumonia2', 'Chest, PA (another patient)', 'A second patient. The arrow is the author\'s.')],
  levels=[L('Right upper lobe', 'pa', 'The upper right lung is white down to a sharp straight edge: the horizontal fissure.', 'F:Right upper lobe consolidation 280,400; F:Horizontal fissure 240,585'),
          L('Second example', 'pa2', 'Consolidation in the right lung next to the hilum.', 'F:Consolidation 190,430')])

# ---------------- Spine ----------------
x('xray-spine', 'spine', kind='normal', title='Normal lumbar spine', summary='Frontal and lateral lumbar spine: five vertebrae, discs, pedicles and the sacroiliac joints.',
  findings='Five lumbar vertebrae of normal height and alignment. The disc spaces are preserved. On the frontal view the pedicles are present at every level and the sacroiliac joints are clear.',
  signs=['On the lateral view, trace the front and back of the vertebral bodies: both lines should be smooth curves (lordosis).',
         'Each vertebral body is a box. A wedge, a loss of height or a bulging back wall suggests a fracture.',
         'On the frontal view, check that each vertebra has two pedicles (owl eyes). A missing pedicle (winking owl) suggests a metastasis.',
         'Look at the soft tissues too: psoas outlines, kidneys, calcified aorta.'],
  report='AP and lateral lumbar spine: normal alignment, vertebral body height and disc spaces. Pedicles intact. Sacroiliac joints normal. Conclusion: normal lumbar spine.',
  normality='Teaching pictures of a lumbar spine. The uploader gives no diagnosis and no abnormality is seen.',
  scan={'Projection': 'AP and lateral'}, credits=[C('sp-n2'), C('sp-n1')],
  series=[X('ap', 'lspine-ap', 'Lumbar spine, AP', 'Frontal view.'),
          X('lat', 'lspine-lat', 'Lumbar spine, lateral', 'Side view, front to the right.')],
  levels=[L('Frontal', 'ap', 'Count the five lumbar vertebrae and find the two pedicles on each.', 'B:L3 vertebral body 630,650; B:Spinous process 630,737; B:Right sacroiliac joint 452,1070'),
          L('Lateral', 'lat', 'The bodies are square boxes in a smooth curve, separated by even disc spaces.', 'B:Lumbar vertebral body 600,560')])

x('xray-spine-1-ankylosing-spondylitis', 'spine', kind='pathology', finding='Ankylosing spondylitis', title='Ankylosing spondylitis', summary='Thin bony bridges joining the vertebrae: the bamboo spine.',
  findings='Thin, vertical bony bridges (syndesmophytes) join the corners of adjacent vertebral bodies across the discs, giving a smooth undulating outline (bamboo spine). The vertebral bodies are squared.',
  signs=['Early: sacroiliitis, both sides, with blurred and eroded joints. Look at the sacroiliac joints first.',
         'Then: shiny corners (Romanus lesions), squared vertebrae, then thin vertical syndesmophytes.',
         'Late: complete fusion (bamboo spine). A fused spine breaks easily and the fracture is easy to miss: use CT after any fall.',
         'Thick, flowing bridges on the right side of the thoracic spine in an older person suggest DISH instead.'],
  report='Lateral lumbar spine: marginal syndesmophytes bridging the vertebral bodies with squaring. Conclusion: appearances of ankylosing spondylitis (bamboo spine).',
  normality='A teaching picture; the diagnosis is the uploader\'s.',
  scan={'Projection': 'Lateral'}, credits=[C('sp-a1')],
  series=[X('lat', 'spine-as', 'Lumbar spine, lateral', 'Side view.', 'xrbone')],
  levels=[L('Bony bridges', 'lat', 'Look at the front corners of the vertebrae: thin bony bridges join one to the next across the discs.', 'F:Bridging syndesmophytes 690,1240', preset='xrbone')])

# ---------------- Abdomen ----------------
x('xray-abdomen', 'abdomen', kind='normal', title='Normal abdominal radiograph', summary='A supine abdomen: bowel gas, solid organs, bones and the outlines of the psoas and kidneys.',
  findings='Small amounts of gas lie in the stomach and colon, with no dilated loops. The liver and the bones of the spine and pelvis are normal. There is no calcification on the path of the kidneys and ureters.',
  signs=['Read gas (where is it, how wide), bones, soft tissues and stones (calcification), in that order.',
         'Upper limits of bowel width, the 3-6-9 rule: small bowel 3 cm, colon 6 cm, caecum 9 cm.',
         'Small bowel has folds that cross the whole loop (valvulae conniventes) and lies in the middle; colon has folds that do not (haustra) and lies at the edges.',
         'Trace the path of the ureters: along the tips of the lumbar transverse processes, over the sacroiliac joints, to the bladder.'],
  report='Supine abdomen: normal bowel gas pattern. No dilated loops. No abnormal calcification. Bones normal. Conclusion: normal abdominal radiograph.',
  normality='A teaching picture of an abdomen. The uploader gives no diagnosis and no abnormality is seen.',
  scan={'Projection': 'AP supine'}, credits=[C('ab-n3')],
  series=[X('ap', 'abdo-normal', 'Abdomen, AP supine', 'Frontal view lying down. The patient\'s left is marked L.')],
  levels=[L('Abdomen', 'ap', 'Check the gas, the solid organ outlines, the bones and any calcification.', 'O:Liver 317,293; O:Gas in the stomach 977,195; B:L3 vertebra 623,537; O:Bladder 623,1196')])

x('xray-abdomen-1-small-bowel-obstruction', 'abdomen', kind='pathology', finding='Small bowel obstruction', title='Small bowel obstruction', summary='Dilated central small bowel loops and stepped air-fluid levels.',
  findings='Many dilated loops of small bowel lie in the middle of the abdomen. Their folds cross the whole width of the loop. On the side-lying film, the loops show many air-fluid levels at different heights. Little gas is seen in the colon.',
  signs=['Small bowel over 3 cm wide, central, with folds crossing the whole loop.',
         'Air-fluid levels on an upright or decubitus film, especially at different heights in one loop.',
         'Little or no gas in the colon suggests a complete obstruction.',
         'Most common causes: adhesions, hernias (check the groins) and tumours. CT finds the cause and signs of strangulation.'],
  report='Supine and left lateral decubitus abdomen: multiple dilated small bowel loops with air-fluid levels; paucity of colonic gas. Conclusion: mechanical small bowel obstruction; CT recommended.',
  normality='A 43-year-old man with a mechanical small bowel obstruction. The diagnosis is the author\'s.',
  scan={'Projection': 'AP supine and left lateral decubitus'}, credits=[C('ab-o2')],
  series=[X('ap', 'abdo-sbo-ap', 'Abdomen, AP supine', 'Frontal view lying down.'),
          X('dec', 'abdo-sbo-decub', 'Abdomen, left side down', 'Taken with the patient lying on the left side, with a horizontal beam, so fluid levels show.')],
  levels=[L('Dilated loops', 'ap', 'Wide loops with folds that cross the whole loop lie in the middle of the abdomen.', 'F:Dilated small bowel loops 114,256'),
          L('Fluid levels', 'dec', 'With a horizontal beam, gas floats on fluid: many short straight levels.', 'F:Air-fluid levels 853,290')])

x('xray-abdomen-2-free-gas', 'abdomen', kind='pathology', finding='Free gas under the diaphragm', title='Free gas under the diaphragm', summary='A dark crescent of gas between the right hemidiaphragm and the liver.',
  findings='On the erect chest film, a dark crescent of gas lies under the right hemidiaphragm, separating it from the liver. The diaphragm is a thin line with gas on both sides.',
  signs=['An erect chest radiograph is the best plain film for free gas: as little as 1 to 2 ml can show under the right hemidiaphragm.',
         'Do not mistake gas in the stomach (left side, with a fluid level and rugae) or colon between liver and diaphragm (Chilaiditi sign, with haustra) for free gas.',
         'On a supine film, look for both sides of the bowel wall (Rigler sign) or the falciform ligament outlined by gas.',
         'Free gas after recent abdominal surgery may be normal for some days.'],
  report='Erect chest: free subdiaphragmatic gas under the right hemidiaphragm. Conclusion: pneumoperitoneum, in keeping with a perforated viscus.',
  normality='A 71-year-old woman with a perforated sigmoid colon. The diagnosis is the author\'s.',
  scan={'Projection': 'AP erect'}, credits=[C('ab-g1')],
  series=[X('ap', 'abdo-freegas', 'Chest, erect', 'Frontal view sitting up. The patient\'s right is on the image left.', 'xrsoft')],
  levels=[L('Crescent of gas', 'ap', 'Look under the right hemidiaphragm: a dark crescent of gas sits between the thin diaphragm and the liver.', 'F:Free gas under the diaphragm 394,757; O:Right hemidiaphragm 394,694')])

x('xray-abdomen-3-renal-calculus', 'abdomen', kind='pathology', finding='Renal calculus', title='Staghorn renal calculus', summary='A large branching stone filling the collecting system of the kidney.',
  findings='A large, dense, branching calcification fills the pelvis and calyces of the kidney, in the shape of a stag\'s antlers.',
  signs=['About nine in ten kidney stones are dense enough to see on a plain film; uric acid stones are not.',
         'A staghorn calculus fills the renal pelvis and branches into the calyces. It is usually struvite, linked to infection.',
         'Phleboliths (round, with a lucent centre, low in the pelvis) and calcified nodes can mimic ureteric stones.',
         'Low-dose CT is the test of choice for a suspected stone.'],
  report='Large branching calcification conforming to the renal collecting system. Conclusion: staghorn calculus.',
  normality='A teaching picture of a staghorn calculus. The diagnosis is the author\'s.',
  scan={'Projection': 'AP'}, credits=[C('ab-k1')],
  series=[X('ap', 'abdo-staghorn', 'Kidney area, AP', 'A frontal view centred on the kidney.')],
  levels=[L('Staghorn stone', 'ap', 'The dense white branching shape fills the pelvis and calyces of the kidney.', 'F:Staghorn calculus 300,330')])

# ---------------- Upper limb ----------------
x('xray-upper-1-colles-fracture', 'upper', kind='pathology', finding='Colles fracture', title='Colles fracture', summary='A fracture of the distal radius with the fragment tilted toward the back of the hand.',
  findings='The distal radius is broken about 2 cm above the wrist joint. On the lateral view, the distal fragment is tilted and displaced toward the back of the hand (dorsal angulation), giving the dinner-fork shape.',
  signs=['Colles: distal radius fracture with dorsal tilt, after a fall on the outstretched hand.',
         'Smith fracture: the opposite, with the fragment tilted toward the palm.',
         'On the lateral view the normal radial joint surface tilts about 11 degrees toward the palm. Measure the tilt before and after reduction.',
         'Check the ulnar styloid and the scaphoid, which are often hurt in the same fall.'],
  report='Distal radius fracture with dorsal angulation and displacement of the distal fragment. Conclusion: Colles fracture.',
  normality='A teaching picture of a Colles fracture; the diagnosis is the author\'s.',
  scan={'Projection': 'PA and lateral'}, credits=[C('up-c1')],
  series=[X('pl', 'wrist-colles', 'Wrist, PA and lateral', 'Left: frontal view. Right: side view.', 'xrbone')],
  levels=[L('Distal radius', 'pl', 'On the side view (right), the end of the radius is broken and tilted toward the back of the hand.', 'F:Distal radius fracture, dorsal tilt 920,660; F:Fracture on the frontal view 376,650', preset='xrbone')])

x('xray-upper-2-supracondylar-fracture', 'upper', kind='pathology', finding='Supracondylar fracture', title='Supracondylar fracture of the humerus', summary='A displaced fracture just above the elbow in a child.',
  findings='The distal humerus is broken just above the condyles (arrow). The lower fragment, carrying the elbow joint, is displaced backward.',
  signs=['The most common elbow fracture in children, after a fall on the outstretched hand.',
         'On a lateral view, the anterior humeral line should pass through the middle third of the capitellum. If it passes in front, the capitellum has moved back.',
         'A raised fat pad behind the humerus (posterior fat pad sign) means blood in the joint, even if no fracture line is seen.',
         'Check the pulse and the nerves: the brachial artery and the median nerve lie close.'],
  report='Displaced supracondylar fracture of the distal humerus with posterior displacement of the distal fragment. Conclusion: displaced supracondylar fracture.',
  normality='A teaching picture; the arrow and the labels (H, R, U) are the author\'s.',
  scan={'Projection': 'Lateral'}, credits=[C('up-s1')],
  series=[X('lat', 'elbow-supracondylar', 'Elbow, lateral', 'Side view of the elbow. H humerus, R radius, U ulna.', 'xrbone')],
  levels=[L('Fracture', 'lat', 'The humerus is broken just above the elbow and the lower piece has moved back.', 'F:Supracondylar fracture 575,705; B:Humerus 369,569; B:Radius 500,1400; B:Ulna 720,1380', preset='xrbone')])

# ---------------- Lower limb ----------------
x('xray-lower-1-neck-of-femur-fracture', 'lower', kind='pathology', finding='Neck of femur fracture', title='Fracture of the neck of the femur', summary='A displaced fracture of the right femoral neck in an older woman.',
  findings='The right femoral neck is broken. The femoral shaft has moved up and turned outward, so the head and the shaft are no longer in line. The left hip is intact.',
  signs=['Trace Shenton\'s line: a smooth curve from the lower edge of the femoral neck to the upper edge of the obturator foramen. A step means a fracture or dislocation.',
         'Compare the two sides: the injured leg is short and turned out.',
         'Intracapsular (subcapital, transcervical) fractures can cut off the blood supply to the head. Displaced ones usually need a joint replacement.',
         'If the film is normal but the hip hurts after a fall, get an MRI or CT: some fractures do not show at first.'],
  report='AP pelvis: displaced transcervical fracture of the right femoral neck. Conclusion: displaced right intracapsular neck of femur fracture.',
  normality='An 82-year-old woman. The diagnosis is the author\'s.',
  scan={'Projection': 'AP pelvis'}, credits=[C('lo-f2')],
  series=[X('ap', 'hip-nof', 'Pelvis, AP', 'Frontal view. The patient\'s right is on the image left.')],
  levels=[L('Fracture', 'ap', 'On the image left, the femoral head stays in the socket while the shaft has moved up and out. Compare with the other hip.', 'F:Femoral neck fracture 210,690; B:Femoral head 271,640; B:Greater trochanter 122,640')])

x('xray-lower-2-knee-osteoarthritis', 'lower', kind='pathology', finding='Knee osteoarthritis', title='Osteoarthritis of the knee', summary='Narrowing of the joint space with bony spurs at the edges of the joint.',
  findings='The joint space of the knee is narrowed, more on one side. Bony spurs (osteophytes) stick out from the edges of the joint (arrow), and the bone under the cartilage is denser (sclerosis).',
  signs=['LOSS: Loss of joint space (uneven), Osteophytes, Subchondral sclerosis, Subchondral cysts.',
         'The medial compartment is narrowed most often, which bows the leg (varus).',
         'Judge the joint space on a weight-bearing film: lying down can hide the narrowing.',
         'Even, symmetrical narrowing with erosions and thin bones suggests an inflammatory arthritis instead.'],
  report='Knee: joint space narrowing with marginal osteophytes and subchondral sclerosis. Conclusion: osteoarthritis of the knee.',
  normality='A teaching picture of osteoarthritis of the left knee; the arrow and the diagnosis are the author\'s.',
  scan={'Projection': 'AP'}, credits=[C('lo-o1')],
  series=[X('ap', 'knee-oa', 'Knee, AP', 'Frontal view of the knee. The arrow is the author\'s.')],
  levels=[L('Arthritis', 'ap', 'Look at the joint space and at the edges of the joint, where bony spurs grow.', 'F:Osteophyte 985,950; F:Narrowed joint space 780,905')])

x('xray-upper', 'upper', kind='normal', title='Normal shoulder and elbow', summary='A Grashey view of the shoulder and a lateral elbow: the joints and the landmarks used to judge them.',
  findings='Shoulder: the humeral head sits evenly against the glenoid with a clear joint space. The acromion and the acromioclavicular joint are normal. Elbow: the capitellum and trochlea make a smooth circle, and the radial head lines up with the capitellum.',
  signs=['The Grashey view is turned so the beam runs along the joint: the glenohumeral space should be an open, even gap.',
         'A dislocated shoulder loses this gap. Anterior: the head lies under the coracoid. Posterior: the head looks like a light bulb on the AP.',
         'On a lateral elbow, a line along the radius should pass through the capitellum in every view (radiocapitellar line).',
         'The anterior humeral line should cross the middle third of the capitellum. Raised fat pads mean fluid in the joint.'],
  report='Shoulder (Grashey) and lateral elbow: normal alignment and joint spaces. No fracture. Conclusion: normal shoulder and elbow.',
  normality='Shoulder: a normal Grashey view. Elbow: a normal lateral view. Both from teaching sets of normal radiographs.',
  scan={'Projection': 'Grashey (shoulder) and lateral (elbow)'}, credits=[C('up-n5'), C('up-n4')],
  series=[X('sh', 'shoulder-grashey', 'Shoulder, Grashey view', 'A frontal view turned to look straight along the joint.', 'xrbone'),
          X('el', 'elbow-lat', 'Elbow, lateral', 'Side view of the elbow bent to a right angle.', 'xrbone')],
  levels=[L('Shoulder', 'sh', 'The humeral head and the glenoid face each other across an even gap.', 'B:Humeral head 400,450; B:Glenoid 610,430; B:Acromion 450,150; B:Greater tuberosity 230,420; B:Clavicle 820,110', preset='xrbone'),
          L('Elbow', 'el', 'The capitellum and trochlea make a circle at the end of the humerus; the radius points at it.', 'B:Humerus 700,560; B:Capitellum and trochlea 535,690; B:Radial head 410,690; B:Ulna 300,820; B:Olecranon 650,840', preset='xrbone')])

x('xray-lower', 'lower', kind='normal', title='Normal hip and knee', summary='A frontal hip and the knee in two views: the femoral head and neck, the joint spaces and the patella.',
  findings='Hip: the femoral head sits deep in the acetabulum with a smooth joint space. The neck, the greater and lesser trochanters and the shaft are intact. Knee: the joint space is even on both sides, the tibial spines are sharp, and the patella sits in front of the femur on the lateral view.',
  signs=['Shenton line: a smooth curve from the medial femoral neck to the top of the obturator foramen.',
         'Look along both cortices of the femoral neck for a step, a buckle or a white band (impaction).',
         'On the knee AP the medial and lateral joint spaces should be about equal; a weight-bearing film shows narrowing best.',
         'On the lateral knee, a fat-fluid level in the suprapatellar pouch means a fracture into the joint, even when no break is seen.'],
  report='Hip and knee: normal alignment and joint spaces. No fracture. No arthritis. Conclusion: normal hip and knee.',
  normality='Hip: a 51-year-old woman. Knee: a 31-year-old. Both from teaching sets of normal radiographs.',
  scan={'Projection': 'AP hip, AP and lateral knee'}, credits=[C('lo-n1'), C('lo-n2'), C('lo-n3')],
  series=[X('hip', 'hip-normal', 'Hip, AP', 'Frontal view of one hip.', 'xrbone'),
          X('kap', 'knee-ap', 'Knee, AP', 'Frontal view of the knee.', 'xrbone'),
          X('klat', 'knee-lat', 'Knee, lateral', 'Side view, front to the left.', 'xrbone')],
  levels=[L('Hip', 'hip', 'The femoral head sits deep in the socket; follow the neck down to the trochanters.', 'B:Femoral head 300,170; B:Femoral neck 210,290; B:Greater trochanter 105,220; B:Lesser trochanter 255,520; B:Acetabular roof 340,90; B:Obturator foramen 500,290', preset='xrbone'),
          L('Knee, front', 'kap', 'The joint space is even on both sides and the tibial spines point up between the condyles.', 'B:Femur 500,300; B:Patella 540,520; O:Medial joint space 700,815; B:Tibial spines 540,790; B:Fibular head 180,1020; B:Tibia 560,1300', preset='xrbone'),
          L('Knee, side', 'klat', 'The patella sits in front of the femur; the tibial plateau sits under the condyles.', 'B:Patella 160,610; B:Femoral condyles 640,560; B:Tibial plateau 650,800; B:Fibula 880,1100', preset='xrbone')])

x('xray-lower-3-ankle-fracture', 'lower', kind='pathology', finding='Ankle fracture', title='Weber B ankle fracture', summary='An oblique fracture of the distal fibula at the level of the ankle joint.',
  findings='An oblique fracture runs through the distal fibula at the level of the ankle joint (syndesmosis). The ankle mortise is congruent: the joint space around the talus is even, and the medial clear space is not widened.',
  signs=['Weber A: below the joint line, stable. Weber B: at the joint line. Weber C: above it, with a torn syndesmosis, unstable.',
         'Check the medial clear space (between the medial malleolus and talus): over 4 to 5 mm suggests a deltoid ligament tear and an unstable ankle.',
         'Look on the lateral view for a posterior malleolus fragment.',
         'With a medial injury and no fibula fracture near the ankle, look at the top of the fibula (Maisonneuve fracture).'],
  report='AP and lateral ankle: oblique fracture of the distal fibula at the level of the syndesmosis. Mortise congruent. Conclusion: Weber B fracture of the lateral malleolus.',
  normality='A 61-year-old woman with a Weber B fracture. The diagnosis is the author\'s.',
  scan={'Projection': 'AP and lateral'}, credits=[C('lo-a1')],
  series=[X('al', 'ankle-weber', 'Ankle, AP and lateral', 'Left: frontal view. Right: side view.', 'xrbone')],
  levels=[L('Fibula fracture', 'al', 'On the frontal view, follow the outer edge of the fibula down to the ankle: it is broken by an oblique line at the level of the joint.', 'F:Weber B fibula fracture 120,290; B:Medial malleolus 440,430; B:Talus 330,410; B:Talar dome 790,450', preset='xrbone')])

x('xray-spine-2-compression-fracture', 'spine', kind='pathology', finding='Compression fracture', title='Lumbar compression fracture', summary='A vertebral body that has lost height, compared with the normal one above it.',
  findings='One lumbar vertebral body (labelled L4 by the uploader) is lower than the body above it, with a depressed upper endplate. The back wall of the body and the alignment of the spine are preserved on this view.',
  signs=['Compare each vertebral body with the ones above and below: a loss of 20 percent or more of height is a fracture.',
         'Wedge: the front is lower than the back. Biconcave: the middle is lowest. Crush: the whole body is lower.',
         'Check the back wall: if it bulges into the canal, the fracture is a burst fracture and needs CT.',
         'In an older person with no injury, think osteoporosis first, but a destroyed pedicle or a soft-tissue mass suggests a tumour: get MRI.'],
  report='Lateral lumbar spine: loss of height of the L4 vertebral body with endplate depression. Posterior wall and alignment maintained. Conclusion: L4 compression fracture; CT if a burst component is suspected.',
  normality='A teaching picture; the level and the diagnosis are the uploader\'s. The picture is a photograph of a film, so detail is limited.',
  scan={'Projection': 'Lateral'}, credits=[C('sp-c2')],
  series=[X('lat', 'spine-compression', 'Lumbar spine, lateral', 'Side view, front to the right.')],
  levels=[L('Lost height', 'lat', 'Compare the height of each vertebral body with its neighbour: one is lower, with a dipped top.', 'F:Compressed vertebral body 560,700; B:Normal vertebral body above 560,450')])
