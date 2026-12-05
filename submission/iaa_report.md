# Báo cáo đồng thuận (IAA) · Nhóm 45

So sánh 2 clip chung (overlap): `c01` (`giao_lo`, ban ngày, 20 frame) và `c02` (`giao_lo`, ban ngày, 20 frame) theo [`sources.csv`](sources.csv).

| Vòng | Bản ann1 | Bản ann2 | Người tính | Thư mục / File XML |
|---|---|---|---|---|
| v0 | A · Nguyễn Xuân Khánh | B · Trương Thành Đức | A | [`v0`](cvat_export/v0/) (`team45_c01_Khanh.xml` vs `team45_c01_duc.xml`; `team45_c02_Khanh.xml` vs `team45_c02_duc.xml`) |
| v1 | C · Huỳnh Nhật Quang (sửa bản A) | D · Võ Khắc Xuân Nguyên (sửa bản B) | C | [`v1`](cvat_export/v1/) (`team45_c01_ann1.xml` vs `team45_c01_ann2.xml`; `team45_c02_ann1.xml` vs `team45_c02_ann2.xml`) |

Tính hai vòng trên cùng 2 clip (`c01`, `c02`), cùng ngưỡng và cùng cách lấy mẫu. Người sửa thay đổi giữa hai vòng (A/B → C/D) nên cần nêu hạn chế này khi so sánh v0 → v1. Tách riêng kết quả so với [`team-gold`](cvat_export/team-gold/).

- **Ngưỡng**: IoU ≥ 0,5 · lệch vạch ≤ 5 px (N/A vì nhóm chỉ dùng 4 lớp, không dùng `lane`) · Cohen's kappa ≥ 0,8 tốt / < 0,6 bắt buộc sửa quy tắc.
- **Công cụ đo**: `scripts/iaa_check.py` do nhóm tự viết (đề mục 11: lớp không phát script). Cùng script, cùng ngưỡng cho cả v0 (2 cặp XML trong `v0/`) và v1 (2 cặp XML trong `v1/`).

## Kiểm tra cặp XML và thứ tự frame (v0)

- **Thứ tự và số lượng frame**: Cả 4 file (`c01`, `c02` × `Khanh`, `duc`) đều đủ **20 frame** (`0..19`, tương ứng ảnh `001..020`), toạ độ nằm gọn trong khung `1280×720` (`c01`: `x ∈ [0,0; 1280,0]`, `y ∈ [2,7; 719,0]`; `c02`: `x ∈ [0,0; 1279,0]`, `y ∈ [321,9; 719,0]`).
- **Định nghĩa lớp và thuộc tính**: Đủ đúng 4 lớp theo [`guideline_v0.md`](guideline_v0.md) (`drivable`, `crosswalk`, `traffic_light`, `traffic_sign`), **0** hình thiếu thuộc tính bắt buộc (`occluded`, `color`, `sign_group`).
- **Khác biệt cấu trúc phát hiện khi kiểm cặp XML**:
  - Bản `ann1` (Khánh) xuất ở chế độ `mode=interpolation`, **100%** track có `source="file"` (`c01`: 28 track / 251 hình XML + 3 hình nội suy = 254 hình; `c02`: 24 track / 284 hình XML + 6 hình nội suy = 290 hình), số track trùng khít đầu ra `clean_tracks.py` trong [`prelabel_report.md`](prelabel_report.md) và nhiều thuộc tính `color`/`sign_group` vẫn mang giá trị heuristic HSV (`unknown`/`other`).
  - Bản `ann2` (Đức) xuất ở chế độ `mode=annotation`, gồm cả track `file` và `manual` (`c01`: 15 track / 201 hình; `c02`: 13 track / 228 hình), 0 khoảng trống frame bên trong track.

## Bảng tổng hợp v0 → v1 (gộp 2 overlap clip `c01 + c02`)

