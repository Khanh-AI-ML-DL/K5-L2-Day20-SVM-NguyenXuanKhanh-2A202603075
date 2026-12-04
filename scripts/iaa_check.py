#!/usr/bin/env python3
"""
Đo đồng thuận giữa 2 bản gán (ann1, ann2) của 1 hoặc nhiều clip, định dạng CVAT for video 1.1 (có <track>).

  # 1 clip:
  python3 scripts/iaa_check.py submission/cvat_export/v0/team45_c01_Khanh.zip \
                               submission/cvat_export/v0/team45_c01_duc.zip
  # Nhiều clip (in từng clip + bảng tổng hợp gộp):
  python3 scripts/iaa_check.py submission/cvat_export/v0/team45_c01_Khanh.zip \
                               submission/cvat_export/v0/team45_c01_duc.zip \
                               submission/cvat_export/v0/team45_c02_Khanh.zip \
                               submission/cvat_export/v0/team45_c02_duc.zip

Chỉ số: F1 theo lớp (IoU >= 0.5), Cohen's kappa cho thuộc tính (occluded, color, sign_group)
trên các cặp hình đã khớp, ID switch giữa hai bản, flicker thuộc tính (A->B->A trong <= 3 frame).
Đây là bản đối chiếu nhanh của mình; số nộp bài phải lấy từ công cụ iaa_video của lớp.
"""
import argparse
import collections
import io
import sys
import xml.etree.ElementTree as ET
import zipfile

import cv2
import numpy as np

ATTRS = {"traffic_light": ["occluded", "color"], "traffic_sign": ["occluded", "sign_group"],
         "drivable": ["occluded"], "crosswalk": ["occluded"]}


def read_xml(path):
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            name = next(n for n in z.namelist() if n.endswith("annotations.xml"))
            return ET.fromstring(z.read(name))
    return ET.parse(path).getroot()


def pts_of(el):
    if el.tag == "box":
        x1, y1, x2, y2 = (float(el.get(k)) for k in ("xtl", "ytl", "xbr", "ybr"))
        return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    return [tuple(float(v) for v in p.split(",")) for p in el.get("points").split(";")]


def load(path):
    root = read_xml(path)
    nf = int(root.findtext("meta/task/size") or 0)
    w = int(root.findtext("meta/task/original_size/width") or 1280)
    h = int(root.findtext("meta/task/original_size/height") or 720)
    items = []  # dict(frame,label,tid,pts,attrs,kind)
    for t in root.findall("track"):
        tid, label = int(t.get("id")), t.get("label")
        seq = []
        for s in t:
            if s.tag not in ("box", "polygon"):
                continue
            attrs = {a.get("name"): (a.text or "") for a in s.findall("attribute")}
            attrs.setdefault("occluded", "true" if s.get("occluded") == "1" else "false")
            seq.append(dict(frame=int(s.get("frame")), out=s.get("outside") == "1", pts=pts_of(s),
                            attrs=attrs, kind=s.tag))
        seq.sort(key=lambda d: d["frame"])
        for i, a in enumerate(seq):
            if a["out"]:
                continue
            items.append(dict(a, label=label, tid=tid, interp=False))
            nxt = seq[i + 1] if i + 1 < len(seq) else None
            end = (nxt["frame"] if nxt else nf)  # sau shape cuối chưa outside -> kéo dài tới hết
            for f in range(a["frame"] + 1, end):
                if nxt and nxt["out"] is False and a["kind"] == "box" and len(a["pts"]) == 4:
                    k = (f - a["frame"]) / (nxt["frame"] - a["frame"])
                    pts = [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k) for p, q in zip(a["pts"], nxt["pts"])]
                else:
                    pts = a["pts"]
                items.append(dict(a, frame=f, pts=pts, label=label, tid=tid, interp=True))
    # frame có sẵn trong XML thắng frame tự nội suy
    uniq = {}
    for it in items:
        k = (it["tid"], it["frame"])
        if k not in uniq or (uniq[k]["interp"] and not it["interp"]):
            uniq[k] = it
    for im in root.findall("image"):  # dự phòng nếu là bản export theo ảnh
        f = int(im.get("id"))
        for e in im:
            if e.tag in ("box", "polygon"):
                attrs = {a.get("name"): (a.text or "") for a in e.findall("attribute")}
                attrs.setdefault("occluded", "true" if e.get("occluded") == "1" else "false")
                tid = -1 - len(uniq)
                uniq[(tid, f)] = dict(frame=f, label=e.get("label"), tid=tid, pts=pts_of(e),
                                      attrs=attrs, kind=e.tag, interp=False)
    return list(uniq.values()), (w, h), nf


def mask(pts, wh):
    m = np.zeros((wh[1], wh[0]), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 1)
    return m


