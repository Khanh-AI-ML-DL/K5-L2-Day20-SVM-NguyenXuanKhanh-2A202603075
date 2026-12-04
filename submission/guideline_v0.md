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

2. **[R-TRK-02] Khi bị che**. Khi vật bị che một phần, thì occluded phải là true từ frame đầu bị che và trở về false ngay khi hết che. Giữ ID nếu xác định được cùng vật, đạt 0 frame sai trạng thái.  

3. **[R-TRK-03] Kết thúc track**. Khi vật ra khỏi khung hình, thì phải bật Outside ở frame đầu tiên vật vắng mặt, đạt 0 frame gán thừa và không mất frame cuối còn thấy vật.  

4. **[R-TRK-04] Bắt đầu track mới**. Khi một vật mới xuất hiện, thì phải mở một track riêng ở frame đầu nhận diện được vật, đạt đúng 1 ID cho mỗi vật và 0 frame trễ.  

5. **[R-LIGHT-05] Thuộc tính đổi theo thời gian**. Khi đèn đổi màu thật, thì color phải đổi đúng tại frame đầu hiển thị màu mới và giữ nguyên ID, đạt 0 frame trễ và 0 lần đổi màu giả.  

## 3. Ca chưa rõ (để ngỏ, ghi vào edge_cases.csv)

- Khi hẻm không có bó vỉa, lấy mép tường hay rãnh thoát nước làm biên drivable?
- Khi xe che kín phần giữa crosswalk, dựa vào đâu để nối hai phần vạch còn thấy?
- Khi đèn bị lóa, dấu hiệu nào đủ để chọn off thay cho unknown?
- Khi thấy mặt biển nhưng không đọc được nội dung, xử lý sign_group thế nào nếu không có unknown?
