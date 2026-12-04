# Lab Ngày 20 · Xưởng nhãn video Road/SVM

> AI20K K5 · L2–L3 · Ngày 20 · Quy trình gán nhãn video giao thông Việt Nam:
> pre-label → gán độc lập → đo đồng thuận → xử lý ca khó → guideline v1 → QC → Release / Hold / Rework.

| | |
|---|---|
| **Trưởng nhóm** | Nguyễn Xuân Khánh |
| **Mã sinh viên** | 2A202603075 |
| **Tên nhóm** | `Team 45` |
| **Guideline** | Road v2.0 → guideline nhóm v0 → v1 |

## ⚠️ Quyền riêng tư (đọc trước khi push)

Đề bài yêu cầu video và frame **chỉ lưu trong thư mục Drive của lớp, không đăng công khai**.
Vì vậy repo này:

- **Chỉ chứa** tài liệu, báo cáo, số liệu, script. **Không chứa** video, frame, contact sheet (đã chặn trong `.gitignore`).
- Nên để repo ở chế độ **Private**.
- Không commit ảnh có biển số xe, mặt người, toạ độ GPS. Ảnh minh hoạ phải làm mờ trước.

## Thành viên và vai trò

**[Mở bảng phân công 4 người, lịch làm việc và danh sách kiểm trước khi nộp](docs/team_roles.md)**

| Người | Vòng 1 | Vòng 2 | Clip kiểm chéo (15 nhãn/người) |
|---|---|---|---|
| A · Nguyễn Xuân Khánh | Dữ liệu, c01–c05 | Reviewer, team-gold, quyết định | c06, c07 |
| B · Trương Thành Đức | CVAT, c01–c02 và c06–c08 | Giữ guideline, đo IAA và tổng hợp QC | c03, c04 |
| C · Huỳnh Nhật Quang | Reviewer, c09 | Sửa bản ann1 của c01 và c02 | c05, c10 |
| D · Võ Khắc Xuân Nguyên | Guideline, form, c10 | Sửa bản ann2 của c01 và c02, nộp bài | c08, c09 |

Điền tên và MSV của B, C, D trong bảng phân công. Đặt mã nhóm thay cho `<TEAM>` khi đặt tên file. Dự kiến dùng c01 và c02 làm hai clip chung sau khi xác nhận loại cảnh.

## Cấu trúc repo

```
.
├── README.md
├── .gitignore
├── docs/
│   └── team_roles.md            # phân vai round 1 / round 2
├── scripts/
│   ├── cut_frames.py            # cắt 10 clip × 20 frame từ sources.csv (cần ffmpeg)
│   ├── check_dataset.py         # kiểm QCD-25, QCD-27 + đủ 4 loại cảnh
│   └── prelabel_sam3.py         # pre-label bằng SAM3 (Hugging Face transformers, chạy MPS/CPU)
├── submission/                  # = gói nộp mục 7 của đề
│   ├── sources.csv
│   ├── guideline_v0.md          # xuất ra guideline_v0.pdf để nộp
│   ├── guideline_v1.md          # xuất ra guideline_v1.pdf để nộp
│   ├── changelog.md
│   ├── prelabel_report.md
│   ├── iaa_report.md
│   ├── edge_cases.csv
│   ├── qc2_sheet.csv
│   ├── decision.md
│   ├── present_outline.md       # nội dung 5 slide → xuất present.pdf
│   └── cvat_export/             # XML theo v0/, v1/ và team-gold/
├── raw/                         # video gốc (KHÔNG commit)
└── frames/                      # frames/cXX/ (KHÔNG commit)
```

Script chính thức của lớp (`make_clips`, `check_dataset`, `prelabel_acceptance`, `iaa_video`,
`check_tracks`, `gold_compare`) nằm trong repo `K5-L23-Day20-SVM-Student`. Các script trong
`scripts/` ở đây là bản dự phòng/bổ sung; **số liệu nộp nên chạy bằng script của lớp**.

## Cài đặt

Trên Windows, mở PowerShell tại thư mục dự án. Kiểm tra bằng `python --version` và `ffmpeg -version`. Dùng `python` thay cho `python3` trong lệnh bên dưới nếu máy dùng lệnh `python`. Script `cut_frames.py` chỉ cắt ảnh. A dùng thêm `make_clips` của lớp để tạo contact sheet nếu có.

```bash
# macOS
brew install ffmpeg
python3 -m pip install pillow                 # cho check_dataset.py
python3 -m pip install torch transformers     # cho prelabel_sam3.py (đã có sẵn trên máy)
ffmpeg -version
```

## Quy trình theo giờ (09:30–13:00)