| Chỉ số | Lớp / thuộc tính | v0 (gộp `c01 + c02`) | v1 | Ghi chú |
|---|---|---:|---:|---|
| F1 (IoU ≥ 0,5) | `drivable` | **0,909** (TP 40, FN 0, FP 8) | **1,000** (TP 40, FN 0, FP 0) | v0 `c01`: 1,000 · `c02`: 0,833 (ann2 thêm 2 track phụ, 8 hình) → v1 `c01`: 1,000 · `c02`: 1,000 |
| F1 (IoU ≥ 0,5) | `traffic_light` | **0,764** (TP 218, FN 74, FP 61) | **0,768** (TP 218, FN 71, FP 61) | v0 `c01`: 0,918 · `c02`: 0,639 → v1 `c01`: 0,921 · `c02`: 0,643 |
| F1 (IoU ≥ 0,5) | `traffic_sign` | **0,682** (TP 88, FN 77, FP 5) | **0,740** (TP 87, FN 55, FP 6) | v0 `c01`: 0,774 · `c02`: 0,597 → v1 `c01`: 0,817 · `c02`: 0,667 |
| F1 (IoU ≥ 0,5) | `crosswalk` | **0,000** (TP 0, FN 47, FP 9) | **0,286** (TP 5, FN 21, FP 4) | v0 `c01`: 0,000 · `c02`: 0,000 → v1 `c01`: 0,500 · `c02`: 0,000 (ann2 không gán `crosswalk`) |
| **F1 tổng (micro)** | **tất cả 4 lớp** | **0,711** (TP 346 / ann1 544 / ann2 429) | **0,763** (TP 350 / ann1 497 / ann2 421) | v0 `c01`: **0,813** · `c02`: **0,622** → v1 `c01`: **0,881** · `c02`: **0,658** |
| Độ lệch vạch (px) | `lane` | **N/A** | N/A | Nhóm 45 chỉ dùng 4 lớp, không gán lớp `lane` |
| Cohen's kappa | `traffic_light.color` | **0,231** (218 cặp, đồng ý 30,7%) | **0,663** (218 cặp, đồng ý 76,6%) | v0 `c01`: 0,167 · `c02`: 0,194 → v1 `c01`: **0,928** · `c02`: 0,397 (v1 gộp đã vượt ngưỡng 0,6) |
| Cohen's kappa | `traffic_sign.sign_group` | **0,614** (88 cặp, đồng ý 76,1%) | **0,611** (87 cặp, đồng ý 75,9%) | v0 `c01`: 0,388 · `c02`: 1,000 → v1 `c01`: 0,382 · `c02`: 1,000 (gần như không đổi) |
| Cohen's kappa | `drivable.occluded` | **0,000** (40 cặp, đồng ý 50,0%) | **0,000** (40 cặp, đồng ý 50,0%) | `c01`: 100% `false` ở cả 2 vòng · `c02`: đồng ý 0/20 ở cả 2 vòng (ann1 `false`, ann2 `true`) |
| Cohen's kappa | `traffic_light.occluded` | **0,000** (218 cặp, đồng ý 98,6%) | **0,000** (218 cặp, đồng ý 98,6%) | ann1 0/218 `true`, ann2 3/218 `true` (`p_o = p_e`) |
| Cohen's kappa | `traffic_sign.occluded` | **0,000** (88 cặp, đồng ý 97,7%) | không xác định (87 cặp, đồng ý 100%, 1 giá trị `false`) | ann1 0/88 `true`, ann2 2/88 `true` (`p_o = p_e`) |
| ID switch | tất cả (`ann1→ann2` / `ann2→ann1`) | **1 / 4** (tổng **5**) | **1 / 2** (tổng **3**) | v0 `c01`: 1 / 3 · `c02`: 0 / 1 → v1 `c01`: 1 / 2 · `c02`: 0 / 0 |
| Flicker | `color` (`ann1` / `ann2`) | **17 / 0** | **0 / 0** | v0 `c01`: 11 / 0 · `c02`: 6 / 0 → v1: 0 ở cả 2 clip |
| Flicker | `occluded` (`ann1` / `ann2`) | **0 / 2** | **0 / 0** | v0 `c02`: 0 / 2 (`t11`, `t12` `traffic_sign`) → v1: 0 ở cả 2 clip |
| Flicker | `sign_group` (`ann1` / `ann2`) | **0 / 0** | **0 / 0** | Không có flicker `sign_group` ở cả 2 clip |

## Chi tiết từng clip (v0)

### Clip `c01` (`team45_c01_Khanh.xml`: 28 track / 254 hình vs `team45_c01_duc.xml`: 15 track / 201 hình)