def iou(a, b):
    i, u = (a & b).sum(), (a | b).sum()
    return i / u if u else 0.0


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return None, 0, None
    cats = sorted({x for p in pairs for x in p})
    po = sum(1 for a, b in pairs if a == b) / n
    pe = sum((sum(1 for a, _ in pairs if a == c) / n) * (sum(1 for _, b in pairs if b == c) / n) for c in cats)
    k = 1.0 if pe == 1 else (po - pe) / (1 - pe)
    return k, n, po


def flicker(items, attr):
    """Đếm kiểu A -> B -> A (hoặc A -> B -> B -> A) trong tối đa 3 frame của cùng 1 track."""
    by = collections.defaultdict(dict)
    for it in items:
        if attr in it["attrs"]:
            by[it["tid"]][it["frame"]] = it["attrs"][attr]
    n = 0
    for seq in by.values():
        fs = sorted(seq)
        for i in range(len(fs) - 2):
            f0, f1, f2 = fs[i], fs[i + 1], fs[i + 2]
            if f2 - f0 <= 3 and seq[f0] == seq[f2] != seq[f1]:
                n += 1
            elif i + 3 < len(fs) and fs[i + 3] - f0 <= 3 and seq[f0] == seq[fs[i + 3]] != seq[f1] == seq[f2]:
                n += 1
    return n


def eval_pair(ann1, ann2, iou_thr=0.5):
    A, wh, nf = load(ann1)
    B, wh2, nf2 = load(ann2)
    for it in A + B:
        it["m"] = mask(it["pts"], wh)
    labels = sorted({i["label"] for i in A + B})
    frames = sorted({i["frame"] for i in A + B})
    tp = collections.Counter(); fp = collections.Counter(); fn = collections.Counter()
    pair_attr = collections.defaultdict(list)
    link = collections.defaultdict(dict)   # ann1 tid -> {frame: ann2 tid}
    link2 = collections.defaultdict(dict)  # ann2 tid -> {frame: ann1 tid}
    miss = collections.defaultdict(collections.Counter)
    for f in frames:
        for l in labels:
            a1 = [x for x in A if x["frame"] == f and x["label"] == l]
            b1 = [x for x in B if x["frame"] == f and x["label"] == l]
            cand = sorted(((iou(x["m"], y["m"]), i, j) for i, x in enumerate(a1) for j, y in enumerate(b1)), reverse=True)
            ua, ub = set(), set()
            for s, i, j in cand:
                if s < iou_thr:
                    break
                if i in ua or j in ub:
                    continue
                ua.add(i); ub.add(j)
                tp[l] += 1
                x, y = a1[i], b1[j]
                for at in ATTRS.get(l, ["occluded"]):
                    if at in x["attrs"] and at in y["attrs"]:
                        pair_attr[(l, at)].append((x["attrs"][at], y["attrs"][at]))
                link[x["tid"]][f] = y["tid"]; link2[y["tid"]][f] = x["tid"]
            fn[l] += len(a1) - len(ua); fp[l] += len(b1) - len(ub)
            miss[l][f] += (len(a1) - len(ua)) + (len(b1) - len(ub))

    sw1 = sum(sum(1 for f1_, f2_ in zip(sorted(m), sorted(m)[1:]) if m[f1_] != m[f2_]) for m in link.values())
    sw2 = sum(sum(1 for f1_, f2_ in zip(sorted(m), sorted(m)[1:]) if m[f1_] != m[f2_]) for m in link2.values())
    fl1 = {at: flicker(A, at) for at in ("occluded", "color", "sign_group")}
    fl2 = {at: flicker(B, at) for at in ("occluded", "color", "sign_group")}
    return dict(
        ann1=ann1, ann2=ann2,
        n_tracks1=len({i["tid"] for i in A}), n_shapes1=len(A),
        n_tracks2=len({i["tid"] for i in B}), n_shapes2=len(B),
        labels=labels, tp=tp, fp=fp, fn=fn, pair_attr=pair_attr,
        sw1=sw1, sw2=sw2, fl1=fl1, fl2=fl2, miss=miss,
    )


