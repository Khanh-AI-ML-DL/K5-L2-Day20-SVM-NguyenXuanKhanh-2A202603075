#!/usr/bin/env python3
"""Kiểm nhanh dữ liệu: QCD-25 (nguồn), QCD-27 (quy cách), 2 overlap clip, đủ 4 loại cảnh.

Chỉ là bản dự phòng; số liệu nộp nên chạy check_dataset của lớp.
Cần Pillow: python3 -m pip install pillow
"""
import argparse, csv, hashlib, re
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

REQ_COLS = ["clip_id","video_file","source_type","url_or_owner","licence_or_consent","recorded_date",
            "location","start_time","scene","conditions","overlap","note"]
VALID_SRC = {"tu_quay", "dashcam_nguoi_than", "creative_commons"}
SCENES = {  # từ khoá -> (nhãn, tối thiểu)
    "giao_lo": ("giao lộ có đèn", 2), "vach_ro": ("đường vạch rõ", 2),
    "hem": ("hẻm / vạch mờ / không vạch", 2), "nhieu_bien": ("nhiều biển báo", 2),
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True)
    ap.add_argument("--sources", default="submission/sources.csv")
    ap.add_argument("--frames", default="frames")
    a = ap.parse_args()
    err, warn = [], []

    rows = list(csv.DictReader(open(a.sources, encoding="utf-8")))
    miss = [c for c in REQ_COLS if c not in (rows[0].keys() if rows else [])]
    if miss: err.append(f"sources.csv thiếu cột: {miss}")
    if len(rows) != 10: warn.append(f"sources.csv có {len(rows)} dòng (cần 10; ≥ 8 nếu trễ 10:05)")

    # QCD-25
    for r in rows:
        c = r["clip_id"]
        if r["source_type"].strip() not in VALID_SRC:
            err.append(f"QCD-25 {c}: source_type phải là {sorted(VALID_SRC)}")
        if not r["licence_or_consent"].strip() or not r["url_or_owner"].strip():
            err.append(f"QCD-25 {c}: thiếu url_or_owner / licence_or_consent")
        if r["source_type"].strip() == "creative_commons" and "cc" not in r["licence_or_consent"].lower():
            warn.append(f"{c}: nguồn creative_commons nhưng licence không ghi CC")

    ov = [r["clip_id"] for r in rows if r["overlap"].strip().lower() == "yes"]
    if len(ov) != 2: err.append(f"Cần đúng 2 overlap clip, đang có {len(ov)}: {ov}")

    # loại cảnh
    cnt = {k: 0 for k in SCENES}
    for r in rows:
        tags = r["scene"].lower()
        for k in SCENES:
            if k in tags: cnt[k] += 1
    for k, (lab, mn) in SCENES.items():
        if cnt[k] < mn:
            err.append(f"Thiếu loại cảnh '{lab}': {cnt[k]}/{mn} (ghi scene dùng từ khoá: {k})")

    # QCD-27
    total = 0
    for r in rows:
        c = r["clip_id"]
        d = Path(a.frames) / c
        files = sorted(d.glob("*.jpg"))
        total += len(files)
        if len(files) != 20:
            err.append(f"QCD-27 {c}: {len(files)}/20 frame"); continue
        pat = re.compile(rf"^{re.escape(a.team)}_{c}_(\d{{3}})\.jpg$")
        nums = [int(m.group(1)) if (m := pat.match(f.name)) else None for f in files]
        if None in nums or nums != list(range(1, 21)):
            err.append(f"QCD-27 {c}: tên/thứ tự frame sai (mẫu {a.team}_{c}_001..020.jpg)")
        hashes = [hashlib.md5(f.read_bytes()).hexdigest() for f in files]
        if len(set(hashes)) != len(hashes):
            err.append(f"QCD-27 {c}: có frame trùng nhau")
        if Image:
            w = {Image.open(f).size[0] for f in files}
            if w != {1280}: err.append(f"QCD-27 {c}: chiều rộng {sorted(w)} (cần 1280)")
        else:
            warn.append("Chưa cài Pillow, bỏ qua kiểm độ rộng 1280 px")

    print(f"Tổng frame: {total}/200")
    for w in dict.fromkeys(warn): print("CẢNH BÁO:", w)
    for e in err: print("LỖI    :", e)
    print("\nKẾT QUẢ:", "ĐẠT" if not err else f"{len(err)} lỗi")
    raise SystemExit(1 if err else 0)

if __name__ == "__main__":
    main()
