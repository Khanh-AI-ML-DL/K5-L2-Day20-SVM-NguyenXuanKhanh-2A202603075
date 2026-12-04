# Phân công Lab Day 20 · Nhóm 4 người

[Hướng dẫn chung](../README.md) · [Thư mục nộp](../submission/) · [Kịch bản 5 slide](../submission/present_outline.md)

Điền tên và mã sinh viên của B, C, D vào bảng này khi nhóm chốt nhân sự. Dùng mã A–D xuyên suốt để dễ bàn giao. Đây là kế hoạch phân công, các ô kiểm chỉ đánh dấu sau khi có kết quả.

| Mã | Họ tên | MSV | Vòng 1 | Vòng 2 |
|---|---|---|---|---|
| A | Nguyễn Xuân Khánh (trưởng nhóm) | 2A202603075 | Phụ trách dữ liệu, gán nhãn ann1 | Reviewer, chốt team-gold và quyết định QC |
| B | Trương Thành Đức | 2A202603034 | Quản lý CVAT, gán nhãn ann2 | Giữ guideline v1, tính đồng thuận và tổng hợp QC |
| C | Huỳnh Nhật Quang | 2A202603113 | Reviewer, kiểm chéo và ghi ca khó | Sửa độc lập bản ann1, bàn giao cho A |
| D | Võ Khắc Xuân Nguyên | 2A202503122 | Giữ guideline v0, gửi form và cập nhật v1 | Sửa độc lập bản ann2, tổng hợp slide và gói nộp |

## Trước buổi học

Mỗi người chuẩn bị 3 video ứng viên để cả nhóm có 12 video chọn 10. Ghi nguồn, giấy phép hoặc sự đồng ý, thời điểm cắt và loại cảnh. Ưu tiên thêm cảnh mưa hoặc đêm nếu có. Không dùng clip do người lái tự quay.

| Người | Cảnh cần tìm | Việc cần thử trước 09:30 |
|---|---|---|
| A | Giao lộ có đèn | Kiểm tra FFmpeg, công cụ cắt frame, tạo ảnh ghép và model pre-label |
| B | Đường có vạch rõ | Tạo task thử trên CVAT, nội suy track, xuất XML và thử công cụ đo đồng thuận |
| C | Hẻm, vạch mờ hoặc bị che | Đọc Road v2.0, đối chiếu mã QC, chuẩn bị cách chọn mẫu |
| D | Đoạn có nhiều biển báo | Kiểm tra quyền truy cập Drive, Sheet, Form và chuẩn bị khung 5 slide |

## Chia clip vòng 1

Sau khi xem video, đặt mã c01 cho giao lộ có đèn khó nhất và c02 cho đoạn vạch mờ hoặc bị xe máy che nhiều. Ghi cảnh thực tế vào [sources.csv](../submission/sources.csv). Chỉ đánh dấu `overlap=yes` cho hai clip chung. Các mã dưới đây là phương án dự kiến.

| Clip | Người gán | Loại | Người kiểm mẫu vòng 2 |
|---|---|---|---|
| c01 | A + B | Chung, hai task riêng | A đối chiếu team-gold |
| c02 | A + B | Chung, hai task riêng | A đối chiếu team-gold |
| c03 | A | Riêng | B |
| c04 | A | Riêng | B |
| c05 | A | Riêng | C |
| c06 | B | Riêng | A |
| c07 | B | Riêng | A |
| c08 | B | Riêng | D |
| c09 | C | Riêng | D |
| c10 | D | Riêng | C |

**Khối lượng vòng 1** · A và B mỗi người 100 frame. C và D mỗi người 20 frame, đồng thời phụ trách kiểm tra và tài liệu. Tổng cộng 200 frame khác nhau, 240 lượt gán và 12 task CVAT.

B tạo 8 task riêng và 4 task cho c01, c02. A và B làm hai clip chung trước, mỗi người một bản, không trao đổi cách gán đến 11:30. C chỉ kiểm chéo clip riêng trong vòng 1.

## Lịch làm việc và bàn giao

