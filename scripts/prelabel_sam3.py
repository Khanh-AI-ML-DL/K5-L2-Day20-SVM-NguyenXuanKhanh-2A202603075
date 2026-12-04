#!/usr/bin/env python3
"""Pre-label thử bằng SAM3 (Hugging Face transformers) cho 1 clip 20 frame.

SAM3 nhận text prompt và trả mask/box/score theo từng prompt; nó KHÔNG tự gán lớp CVAT,
KHÔNG cho màu đèn hay nhóm biển Việt Nam, và không tự nối track. Kết quả dùng để
đếm giữ / sửa / xoá / bỏ sót (Task 2), không thay cho việc người kiểm lại.

Ví dụ:
    python3 prelabel_sam3.py --clip frames/c03 --prompts "road" "traffic light" "traffic sign"

Xuất: prelabel_out/<tên clip>/predictions.json  và  ảnh overlay mỗi frame.
Lưu ý: ảnh overlay chứa cảnh thật => không commit (đã chặn trong .gitignore).
Đã kiểm cú pháp, CHƯA chạy thử trên GPU/MPS thật; nếu API khác phiên bản transformers
của bạn, xem docs "Sam3Model" của Hugging Face.
"""
import argparse, json
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import Sam3Model, Sam3Processor

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True, help="thư mục chứa 20 frame, vd frames/c03")
    ap.add_argument("--prompts", nargs="+", default=["road", "traffic light", "traffic sign", "crosswalk"])
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--model", default="facebook/sam3")
    ap.add_argument("--out", default="prelabel_out")
    ap.add_argument("--no-overlay", action="store_true")
    a = ap.parse_args()

    device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    print("Thiết bị:", device)
    model = Sam3Model.from_pretrained(a.model).to(device).eval()
    proc = Sam3Processor.from_pretrained(a.model)

    clip = Path(a.clip)
    frames = sorted(clip.glob("*.jpg"))
    out_dir = Path(a.out) / clip.name
    out_dir.mkdir(parents=True, exist_ok=True)
    preds = {}

    for f in frames:
        img = Image.open(f).convert("RGB")
        preds[f.name] = {}
        overlay = np.array(img, dtype=np.float32)
        for pi, prompt in enumerate(a.prompts):
            inputs = proc(images=img, text=prompt, return_tensors="pt").to(device)
            with torch.no_grad():
                outputs = model(**inputs)
            res = proc.post_process_instance_segmentation(
                outputs, threshold=a.threshold, mask_threshold=0.5,
                target_sizes=inputs.get("original_sizes").tolist())[0]
            boxes = res["boxes"].cpu().tolist() if len(res["boxes"]) else []
            scores = res["scores"].cpu().tolist() if len(res["scores"]) else []
            preds[f.name][prompt] = [{"box_xyxy": [round(v, 1) for v in b], "score": round(s, 3)}
                                     for b, s in zip(boxes, scores)]
            if not a.no_overlay and len(res["masks"]):
                color = np.array([(255, 0, 0), (0, 200, 0), (0, 0, 255), (255, 200, 0)][pi % 4], dtype=np.float32)
                for m in res["masks"].cpu().numpy().astype(bool):
                    overlay[m] = 0.55 * overlay[m] + 0.45 * color
        if not a.no_overlay:
            Image.fromarray(overlay.clip(0, 255).astype(np.uint8)).save(out_dir / f"overlay_{f.name}")
        print(f"{f.name}: " + ", ".join(f"{p}={len(v)}" for p, v in preds[f.name].items()))

    (out_dir / "predictions.json").write_text(json.dumps(preds, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Đã ghi", out_dir / "predictions.json")

if __name__ == "__main__":
    main()
