#!/usr/bin/env python3
"""Dọn pre-label SAM3 (prelabel_out/cXX_tracks.xml) -> CVAT for video 1.1 sạch hơn.

Quy tắc (mỗi quy tắc đếm số lần áp dụng, ghi ra JSON để làm prelabel_report):
 D1  xoá traffic_sign trùng khung với traffic_light (IoU>=0.5 cùng frame): đèn không phải biển
 M1  nối 2 track cùng lớp: A kết thúc, B bắt đầu sau <=3 frame, khung nối gần nhau
 D2  xoá track còn <3 frame sau khi nối (nhiễu 1-2 frame), trừ khi chạm mép ảnh (vật vào/ra khung)
 K1  đặt keyframe ở đầu, cuối và mỗi 5 frame (phần giữa để CVAT nội suy)
 A1  thuộc tính: occluded=false; color đèn và sign_group biển gán bằng heuristic HSV (CẦN NGƯỜI KIỂM)
"""
import os, sys, json, cv2, numpy as np, xml.etree.ElementTree as ET
from pathlib import Path

def iou(a, b):
    x1, y1, x2, y2 = max(a[0],b[0]), max(a[1],b[1]), min(a[2],b[2]), min(a[3],b[3])
    i = max(0, x2-x1)*max(0, y2-y1)
    u = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - i
    return i/u if u else 0

def load(path):
    r = ET.parse(path).getroot(); tr = []
    for t in r.findall('track'):
        sh = {}
        for s in t:
            if s.get('outside') == '1': continue
            f = int(s.get('frame'))
            if s.tag == 'box': sh[f] = [float(s.get(k)) for k in ('xtl','ytl','xbr','ybr')]
            else: sh[f] = s.get('points')
        tr.append({'label': t.get('label'), 'shapes': sh, 'src': [int(t.get('id'))]})
    return r, tr

def center(b): return ((b[0]+b[2])/2, (b[1]+b[3])/2)
def size(b): return max(b[2]-b[0], b[3]-b[1], 1)

def touches_edge(b, W=1280, H=720, m=6): return b[0] <= m or b[1] <= m or b[2] >= W-m or b[3] >= H-m

def can_link(A, B):
    fa, fb = max(A['shapes']), min(B['shapes'])
    gap = fb - fa
    if not (1 <= gap <= 3): return False
    a, b = A['shapes'][fa], B['shapes'][fb]
    if iou(a, b) >= 0.3: return True
    (ax, ay), (bx, by) = center(a), center(b)
    return ((ax-bx)**2 + (ay-by)**2) ** .5 <= 1.2 * max(size(a), size(b)) * gap and 0.5 <= size(a)/size(b) <= 2

def interp(A, B):
    fa, fb = max(A['shapes']), min(B['shapes'])
    a, b = A['shapes'][fa], B['shapes'][fb]
    for f in range(fa+1, fb):
        t = (f-fa)/(fb-fa); A['shapes'][f] = [a[i]+(b[i]-a[i])*t for i in range(4)]
    A['shapes'].update(B['shapes'])

def color_of(img, b):
    x1, y1, x2, y2 = [int(v) for v in b]
    crop = img[max(0,y1):y2, max(0,x1):x2]
    if crop.size == 0: return 'unknown'
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[...,0].astype(int), hsv[...,1].astype(int), hsv[...,2].astype(int)
    lit = (s > 60) & (v > 110)
    n = lit.sum()
    if n < 3: return 'unknown'
    red = (((h <= 8) | (h >= 170)) & lit).sum(); yel = (((h > 15) & (h <= 35)) & lit).sum()
    grn = (((h > 40) & (h <= 95)) & lit).sum()
    c = max((red, 'red'), (yel, 'yellow'), (grn, 'green'))
    return c[1] if c[0] >= 0.5*n else 'unknown'