| Lớp | ann1 | ann2 | Khớp (TP) | Chỉ ann1 (FN) | Chỉ ann2 (FP) | F1 | Frame lệch nhiều nhất (`f001..f020`) |
|---|---:|---:|---:|---:|---:|---:|---|
| `drivable` | 20 | 20 | 20 | 0 | 0 | 1,000 | — |
| `traffic_light` | 136 | 119 | 117 | 19 | 2 | 0,918 | `f003:3, f011:3, f009:2` |
| `traffic_sign` | 71 | 53 | 48 | 23 | 5 | 0,774 | `f003:6, f001:4, f002:4` |
| `crosswalk` | 27 | 9 | 0 | 27 | 9 | 0,000 | `f014:4, f015:4, f016:4` |
| **Tổng** | **254** | **201** | **185** | **69** | **16** | **0,813** | |

- **Thuộc tính (`c01`)**: `drivable.occluded` 20/20 (100%, 1 giá trị `false`); `traffic_light.color` 42/117 (35,9%, **κ = 0,167**); `traffic_light.occluded` 114/117 (97,4%, **κ = 0,000**); `traffic_sign.occluded` 48/48 (100%, 1 giá trị `false`); `traffic_sign.sign_group` 27/48 (56,2%, **κ = 0,388**).
- **ID switch (`c01`)**: `ann1→ann2` = **1** (`ann1#12` `traffic_light`: frame 16 khớp `ann2#2`, frame 18 chuyển sang `ann2#3`); `ann2→ann1` = **3** (`ann2#3` `traffic_light`: frame 17→18 đổi `ann1#10 → ann1#12`; `ann2#14` `traffic_sign`: frame 0→1→3 đổi `ann1#16 → ann1#22 → ann1#24`).
- **Flicker (`c01`)**: `ann1` có **11** lần flicker `color` (`t7`: 4, `t9`: 2, `t12`: 3, `t13`: 2 — toàn bộ là dao động `green ↔ unknown`); `ann2` có **0** lần.

### Clip `c02` (`team45_c02_Khanh.xml`: 24 track / 290 hình vs `team45_c02_duc.xml`: 13 track / 228 hình)

| Lớp | ann1 | ann2 | Khớp (TP) | Chỉ ann1 (FN) | Chỉ ann2 (FP) | F1 | Frame lệch nhiều nhất (`f001..f020`) |
|---|---:|---:|---:|---:|---:|---:|---|
| `drivable` | 20 | 28 | 20 | 0 | 8 | 0,833 | `f017:2, f018:2, f015:1` |
| `traffic_light` | 156 | 160 | 101 | 55 | 59 | 0,639 | `f007:12, f002:9, f009:9` |
| `traffic_sign` | 94 | 40 | 40 | 54 | 0 | 0,597 | `f009:4, f010:4, f011:4` |
| `crosswalk` | 20 | 0 | 0 | 20 | 0 | 0,000 | `f002:2, f003:2, f004:2` |
| **Tổng** | **290** | **228** | **161** | **129** | **67** | **0,622** | |

- **Thuộc tính (`c02`)**: `drivable.occluded` 0/20 (0,0%, **κ = 0,000**); `traffic_light.color` 25/101 (24,8%, **κ = 0,194**); `traffic_light.occluded` 101/101 (100%, 1 giá trị `false`); `traffic_sign.occluded` 38/40 (95,0%, **κ = 0,000**); `traffic_sign.sign_group` 40/40 (100,0%, **κ = 1,000**).
- **ID switch (`c02`)**: `ann1→ann2` = **0**; `ann2→ann1` = **1** (`ann2#4` `traffic_light`: frame 0→2 đổi `ann1#9 → ann1#13`).
- **Flicker (`c02`)**: `ann1` có **6** lần flicker `color` (`t7`: 3, `t9`: 1, `t10`: 2 — dao động `yellow/green ↔ unknown`); `ann2` có **2** lần flicker `occluded` (`t11`, `t12` `traffic_sign`: frame 15 `false` → frame 16 `true` → frame 17 `false`).

## 3 chỗ đồng thuận thấp nhất (v0)

