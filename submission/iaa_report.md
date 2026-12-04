# Báo cáo đồng thuận (IAA)

Dự kiến so sánh `c01` (cảnh thực tế ___) và `c02` (cảnh thực tế ___). Cập nhật nếu nhóm chọn mã khác.

| Vòng | Bản ann1 | Bản ann2 | Người tính | Thư mục XML |
|---|---|---|---|---|
| v0 | A · Nguyễn Xuân Khánh | B | A | [v0](cvat_export/v0/) |
| v1 | C sửa bản A | D sửa bản B | B | [v1](cvat_export/v1/) |

Ghi nhận người thực hiện thực tế nếu đổi phân công. Tính hai vòng trên cùng clip, cùng ngưỡng và cùng cách lấy mẫu. Người sửa thay đổi giữa hai vòng nên cần nêu hạn chế này khi nhận xét. Tách riêng kết quả so với [team-gold](cvat_export/team-gold/).

Ngưỡng: IoU ≥ 0,5 · lệch vạch ≤ 5 px · kappa ≥ 0,8 tốt / < 0,6 phải sửa quy tắc.

## Bảng v0 → v1

| Chỉ số | Lớp / thuộc tính | v0 | v1 | Ghi chú |
|---|---|---|---|---|
| F1 | _(lớp)_ | | | |
| F1 | _(lớp)_ | | | |
| Độ lệch vạch (px) | lane | | | |
| Cohen's kappa | _(thuộc tính)_ | | | |
| ID switch | tất cả | | | |
| Flicker | _(thuộc tính)_ | | | |

## 3 chỗ đồng thuận thấp nhất (v0)

1. _(lớp/thuộc tính, số liệu, nguyên nhân A–D)_
2.
3.

## Nhận xét (mỗi kết luận kèm số liệu)

- _(vd: F1 của traffic_sign tăng x → y sau CR-`<TEAM>`-02)_
- Lưu ý: chỉ so v0 với v1 của chính nhóm; không so trực tiếp với nhóm khác nếu loại cảnh khác nhau.
