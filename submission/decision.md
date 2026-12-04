# Memo quyết định

Nhóm: 45   Guideline: v1   Ngày: 04/12/2026   Dữ liệu: 10 clip / 200 frame (0 tự quay, 10 Creative Commons)
Mẫu kiểm: 60 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 11,7% (7/60) · lỗi nhẹ: 9 · lỗi dữ liệu (QCD): 0 (QCD-26 và phần ảnh của QCD-27 chưa kiểm)
Đồng thuận (2 overlap clip): F1 0,711 → 0,763, kappa `color` 0,231 → 0,663 (`sign_group` 0,614 → 0,611), ID switch 5 → 3
Quyết định: **Rework** — lý do: lỗi chính 11,7% > ngưỡng 5% (quy tắc 3); 6/7 lỗi chính nằm ở `c03`–`c05` (pre-label chưa sửa tay: 3 track chỉ hiện 1 frame QCV-24, 3 track flicker `color` QCV-22) và 1 ở `c08` (QCV-24).
Rủi ro còn lại: phần kiểm hình học bằng mắt (QC1/QC2) chưa xong nên lỗi có thể còn tăng; team-gold ghép tự động, chưa xem ảnh để chốt (F1 so với gold: `ann1` 0,976, `ann2` 0,794); `c02` còn bất đồng `drivable.occluded` (0/20) và `crosswalk` (F1 0,000); chỉ có 5 video gốc khác nhau / yêu cầu 10.

## Căn cứ (xét theo thứ tự quy tắc)

| # | Quy tắc | Số liệu nhóm 45 | Kết quả |
|---|---|---|---|
| 1 | Mẫu kiểm < 60 → kiểm thêm | 60 nhãn từ 8 clip riêng (`c03`–`c10`) | Đủ |
| 2 | ≥ 1 lỗi nặng → Rework (QCD-25 thiếu nguồn → Hold) | 0 lỗi nặng; QCD-25 đạt 10/10 dòng | Không áp dụng |
| 3 | Lỗi chính > 5% → Rework | 7/60 = **11,7%** | **Rework** |
| 4 | Còn ca chờ coach duyệt → Hold | 4/4 form ghi Approve trong `changelog.md` | (đã dừng ở quy tắc 3) |

## Lỗi chính trong mẫu (chi tiết ở `qc2_sheet.csv`)

| Mã | Số nhãn | Clip | Ghi chú |
|---|---:|---|---|
| QCV-24 (vòng đời track) | 4 | `c04` ×2, `c05`, `c08` | Track chỉ hiện 1 frame |
| QCV-22 (flicker) | 3 | `c03` ×2, `c04` | `color` dao động `green ↔ unknown` |
| QCV-23 (hình giật > 10 px, nhẹ) | 9 | `c03`, `c05` ×2, `c06` ×2, `c09` ×2, `c10` ×2 | Ứng viên, cần xem ảnh để loại trường hợp do xe chạy |

## Việc cần làm để chuyển sang Release

1. Sửa tay `c03`–`c05` theo guideline v1: nối hoặc xoá track 1 frame, sửa `color`/`sign_group` còn `unknown`/`other`; sửa track 1 frame ở `c08`.
2. Xem ảnh 60 nhãn mẫu để kiểm hình học (QC1/QC2) và xác nhận 9 ca QCV-23.
3. Kiểm lại mẫu; nếu lỗi chính ≤ 5% (≤ 3/60) và không còn ca chờ duyệt thì Release.

---

## Quy tắc quyết định (xét theo thứ tự)

1. Mẫu kiểm < 60 nhãn → kiểm thêm cho đủ.
2. Có ≥ 1 lỗi nặng → **Rework** (riêng QCD-25 do thiếu thông tin nguồn → **Hold**).
3. Lỗi chính > 5% số nhãn đã kiểm → **Rework**.
4. Còn ca chưa rõ chờ coach duyệt → **Hold**.
5. Còn lại → **Release**.

## Mã kiểm

QC1-01…12 (Day 11) · QC2-13…20 (Day 20) · QCV-21 ID (chính) · QCV-22 Flicker (chính) · QCV-23 Hình vẽ giật >10 px (nhẹ) · QCV-24 Vòng đời track (chính) · QCD-25 Nguồn (nặng) · QCD-26 Quyền riêng tư (chính) · QCD-27 Quy cách (nhẹ)