1. **`crosswalk` — F1 = 0,000** (gộp 2 clip: `ann1` = 47 hình, `ann2` = 9 hình, TP = 0; cả `c01` và `c02` đều F1 = 0,000) — **Nguyên nhân: Loại B + Loại A/D**.
   - Ở `c01`, `ann1` giữ 5 track mảnh rời rạc từ pre-label SAM3 (`t1–t5`, frame 9–19, `occluded=false`), còn `ann2` gộp thành 1 vùng bao lớn (`t1`, frame 11–19, `occluded=true`). IoU lớn nhất giữa từng mảnh `ann1` và `ann2` chỉ đạt **0,392** (frame 18), và ngay cả khi hợp nhất toàn bộ mảnh `ann1` thì IoU cao nhất cũng chỉ **0,475** (< 0,5).
   - Ở `c02`, `ann1` có 5 track (20 hình, frame 0–14) còn `ann2` có **0** track.
   - Đúng vào câu hỏi đang để ngỏ ở mục 3 [`guideline_v0.md`](guideline_v0.md) (*nối hai phần `crosswalk` bị xe che giữa bằng cách nào?* — loại B) đồng thời do `ann1` chưa chạy gộp mảnh/rà tay sau pre-label (loại A/D).

2. **`traffic_light.color` — Cohen's kappa = 0,231** (218 cặp khớp, đồng ý 67/218 = **30,7%**; `c01` κ = **0,167**, `c02` κ = **0,194**, đều dưới ngưỡng 0,6) — **Nguyên nhân: Loại A/D + Loại B**.
   - Trong **151 cặp lệch**, có **150 cặp (99,3%)** do `ann1` để `unknown` (từ heuristic HSV của `clean_tracks.py`, chưa sửa tay trên CVAT) trong khi `ann2` gán màu cụ thể: `unknown` vs `off` = **81 cặp** (`c01`: 39, `c02`: 42), `unknown` vs `green` = **34 cặp**, `unknown` vs `red` = **20 cặp**, `unknown` vs `yellow` = **15 cặp**; chỉ **1 cặp** lệch màu thật (`yellow` vs `red` ở `c02`).
   - Hệ quả trực tiếp: **17 lần flicker `color`** ở `ann1` (`c01`: 11, `c02`: 6), vi phạm `[R-LIGHT-05]` và `QCV-22`.
   - Riêng nhóm lệch lớn nhất **81/151 cặp (`unknown` vs `off`)** phản ánh đúng khoảng trống mục 3 [`guideline_v0.md`](guideline_v0.md) (*dấu hiệu nào chọn `off` thay cho `unknown`?* — loại B).

3. **`drivable.occluded` — Cohen's kappa = 0,000** (gộp 2 clip: 40 cặp, đồng ý 20/40 = **50,0%**; riêng `c02` đồng ý **0/20 = 0,0%**, κ = **0,000**) — **Nguyên nhân: Loại B + Loại A**.
   - Ở `c02`, toàn bộ 20/20 frame của track `drivable` chính (`t0`) được `ann1` gán `occluded=false` nhưng `ann2` gán `occluded=true`; đồng thời `ann2` tách thêm 2 track `drivable` phụ (`t1` frame 14–19, `t2` frame 16–17, IoU = 0,000 với `ann1`) làm F1 `drivable` ở `c02` giảm xuống **0,833**.
   - Ngoài ra trên toàn bộ 346 cặp khớp của mọi lớp, `ann1` có **0/346** hình `occluded=true` (so với `ann2` có 25/346), kéo kappa của `traffic_light.occluded` (đồng ý 98,6%) và `traffic_sign.occluded` (đồng ý 97,7%) về **0,000** do `p_o = p_e`. Guideline v0 chưa định rõ ngưỡng che khuất trên `drivable` khi đường có nhiều xe máy (loại B).

## Nhận xét (v0 — mỗi kết luận kèm số liệu)

