# Guideline v0 — Nhóm `<TEAM>`

Cơ sở: Guideline Road v2.0 · QCVN 41. Người giữ: _(Guideline owner)_ · Ngày: _(điền)_

## 1. Lớp nhãn được chọn (4–5 lớp) và lý do

> Gợi ý khởi đầu theo yêu cầu 4 loại cảnh bắt buộc; nhóm xác nhận lại sau khi xem contact sheet.

| Lớp | Kiểu vẽ | Thuộc tính bắt buộc (theo Road v2.0) | Lý do chọn (có số liệu) |
|---|---|---|---|
| `lane` | polyline | _(điền)_ | _vd: x/10 clip có vạch rõ_ |
| `drivable` | polygon | _(điền)_ | _vd: x/10 clip là hẻm không vạch_ |
| `traffic_light` | hộp chữ nhật | color _(điền thêm)_ | _vd: x/10 clip giao lộ có đèn_ |
| `traffic_sign` | hộp chữ nhật | nhóm biển _(điền)_ | _vd: x/10 clip nhiều biển_ |
| `crosswalk` | _(điền)_ | _(điền)_ | |

Các lớp không gán trong v0: _(liệt kê + lý do)_. Không gán xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp; khi chúng che phần tử đường thì đánh dấu phần tử đó **occluded**.

## 2. Năm quy tắc quan trọng nhất cho video

1. **Giữ ID**: _(vật còn trong cảnh giữ nguyên ID suốt clip; …)_
2. **Bị xe máy che**: _(che tối đa __ frame và chắc là cùng vạch → giữ ID cũ + occluded; không chắc → mở track mới + ghi edge-case log)_
3. **Kết thúc track**: _(khi vật ra khỏi hình hoặc …)_
4. **Mở track mới**: _(khi …)_
5. **Đổi thuộc tính theo thời gian**: _(chỉ đổi tại frame đèn đổi màu thật; không để màu nhảy qua lại giữa hai frame liền nhau)_

## 3. Vùng không gán

- Chữ giờ, tốc độ, toạ độ GPS in trên hình
- Nắp capo
- Vết bẩn trên kính
- _(bổ sung từ lỗi dữ liệu loại D)_

## 4. Ca còn chưa rõ

- _(liệt kê, đồng bộ với `edge_cases.csv`)_