def print_report(res, title=None):
    if title:
        print(f"=== {title} ===")
    if res.get("ann1"):
        print(f"ann1: {res['ann1']}  ({res['n_tracks1']} track, {res['n_shapes1']} hình)")
        print(f"ann2: {res['ann2']}  ({res['n_tracks2']} track, {res['n_shapes2']} hình)\n")
    else:
        print(f"ann1 tổng: {res['n_tracks1']} track, {res['n_shapes1']} hình")
        print(f"ann2 tổng: {res['n_tracks2']} track, {res['n_shapes2']} hình\n")
    tp, fp, fn = res["tp"], res["fp"], res["fn"]
    print("| Lớp | ann1 | ann2 | Khớp (TP) | Chỉ ann1 (FN) | Chỉ ann2 (FP) | F1 |\n|---|---|---|---|---|---|---|")
    T = [0, 0, 0]
    rows = []
    for l in res["labels"]:
        p = tp[l] / (tp[l] + fp[l]) if tp[l] + fp[l] else 0
        r = tp[l] / (tp[l] + fn[l]) if tp[l] + fn[l] else 0
        f1 = 2 * p * r / (p + r) if p + r else 0
        rows.append((l, f1))
        print(f"| {l} | {tp[l] + fn[l]} | {tp[l] + fp[l]} | {tp[l]} | {fn[l]} | {fp[l]} | {f1:.3f} |")
        T[0] += tp[l]; T[1] += fp[l]; T[2] += fn[l]
    p = T[0] / (T[0] + T[1]) if T[0] + T[1] else 0
    r = T[0] / (T[0] + T[2]) if T[0] + T[2] else 0
    print(f"| **Tổng** | {T[0] + T[2]} | {T[0] + T[1]} | {T[0]} | {T[2]} | {T[1]} | {2 * p * r / (p + r) if p + r else 0:.3f} |\n")

    print("| Lớp | Thuộc tính | Số cặp | Đồng ý (%) | Cohen's kappa |\n|---|---|---|---|---|")
    low = []
    for (l, at), prs in sorted(res["pair_attr"].items()):
        k, n, po = kappa(prs)
        ks = "không xác định (1 giá trị duy nhất)" if k is None or (len({x for q in prs for x in q}) == 1) else f"{k:.3f}"
        print(f"| {l} | {at} | {n} | {po * 100:.1f} | {ks} |")
        if k is not None and len({x for q in prs for x in q}) > 1:
            low.append((k, f"{l}.{at}"))

    print(f"\nID switch (ann1 -> ann2): {res['sw1']} · (ann2 -> ann1): {res['sw2']}")
    print("Flicker ann1: " + ", ".join(f"{k}={v}" for k, v in res["fl1"].items()))
    print("Flicker ann2: " + ", ".join(f"{k}={v}" for k, v in res["fl2"].items()))

    print("\n3 chỗ đồng thuận thấp nhất:")
    cand = [(f1, f"F1 {l}") for l, f1 in rows if tp[l] + fp[l] + fn[l]] + low
    for v, name in sorted(cand)[:3]:
        print(f"  - {name}: {v:.3f}")
    if res.get("miss"):
        print("\nFrame lệch nhiều nhất theo lớp (frame: số hình không khớp):")
        for l in res["labels"]:
            top = res["miss"][l].most_common(3)
            print(f"  {l}: " + ", ".join(f"f{f + 1:03d}:{n}" for f, n in top if n))


def main():
    ap = argparse.ArgumentParser(description="Đo IAA cho 1 hoặc nhiều cặp (ann1 ann2 [ann1_2 ann2_2 ...]).")
    ap.add_argument("files", nargs="+", help="các cặp file ann1 ann2 (số lượng chẵn)")
    ap.add_argument("--iou", type=float, default=0.5)
    a = ap.parse_args()
    if len(a.files) < 2 or len(a.files) % 2 != 0:
        ap.error("Cần truyền số chẵn đường dẫn theo từng cặp: ann1 ann2 [ann1_2 ann2_2 ...]")

    results = []
    for idx in range(0, len(a.files), 2):
        res = eval_pair(a.files[idx], a.files[idx + 1], a.iou)
        results.append(res)
        if idx > 0:
            print("\n" + "-" * 60 + "\n")
        print_report(res)

    if len(results) > 1:
        agg_tp = collections.Counter(); agg_fp = collections.Counter(); agg_fn = collections.Counter()
        agg_attr = collections.defaultdict(list)
        agg_fl1 = collections.Counter(); agg_fl2 = collections.Counter()
        for r in results:
            agg_tp += r["tp"]; agg_fp += r["fp"]; agg_fn += r["fn"]
            for k, v in r["pair_attr"].items():
                agg_attr[k].extend(v)
            agg_fl1.update(r["fl1"]); agg_fl2.update(r["fl2"])
        agg = dict(
            n_tracks1=sum(r["n_tracks1"] for r in results),
            n_shapes1=sum(r["n_shapes1"] for r in results),
            n_tracks2=sum(r["n_tracks2"] for r in results),
            n_shapes2=sum(r["n_shapes2"] for r in results),
            labels=sorted(set(agg_tp) | set(agg_fp) | set(agg_fn)),
            tp=agg_tp, fp=agg_fp, fn=agg_fn, pair_attr=agg_attr,
            sw1=sum(r["sw1"] for r in results), sw2=sum(r["sw2"] for r in results),
            fl1={k: agg_fl1[k] for k in ("occluded", "color", "sign_group")},
            fl2={k: agg_fl2[k] for k in ("occluded", "color", "sign_group")},
        )
        print("\n" + "=" * 60 + "\n")
        print_report(agg, title=f"TỔNG HỢP ({len(results)} clip)")


if __name__ == "__main__":
    sys.exit(main())