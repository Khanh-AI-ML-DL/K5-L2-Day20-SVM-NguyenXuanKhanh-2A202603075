# Guideline v1 (Dự thảo chờ duyệt form) · Nhóm 45 · Road v2.0 · Ngày 04/12/2026

> [!IMPORTANT]
> **Quy tắc bắt buộc**: Chỉ giữ lại và kích hoạt trong bản `guideline_v1.pdf` chính thức những quy tắc có mã form được coach đánh dấu **`Approve`** trong [`changelog.md`](changelog.md). Mọi form bị **`Reject`** phải xoá khỏi Mục 3; mọi form **`Need info`** chuyển lại xuống Mục 4 (*Ca chưa rõ*). Sửa quy tắc không qua form bị trừ 5 điểm.
>
> D gửi 4 form `CR-45-01` … `CR-45-04`, cập nhật trạng thái duyệt vào [`changelog.md`](changelog.md) và bàn giao cho B rà mã form, chốt bản cuối rồi xuất `submission/guideline_v1.pdf`.

---

## 1. Lớp cốt lõi (4 lớp) và lý do

Giữ nguyên 4 lớp cốt lõi từ v0 cho cả hai vòng trên các clip phải nộp. Chỉ gán phần tử đường, không gán xe, người.

| Lớp | Kiểu | Thuộc tính bắt buộc |
|---|---|---|
| `drivable` | polygon | `occluded` (`true` hoặc `false`, mặc định `false`). |
| `crosswalk` | polygon | `occluded` (`true` hoặc `false`, mặc định `false`). |
| `traffic_light` | rectangle | `color` (`green`, `red`, `yellow`, `off`, `unknown`, mặc định `green`); `occluded` (`true` hoặc `false`, mặc định `false`). |
| `traffic_sign` | rectangle | `sign_group` (`prohibition`, `danger`, `mandatory`, `indication`, `auxiliary`, `other`, mặc định `prohibition`); `occluded` (`true` hoặc `false`, mặc định `false`). |

## 2. Năm quy tắc cốt lõi cho video (giữ từ v0)

1. **[R-TRK-01] ID ổn định**. Khi cùng một phần tử đường còn trong khung hình, thì track phải giữ nguyên ID qua các frame, đạt 0 lần đổi ID cho vật đó.
   - *Ví dụ dương*: f03 đến f08, cùng một biển giữ ID 7.
   - *Ví dụ âm*: f06, biển đó đổi từ ID 7 sang ID 9.
   - *Nguồn*: Road v2.0 · Lab ngày 20 §7, `QCV-21` · Phiên bản v0.

2. **[R-TRK-02] Khi bị che**. Khi vật bị che một phần, thì `occluded` phải là `true` từ frame đầu bị che và trở về `false` ngay khi hết che. Giữ ID nếu xác định được cùng vật, đạt 0 frame sai trạng thái.
   - *Ví dụ dương*: f05 đến f07, xe che vạch qua đường nên đặt `true`. Tại f08 vạch hiện rõ, đặt `false`.
   - *Ví dụ âm*: f06, vạch vẫn bị che nhưng `occluded` là `false`.
   - *Nguồn*: Road v2.0 · Lab ngày 20 §7, `QCV-24` · Phiên bản v0.

3. **[R-TRK-03] Kết thúc track**. Khi vật ra khỏi khung hình, thì phải bật `Outside` ở frame đầu tiên vật vắng mặt, đạt 0 frame gán thừa và không mất frame cuối còn thấy vật.
   - *Ví dụ dương*: f12 còn thấy biển, f13 biển ra khỏi ảnh. Bật `Outside` ở f13.
   - *Ví dụ âm*: Bật `Outside` ở f12 khi vẫn còn thấy biển.
   - *Nguồn*: Road v2.0 · Lab ngày 20 §7, `QCV-24` · Phiên bản v0.

4. **[R-TRK-04] Bắt đầu track mới**. Khi một vật mới xuất hiện, thì phải mở một track riêng ở frame đầu nhận diện được vật, đạt đúng 1 ID cho mỗi vật và 0 frame trễ.
   - *Ví dụ dương*: f04, hai mặt biển trên cùng cột hiện rõ. Tạo hai hộp với hai ID riêng tại f04.
   - *Ví dụ âm*: f04, gộp hai mặt biển vào một hộp và một ID.
   - *Nguồn*: Road v2.0 · Lab ngày 20 §7, `QCV-21`, `QCV-24` · Phiên bản v0.

5. **[R-LIGHT-05] Thuộc tính đổi theo thời gian**. Khi đèn đổi màu thật, thì `color` phải đổi đúng tại frame đầu hiển thị màu mới và giữ nguyên ID, đạt 0 frame trễ và 0 lần đổi màu giả.
   - *Ví dụ dương*: f08 đèn đỏ, f09 chuyển xanh. Đặt `red` ở f08 và `green` từ f09 trên cùng track.
   - *Ví dụ âm*: f09 đã xanh nhưng đến f10 mới đổi `color`.
   - *Nguồn*: Road v2.0 · Lab ngày 20 §7, `QCV-22` · Phiên bản v0.

## 3. Quy tắc bổ sung cho v1 (DỰ THẢO — CHỈ ÁP DỤNG KHI FORM ĐƯỢC COACH APPROVE)

