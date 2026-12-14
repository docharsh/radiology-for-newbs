// Curriculum map. Every case is "planned" until a licensed study is in place.
const MODALITIES = {
  ct:   { name:'CT',    full:'Computed tomography',        color:'var(--amber)' },
  mri:  { name:'MRI',   full:'Magnetic resonance imaging', color:'var(--magenta)' },
  xray: { name:'X-ray', full:'Radiography',                color:'var(--rose)' },
  usg:  { name:'USG',   full:'Ultrasonography',            color:'var(--teal)' },
};
const REGIONS = {
  brain:'Brain', headneck:'Head and neck', spine:'Spine', thorax:'Thorax',
  abdomen:'Abdomen and pelvis', upper:'Upper limb', lower:'Lower limb',
};
const PATHOLOGY = {
  ct:{
    brain:['Extradural haematoma','Subdural haematoma','Subarachnoid haemorrhage','Acute infarct'],
    headneck:['Sinusitis','Facial fractures','Neck abscess','Cervical lymphadenopathy'],
    spine:['Burst fracture','Facet dislocation','Spondylolisthesis'],
    thorax:['Pulmonary embolism','Pneumothorax','Lobar consolidation','Lung nodule'],
    abdomen:['Acute appendicitis','Renal calculus','Acute pancreatitis','Liver lesions'],
    upper:['Scaphoid fracture','Distal radius fracture','Proximal humerus fracture'],
    lower:['Tibial plateau fracture','Calcaneal fracture','Acetabular fracture'] },
  mri:{
    brain:['Acute infarct','Multiple sclerosis','Glioma','Meningioma'],
    headneck:['Vestibular schwannoma','Parotid tumour','Orbital lesion'],
    spine:['Disc herniation','Cord compression','Spondylodiscitis'],
    thorax:['Mediastinal mass','Chest wall tumour','Cardiomyopathy'],
    abdomen:['Choledocholithiasis on MRCP','Liver haemangioma','Prostate cancer','Perianal fistula'],
    upper:['Rotator cuff tear','Labral tear','Triangular fibrocartilage tear'],
    lower:['Anterior cruciate ligament tear','Meniscal tear','Avascular necrosis of the hip'] },
  xray:{
    brain:['Skull fracture','Lytic skull lesions'],
    headneck:['Enlarged adenoids','Retropharyngeal swelling','Mandibular fracture'],
    spine:['Compression fracture','Scoliosis','Ankylosing spondylitis'],
    thorax:['Pneumothorax','Pleural effusion','Consolidation','Cardiac failure'],
    abdomen:['Small bowel obstruction','Free gas under the diaphragm','Renal calculus'],
    upper:['Colles fracture','Shoulder dislocation','Supracondylar fracture'],
    lower:['Neck of femur fracture','Ankle fracture','Knee osteoarthritis'] },
  usg:{
    brain:['Germinal matrix haemorrhage','Neonatal hydrocephalus'],
    headneck:['Thyroid nodule','Cervical lymphadenopathy','Carotid stenosis'],
    spine:['Tethered cord in the newborn','Spinal dysraphism'],
    thorax:['Pleural effusion','Pneumothorax','Consolidation'],
    abdomen:['Gallstones','Hydronephrosis','Acute appendicitis','Free fluid'],
    upper:['Rotator cuff tear','Upper limb vein thrombosis'],
    lower:['Deep vein thrombosis','Baker cyst','Hip dysplasia in infants'] },
};
