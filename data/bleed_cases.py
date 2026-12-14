"""Teaching text for the CT brain bleed cases. Pins: "F:Name x,y" in mm (F findings, O organs, B bones), on the level's z."""
URL_CQ = 'http://headctstudy.qure.ai/dataset'
CREDIT_CQ = lambda n: {'what': 'Images', 'text': f'CQ500 dataset by qure.ai, scan CQ500-CT-{n} (Chilamkurthy and colleagues, Lancet 2018). Thin plain series, straightened where the gantry was tilted, and packed for the web. Under the CQ500 licence this case may only be used for non-commercial purposes and is shared under the same licence.', 'licence': 'CC BY-NC-SA 4.0', 'url': URL_CQ}
CREDIT_SEG = {'what': 'Bleed outline', 'text': 'Seg-CQ500 (Spahr, Ståhle, Wang and Kaijser, Frontiers in Neuroimaging 2023), drawn by radiologists at Karolinska Institutet.', 'licence': 'CC BY 4.0 on Zenodo, MIT in the files', 'url': 'https://doi.org/10.5281/zenodo.8063221'}
PRESETS = ['brain', 'subdural', 'stroke', 'bone']
READS = 'Three radiologists read this scan for the CQ500 study, and all three reported {what}.'
BASE = {'presets': PRESETS, 'slab': 5, 'contrast': 'None. Fresh blood is brighter than brain, about 50 to 90 HU, because clotted blood packs in protein. Over days it fades to the grey of brain and then to the dark of fluid.'}

L = lambda name, z, note, mark='', preset=None: {'name': name, 'z': z, 'note': note, 'mark': mark, **({'preset': preset} if preset else {})}

