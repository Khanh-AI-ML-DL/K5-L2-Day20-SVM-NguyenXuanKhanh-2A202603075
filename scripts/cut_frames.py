#!/usr/bin/env python3
"""Cắt mỗi video một đoạn 4 s thành 20 frame JPG (5 fps, rộng 1280 px).

Đọc submission/sources.csv. CHỈ cắt clip có đủ nguồn + giấy phép/đồng ý + start_time
(đề bài: clip chưa có nguồn hợp lệ thì chưa đưa vào CVAT).

Ví dụ:
    python3 cut_frames.py --team teamA
"""
import argparse, csv, subprocess, sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True, help="tên nhóm, dùng trong tên frame")
    ap.add_argument("--sources", default="submission/sources.csv")
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--out", default="frames")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.sources, encoding="utf-8")))
    ok = skipped = 0
    for r in rows:
        cid, vid = r["clip_id"].strip(), r["video_file"].strip()
        missing = [k for k in ("source_type", "url_or_owner", "licence_or_consent", "start_time") if not r.get(k, "").strip()]
        if missing:
            print(f"[BỎ QUA] {cid}: thiếu {', '.join(missing)} trong sources.csv")
            skipped += 1
            continue
        src = Path(a.raw) / vid
        if not src.exists():
            print(f"[BỎ QUA] {cid}: không thấy {src}")
            skipped += 1
            continue
        out = Path(a.out) / cid
        out.mkdir(parents=True, exist_ok=True)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", r["start_time"].strip(), "-i", str(src),
               "-vf", "fps=5,scale=1280:-2", "-frames:v", "20", "-q:v", "2",
               str(out / f"{a.team}_{cid}_%03d.jpg")]
        subprocess.run(cmd, check=True)
        n = len(list(out.glob("*.jpg")))
        print(f"[{'OK' if n == 20 else 'LỖI'}] {cid}: {n}/20 frame")
        ok += n == 20
    print(f"\nĐủ 20 frame: {ok} clip · bỏ qua: {skipped} clip")
    sys.exit(0 if skipped == 0 and ok == len(rows) else 1)

if __name__ == "__main__":
    main()