- **Chênh lệch tổng thể giữa 2 clip overlap**: F1 tổng của `c01` đạt **0,813** (TP 185 / 254 ann1 / 201 ann2), cao hơn `c02` **0,191** điểm (F1 = **0,622**, TP 161 / 290 ann1 / 228 ann2). Độ lệch ở `c02` tập trung vào `traffic_light` (F1 = **0,639**, 55 FN + 59 FP) và `traffic_sign` (F1 = **0,597**, 54 FN, 0 FP).
- **`traffic_sign.sign_group` ở `c01` cũng dưới ngưỡng 0,6**: đạt **κ = 0,388** (27/48 = 56,2%) do toàn bộ **21/21** cặp lệch là `ann1` để `other` còn `ann2` gán `prohibition` (20) hoặc `mandatory` (1); trong khi ở `c02` đạt **κ = 1,000** (40/40), kéo gộp 2 clip lên **κ = 0,614** (vẫn dưới ngưỡng tốt 0,8). Đồng thời `ann1` có nhiều hơn `ann2` **72** hình biển báo (`165` vs `93`, FN = 77), cần chốt quy tắc loại mặt sau biển và biển không đọc được nội dung ở Task 5.
- **Ổn định ID và thuộc tính theo thời gian**: ghi nhận **5** lần ID switch hai chiều (`1` từ `ann1→ann2` ở `c01`; `4` từ `ann2→ann1`: 3 ở `c01`, 1 ở `c02`), tập trung ở `traffic_light` (3 lần) và `traffic_sign` (2 lần). Flicker tập trung ở `ann1.color` (**17** lần) do chưa chỉnh tay đầu ra heuristic HSV, và `ann2.occluded` (**2** lần tại frame 16 của `c02`).
- **Định hướng trực tiếp cho Task 5 (gửi ≥ 3 form CR để ra guideline v1)**:
  1. Quy tắc gộp vùng `crosswalk` bị xe che thành 1 track duy nhất kèm điều kiện bật `occluded=true` (tác động trực tiếp đến F1 = 0,000, 47 + 9 hình).
  2. Quy tắc phân biệt `traffic_light.color`: `off` vs `unknown` (và bắt buộc người gán kiểm đè heuristic HSV để xử lý 81 cặp lệch `unknown`/`off` và 17 lần flicker).
  3. Quy tắc `drivable`: 1 track hay tách nhiều track khi bị che/phân nhánh, và ngưỡng bật `occluded=true` cho mặt đường (xử lý 20/20 frame lệch ở `c02` + 8 hình FP).
  4. Quy tắc `traffic_sign`: xử lý mặt sau biển / biển mờ không đọc được nội dung (bỏ qua hay gán `other`, xử lý 77 FN và 21 cặp lệch `sign_group` ở `c01`).
- **Lưu ý so sánh**: chỉ so v0 với v1 của chính Nhóm 45 trên cùng 2 clip `c01`, `c02`; không so trực tiếp với nhóm khác nếu loại cảnh khác nhau.

## Chi tiết từng clip (v1)

Chạy lệnh:

```bash
V=submission/cvat_export/v1
python scripts/iaa_check.py $V/team45_c01_ann1.xml $V/team45_c01_ann2.xml \
                            $V/team45_c02_ann1.xml $V/team45_c02_ann2.xml
```

### Clip `c01` (`team45_c01_ann1.xml`: 19 track / 228 hình vs `team45_c01_ann2.xml`: 15 track / 201 hình)

| Lớp | ann1 | ann2 | Khớp (TP) | Chỉ ann1 (FN) | Chỉ ann2 (FP) | F1 | Frame lệch nhiều nhất (`f001..f020`) |
|---|---:|---:|---:|---:|---:|---:|---|
| `drivable` | 20 | 20 | 20 | 0 | 0 | 1,000 | — |
| `traffic_light` | 135 | 119 | 117 | 18 | 2 | 0,921 | `f003:3, f009:2, f010:2` |
| `traffic_sign` | 62 | 53 | 47 | 15 | 6 | 0,817 | `f003:5, f001:4, f002:3` |
| `crosswalk` | 11 | 9 | 5 | 6 | 4 | 0,500 | `f012:2, f013:2, f014:2` |
| **Tổng** | **228** | **201** | **189** | **39** | **12** | **0,881** | |

- **Thuộc tính (`c01`)**: `drivable.occluded` 20/20 (100%, 1 giá trị); `crosswalk.occluded` 5/5 (100%, 1 giá trị); `traffic_light.color` 113/117 (96,6%, **κ = 0,928**); `traffic_light.occluded` 114/117 (97,4%, **κ = 0,000**); `traffic_sign.occluded` 47/47 (100%, 1 giá trị); `traffic_sign.sign_group` 26/47 (55,3%, **κ = 0,382**).
- **ID switch (`c01`)**: `ann1→ann2` = **1**, `ann2→ann1` = **2**.
- **Flicker (`c01`)**: **0** ở cả 2 bản (`occluded`, `color`, `sign_group`).

### Clip `c02` (`team45_c02_ann1.xml`: 18 track / 269 hình vs `team45_c02_ann2.xml`: 11 track / 220 hình)

