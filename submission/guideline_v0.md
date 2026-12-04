# Guideline v0 · Nhóm 45 · Road v2.0 · Ngày 04/12/2026

## 1. Lớp cốt lõi (4 lớp) và lý do

Dùng cả 4 lớp cho hai vòng trên các clip phải nộp. Chỉ gán phần tử đường, không gán xe, người.

| Lớp | Kiểu | Thuộc tính bắt buộc |
|---|---|---|
| drivable | polygon | occluded (true hoặc false, mặc định false). |
| crosswalk | polygon | occluded (true hoặc false, mặc định false). |
| traffic_light | rectangle | color (green, red, yellow, off, unknown), mặc định green. occluded (true hoặc false, mặc định false). |
| traffic_sign | rectangle | sign_group (prohibition, danger, mandatory, indication, auxiliary, other), mặc định prohibition. occluded (true hoặc false, mặc định false). |

## 2. Năm quy tắc quan trọng nhất cho video

1. **[R-TRK-01] ID ổn định**. Khi cùng một phần tử đường còn trong khung hình, thì track phải giữ nguyên ID qua các frame, đạt 0 lần đổi ID cho vật đó.
   - **Ví dụ dương**: f03 đến f08, cùng một biển giữ ID 7.
   - **Ví dụ âm**: f06, biển đó đổi từ ID 7 sang ID 9.
   - *Nguồn*: Road v2.0 §… · Lab ngày 20 §7, QCV-21 · Phiên bản v0

2. **[R-TRK-02] Khi bị che**. Khi vật bị che một phần, thì occluded phải là true từ frame đầu bị che và trở về false ngay khi hết che. Giữ ID nếu xác định được cùng vật, đạt 0 frame sai trạng thái.
   - **Ví dụ dương**: f05 đến f07, xe che vạch qua đường nên đặt true. Tại f08 vạch hiện rõ, đặt false.
   - **Ví dụ âm**: f06, vạch vẫn bị che nhưng occluded là false.
   - *Nguồn*: Road v2.0 §… · Lab ngày 20 §7, QCV-24 · Phiên bản v0

3. **[R-TRK-03] Kết thúc track**. Khi vật ra khỏi khung hình, thì phải bật Outside ở frame đầu tiên vật vắng mặt, đạt 0 frame gán thừa và không mất frame cuối còn thấy vật.
   - **Ví dụ dương**: f12 còn thấy biển, f13 biển ra khỏi ảnh. Bật Outside ở f13.
   - **Ví dụ âm**: Bật Outside ở f12 khi vẫn còn thấy biển.
   - *Nguồn*: Road v2.0 §… · Lab ngày 20 §7, QCV-24 · Phiên bản v0

4. **[R-TRK-04] Bắt đầu track mới**. Khi một vật mới xuất hiện, thì phải mở một track riêng ở frame đầu nhận diện được vật, đạt đúng 1 ID cho mỗi vật và 0 frame trễ.
   - **Ví dụ dương**: f04, hai mặt biển trên cùng cột hiện rõ. Tạo hai hộp với hai ID riêng tại f04.
   - **Ví dụ âm**: f04, gộp hai mặt biển vào một hộp và một ID.
   - *Nguồn*: Road v2.0 §… · Lab ngày 20 §7, QCV-21, QCV-24 · Phiên bản v0

5. **[R-LIGHT-05] Thuộc tính đổi theo thời gian**. Khi đèn đổi màu thật, thì color phải đổi đúng tại frame đầu hiển thị màu mới và giữ nguyên ID, đạt 0 frame trễ và 0 lần đổi màu giả.
   - **Ví dụ dương**: f08 đèn đỏ, f09 chuyển xanh. Đặt red ở f08 và green từ f09 trên cùng track.
   - **Ví dụ âm**: f09 đã xanh nhưng đến f10 mới đổi color.
   - *Nguồn*: Road v2.0 §… · Lab ngày 20 §7, QCV-22 · Phiên bản v0

## 3. Ca chưa rõ (để ngỏ, ghi vào edge_cases.csv)

- Khi hẻm không có bó vỉa, lấy mép tường hay rãnh thoát nước làm biên drivable?
- Khi xe che kín phần giữa crosswalk, dựa vào đâu để nối hai phần vạch còn thấy?
- Khi đèn bị lóa, dấu hiệu nào đủ để chọn off thay cho unknown?
- Khi thấy mặt biển nhưng không đọc được nội dung, xử lý sign_group thế nào nếu không có unknown?
