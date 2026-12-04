# Kịch bản trình bày 5 slide (4′ trình bày + 1′ hỏi đáp) · Nhóm 45

- **File xuất**: [`present.pdf`](present.pdf) (khổ 16:9, đúng 5 slide, không dùng ảnh thô có mặt người/biển số/GPS → đạt QCD-26).
- **Tổng thời lượng nói**: **240 giây** (A: 45s + B: 35s + A: 50s + C: 60s + D: 50s).
- **Đối chiếu phân công thực tế**: khớp với [`docs/team_roles.md`](../docs/team_roles.md), [`iaa_report.md`](iaa_report.md), [`qc2_sheet.csv`](qc2_sheet.csv) và [`decision.md`](decision.md).

---

## Slide 1 · A (Nguyễn Xuân Khánh) · 45 giây · Dữ liệu & Pre-label

- **Dữ liệu (`sources.csv`)**: **10 clip / 200 frame** (20 frame/clip, 5 fps, 1280 px); **10/10 Creative Commons (CC BY 4.0)** (0 tự quay, 0 dashcam); **6 clip ban ngày** (`c01–c06`), **4 clip ban đêm** (`c07–c10`); đủ 4 loại cảnh (`giao_lo`: 7, `nhieu_bien`: 6, `hem`: 3, `vach_ro`: 2); 2 clip overlap (`c01`, `c02`).
- **Clip bị loại & rủi ro nguồn**: **0 clip bị loại** vì sai giấy phép (QCD-25 đạt 10/10 dòng), nhưng minh bạch rủi ro đa dạng nguồn: chỉ có **5 video YouTube gốc khác nhau** (`c01–c05` cắt 5 đoạn từ 1 video, `c08–c09` từ 1 video) thay vì 10 video độc lập.
- **Pre-label (`prelabel_report.md`)**: Model **SAM3** (`facebook/sam3`, ngưỡng 0,5) + `scripts/clean_tracks.py` (4 quy tắc D1, M1, D2, C1).
  - Clip thử `c03` (**72 track**): giữ **16 (22,2%)**, sửa **39 (54,2%)**, xoá **17 (23,6%)**, bỏ sót **≥ 1**; ID switch trước dọn: **16 lần**.
  - 5 clip đã dọn `c01–c05` (**269 → 133 track**): giữ **97 (36,1%)**, sửa **106 (39,4%)**, xoá **66 (24,5%)**; ID switch trước dọn: **57 lần**.
  - Hạn chế: heuristic HSV gán nhiều `color=unknown` / `sign_group=other` → bắt buộc sửa tay.

---

## Slide 2 · B (Trương Thành Đức) · 35 giây · Quy trình & Phân vai 2 vòng

- **Quy trình khép kín**: Thu thập (`sources.csv`) → Guideline v0 (4 lớp: `drivable`, `crosswalk`, `traffic_light`, `traffic_sign`) → Pre-label SAM3 → Round 1 độc lập (`v0`, 12 XML) → Đo IAA v0 + 9 ca khó + 4 CR → Guideline v1 → Round 2 đổi vai (`v1`), `team-gold`, QC 2 (60 nhãn) → Memo quyết định.
- **Phân vai thực tế (4 người)**:
  - **A · Nguyễn Xuân Khánh**: Dữ liệu, pre-label, gán `c01–c05` (`ann1` v0, 100 frame), đo IAA v0, chốt `team-gold` & `decision.md`, QC `c06–c07` (15 nhãn).
  - **B · Trương Thành Đức**: Quản lý CVAT, gán `c01–c02` (`ann2` v0) & `c06–c08` (100 frame), giữ guideline v1, tổng hợp QC, QC `c03–c04` (15 nhãn).
  - **C · Huỳnh Nhật Quang**: Gán `c09` (20 frame), phân loại 9 ca khó A–D, **sửa độc lập `ann1` v1** (`c01–c02`), đo IAA v1, kiểm QCD-25/26/27 & QC `c05, c10` (15 nhãn).
  - **D · Võ Khắc Xuân Nguyên**: Guideline v0, lập 4 form `CR-45-01..04` + `changelog.md`, gán `c10` (20 frame), **sửa độc lập `ann2` v1** (`c01–c02`), QC `c08–c09` (15 nhãn), ghép `present.pdf`.
- **Nguyên tắc kiểm soát**: Vòng 1 A vs B độc lập; Vòng 2 đổi vai C vs D sửa độc lập; QC 2 kiểm chéo 60 nhãn không ai tự kiểm bài mình.

---

## Slide 3 · A (Nguyễn Xuân Khánh) · 50 giây · Đồng thuận v0 → v1

- **Kết quả gộp 2 overlap clip (`c01 + c02`, IoU ≥ 0,5)**:
  - **F1 tổng**: **0,711 → 0,763** (`+0,052`; `c01`: `0,813 → 0,881`, `c02`: `0,622 → 0,658`).
  - Theo lớp: `drivable` **0,909 → 1,000** · `traffic_light` **0,764 → 0,768** · `traffic_sign` **0,682 → 0,740** · `crosswalk` **0,000 → 0,286** (`c01`: `0,500`, `c02`: `0,000`).
  - **Cohen's kappa `traffic_light.color`**: **0,231 → 0,663** (`+0,432`, vượt ngưỡng 0,6; riêng `c01` đạt **0,928**).
  - **ID switch**: **5 → 3** (`c02` về **0/0**). **Flicker**: `color` **17 → 0**, `occluded` **2 → 0**.
