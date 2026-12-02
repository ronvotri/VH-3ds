# Fujiko CP025 — tích hợp đầu tiên, chưa kiểm runtime

Tiếp nhận ZIP FINAL-HANDOFF-CP024; chỉ dùng ba CONSOLIDATED, không dịch lại.
Đối chiếu nhánh Fujiko tại a4f5473b0eb26ae21240c4a45412397e5edbfe97.

- Xác minh hash 2.319 file RomFS và ba metadata nguồn của handoff.
- Main: chèn 2.358/2.358 bản ghi vào 485 BTXT. Kiểm toàn bộ 486 file/2.504
  chuỗi, no-op đúng byte, pointer/alignment, descriptor/nhãn/biến thể và controls;
  giữ 146 mục thử nghiệm/rỗng. Không có khác biệt số khi chuẩn hóa NFKC hai phía.
- Ba font riêng có đủ 134 chữ Việt hoa/thường; giữ mapping và glyph Nhật/icon
  còn dùng. Noto Sans SemiBold có SIL OFL được lưu kèm script. Xem FONT_QA.
- 78 ảnh chữ đơn đã đóng lại, giữ format/kích thước/padding/alpha và kiểm
  decode đọc lại. 36 DARC chứa ảnh thay đổi. Chưa chèn 539 bản dịch ảnh khác.
- Theo yêu cầu bổ sung, tạo logo “Tinh Hoa Hội Tụ!” theo ảnh mẫu thứ hai,
  kèm “Việt hóa bởi Votri Valley”. Dùng imagegen tích hợp, prompt và PNG mới
  nằm trong integration/assets. Thay ba fragment logo; giữ layout, animation,
  hình nhân vật, nền, copyright. Preview tĩnh không phải ảnh emulator.
- Manual: 1.671 ô hợp lệ, 4 U+3000 giữ đúng ID; 62 layout riêng đã rebuild,
  1.438 ô cần mở rộng. Chưa đóng gói vào Luma vì manual là content riêng và
  còn phụ thuộc font hệ thống. Không tuyên bố manual đã chơi được bằng patch.
- Candidate Luma có 525 file RomFS, 11.198.006 byte. Build lại ở thư mục mới,
  so 525 file hash khớp toàn bộ. Không sửa ExeFS, CIA, bản gốc hay save.

**Chưa kiểm boot/gameplay/hardware, chưa hoàn tất toàn bộ ảnh, không phát hành
như bản hoàn chỉnh.** 120/123 ảnh chờ còn phải xử lý; ba fragment tiêu đề được
thay bằng thiết kế mới của chủ dự án. CAN_RA_SOAT vẫn không tự động áp dụng.
Không đổi nhánh main hoặc nội dung dự án game khác.