| Giờ | A · Khánh | B · CVAT | C · Kiểm tra | D · Tài liệu |
|---|---|---|---|---|
| 09:30–09:40 | Chốt mã nhóm và gom video | Kiểm tra tài khoản CVAT | Lọc nguồn không hợp lệ | Điền danh sách nhóm và mở biểu mẫu |
| 09:40–10:05 | Chốt nguồn, cắt 200 frame, chạy kiểm tra | Chọn mốc cắt và tạo 12 task | Kiểm 4 loại cảnh, ảnh ghép và chọn 2 clip chung | Nhập nguồn, ghi lý do loại clip và bàn giao cho A trước khi cắt |
| 10:05–10:20 | Đếm cảnh, gán thử 1 frame | Cấu hình 4–5 lớp, gán thử 1 frame | Gán thử 1 frame khác, ghi ít nhất 3 ca khó | Viết v0 một trang, ghi lý do chọn lớp và vùng bỏ qua |
| 10:20–10:35 | Chạy model trên 1 clip riêng | Đưa kết quả vào CVAT, kiểm khả năng dùng track | Rà 10 track đầu và tìm 3 chỗ bỏ sót | Ghi số giữ, sửa, xoá, bỏ sót và lý do chọn model |
| 10:35–11:05 | Gán c01–c05, xuất XML | Gán c01, c02, c06–c08, xuất XML | Gán và xuất c09, kiểm chéo clip riêng đã xong | Gán và xuất c10, rà đủ các file vòng 1 |
| 11:05–11:20 | Tính chỉ số v0 | Kiểm cặp XML và thứ tự frame | Chọn 3 chỗ đồng thuận thấp nhất | Ghi báo cáo v0 và Sheet lớp |
| 11:30–11:50 | Phân tích lỗi ID, ước lượng track bị ảnh hưởng | Chuẩn bị bằng chứng đã che thông tin cá nhân | Phân loại A–D, hoàn tất ít nhất 5 ca | Gửi ít nhất 3 form, ghi phản hồi và bàn giao v1 cho B |
| 11:50–11:58 | Chuẩn bị đối chiếu, kiểm QCD-25–27 | Rà mã form và quy tắc đã duyệt, chuẩn bị tính v1 | Sửa bản sao ann1 của c01, c02 | Sửa bản sao ann2 của c01, c02 |
| 11:58–12:06 | Chốt 2 bản gold, kiểm 15 nhãn | Tính v1 trước khi hợp nhất, kiểm 15 nhãn | Kiểm 15 nhãn và rà bằng chứng | Kiểm 15 nhãn và cập nhật khung slide |
| 12:06–12:10 | Chốt quyết định, viết memo 5 dòng | Tổng hợp phiếu QC và báo cáo v0 → v1 | Đối chiếu mã lỗi với mẫu | Kiểm tra ca chờ coach, rà danh mục nộp |
| 12:10–12:20 | Slide 1 và 3 | Slide 2 | Slide 4 | Slide 5, ghép và xuất PDF |
| 12:20–12:50 | Trình bày dữ liệu và IAA | Trình bày quy trình | Giải thích 2 ca khó | Trình bày quyết định và bài học |
| 12:50–13:00 | Xác nhận đủ bài, làm form cá nhân | Rà XML, làm form cá nhân | Rà QC, làm form cá nhân | Nộp gói nhóm trên Drive, làm form cá nhân |

Nghỉ 11:20–11:30. Nếu thiếu thời gian, giữ cả hai clip chung và phần đo đồng thuận. Lúc 10:05, nếu có 8–9 clip hợp lệ thì ghi số thực tế vào memo và chia lại clip riêng. Dưới 8 clip thì xin gói dự phòng của coach.

## Lưu hai vòng và kiểm tra chất lượng

- Giữ nguyên bản xuất vòng 1. Lưu XML trong [cvat_export](../submission/cvat_export/) theo các thư mục `v0/`, `v1/` và `team-gold/`. Ví dụ với c01, dùng `v0/<TEAM>_c01_ann1.xml`, `v1/<TEAM>_c01_ann1.xml`, `team-gold/<TEAM>_c01_gold.xml`. Bản ann2 làm tương tự.
- C và D sửa riêng theo quy tắc được duyệt. B tính F1, độ lệch vạch, kappa, ID switch và flicker trên hai bản độc lập của cùng hai clip. Ghi rõ người sửa thay đổi giữa hai vòng. A đối chiếu các bản rồi lưu bản chuẩn riêng.
- Mỗi người lấy 15 nhãn khác nhau từ hai clip riêng được giao kiểm, ưu tiên 8 nhãn ở clip đầu và 7 ở clip sau. Ghi mã nhãn, clip, frame, track và người kiểm kể cả khi đạt. Nếu thiếu, lấy từ clip khác do người khác gán và tránh trùng mẫu. B xác nhận đủ ít nhất 60 nhãn riêng biệt.
- A kiểm nguồn, quyền riêng tư và quy cách trên toàn bộ dữ liệu. Mẫu dưới 60 thì kiểm thêm. Thiếu thông tin nguồn thì Hold, nguồn không được phép thì loại clip. Lỗi nặng khác hoặc lỗi chính trên 5% thì Rework. Nếu còn ca chờ duyệt thì Hold. Các trường hợp còn lại được Release.

## Kiểm trước khi nộp

- [ ] **A** bàn giao [nguồn](../submission/sources.csv), ảnh ghép, thư mục frame, hai bản team-gold và [memo](../submission/decision.md).
- [ ] **B** rà XML hai vòng, [báo cáo đồng thuận](../submission/iaa_report.md), [QC](../submission/qc2_sheet.csv) và xuất guideline v1 thành PDF.
- [ ] **C** kiểm [ca khó](../submission/edge_cases.csv), mã của ít nhất 3 form, kết quả duyệt và [báo cáo pre-label](../submission/prelabel_report.md). Mục tiêu có ít nhất 1 form được duyệt.
- [ ] **D** xuất guideline v0 thành PDF, rà [nhật ký thay đổi](../submission/changelog.md), xuất `present.pdf` và kiểm ảnh đã làm mờ mặt, biển số, che GPS trước khi nộp.
- [ ] **Cả 4 người** hoàn thành riêng 3 câu exit ticket và 3 câu retro.
