#!/usr/bin/env python3
"""
Nối các shape pre-label (XML 'CVAT 1.1' từ prelabel_to_cvat.py) thành TRACK
(định dạng 'CVAT for video 1.1'), để import vào CVAT dưới dạng track.

Ví dụ:
  python3 scripts/shapes_to_tracks.py prelabel_out/c03_cvat.xml          # -> prelabel_out/c03_tracks.xml
  for f in prelabel_out/c*_cvat.xml; do python3 scripts/shapes_to_tracks.py "$f"; done

Cách nối: trong cùng 1 label, so khớp hộp bao của từng detection với track đang chạy
ở frame trước (IoU, sau đó dự phòng theo khoảng cách tâm + tỉ lệ kích thước).
Label trong --single (mặc định: drivable) chỉ có 1 track duy nhất cho cả clip.
Đây chỉ là pre-label: bạn vẫn phải rà soát, tách/nối lại track sai trong CVAT.
"""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path


def bbox_of(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def center(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def parse(path):
    root = ET.parse(path).getroot()
    labels = {}
    for lb in root.iterfind("./meta/task/labels/label"):
        labels[lb.findtext("name")] = (lb.findtext("color"), lb.findtext("type"))
    frames, size = {}, {}
    for im in root.findall("image"):
        f = int(im.get("id"))
        size[f] = (im.get("width"), im.get("height"))
        dets = []
        for el in im:
            if el.tag == "box":
                x1, y1, x2, y2 = (float(el.get(k)) for k in ("xtl", "ytl", "xbr", "ybr"))
                pts = [(x1, y1), (x2, y2)]
                dets.append(dict(label=el.get("label"), kind="box", pts=pts, bbox=(x1, y1, x2, y2)))
            elif el.tag == "polygon":
                pts = [tuple(float(v) for v in p.split(",")) for p in el.get("points").split(";")]
                dets.append(dict(label=el.get("label"), kind="polygon", pts=pts, bbox=bbox_of(pts)))
        frames[f] = dets
    return labels, frames, size


def link(frames, label, single, iou_thr, max_gap):
    """Trả về list track; mỗi track = {frame: det}."""
    nf = max(frames) + 1 if frames else 0
    tracks = []
    for f in range(nf):
        dets = [d for d in frames.get(f, []) if d["label"] == label]
        if not dets:
            continue
        if single:
            if not tracks:
                tracks.append({})
            tracks[0][f] = max(dets, key=lambda d: area(d["bbox"]))
            continue
        active = [t for t in tracks if f - 1 - max_gap <= max(t) <= f - 1]
        used_t, used_d = set(), set()
        pairs = []
        for ti, t in enumerate(active):
            last = t[max(t)]["bbox"]
            for di, d in enumerate(dets):
                pairs.append((iou(last, d["bbox"]), ti, di))
        for score, ti, di in sorted(pairs, reverse=True):
            if score < iou_thr or ti in used_t or di in used_d:
                continue
            active[ti][f] = dets[di]
            used_t.add(ti)
            used_d.add(di)
        # dự phòng: khoảng cách tâm + kích thước tương đương (camera di chuyển, IoU thấp)
        extra = []
        for ti, t in enumerate(active):
            if ti in used_t:
                continue
            last = t[max(t)]["bbox"]
            lc = center(last)
            scale = max(last[2] - last[0], last[3] - last[1], 1.0)
            for di, d in enumerate(dets):
                if di in used_d:
                    continue
                dc = center(d["bbox"])
                dist = ((lc[0] - dc[0]) ** 2 + (lc[1] - dc[1]) ** 2) ** 0.5 / scale
                ratio = (area(d["bbox"]) + 1) / (area(last) + 1)
                if dist < 1.0 and 0.4 < ratio < 2.5:
                    extra.append((dist, ti, di))
        for dist, ti, di in sorted(extra):
            if ti in used_t or di in used_d:
                continue
            active[ti][f] = dets[di]
            used_t.add(ti)
            used_d.add(di)
        for di, d in enumerate(dets):
            if di not in used_d:
                tracks.append({f: d})
    return tracks


def write_tracks(labels, tracks_by_label, nf, size, out):
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "size").text = str(nf)
    ET.SubElement(task, "mode").text = "interpolation"
    ET.SubElement(task, "start_frame").text = "0"
    ET.SubElement(task, "stop_frame").text = str(nf - 1)
    lbs = ET.SubElement(task, "labels")
    for name, (color, typ) in labels.items():
        lb = ET.SubElement(lbs, "label")
        ET.SubElement(lb, "name").text = name
        ET.SubElement(lb, "color").text = color or "#888888"
        ET.SubElement(lb, "type").text = typ or "any"
        ET.SubElement(lb, "attributes")
    tid = 0
    n_tracks = 0
    for label, tracks in tracks_by_label.items():
        for t in tracks:
            tr = ET.SubElement(root, "track", id=str(tid), label=label, source="auto")
            tid += 1
            n_tracks += 1
            frames_sorted = sorted(t)
            for f in frames_sorted:
                _emit(tr, t[f], f, outside=0)
            last = frames_sorted[-1]
            if last + 1 < nf:
                _emit(tr, t[last], last + 1, outside=1)
    ET.indent(root)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    return n_tracks


def _emit(tr, det, frame, outside):
    common = dict(frame=str(frame), outside=str(outside), occluded="0", keyframe="1", z_order="0")
    if det["kind"] == "box":
        x1, y1, x2, y2 = det["bbox"]
        ET.SubElement(tr, "box", **common, xtl=f"{x1:.2f}", ytl=f"{y1:.2f}", xbr=f"{x2:.2f}", ybr=f"{y2:.2f}")
    else:
        pts = ";".join(f"{x:.2f},{y:.2f}" for x, y in det["pts"])
        ET.SubElement(tr, "polygon", **common, points=pts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="prelabel_out/cXX_cvat.xml")
    ap.add_argument("--out", default=None)
    ap.add_argument("--iou", type=float, default=0.25, help="ngưỡng IoU để nối track")
    ap.add_argument("--max-gap", type=int, default=1, help="số frame bị bỏ sót tối đa vẫn nối được")
    ap.add_argument("--single", default="drivable", help="label chỉ có 1 track/clip, cách nhau dấu phẩy")
    ap.add_argument("--min-len", type=int, default=1, help="bỏ track ngắn hơn số frame này")
    a = ap.parse_args()

    labels, frames, size = parse(a.input)
    if not frames:
        raise SystemExit("XML không có <image>")
    nf = max(frames) + 1
    single = {s.strip() for s in a.single.split(",") if s.strip()}
    present = sorted({d["label"] for ds in frames.values() for d in ds})
    for l in present:
        labels.setdefault(l, ("#888888", "any"))
    out = a.out or str(Path(a.input).with_name(Path(a.input).name.replace("_cvat.xml", "_tracks.xml")))

    by_label = {}
    for l in labels:
        ts = link(frames, l, l in single, a.iou, a.max_gap)
        by_label[l] = [t for t in ts if len(t) >= a.min_len]
    n = write_tracks(labels, by_label, nf, size, out)
    print(f"{Path(a.input).name}: " + ", ".join(f"{l}={len(v)}" for l, v in by_label.items()) + f" -> {n} track -> {out}")


if __name__ == "__main__":
    main()