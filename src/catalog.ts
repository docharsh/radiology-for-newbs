export type ModalityId = 'ct' | 'mri' | 'xray' | 'usg';
export type RegionId = 'brain' | 'headneck' | 'spine' | 'thorax' | 'abdomen' | 'upper' | 'lower';
// Curriculum map. Pathology is planned; normal cases come from public/cases/index.json.
export const MODALITIES: Record<ModalityId,{name:string;full:string;color:string}> = {
  ct:   { name:'CT',    full:'Computed tomography',        color:'var(--amber)' },
  mri:  { name:'MRI',   full:'Magnetic resonance imaging', color:'var(--magenta)' },
  xray: { name:'X-ray', full:'Radiography',                color:'var(--rose)' },
  usg:  { name:'USG',   full:'Ultrasonography',            color:'var(--teal)' },
};
export const REGIONS: Record<RegionId,string> = {
  brain:'Brain', headneck:'Head and neck', spine:'Spine', thorax:'Thorax',
  abdomen:'Abdomen and pelvis', upper:'Upper limb', lower:'Lower limb',
};
/** Regions shown for each modality, in order. Ultrasound starts with the abdomen and pelvis and has no brain or spine section. */
export const regionsFor = (k: ModalityId): RegionId[] => k === 'usg' ? ['abdomen', 'headneck', 'thorax', 'upper', 'lower'] : Object.keys(REGIONS) as RegionId[];
export const PATHOLOGY: Record<ModalityId,Record<RegionId,string[]>> = {
  ct:{
    brain:['Extradural haematoma','Subdural haematoma','Subarachnoid haemorrhage','Intracerebral haemorrhage','Intraventricular haemorrhage','Acute infarct'],
    headneck:['Sinusitis','Facial fractures','Neck abscess','Cervical lymphadenopathy'],
    spine:['Osteoporotic compression fracture','Burst fracture','Facet dislocation','Spondylolisthesis'],
    thorax:['Lung nodule','Aortic dissection','Pneumothorax','Pulmonary embolism','Lobar consolidation'],
    abdomen:['Liver lesions','Renal tumour','Acute pancreatitis','Acute appendicitis','Renal calculus'],
    upper:['Scaphoid fracture','Distal radius fracture','Proximal humerus fracture'],
    lower:['Pelvic ring fracture','Acetabular fracture','Tibial plateau fracture','Calcaneal fracture'] },
  mri:{
    brain:['Glioma','Acute infarct','Multiple sclerosis','Vestibular schwannoma','Meningioma'],
    headneck:['Oropharyngeal cancer','Parotid tumour','Orbital lesion'],
    spine:['Disc herniation','Cord compression','Spondylodiscitis'],
    thorax:['Cardiomyopathy','Breast cancer','Mediastinal mass'],
    abdomen:['Prostate cancer','Liver lesions','Choledocholithiasis on MRCP','Perianal fistula'],
    upper:['Soft-tissue sarcoma','Rotator cuff tear','Labral tear','Triangular fibrocartilage tear'],
    lower:['Soft-tissue sarcoma','Anterior cruciate ligament tear','Meniscal tear','Avascular necrosis of the hip'] },
  xray:{
    brain:['Skull fracture','Lytic skull lesions'],
    headneck:['Retropharyngeal swelling','Mandibular fracture'],
    spine:['Compression fracture','Scoliosis','Ankylosing spondylitis'],
    thorax:['Pneumothorax','Pleural effusion','Consolidation','Cardiac failure'],
    abdomen:['Small bowel obstruction','Free gas under the diaphragm','Renal calculus'],
    upper:['Colles fracture','Shoulder dislocation','Supracondylar fracture'],
    lower:['Neck of femur fracture','Ankle fracture','Knee osteoarthritis'] },
  usg:{
    brain:['Germinal matrix haemorrhage','Neonatal hydrocephalus'],
    headneck:['Thyroid nodule','Thyroid cancer','Cervical lymphadenopathy','Carotid stenosis'],
    spine:['Tethered cord in the newborn','Spinal dysraphism'],
    thorax:['Dilated cardiomyopathy','Aortic stenosis','Pleural effusion','Pneumothorax','Consolidation'],
    abdomen:['Gallstones','Fatty liver','Cirrhosis','Liver cysts','Renal cyst','Renal mass','Twin pregnancy','Hydronephrosis','Acute appendicitis','Free fluid'],
    upper:['Rotator cuff tear','Biceps rupture','Upper limb vein thrombosis'],
    lower:['Deep vein thrombosis','Baker cyst','Achilles tendon rupture','Hip dysplasia in infants'] },
};