CASES = {
 'ct-brain-1-edh': {**BASE, 'src': '137', 'finding': 'Extradural haematoma', 'outline': 'Extradural haematoma',
   'title': 'Extradural haematoma', 'summary': 'A small right frontal extradural haematoma under a skull fracture.',
   'findings': 'A small lens-shaped collection of fresh blood lies under the right frontal bone, about 3 ml in all. A linear fracture crosses the right frontal bone above it. The brain under it is barely pressed, the ventricles are central and there is no midline shift.',
   'signs': ['A lens shape, convex towards the brain, because the dura is torn off the bone only as far as the sutures allow.', 'It does not cross a suture line, but it can cross the midline and the tentorium.', 'A fracture over it in most adults, often over a meningeal artery or a venous sinus.', 'Dark swirls inside fresh blood suggest active bleeding and fast growth.', 'Look for a second injury on the opposite side, a contrecoup contusion.'],
   'report': 'Small acute right frontal extradural haematoma, about 6 mm thick, under an undisplaced linear fracture of the right frontal bone. No midline shift and no herniation. Advise urgent neurosurgical review and a repeat CT if the patient worsens, because extradural haematomas can grow within hours.',
   'normality': READS.format(what='an extradural haematoma with a skull fracture') + ' Age and sex were removed from the files.',
   'levels': [
     L('The lens of blood', 50, 'Under the right frontal bone sits a bright lens, convex towards the brain. Use the Subdural window to separate it from bone, and measure its thickness with Length.', 'F:Extradural haematoma -22,-82; B:Right frontal bone -30,-92; O:Right frontal lobe -30,-60; O:Left frontal lobe 30,-60', 'subdural'),
     L('Fracture line', 70, 'On the Bone window a dark line breaks the right frontal bone. A fracture over a bleed is what makes the bleed extradural in most adults.', 'B:Fracture, right frontal bone -27,-83; B:Left frontal bone 25,-86; F:Extradural haematoma -21,-77', 'bone'),
     L('Fracture higher up', 80, 'Follow the line upwards from slice to slice. Scroll back and forth on the Bone window, because a fracture in the plane of the slice is easy to miss.', 'B:Fracture, right frontal bone -23,-75', 'bone'),
     L('Midline and ventricles', 65, 'Always check the midline and the ventricles. Here the septum stays central and both frontal horns are open, so there is no mass effect yet.', 'O:Septum pellucidum 0,-22; O:Right frontal horn -7,-24; O:Left frontal horn 8,-24; F:Extradural haematoma -21,-78'),
   ]},
 'ct-brain-2-sdh': {**BASE, 'src': '86', 'finding': 'Subdural haematoma',
   'title': 'Acute subdural haematoma', 'summary': 'A crescent of blood over the right hemisphere, pushing the midline to the left.',
   'findings': 'A crescent of blood covers the right convexity from the temporal lobe to the vertex. The right sulci are effaced and the right lateral ventricle is squashed. The midline is pushed to the left. The left sulci are wide, which shows the brain was already shrunken, a common setting for a subdural bleed.',
   'signs': ['A crescent, concave towards the brain, that can spread over the whole hemisphere because the bridging veins tear inside the subdural space.', 'It crosses sutures but not the midline, where it stops at the falx.', 'Blood next to bone is easy to miss on the Brain window. Widen to the Subdural window.', 'Measure the thickest part and the midline shift, at the level of the septum pellucidum.', 'Compare the sulci on both sides. Effaced sulci on one side may be the main clue.'],
   'report': 'Acute right holohemispheric subdural haematoma with mass effect: effacement of the right sulci and right lateral ventricle and leftward midline shift. Measure the maximum thickness and the shift at the septum pellucidum. Urgent neurosurgical referral.',
   'normality': READS.format(what='a subdural haematoma with mass effect and midline shift') + ' No bleed outline is available for this scan, so the finding is marked with points only.',
   'levels': [
     L('Crescent over the hemisphere', 45, 'A pale crescent lies between the right skull and the brain. Switch to the Subdural window and it separates from the bone. Measure its thickness with Length.', 'F:Acute subdural haematoma -72,0; O:Right hemisphere, sulci effaced -40,-10; O:Left hemisphere, sulci open 55,0; O:Left lateral ventricle 15,10', 'subdural'),
     L('Midline shift', 60, 'Draw a line from the front to the back of the falx, then measure from it to the septum with Length. Shift of more than 5 mm usually needs surgery.', 'F:Acute subdural haematoma -64,-30; O:Left lateral ventricle, body 10,0; O:Falx cerebri, front -3,-80', 'subdural'),
     L('Near the vertex', 75, 'The crescent thins near the top of the head. Scroll to the vertex every time, because a thin collection here is easy to miss.', 'F:Acute subdural haematoma -57,0; O:Left hemisphere, sulci open 45,-20', 'subdural'),
   ]},
 'ct-brain-3-sdh-mixed': {**BASE, 'src': '210', 'finding': 'Subdural haematoma, mixed age', 'outline': 'Subdural haematoma',
   'title': 'Subdural haematoma of mixed age', 'summary': 'A thin left subdural collection over the whole hemisphere, with old and new blood.',
   'findings': 'A thin collection covers the left convexity from the temporal lobe to the vertex. Parts of it are as grey as brain and parts are slightly brighter, which means blood of different ages. The left sulci are less visible than the right. There is little midline shift.',
   'signs': ['After about a week a subdural bleed turns as grey as brain, isodense, and can hide in plain sight.', 'Look for sulci that stop short of the skull, and grey and white matter pushed inwards.', 'Mixed brightness, or a layer of fresh blood lying at the back, means a new bleed into an old one.', 'On the Subdural window the edge of the collection is easier to see.'],
   'report': 'Left holohemispheric subdural haematoma of mixed density, in keeping with acute on chronic haemorrhage. Mild mass effect on the left hemisphere without significant midline shift.',
   'normality': READS.format(what='a subdural haematoma, two of them calling it chronic') + ' The bleed outline was drawn by radiologists for the Seg-CQ500 study.',
   'levels': [
     L('A thin grey layer', -415, 'The collection is almost as grey as the brain next to it. Notice that the sulci on the left stop short of the skull. Try the Subdural window.', 'F:Subdural haematoma 58,-27; O:Left frontal lobe 30,-60; O:Right frontal lobe -35,-60', 'subdural'),
     L('Temporal and frontal parts', -440, 'Lower down the collection lies over the frontal and temporal lobes. Compare with the right side, where the sulci reach the skull.', 'F:Subdural haematoma 59,-62; O:Left lateral ventricle 12,-40; O:Right lateral ventricle -12,-40', 'subdural'),
     L('Near the vertex', -390, 'High up the collection is still present. Scroll through it to judge how far it spreads.', 'F:Subdural haematoma 47,-23', 'subdural'),
   ]},
 'ct-brain-4-sah': {**BASE, 'src': '202', 'finding': 'Subarachnoid haemorrhage', 'outline': 'Subarachnoid blood',
   'title': 'Subarachnoid haemorrhage', 'summary': 'Blood in the sulci over the right convexity and near the vertex, the easiest bleed to miss.',
   'findings': 'Thin lines of blood fill sulci over the right side of the brain and near the top of the head on both sides. The basal cisterns are clear and the ventricles are not enlarged. This pattern, blood over the convexity with clear cisterns, is more typical of trauma or a small vessel cause than of a burst aneurysm.',
   'signs': ['Bright lines that follow the shape of a sulcus, where dark fluid should be.', 'Check the basal cisterns, the Sylvian fissures, the interhemispheric fissure and the back of the lateral ventricles.', 'A sulcus that is bright on one side and dark on the other is a strong sign.', 'Blood in the basal cisterns suggests an aneurysm and needs a CT angiogram.', 'Look for hydrocephalus: rounded temporal horns are an early sign.'],
   'report': 'Subarachnoid haemorrhage in sulci over the right convexity and in both parasagittal regions near the vertex. Basal cisterns clear. No hydrocephalus. Suggest a CT angiogram if there was no trauma.',
   'normality': READS.format(what='subarachnoid blood and no other kind of bleed') + ' The scanner was tilted 3 degrees for this scan, and the slices were straightened for the viewer.',
   'levels': [
     L('Blood in right sulci', 70, 'Follow the bright lines in the right sulci. On the left side the same sulci are dark with fluid.', 'F:Subarachnoid blood -48,15; F:Subarachnoid blood, Sylvian region -66,26; O:Right lateral ventricle -20,-10; O:Left sulci, clear fluid 60,10'),
     L('Higher on the right', 85, 'The bleed is in sulci over the convexity, not deep in the cisterns.', 'F:Subarachnoid blood -62,16'),
     L('Near the vertex', 95, 'Bright sulci on both sides of the midline. Use the Stroke window to make faint blood stand out.', 'F:Subarachnoid blood, left 9,17; F:Subarachnoid blood, right -8,-17; O:Falx cerebri 0,40', 'stroke'),
     L('Basal cisterns', 30, 'Always look here. The cisterns around the midbrain and above the pituitary are dark and clear, which makes a burst aneurysm less likely.', 'O:Suprasellar cistern 0,-17; O:Ambient cistern -17,8; O:Midbrain 0,5; O:Right Sylvian fissure -38,-11'),
   ]},
 'ct-brain-5-ich': {**BASE, 'src': '249', 'finding': 'Intracerebral haemorrhage', 'outline': 'Intracerebral haematoma',
   'title': 'Intracerebral haemorrhage', 'summary': 'A left basal ganglia haematoma with surrounding oedema and mass effect.',
   'findings': 'An oval haematoma of about 16 ml lies in the left lentiform nucleus and external capsule. A thin dark rim of oedema surrounds it. It presses on the left lateral ventricle and pushes the midline slightly to the right. No blood has entered the ventricles.',
   'signs': ['Deep bleeds in the basal ganglia, thalamus, pons and cerebellum are typical of high blood pressure.', 'Bleeds near the surface in older people suggest amyloid angiopathy. In the young, look for a vascular malformation.', 'Estimate the volume as length times width times height divided by 2 (ABC/2).', 'Report blood in the ventricles, midline shift and hydrocephalus.', 'Irregular edges, fluid levels or a swirl sign predict growth.'],
   'report': 'Acute left lentiform nucleus haematoma, about 4 by 3 by 3 cm (about 16 ml), with surrounding oedema, effacement of the left lateral ventricle and mild rightward midline shift. No intraventricular extension. The site suggests hypertensive haemorrhage.',
   'normality': READS.format(what='an intracerebral haemorrhage with mass effect') + ' The scanner was tilted 7 degrees for this scan, and the slices were straightened for the viewer.',
   'levels': [
     L('The haematoma', 8, 'An oval of fresh blood in the left lentiform nucleus. Measure its two widest diameters on this slice with Two axes, and count the slices it spans to get its height.', 'F:Intracerebral haematoma 25,26; O:Left thalamus 7,28; O:Right thalamus -9,27; O:Right lentiform nucleus -22,15; O:Calcified pineal gland 8,40'),
     L('Ventricles and midline', 20, 'The left lateral ventricle is narrowed by the bleed. Compare it with the right one.', 'F:Intracerebral haematoma 20,31; O:Right lateral ventricle -12,-10; O:Left lateral ventricle 10,-12'),
     L('Above the bleed', 35, 'Above the haematoma the brain looks normal. Scroll up and down to see where the bleed starts and stops.', 'O:Right frontal lobe -30,-40; O:Left frontal lobe 30,-40'),
   ]},
 'ct-brain-6-ivh': {**BASE, 'src': '95', 'finding': 'Intraventricular haemorrhage', 'outline': 'Haemorrhage',
   'title': 'Intraventricular haemorrhage', 'summary': 'A bleed in the left caudate head that has burst into the left lateral ventricle.',
   'findings': 'A haematoma in the head of the left caudate nucleus has broken into the left frontal horn and fills it. Blood extends back into the body of the left lateral ventricle. The right lateral ventricle is mildly enlarged. Very bright dots in the back of both lateral ventricles are calcified choroid plexus, which is normal.',
   'signs': ['Blood in a ventricle is bright and fills it like a cast, or settles at the back of the occipital horns as a fluid level.', 'Most bleeds in a ventricle come from a nearby bleed in the brain, such as the caudate or thalamus.', 'Watch for hydrocephalus: rounded temporal horns and a widening third ventricle.', 'Do not mistake calcified choroid plexus or pineal for blood. Calcium is much brighter, over 100 HU. Check with HU point.'],
   'report': 'Acute left caudate head haematoma with rupture into the left lateral ventricle, filling the frontal horn and body. Mild enlargement of the right lateral ventricle, which may be early hydrocephalus. Suggest a CT angiogram to look for a vascular cause.',
   'normality': READS.format(what='intraventricular and intracerebral haemorrhage with mass effect') + ' The bleed outline was drawn by radiologists for the Seg-CQ500 study and covers the bleed in the brain and in the ventricle as one area.',
   'levels': [
     L('Caudate bleed', 78, 'The bright oval is in the head of the left caudate, beside the frontal horn. Check its density with HU point: fresh blood is 50 to 90 HU.', 'F:Haemorrhage, left caudate head 1,-51; O:Right frontal horn -11,-50; O:Calcified choroid plexus, right -25,8; O:Calcified choroid plexus, left 25,6'),
     L('Into the ventricle', 86, 'The blood now fills the left frontal horn. Compare with the dark fluid on the right.', 'F:Haemorrhage, left frontal horn 1,-53; F:Haemorrhage, left caudate 9,-35; O:Right frontal horn -15,-45'),
     L('Body of the ventricle', 94, 'Blood fills the body of the left lateral ventricle like a cast. The right one is wide, so look for hydrocephalus.', 'F:Haemorrhage, left lateral ventricle 3,-43; O:Right lateral ventricle -15,-30'),
   ]},
}
