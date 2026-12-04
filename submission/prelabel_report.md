# Báo cáo pre-label (Task 2) · Nhóm 45

## Model đã dùng

| Lớp | Model | Cách chạy | Ghi chú |
|---|---|---|---|
| drivable, traffic_light, traffic_sign, crosswalk | SAM3 (`facebook/sam3`, Hugging Face transformers) | text prompt `road`, `traffic light`, `traffic sign`, `crosswalk`, ngưỡng 0,5, chạy từng frame (`scripts/prelabel_sam3.py`) | SAM3 không tự biết lớp CVAT, không cho màu đèn hay nhóm biển Việt Nam, không tự nối track. Kết quả ghi ở `prelabel_out/cXX_tracks.xml` |

- Clip thử để đánh giá: **c03** (clip riêng, giao lộ có đèn), 72 track, 20 frame.
- Bước sửa: `scripts/clean_tracks.py` áp 4 quy tắc, mỗi quy tắc đều đếm số lần áp dụng:
  - **D1** xoá `traffic_sign` trùng khung với `traffic_light` (IoU ≥ 0,5).
  - **M1** nối hai track cùng lớp cách nhau ≤ 3 frame khi hai khung nối gần nhau.
  - **D2** xoá track còn dưới 3 frame sau khi nối, trừ khi chạm mép ảnh.
  - **C1** gộp các mảnh `crosswalk` thành 1 track, `occluded=true` ở frame bị chia nhiều mảnh (chỉ áp cho c03, nơi đã xem bằng mắt).
- Cách đếm: **giữ** = track không đổi; **sửa** = track bị nối hoặc gộp; **xoá** = track bị loại. Mỗi track pre-label gốc được tính đúng một lần.
- Chốt pre-label dùng cho Round 1: SAM3 + `clean_tracks.py`. Lý do 1: SAM3 chạy được trên máy nhóm và cho khung khá sát vật ở cảnh giao lộ ban ngày. Lý do 2: bản gốc vỡ track (24/30 track biển ở c01 chỉ dài 1–2 frame), nên bắt buộc phải nối và lọc trước khi người gán.

## Kết quả giữ / sửa / xoá / bỏ sót (clip c03, toàn bộ 72 track)

| Lớp | Giữ | Sửa | Xoá | Bỏ sót | Tỉ lệ giữ | Tỉ lệ sửa | Tỉ lệ xoá |
|---|---|---|---|---|---|---|---|
| drivable | 1 | 0 | 0 | 0 | 100,0% | 0,0% | 0,0% |
| traffic_light | 13 | 13 | 6 | chưa đếm | 40,6% | 40,6% | 18,8% |
| traffic_sign | 2 | 12 | 11 | ≥ 1 | 8,0% | 48,0% | 44,0% |
| crosswalk | 0 | 14 | 0 | 0 | 0,0% | 100,0% | 0,0% |
| **Tổng** | **16** | **39** | **17** | **≥ 1** | **22,2%** | **54,2%** | **23,6%** |

10 track đầu của c03 (id 0–9): giữ 6, sửa 3, xoá 1 (60% / 30% / 10%).

Cả 5 clip đã dọn (c01–c05, 269 track): giữ 97 (36,1%), sửa 106 (39,4%), xoá 66 (24,5%).

| Clip | Track pre-label | Giữ | Sửa | Xoá | Track sau sửa |
|---|---|---|---|---|---|
| c01 | 61 | 16 | 30 | 15 | 28 |
| c02 | 42 | 18 | 14 | 10 | 24 |
| c03 | 72 | 16 | 39 | 17 | 26 |
| c04 | 65 | 26 | 21 | 18 | 33 |
| c05 | 29 | 21 | 2 | 6 | 22 |

**ID switch trước khi sửa:** c03 có **16** lần (số lần M1 nối hai track của cùng một vật); c01–c05 cộng lại **57** lần (18 + 8 + 16 + 14 + 1). Đây là số xấp xỉ, đếm bằng quy tắc nối chứ không đếm tay từng vật.

## 3 chỗ model sai hoặc bỏ sót trên cảnh Việt Nam

1. **Đèn đếm ngược bị gán hai lần** (c03, f0–f2): số đếm ngược xanh ("45", "44") vừa là `traffic_light` (track 3, 10) vừa là `traffic_sign` (track 34). Quy tắc D1 xoá 4 track biển trùng ở c03. Ca khó: đèn đếm ngược thuộc lớp nào? (loại B)
2. **Biển tên đường xanh dương không được gán** (c03, f19, khoảng x 1130–1210, y 430–455): model bỏ sót, và guideline chưa nói biển tên đường có phải `traffic_sign` không. (loại B, bỏ sót)
3. **Mặt sau biển tròn bị gán thành biển** (c03, f0–f11, khoảng x 274–311, y 446–480, track 36): thấy được mặt sau, không đọc được nội dung, nhưng model vẫn gán `traffic_sign`. (loại C)

Một lỗi cấu trúc ngoài 3 chỗ trên: c03 có 14 track `crosswalk` cho cùng một vạch qua đường bị xe máy che từng đoạn (f1–f12). Đã gộp thành 1 track bằng C1.

## Hạn chế cần nêu rõ

- Chỉ c03 được xem bằng mắt (frame 0, 1, 3, 5, 7, 9, 10, 12, 19). Số liệu c01, c02, c04, c05 là kết quả của quy tắc code, chưa kiểm hình ảnh. Với các clip đó, `drivable` và `crosswalk` được tính là "giữ" mà chưa xem lại.
- Số bỏ sót chỉ đếm được các chỗ nhìn thấy trực tiếp (≥ 1 ở c03). Chưa có số bỏ sót đầy đủ cho `traffic_light`.
- Thuộc tính `color` của đèn và `sign_group` của biển do heuristic màu HSV điền tự động; ở c01–c05 phần lớn đèn ra `unknown`. Các thuộc tính này cần người điền lại trong CVAT trước khi đo kappa.
- Dùng `scripts/clean_tracks.py` rồi nhập vào CVAT để người gán nhãn xem lại: bước này chưa thay thế việc kiểm từng track ở Round 1.