- **So với `team-gold` (gộp)**: F1 = **0,889** (`ann1`: 0,976, `ann2`: 0,794; lưu ý gold ghép tự động nghiêng về `ann1` và còn 27 mục chờ xem ảnh).
- **Điểm chưa cải thiện & hạn chế**: κ `sign_group` (`0,614 → 0,611`), `drivable.occluded` ở `c02` (đồng ý `0/20`), và có đổi người sửa giữa 2 vòng (A/B → C/D).

---

## Slide 4 · C (Huỳnh Nhật Quang) · 60 giây · 2 Edge case tiêu biểu & 4 Form CR

- **Tổng quan Task 5**: **9 ca khó** (`EC-01..09`, đủ 4 loại A–D) → lập **4 form CR (`CR-45-01..04`)**, cả **4/4 Approve** (theo uỷ quyền tự quyết định của coach), ảnh hưởng **119/192 track (62,0%)**.
- **Ca tiêu biểu 1 — `EC-01` (Loại B) · `CR-45-01` (`[R-CW-06]` — Approve)**:
  - *Bất đồng*: `crosswalk` bị xe che cắt đoạn ở `c01` (f11–f19): `ann1` tách 5 track mảnh rời (`occluded=false`), `ann2` gộp 1 track (`occluded=true`) → **F1 = 0,000** (IoU tối đa `0,392`).
  - *Quy tắc mới*: Gộp thành **1 track duy nhất** khi che ≤ 50% chiều ngang, bật `occluded=true` (bỏ nếu che > 80%). Ảnh hưởng `11` track overlap / `41` track toàn tập.
  - *Hiệu quả*: F1 `crosswalk` `c01` tăng **0,000 → 0,500**.
- **Ca tiêu biểu 2 — `EC-02 & EC-03` (Loại B + A) · `CR-45-02` (`[R-LIGHT-05b]` — Approve)**:
  - *Bất đồng*: Lệch `unknown` vs `off` chiếm **81/151** cặp lệch màu; **69** cặp `unknown`/màu thật và **17** lần flicker màu giả do giữ nguyên heuristic HSV.
  - *Quy tắc mới*: Thấy hộp đèn không bóng sáng → `off`; chỉ chọn `unknown` khi lóa/mờ/che; bắt buộc kiểm đè HSV; đèn đếm ngược gộp `traffic_light`. Ảnh hưởng `27` track overlap / `52/74` track đèn.
  - *Hiệu quả*: κ `color` tăng **0,231 → 0,663** (`c01`: **0,928**), flicker `color` **17 → 0**.
- **2 form còn lại (đều Approve)**: `CR-45-03` (`[R-DRV-07]`, 1 track `drivable` → F1 `0,909 → 1,000`) và `CR-45-04` (`[R-SIGN-08]`, bỏ biển `< 12 px` → F1 `0,682 → 0,740`).

---

## Slide 5 · D (Võ Khắc Xuân Nguyên) · 50 giây · Quyết định Rework & Bài học

- **Quyết định**: **REWORK** (dừng ở Quy tắc 3: lỗi chính **11,7% > ngưỡng 5%**).
- **Số liệu mẫu kiểm QC 2 (`qc2_sheet.csv` & `decision.md`)**:
  - **60 nhãn** riêng biệt từ 8 clip riêng `c03–c10` (4 người × 15 nhãn → Đủ mẫu).
  - **Lỗi nặng**: **0** (QCD-25 đạt 10/10 dòng; rủi ro 5 video gốc).
  - **Lỗi chính**: **7/60 = 11,7%** — `QCV-24` track 1 frame (**4**: `c04 ×2, c05, c08`) và `QCV-22` flicker `color` (**3**: `c03 ×2, c04`). **6/7 lỗi chính tập trung ở `c03–c05`** (pre-label chưa sửa tay).
  - **Lỗi nhẹ**: **9** ca ứng viên `QCV-23` (giật tâm > 10 px, chờ xem ảnh xác nhận).
  - **Cần làm để Release**: Sửa tay `c03–c05` & track 1 frame `c08` → xem ảnh kiểm hình học QC1/QC2 + 9 ca QCV-23 → kiểm lại đạt lỗi chính ≤ 5% (≤ 3/60).
- **1 Bài học rút ra**: **Pre-label tự động chỉ tăng tốc dựng khung, không thể thay bước rà tay trước khi chốt dữ liệu** — giữ nguyên output pre-label trên `c01–c05` gây **17** flicker, **150/151** cặp lệch màu ở v0 và **6/7** lỗi chính đẩy cả gói sang **Rework (11,7%)**; ngược lại khi siết quy tắc `guideline v1`, flicker về **0** và κ `color` tăng **+0,432**.