| Lớp | ann1 | ann2 | Khớp (TP) | Chỉ ann1 (FN) | Chỉ ann2 (FP) | F1 | Frame lệch nhiều nhất (`f001..f020`) |
|---|---:|---:|---:|---:|---:|---:|---|
| `drivable` | 20 | 20 | 20 | 0 | 0 | 1,000 | — |
| `traffic_light` | 154 | 160 | 101 | 53 | 59 | 0,643 | `f007:12, f002:9, f009:9` |
| `traffic_sign` | 80 | 40 | 40 | 40 | 0 | 0,667 | `f009:3, f010:3, f011:3` |
| `crosswalk` | 15 | 0 | 0 | 15 | 0 | 0,000 | `f001:1, f002:1, f003:1` |
| **Tổng** | **269** | **220** | **161** | **108** | **59** | **0,658** | |

- **Thuộc tính (`c02`)**: `drivable.occluded` 0/20 (0,0%, **κ = 0,000**); `traffic_light.color` 54/101 (53,5%, **κ = 0,397**); `traffic_light.occluded` 101/101 (100%, 1 giá trị); `traffic_sign.occluded` 40/40 (100%, 1 giá trị); `traffic_sign.sign_group` 40/40 (100%, **κ = 1,000**).
- **ID switch (`c02`)**: **0 / 0**.
- **Flicker (`c02`)**: **0** ở cả 2 bản.

## 3 chỗ đồng thuận thấp nhất (v1)

1. **`drivable.occluded` ở `c02` — đồng ý 0/20 (κ = 0,000), không đổi so với v0.** `ann1` để `false`, `ann2` để `true` ở cả 20 frame. Quy tắc `[R-DRV-07]` (`CR-45-03`, che ≥ 30% mới bật `true`) đã sửa được phần số track (F1 `drivable` `c02` 0,833 → 1,000) nhưng ngưỡng 30% vẫn được hai người ước lượng khác nhau → vẫn là **loại B**. Đề xuất cho vòng sau: thêm ảnh ví dụ đúng/sai cho mức che 30% và cách ước lượng (chia mặt đường thành lưới 10 ô).
2. **`crosswalk` ở `c02` — F1 = 0,000** (`ann1` 15 hình, `ann2` 0 hình). `[R-CW-06]` (`CR-45-01`) giúp `c01` tăng từ 0,000 lên 0,500 nhưng ở `c02` hai người bất đồng ngay ở việc có gán vạch hay không (f001–f015), không phải ở cách gộp. Cần Reviewer xem lại f001–f003 khi chốt team-gold.
3. **`traffic_sign.sign_group` ở `c01` — κ = 0,382** (26/47 = 55,3%), không đổi so với v0 (0,388). `[R-SIGN-08]` (`CR-45-04`) chưa được áp dụng hết: bản `ann1` vẫn còn `sign_group = other`. Đồng thời `ann1` nhiều hơn `ann2` 15 hình biển (FN = 15).

## Nhận xét v0 → v1 (mỗi kết luận kèm số liệu)

- **F1 tổng tăng 0,052** (0,711 → 0,763). `c01` tăng 0,068 (0,813 → 0,881), `c02` tăng 0,036 (0,622 → 0,658).
- **Màu đèn cải thiện nhiều nhất**: κ `traffic_light.color` 0,231 → **0,663** (+0,432), vượt ngưỡng bắt buộc sửa 0,6; riêng `c01` đạt **0,928** (≥ 0,8). Flicker `color` 17 → **0**. Đây là tác dụng của `[R-LIGHT-05b]` (`CR-45-02`): bắt buộc sửa tay đầu ra heuristic HSV.
- **`drivable` đạt F1 = 1,000** ở cả 2 clip (v0: 0,909) nhờ `[R-DRV-07]` mục (1) mỗi clip 1 track.
- **`crosswalk` tăng 0,000 → 0,286**, chủ yếu ở `c01` (0,500); `c02` vẫn 0,000.
- **ID switch giảm 5 → 3**; flicker `occluded` 2 → 0.
- **Chưa cải thiện**: κ `sign_group` 0,614 → 0,611 và `drivable.occluded` (đồng ý 50,0% ở cả 2 vòng). Hai quy tắc `CR-45-03` mục (2) và `CR-45-04` cần thêm ví dụ minh hoạ.
- **κ `traffic_light.occluded` = 0,000 dù đồng ý 98,6%**: gần như mọi nhãn là `false` nên `p_o ≈ p_e`, kappa không phản ánh bất đồng thật.

## Hạn chế khi so sánh v0 → v1

