#!/usr/bin/env python3
"""
Tạo 1 CVAT project từ v01..v10: mỗi clip 1 task (20 frame), clip overlap -> 2 task _ann1/_ann2.

Việc script làm:
  1. Đọc submission/sources.csv (clip_id, video_file, start_time, overlap).
  2. Clip nào chưa đủ 20 frame trong frames/cXX -> cắt từ raw/vXX.mp4 bằng ffmpeg
     (5 fps, rộng 1280 px, giống scripts/cut_frames.py). Thiếu video thì bỏ qua clip đó.
  3. Tạo project + label, tạo từng task, upload frame.
  4. Nếu có prelabel_out/<clip>_cvat.xml (từ prelabel_to_cvat.py) -> import vào task.

Cài:  python3 -m pip install cvat-sdk
Chạy: python3 scripts/create_cvat_project.py --team team45 --host http://localhost:8080 \
          --user USER --password PASS
(hoặc đặt biến môi trường CVAT_USER / CVAT_PASSWORD)
"""
import argparse
import csv
import os
import subprocess
from pathlib import Path

from cvat_sdk import make_client, models
from cvat_sdk.core.proxies.tasks import ResourceType

# Tên + kiểu label: phải khớp --map của prelabel_to_cvat.py và guideline nhóm.
LABELS = [
    ("drivable", "polygon"),
    ("lane", "polyline"),
    ("traffic_light", "rectangle"),
    ("traffic_sign", "rectangle"),
    ("crosswalk", "polygon"),
]


def ensure_frames(row, team, raw, frames):
    cid = row["clip_id"].strip()
    out = Path(frames) / cid
    if len(list(out.glob("*.jpg"))) == 20:
        return True
    src = Path(raw) / row["video_file"].strip()
    if not src.exists():
        print(f"[BỎ QUA] {cid}: chưa có {src} và chưa đủ 20 frame")
        return False
    out.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-ss", row["start_time"].strip() or "00:00:00",
        "-i", str(src), "-vf", "fps=5,scale=1280:-2", "-frames:v", "20", "-q:v", "2",
        str(out / f"{team}_{cid}_%03d.jpg"),
    ]
    subprocess.run(cmd, check=True)
    n = len(list(out.glob("*.jpg")))
    print(f"[cắt] {cid}: {n}/20 frame")
    return n == 20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True)
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--user", default=os.environ.get("CVAT_USER"))
    ap.add_argument("--password", default=os.environ.get("CVAT_PASSWORD"))
    ap.add_argument("--project-name", default=None)
    ap.add_argument("--sources", default="submission/sources.csv")
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--prelabel-dir", default="prelabel_out")
    ap.add_argument("--project-id", type=int, default=None,
                    help="dùng project đã tạo sẵn trên CVAT (không tạo project mới)")
    ap.add_argument("--no-overlap-split", action="store_true", help="overlap clip chỉ tạo 1 task")
    a = ap.parse_args()
    if not a.user or not a.password:
        raise SystemExit("Thiếu --user/--password (hoặc CVAT_USER/CVAT_PASSWORD)")

    rows = list(csv.DictReader(open(a.sources, encoding="utf-8")))
    ready = [r for r in rows if ensure_frames(r, a.team, a.raw, a.frames)]
    if not ready:
        raise SystemExit("Không có clip nào đủ frame để tạo task")

    with make_client(a.host, credentials=(a.user, a.password)) as client:
        if a.project_id:
            project = client.projects.retrieve(a.project_id)
        else:
            project = client.projects.create(
                models.ProjectWriteRequest(
                    name=a.project_name or f"{a.team}_road_svm",
                    labels=[models.PatchedLabelRequest(name=n, type=t) for n, t in LABELS],
                )
            )
        print(f"Project #{project.id}: {project.name}")

        for r in ready:
            cid = r["clip_id"].strip()
            frames = sorted(str(p) for p in (Path(a.frames) / cid).glob("*.jpg"))
            is_overlap = r.get("overlap", "").strip().lower() == "yes" and not a.no_overlap_split
            names = [f"{a.team}_{cid}_ann1", f"{a.team}_{cid}_ann2"] if is_overlap else [f"{a.team}_{cid}"]
            xml = Path(a.prelabel_dir) / f"{cid}_tracks.xml"  # ưu tiên bản track
            if not xml.exists():
                xml = Path(a.prelabel_dir) / f"{cid}_cvat.xml"  # không có thì dùng bản shape
            for name in names:
                task = client.tasks.create_from_data(
                    spec=models.TaskWriteRequest(name=name, project_id=project.id),
                    resource_type=ResourceType.LOCAL,
                    resources=frames,
                    data_params={"image_quality": 95, "sorting_method": "natural"},
                )
                msg = f"task #{task.id} {name} ({len(frames)} frame)"
                if xml.exists():
                    task.import_annotations("CVAT 1.1", str(xml))
                    msg += " + pre-label"
                print(msg)

    print("Xong. Mở CVAT -> Projects để xem.")


if __name__ == "__main__":
    main()