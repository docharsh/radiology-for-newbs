"""Prepare the radiographs from Wikimedia Commons for build_usg.py: python -I prep_xray.py [names].
Each picture is cropped (box in source pixels), scaled so its longest side is at most 1400 pixels, and written to raw/usg/prep/xr-<name>.npz
with the frames (1, h, w, 3), the pixel size and 'pre' = (crop x0, crop y0, scale), so pins can stay in source pixels.
The pixel size is an estimate from the usual field of view of the projection, because these pictures carry no calibration: field_mm is the width
of the whole crop in mm."""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/raw/xray/commons'; OUT = HERE + '/raw/usg/prep'
MAX = 1400
# name: (source key, crop box or None, field width in mm, keep colour)
PICS = {
    # filling the pathology lists (more_cases.py); ultrasound keeps its colour
    'us-hyd1': ('us-hyd1', None, 200, True), 'us-hyd2': ('us-hyd2', None, 160, True), 'us-app1': ('us-app1', None, 80, True),
    'us-ff1': ('us-ff1', (90, 55, 850, 570), 170, True), 'us-ln1': ('us-ln1', None, 80, True), 'us-ln2': ('us-ln2', None, 80, True),
    'us-ca2': ('us-ca2', None, 100, True), 'us-hip1': ('us-hip1', None, 90, True),
    'hr-uip1': ('hr-uip1', None, 330, False), 'hr-uip4': ('hr-uip4', (0, 0, 690, 527), 330, False), 'hr-nsip1': ('hr-nsip1', None, 360, False),
    'hr-em1': ('hr-em1', None, 400, False), 'hr-em2': ('hr-em2', None, 360, False), 'hr-em3': ('hr-em3', None, 700, False), 'hr-lob': ('hr-lob', None, 25, True),
    'hr-br1': ('hr-br1', None, 360, False), 'hr-br2': ('hr-br2', None, 380, False), 'hr-br3': ('hr-br3', None, 330, False),
    'scoliosis': ('sp-s3', None, 330, True), 'us-ul1': ('us-ul1', None, 50, True), 'us-ul2': ('us-ul2', None, 50, True), 'us-hip0': ('us-hip0', None, 60, True),
    'shoulder-dislocation2': ('up-d1', None, 200, False),
    'shoulder-dislocation': ('up-d2', (0, 0, 650, 709), 200, False),
    'skull-lat': ('sk-n2', (140, 100, 1616, 1760), 260, False),
    'skull-frac': ('sk-f2', (0, 0, 600, 849), 200, False),
    'skull-myeloma': ('sk-m1', None, 230, False),
    'neck-lat': ('hn-n1', (250, 0, 1497, 1900), 170, False),
    'neck-epiglottitis': ('hn-e1', None, 120, True),
    'neck-retro': ('hn-r1', (300, 300, 3058, 3710), 260, True),
    'chest-pa': ('th-n1', None, 400, False),
    'chest-lat': ('th-n2', None, 330, False),
    'chest-ptx': ('th-p1', None, 380, False),
    'chest-chf': ('th-h3', None, 400, False),
    'chest-effusion-lat': ('th-e2', None, 320, True),
    'chest-effusion': ('th-e1', None, 400, False),
    'chest-rul': ('th-c2', None, 400, False),
    'chest-pneumonia2': ('th-c1', None, 400, True),
    'jaw-opg': ('hn-j1', None, 260, True),
    'lspine-lat': ('sp-n1', (200, 0, 900, 1467), 180, False),
    'lspine-ap': ('sp-n2', None, 330, False),
    'spine-as': ('sp-a1', None, 220, False),
    'abdo-normal': ('ab-n3', None, 380, False),
    'abdo-sbo-ap': ('ab-o2', (0, 0, 560, 702), 380, False),
    'abdo-sbo-decub': ('ab-o2', (560, 0, 1280, 702), 480, False),
    'abdo-freegas': ('ab-g1', None, 400, False),
    'abdo-staghorn': ('ab-k1', None, 250, False),
    'wrist-colles': ('up-c1', None, 160, False),
    'elbow-supracondylar': ('up-s1', None, 200, True),
    'hip-nof': ('lo-f2', None, 380, False),
    'knee-oa': ('lo-o1', None, 200, False),
    'hip-normal': ('lo-n1', None, 200, False),
    'knee-ap': ('lo-n2', None, 140, False),
    'knee-lat': ('lo-n3', None, 160, False),
    'elbow-lat': ('up-n4', None, 200, False),
    'shoulder-grashey': ('up-n5', None, 200, False),
    'ankle-weber': ('lo-a1', None, 200, False),
    'spine-compression': ('sp-c2', (100, 0, 1280, 1707), 200, False),
    # priority list (2026-12-14): collapse, TB, lung mass, ovary, ectopic, liver abscess (raw/xray/more2)
    'co-lul': ('co-lul', None, 400, False), 'co-lul-lat': ('co-lul-lat', None, 280, False), 'co-lll': ('co-lll', None, 300, False), 'co-tot': ('co-tot', None, 300, False),
    'tb-cav': ('tb-cav', None, 380, False), 'tb-mil': ('tb-mil', None, 360, False), 'tb-fib': ('tb-fib', None, 420, False), 'tb-old': ('tb-old', None, 400, False),
    'ms-pan': ('ms-pan', None, 440, False), 'ms-pan2': ('ms-pan2', None, 320, False), 'ms-met': ('ms-met', None, 380, False),
    'ov-big': ('ov-big', None, 90, True), 'ov-hem': ('ov-hem', None, 70, True), 'ov-endo': ('ov-endo', None, 70, True),
    'ec-blob': ('ec-blob', None, 110, True), 'ec-mass': ('ec-mass', None, 80, True), 'ec-mor': ('ec-mor', None, 160, True),
    'la-1': ('la-1', None, 230, True), 'la-2': ('la-2', (520, 0, 1280, 582), 200, True), 'la-ceus': ('la-ceus', None, 220, True),
}

def prep(name):
    key, box, field, keep = PICS[name]
    src = next(d for d in (SRC, SRC + '/../more', SRC + '/../more2') if key in json.load(open(d + '/meta.json', encoding='utf8')))
    meta = json.load(open(src + '/meta.json', encoding='utf8'))[key]
    im = Image.open(f"{src}/{key}{meta['ext']}"); im = im.convert('RGB' if keep else 'L')
    x0, y0 = (box[0], box[1]) if box else (0, 0)
    if box: im = im.crop(box)
    # thumbnails were downloaded where the original is wider than 1280: pins are given in pixels of the file on disk
    s = min(1.0, MAX / max(im.size)); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) if s < 1 else im
    a = np.asarray(im.convert('RGB'))[None]
    np.savez_compressed(f'{OUT}/xr-{name}.npz', a=a, mm=field / im.width, ms=np.array([]), pre=np.array([x0, y0, s]))
    print(name, im.size, round(field / im.width, 3), 'mm')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[1:] or PICS: prep(n)