- Người sửa đổi giữa hai vòng (v0: A/B; v1: C/D), nên một phần thay đổi có thể do đổi người, không chỉ do guideline v1.
- Bản `ann2` của `c01` ở v1 có cùng số track và số hình với v0 (15 track / 201 hình), tức gần như giữ nguyên bản v0; thay đổi v0 → v1 ở `c01` chủ yếu đến từ bản `ann1`.

## So với team-gold (chấm chất lượng nhãn)

`team-gold/team45_c01_gold.xml`, `team45_c02_gold.xml` được ghép tự động từ hai bản v1 theo guideline v1: track hai bên khớp (IoU ≥ 0,5) lấy hình của `ann1`; thuộc tính lệch giữa `unknown`/`other` và giá trị cụ thể thì lấy giá trị cụ thể (`[R-LIGHT-05b]`, `[R-SIGN-08]`); track chỉ có ở một bên vẫn giữ lại. `c01`: 20 track (14 ghép, 6 một bên); `c02`: 19 track (10 ghép, 9 một bên).

| Bản v1 so với gold (gộp `c01 + c02`) | F1 tổng | F1 `crosswalk` | F1 `traffic_light` | F1 `traffic_sign` | κ `color` | κ `sign_group` |
|---|---:|---:|---:|---:|---:|---:|
| `ann1` (C) | **0,976** | 1,000 | 0,967 | 0,986 | 0,890 | 0,762 |
| `ann2` (D) | **0,794** | 0,286 | 0,810 | 0,762 | 0,807 | 0,977 |

Chi tiết từng clip (F1 theo IoU ≥ 0,5; TP / số hình bản v1 / số hình gold):

| Clip | Bản | F1 tổng | `crosswalk` | `drivable` | `traffic_light` | `traffic_sign` | κ `color` | κ `sign_group` | `drivable.occluded` đồng ý |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `c01` | `ann1` | **0,991** (228 / 228 / 232) | 1,000 | 1,000 | 1,000 | 0,969 | 0,959 | 0,548 | 100% |
| `c01` | `ann2` | **0,891** (193 / 201 / 232) | 0,500 | 1,000 | 0,921 | 0,857 | 0,982 | 0,951 | 100% |
| `c02` | `ann1` | **0,964** (269 / 269 / 289) | 1,000 | 1,000 | 0,939 | 1,000 | 0,819 | 1,000 | 100% |
| `c02` | `ann2` | **0,711** (181 / 220 / 289) | 0,000 | 1,000 | 0,725 | 0,667 | 0,633 | 1,000 | 0% |

- **F1 gộp cả 2 bản, 2 clip so với gold = 0,889** (TP 871 / 918 hình v1 / 1.042 hình gold). Theo thang chấm mục 8 (F1 ≤ 0,50 → 0 điểm, ≥ 0,85 → 13 điểm), mức này nằm trên ngưỡng 0,85.
- **Điểm thấp nhất là `ann2` ở `c02` (0,711)**: không gán `crosswalk` (gold có 15 hình), thiếu 40 hình `traffic_sign` và 53 hình `traffic_light` so với gold, `drivable.occluded` lệch 20/20 frame. Đây đúng là 2 chỗ đồng thuận thấp nhất của v1 (xem phía trên).
- **`ann1` ở `c01` có κ `sign_group` = 0,548**: gold đã đổi các biển `ann1` để `other` sang nhóm cụ thể của `ann2` theo `[R-SIGN-08]`, nên `ann1` lệch gold ở thuộc tính này dù hình vẽ khớp.

- **Gold nghiêng về `ann1`**: hình vẽ, các ca còn lệch và mọi track chỉ có ở một bên đều lấy theo `ann1`, nên F1 của `ann1` so với gold (0,976) cao hơn `ann2` (0,794) một phần do cách ghép, không chỉ do chất lượng.
- **Gold chưa được Reviewer xem ảnh để chốt**: còn 27 mục cần chốt (`c01`: 10, `c02`: 17), gồm `drivable.occluded` ở `c02` (đang theo `ann1` = `false`), màu đèn lệch thật ở `c02` (`yellow` vs `red`, `green` vs `yellow`), `crosswalk` chỉ có ở `ann1` của `c02`, và 1 biển có khả năng vẽ trùng ở `c01` (track 18, IoU TB 0,87 với track 9). Số liệu so với gold có thể đổi sau khi chốt.