6. **[R-CW-06] Gộp `crosswalk` bị che** — Mã form: `CR-45-01` · *Trạng thái: CHỜ COACH DUYỆT*.
   - Khi một vạch qua đường bị xe che cắt đoạn thành nhiều mảnh nhưng vẫn thấy ≥ 20% chiều ngang vạch (khoảng che ở giữa ≤ 50% chiều ngang), thì **gộp thành đúng 1 track `crosswalk` duy nhất** nối thẳng qua đoạn bị che và bật `occluded=true` ở mọi frame có xe/vật che bất kỳ phần nào của vạch; chỉ bỏ qua khi bị che kín > 80% không xác định được biên vạch. Không tách nhiều track mảnh rời cho cùng 1 vạch.
   - *Ví dụ dương*: `c01` f11–f19, 1 track `crosswalk` bao trọn cả 2 đầu vạch bị xe máy che giữa, `occluded=true`.
   - *Ví dụ âm*: `c01` f11–f19, giữ 5 track mảnh rời từ pre-label SAM3 và để `occluded=false`.
   - *Nguồn*: `CR-45-01` · Ca khó `EC-01` (`QCV-21`, `QCV-24`).

7. **[R-LIGHT-05b] Phân biệt `off` vs `unknown`, đèn đếm ngược & kiểm đè HSV** — Mã form: `CR-45-02` · *Trạng thái: CHỜ COACH DUYỆT*.
   - (a) Chọn `color=off` khi thấy rõ mặt hộp đèn nhưng **không có bóng nào phát sáng**; chỉ chọn `color=unknown` khi đèn bị lóa sáng, mờ, bị che khuất hoặc quay ngang khiến không xác định được trạng thái.
   - (b) Người gán **bắt buộc kiểm tra và ghi đè** giá trị `color` sinh bởi heuristic HSV ở bước pre-label, đạt 0 lần flicker giả (`green/yellow ↔ unknown`).
   - (c) Đèn đếm ngược gắn chung cột gộp chung trong lớp `traffic_light` theo màu đèn tín hiệu đang sáng (không gán `traffic_sign`); bộ đếm ngược đứng tách biệt không có bóng tín hiệu thì bỏ qua.
   - *Ví dụ dương*: `c01` f00–f19, hộp đèn thấy rõ đang tắt đặt `off`; `c03` f00–f02 không gán `traffic_sign` chồng lên đèn đếm ngược.
   - *Ví dụ âm*: Để nguyên `unknown` cho đèn đang tắt hoặc để `color` nhảy `green → unknown → green` trong 3 frame liên tiếp.
   - *Nguồn*: `CR-45-02` · Ca khó `EC-02`, `EC-03`, `EC-07` (`QCV-22`).

8. **[R-DRV-07] Quy tắc 1 track `drivable`, ngưỡng `occluded` & biên hẻm** — Mã form: `CR-45-03` · *Trạng thái: CHỜ COACH DUYỆT*.
   - (a) Mỗi clip chỉ gán **đúng 1 track `drivable`** bao mặt đường xe chạy được liên thông phía trước; không tạo thêm track `drivable` phụ khi xe chạy ngang chia nhỏ hình ảnh.
   - (b) Chỉ bật `drivable.occluded=true` khi xe/vật cản che **≥ 30%** diện tích mặt đường chính phía trước hoặc cắt đôi vùng `drivable`; xe máy lưu thông thưa (< 30%) giữ `occluded=false`.
   - (c) Tại hẻm hoặc đường hẹp không có bó vỉa, lấy **mép rãnh thoát nước** (nếu có) hoặc **mép tường/vật cản cố định sát mặt đường** làm biên `drivable`.
   - *Ví dụ dương*: `c02` f00–f19, giữ 1 track `drivable` duy nhất; chỉ bật `occluded=true` tại frame xe che ≥ 30% mặt đường.
   - *Ví dụ âm*: `c02` f14–f19, tách 3 track `drivable` riêng lẻ và bật `occluded=true` cả 20 frame khi mặt đường vẫn thoáng.
   - *Nguồn*: `CR-45-03` · Ca khó `EC-04`, `EC-09` (`QCV-21`, `QCV-24`).

9. **[R-SIGN-08] Xử lý mặt sau biển, biển mờ & biển tên đường** — Mã form: `CR-45-04` · *Trạng thái: CHỜ COACH DUYỆT*.
   - (a) **Không gán** mặt sau biển báo (chỉ gán khi thấy mặt trước).
   - (b) Biển thấy mặt trước nhưng mờ không đọc được ký hiệu: nếu nhận rõ màu + hình dạng chuẩn GTĐB Việt Nam (tròn viền đỏ = `prohibition`, tam giác vàng = `danger`, tròn xanh = `mandatory`, chữ nhật xanh = `indication`) thì gán đúng nhóm đó; nếu không nhận rõ cả màu lẫn hình dạng thì gán `other` (bỏ qua nếu cạnh nhỏ < 12 px).
   - (c) Biển tên đường / chỉ dẫn giao thông nền xanh chữ nhật chuẩn GTĐB Việt Nam gán `sign_group=indication`; biển quảng cáo, biển hiệu cửa hàng không gán.
   - *Ví dụ dương*: `c03` f00–f11 bỏ qua mặt sau biển tròn (`t36`); `c01` biển tròn viền đỏ gán `prohibition` thay vì để `other` từ HSV.
   - *Ví dụ âm*: Gán `traffic_sign` cho mặt sau biển hoặc giữ mặc định `other` khi đã nhận rõ hình tròn viền đỏ.
   - *Nguồn*: `CR-45-04` · Ca khó `EC-05`, `EC-06` (`QC2`).

## 4. Ca chưa rõ còn để ngỏ

- Toàn bộ 4 câu hỏi mở ở v0 đã được đưa vào 4 form `CR-45-01` … `CR-45-04`. **Mọi form chưa được `Approve` (`Need info` hoặc chưa có phản hồi của coach) sẽ giữ nguyên ở mục này và đưa vào tiêu chí `Hold` trong [`decision.md`](decision.md).**