| Giờ | Task | Việc | File kết quả |
|---|---|---|---|
| 09:40–10:05 | **0** Thu thập | Lọc 10 video, cắt 10 × 20 frame, điền nguồn, tạo task CVAT. **Coach kiểm 10:05** | `sources.csv`, `frames/`, `contact_sheet.jpg` |
| 10:05–10:20 | **1** Guideline v0 | Chọn 4–5 lớp + lý do, viết 1 trang, gán thử 3 frame | `guideline_v0`, `edge_cases.csv` (≥ 3 dòng) |
| 10:20–10:35 | **2** Pre-label | Chạy model trên 1 clip, đếm giữ / sửa / xoá / bỏ sót | `prelabel_report.md` |
| 10:35–11:05 | **3** Round 1 | A và B gán độc lập c01, c02 rồi mỗi người 3 clip riêng. C gán c09, D gán c10 | `cvat_export/v0/*.xml` |
| 11:05–11:20 | **4** Đồng thuận v0 | F1, độ lệch vạch, kappa, ID switch, flicker | `iaa_report.md` (v0) |
| 11:30–11:50 | **5** Bất đồng + form | Phân loại A–D, ≥ 5 ca, ≥ 3 form, guideline v1 | `edge_cases.csv`, `changelog.md`, `guideline_v1` |
| 11:50–12:10 | **6** Round 2 + QC | Đổi vai, đo lại v1, Phiếu QC 2 (≥ 60 nhãn), quyết định | `iaa_report.md` (v1), `qc2_sheet.csv`, `decision.md` |
| 12:10–12:20 | **7** Slide | Khuôn 5 slide | `present.pdf` |
| 12:50–13:00 | Exit ticket + retro | 3 + 3 câu | form của lớp |

## Checklist yêu cầu dữ liệu (Task 0)

- [ ] 10 video khác nhau, mỗi video 1 đoạn liên tục 4 s, 5 fps → 20 frame/clip, tổng 200 frame
- [ ] Camera nhìn phía trước, quay ngang, ≥ 720p, frame rộng 1280 px
- [ ] ≥ 2 giao lộ có đèn · ≥ 2 đường vạch rõ · ≥ 2 hẻm/vạch mờ/không vạch · ≥ 2 đoạn nhiều biển báo
- [ ] Nên có ≥ 1 clip ban đêm hoặc mưa
- [ ] 2 overlap clip (≥ 1 giao lộ có đèn + 1 vạch mờ/bị xe máy che nhiều), `overlap=yes`
- [ ] Mỗi clip có dòng hợp lệ trong `sources.csv` (nguồn + giấy phép/đồng ý). **Chưa có nguồn thì chưa gán**
- [ ] Không dùng: tua nhanh, quay dọc, rung mạnh, logo che > 10%, camera quay người, tai nạn, video ghép/chỉnh màu, YouTube giấy phép chuẩn, dataset chưa đọc điều khoản
- [ ] Không có clip quay khi người quay đang lái (nếu có → loại và 0/10 tiêu chí thu thập)

## Ghi cột `scene` trong sources.csv

Để `check_dataset.py` đếm được loại cảnh, ghi một hoặc nhiều từ khoá, cách nhau bằng dấu `;`:
`giao_lo` · `vach_ro` · `hem` · `nhieu_bien` (vd: `giao_lo;nhieu_bien`). `source_type` dùng đúng:
`tu_quay` / `dashcam_nguoi_than` / `creative_commons`.

## Lệnh nhanh

```bash
# 1. Cắt frame (kiểm nguồn hợp lệ trước khi cắt)
python3 scripts/cut_frames.py --team <TEAM> --sources submission/sources.csv

# 2. Kiểm dataset (QCD-25, QCD-27, đủ loại cảnh)
python3 scripts/check_dataset.py --team <TEAM> --sources submission/sources.csv --frames frames

# 3. Pre-label thử bằng SAM3 trên 1 clip
python3 scripts/prelabel_sam3.py --clip frames/c03 --prompts "road" "traffic light" "traffic sign" "crosswalk"
```

## Quy tắc buổi học

1. Mọi quyết định về quy tắc gán nhãn đều phải ghi lại.
2. **Không sửa guideline bằng lời nói** — mọi thay đổi qua form (sửa không qua form: −5 điểm).
3. Mọi kết luận phải có số liệu cụ thể, không dùng "khoảng", "chắc là" (−5/kết luận thiếu số liệu).
4. Clip chưa có nguồn hợp lệ thì chưa gán.
5. Overlap clip: mỗi người gán riêng, không trao đổi cho đến Task 5.

## Quy ước đặt tên

- Video: `raw/v01.mp4` … `raw/v10.mp4`
- Frame: `frames/c01/<TEAM>_c01_001.jpg` … `_020.jpg`
- CVAT task: `<TEAM>_c01` (clip riêng); overlap: `<TEAM>_c01_ann1`, `<TEAM>_c01_ann2`
- Export: `<TEAM>_c01_ann1.xml` (CVAT for video 1.1); team-gold: `<TEAM>_c01_gold.xml`

## Quyết định (điền cuối buổi)

Xem [`submission/decision.md`](submission/decision.md).