def sign_of(img, b):
    x1, y1, x2, y2 = [int(v) for v in b]
    crop = img[max(0,y1):y2, max(0,x1):x2]
    if crop.size == 0: return 'other'
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[...,0].astype(int), hsv[...,1].astype(int), hsv[...,2].astype(int)
    m = (s > 100) & (v > 70); n = max(1, m.sum())
    red = (((h <= 8) | (h >= 170)) & m).sum()/n; yel = (((h > 15) & (h <= 35)) & m).sum()/n
    blu = (((h > 95) & (h <= 130)) & m).sum()/n
    if blu > .5: return 'mandatory'
    if red > .4: return 'prohibition'
    if yel > .4: return 'danger'
    return 'other'

def run(clip, root='.'):
    root = Path(root)
    src, tr = load(root/f'prelabel_out/{clip}_tracks.xml')
    stats = {'clip': clip, 'tracks_prelabel': len(tr), 'D1': 0, 'M1': 0, 'D2': 0}
    act = {}
    stats['by_label_before'] = {l: sum(t['label'] == l for t in tr) for l in ('drivable','traffic_light','traffic_sign','crosswalk')}
    # D1
    lights = [t for t in tr if t['label'] == 'traffic_light']
    keep = []
    for t in tr:
        if t['label'] == 'traffic_sign' and any(
            sum(1 for f in t['shapes'] if f in L['shapes'] and iou(t['shapes'][f], L['shapes'][f]) >= .5) >= max(1, len(t['shapes'])//2)
            for L in lights):
            stats['D1'] += 1; act[t['src'][0]] = 'delete'; continue
        keep.append(t)
    tr = keep
    # M1 (greedy, lặp tới khi hết nối được)
    for lab in ('traffic_light', 'traffic_sign'):
        changed = True
        while changed:
            changed = False
            T = sorted([t for t in tr if t['label'] == lab], key=lambda t: min(t['shapes']))
            for A in T:
                for B in T:
                    if A is B or B not in tr or A not in tr: continue
                    if can_link(A, B):
                        interp(A, B); A['src'] += B['src']; tr.remove(B); stats['M1'] += 1; changed = True; break
                if changed: break
    # D2
    out = []
    for t in tr:
        if t['label'] in ('traffic_light', 'traffic_sign') and len(t['shapes']) < 3 \
           and not any(touches_edge(b) for b in t['shapes'].values()):
            stats['D2'] += 1
            for i in t['src']: act[i] = 'delete'
            continue
        out.append(t)
    tr = out
    # C1: gộp các mảnh crosswalk thành 1 track (chỉ clip đã kiểm bằng mắt: MERGE_CW=c03)
    stats['C1'] = 0
    if clip in os.environ.get('MERGE_CW', '').split(','):
        cw = [t for t in tr if t['label'] == 'crosswalk']
        if len(cw) > 1:
            per = {}
            for t in cw:
                for f, pts in t['shapes'].items():
                    per.setdefault(f, []).append(np.array([[float(v) for v in q.split(',')] for q in pts.split(';')], np.float32))
            shapes, occ = {}, {}
            for f, polys in per.items():
                hull = cv2.convexHull(np.vstack(polys))[:, 0, :]
                shapes[f] = ';'.join(f'{x:.2f},{y:.2f}' for x, y in hull); occ[f] = len(polys) > 1
            src = [i for t in cw for i in t['src']]
            tr = [t for t in tr if t['label'] != 'crosswalk'] + [{'label': 'crosswalk', 'shapes': shapes, 'src': src, 'occ': occ}]
            stats['C1'] = len(cw)
    for t in tr:
        for i in t['src']: act[i] = 'edit' if len(t['src']) > 1 else 'keep'
    stats['actions'] = {str(k): v for k, v in sorted(act.items())}
    stats['labels'] = {str(i): l for i, l in enumerate([])}
    # thuộc tính + ghi XML
    frames = sorted((root/f'frames/{clip}').glob('*.jpg'))
    imgs = {i: cv2.imread(str(p)) for i, p in enumerate(frames)}
    new = ET.Element('annotations'); ET.SubElement(new, 'version').text = '1.1'
    meta = ET.SubElement(new, 'meta'); task = ET.SubElement(meta, 'task')
    for k, v in (('name', f'team45_{clip}'), ('size', '20'), ('mode', 'interpolation'), ('start_frame', '0'), ('stop_frame', '19')):
        ET.SubElement(task, k).text = v
    labels = ET.SubElement(task, 'labels')
    spec = {'drivable': ('polygon', [('occluded','checkbox','false')]),
            'crosswalk': ('polygon', [('occluded','checkbox','false')]),
            'traffic_light': ('rectangle', [('color','select','green,red,yellow,off,unknown'), ('occluded','checkbox','false')]),
            'traffic_sign': ('rectangle', [('sign_group','select','prohibition,danger,mandatory,indication,auxiliary,other'), ('occluded','checkbox','false')])}
    for l, (ty, at) in spec.items():
        L = ET.SubElement(labels, 'label'); ET.SubElement(L, 'name').text = l; ET.SubElement(L, 'type').text = ty
        A = ET.SubElement(L, 'attributes')
        for n, it, vals in at:
            a = ET.SubElement(A, 'attribute'); ET.SubElement(a, 'name').text = n
            ET.SubElement(a, 'input_type').text = it; ET.SubElement(a, 'values').text = vals
    order = {'drivable': 0, 'crosswalk': 1, 'traffic_light': 2, 'traffic_sign': 3}
    tr.sort(key=lambda t: (order[t['label']], min(t['shapes'])))
    for nid, t in enumerate(tr):
        te = ET.SubElement(new, 'track', id=str(nid), label=t['label'], source='file')
        fr = sorted(t['shapes']); f0, f1 = fr[0], fr[-1]
        for f in range(f0, min(f1+1, 20)):
            if f not in t['shapes']: continue
            key = '1' if f in (f0, f1) or (f-f0) % 5 == 0 else '0'
            if t['label'] in ('drivable', 'crosswalk'):
                oc = '1' if t.get('occ', {}).get(f) else '0'
                e = ET.SubElement(te, 'polygon', frame=str(f), keyframe=key, outside='0', occluded=oc, points=t['shapes'][f], z_order='0')
            else:
                b = t['shapes'][f]
                e = ET.SubElement(te, 'box', frame=str(f), keyframe=key, outside='0', occluded='0', z_order='0',
                                  xtl=f'{b[0]:.2f}', ytl=f'{b[1]:.2f}', xbr=f'{b[2]:.2f}', ybr=f'{b[3]:.2f}')
                mid = fr[len(fr)//2]
                if t['label'] == 'traffic_light': val = color_of(imgs[f], b)
                else: val = sign_of(imgs[mid], t['shapes'][mid])
                a = ET.SubElement(e, 'attribute', name='color' if t['label'] == 'traffic_light' else 'sign_group'); a.text = val
            ET.SubElement(e, 'attribute', name='occluded').text = 'true' if e.get('occluded') == '1' else 'false'
        if f1 < 19:
            last = te[-1]
            o = ET.SubElement(te, last.tag, dict(last.attrib, frame=str(f1+1), outside='1', keyframe='1'))
    stats['tracks_clean'] = len(tr)
    stats['by_label_after'] = {l: sum(t['label'] == l for t in tr) for l in order}
    ET.indent(new)
    outp = root/f'cvat_export/clean/{clip}_clean.xml'; outp.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(new).write(outp, encoding='utf-8', xml_declaration=True)
    return stats

if __name__ == '__main__':
    res = [run(c) for c in sys.argv[1:]]
    Path('prelabel_out').mkdir(exist_ok=True)
    json.dump(res, open('prelabel_out/clean_stats.json', 'w'), indent=1)
    for s in res: print(s)
