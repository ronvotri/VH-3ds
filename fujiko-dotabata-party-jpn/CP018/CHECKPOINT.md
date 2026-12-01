# Fujiko Dotabata Party — CP018

- Main giữ nguyên 2358/2358 ID byte-for-byte từ CP017; QA_MAIN.json kế thừa CP017, không tuyên bố chạy lại validator main khi không có sửa main.
- Mở lại 152 PNG cần kiểm từ ZIP ảnh nguồn; đã xem đủ 10 bảng ảnh, đối chiếu hình liên quan, reference và BTXT. 29 ID cập nhật: 25 chốt bản dịch, 4 xác nhận không chữ. Lũy kế 3355 ID: 617 đã chép/dịch, 123 cần kiểm, 2129 không chữ, 486 giữ nguyên ký hiệu.
- KET_QUA_ANH/OVERLAY_CP018.jsonl là overlay 29 ID, không nối trùng. Blob SHA d8a4c868dc276920e8ebf9e34a3461c5283ea01c đã đọc lại trên GitHub, khớp cục bộ, commit 1172f81ae83d1cdcc8363c425d2720c9903e6a87.
- DS_TEXTURE_CAN_XU_LY.jsonl còn 740 ứng viên gồm 617 đã dịch và 123 chờ. DS_CAN_KIEM_NGU_CANH.jsonl là tập con 123 ID, phân luồng 57 chụp lại sau tích hợp, 12 chụp lại sau texture map, 38 kiểm layout/animation, 16 kiểm chữ/tên riêng. Danh sách chỉ là đề xuất xử lý, không phải lệnh sửa texture tự động. Xem HUONG_DAN_CP018.md trong ZIP để ghép đúng nhóm.
- QA: manifest CP017 khớp SHA256 và số byte; toàn bộ 152 PNG chờ decode được và đúng kích thước; 3355 ID/đường dẫn/thứ tự khớp nguồn; đúng 29 thay đổi. Không sửa pixel PNG, chưa kiểm runtime. Một số ngôi xưng chọn trung tính vì chưa xác nhận người nói; các hiệu ứng dựa trên bối cảnh vẫn cần thử trong game.

## Nối CP019

Ưu tiên văn bản manual (1671 pane, 1484 có tiếng Nhật). Đọc hướng dẫn gốc DICH_RIENG_MANUAL, giữ ID bản lớn/nhỏ và mã điều khiển, dùng thuật ngữ đã chốt ở main, không dịch lại 2358 ID chính hoặc 3355 bản ghi ảnh. Dùng validator gốc với MANUAL_SOURCE.jsonl. Chuyển 123 ảnh chờ sang quy trình tích hợp/QA, không coi chúng là đã duyệt. Còn font, texture, repack, CAN_RA_SOAT và test game.
